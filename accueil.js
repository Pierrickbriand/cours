/* pierrickbriand.fr : accueil « formateur » et pages des formations.
   Trois rôles : renvoyer les anciens liens vers la page des simulations, afficher les prochains
   jours libres (lus par l'Atelier du formateur), envoyer la demande de formation à l'Atelier.
   Tant que le service ne répond pas, le formulaire ouvre la messagerie du visiteur. */
(function () {
  'use strict';

  var CONFIG = {
    email: 'formation@pierrickbriand.fr',
    rdv: 'https://calendar.app.google/65meyYWGSbjqdfsQA',
    // Planning de rendez-vous Google Agenda, affiché dans la page au clic (aucun échange avec Google avant ce clic).
    rdvIntegre: 'https://calendar.google.com/calendar/appointments/schedules/AcZssZ3wxTWz63tEWHlHmfrhbPdHmUld-bfQNNRl2lxPPdRVm4vjo4_igsydWpiJwjPK_BieOe5j-thi?gv=true',
    endpoint: 'https://script.google.com/macros/s/AKfycbwvyFm2CsUrDzXGqqItVq8fx3NA-278M4jG9HVcFYgRQ1jg354T2alXY7QHUWAz2VDk/exec'
  };

  /* Anciens liens de l'accueil (avant le 5 décembre 2026) : ces ancres vivent maintenant sur /simulations. */
  var ANCIENNES_ANCRES = ['#devis', '#demonstration', '#simulations', '#dispositif', '#pilote', '#faq', '#profil', '#qui'];
  if (document.body.hasAttribute('data-accueil') && ANCIENNES_ANCRES.indexOf(location.hash) >= 0) {
    location.replace('/simulations' + location.hash);
    return;
  }

  var $ = function (s) { return document.querySelector(s); };

  /* ---------------- Réservation d'un échange, dans la page ----------------
     Les boutons « Réserver un échange » ouvrent le planning dans une fenêtre de la page.
     Sans JavaScript, ou si la fenêtre n'est pas disponible, le lien ouvre l'agenda dans un nouvel onglet. */
  var fenetre = null;
  function ouvrirReservation() {
    if (!fenetre) {
      fenetre = document.createElement('dialog');
      fenetre.className = 'reservation';
      fenetre.setAttribute('aria-labelledby', 'reservation-titre');
      var tete = document.createElement('div'); tete.className = 'reservation-tete';
      var titre = document.createElement('h2'); titre.id = 'reservation-titre'; titre.textContent = 'Réserver un échange de 30 minutes';
      var fermer = document.createElement('button'); fermer.type = 'button'; fermer.className = 'bouton bouton-marine'; fermer.textContent = 'Fermer';
      fermer.addEventListener('click', function () { fenetre.close(); });
      tete.appendChild(titre); tete.appendChild(fermer);
      var cadre = document.createElement('iframe'); cadre.title = 'Planning de rendez-vous de Pierrick Briand'; cadre.src = CONFIG.rdvIntegre;
      var secours = document.createElement('p'); secours.className = 'reservation-secours';
      var lien = document.createElement('a'); lien.href = CONFIG.rdv; lien.target = '_blank'; lien.rel = 'noopener'; lien.textContent = 'Ouvrir l’agenda dans un nouvel onglet';
      secours.appendChild(document.createTextNode('Le planning ne s’affiche pas ? ')); secours.appendChild(lien);
      fenetre.appendChild(tete); fenetre.appendChild(cadre); fenetre.appendChild(secours);
      fenetre.addEventListener('click', function (ev) { if (ev.target === fenetre) fenetre.close(); }); // clic sur le fond
      document.body.appendChild(fenetre);
    }
    fenetre.showModal();
  }
  if (window.HTMLDialogElement) {
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('a[data-rdv]') : null;
      if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button) return; // clic modifié : le lien s'ouvre normalement
      ev.preventDefault();
      ouvrirReservation();
    });
  }

  /* ---------------- Prochains jours libres ---------------- */
  function dateEnClair(iso) {
    var p = iso.split('-'), d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2], 12));
    var jour = d.toLocaleDateString('fr-FR', { weekday: 'long', timeZone: 'UTC' });
    var mois = d.toLocaleDateString('fr-FR', { month: 'long', timeZone: 'UTC' });
    return jour + ' ' + (+p[2] === 1 ? '1er' : +p[2]) + ' ' + mois;
  }
  var liste = $('#dispos-liste');
  if (liste && window.fetch) {
    fetch(CONFIG.endpoint + '?dispos=1')
      .then(function (r) { return r.json(); })
      .then(function (rep) {
        if (!rep || !rep.ok || !Array.isArray(rep.jours) || !rep.jours.length) return;
        var jours = rep.jours.filter(function (j) { return /^\d{4}-\d{2}-\d{2}$/.test(j); }).slice(0, 3);
        if (jours.length < 3) return; // moins de trois dates : la carte garde son invitation à réserver
        liste.textContent = '';
        jours.forEach(function (j) { var li = document.createElement('li'); li.textContent = dateEnClair(j); liste.appendChild(li); });
        $('#dispos').hidden = false;
        var attente = $('#dispos-attente'); if (attente) attente.hidden = true;
      })
      .catch(function () { /* la carte garde son lien vers l'agenda */ });
  }

  /* ---------------- Demande de formation ---------------- */
  var form = $('#demande');
  if (!form) return;

  // Une page de formation renvoie ici avec ?formation=… : la liste est déjà réglée.
  var voulu = new URLSearchParams(location.search).get('formation'), besoin = $('#c-besoin');
  if (voulu && besoin) {
    Array.prototype.forEach.call(besoin.options, function (o) { if (o.getAttribute('data-cle') === voulu) besoin.value = o.value; });
  }

  var erreur = $('#demande-erreur'), bouton = $('#demande-envoyer');
  var val = function (id) { var n = $('#' + id); return n ? n.value.trim() : ''; };
  var emailValide = function (e) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e); };

  function merci(mode) {
    var bloc = document.createElement('div');
    bloc.className = 'merci'; bloc.setAttribute('role', 'status'); bloc.tabIndex = -1;
    var titre = document.createElement('strong'), texte = document.createElement('p');
    if (mode === 'service') {
      titre.textContent = 'Merci, votre demande est bien reçue.';
      texte.textContent = 'Un e-mail de confirmation vient de vous être envoyé. Je vous réponds sous 48 heures ouvrées.';
    } else {
      titre.textContent = 'Votre messagerie s’ouvre avec le message prêt.';
      texte.textContent = 'Il ne part qu’après votre clic sur « Envoyer ». Je vous réponds sous 48 heures ouvrées.';
    }
    bloc.appendChild(titre); bloc.appendChild(texte);
    form.textContent = ''; form.appendChild(bloc); bloc.focus();
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var d = {
      type: 'formation', prenom: val('c-prenom'), nom: val('c-nom'), fonction: val('c-fonction'), organisme: val('c-org'), ville: val('c-ville'),
      email: val('c-mail'), tel: val('c-tel'), besoin: val('c-besoin'), public: val('c-public'), lieu: val('c-lieu'), periode: val('c-periode'),
      message: val('c-msg'), canal: (form.querySelector('input[name="c-canal"]:checked') || {}).value || 'e-mail', piege: val('c-site')
    };
    var manque = !d.prenom ? 'c-prenom' : !d.nom ? 'c-nom' : !d.organisme ? 'c-org' : !emailValide(d.email) ? 'c-mail' : (d.canal === 'téléphone' && !d.tel) ? 'c-tel' : '';
    if (manque) {
      erreur.textContent = manque === 'c-mail' ? 'Indiquez une adresse e-mail valide.' : manque === 'c-tel' ? 'Indiquez un numéro de téléphone pour être rappelé.' : 'Indiquez votre prénom, votre nom et votre organisme.';
      $('#' + manque).focus();
      return;
    }
    erreur.textContent = '';
    bouton.disabled = true; bouton.textContent = 'Envoi en cours…';
    var lignes = ['Bonjour,', '', 'Je souhaite un échange au sujet d’une formation.', '',
      'Nom : ' + d.prenom + ' ' + d.nom, 'Fonction : ' + d.fonction, 'Organisme : ' + d.organisme, 'Ville : ' + d.ville, 'E-mail : ' + d.email, 'Téléphone : ' + d.tel, '',
      'Formation souhaitée : ' + d.besoin, 'Public et nombre de participants : ' + d.public, 'Lieu : ' + d.lieu, 'Période souhaitée : ' + d.periode, 'Précisions : ' + d.message, '',
      'Je préfère être recontacté par ' + d.canal + '.'];
    var repli = function () {
      location.href = 'mailto:' + CONFIG.email + '?subject=' + encodeURIComponent('Demande de formation – ' + d.organisme) + '&body=' + encodeURIComponent(lignes.join('\n'));
      merci('messagerie');
    };
    if (!window.fetch) return repli();
    // Corps en texte brut : le navigateur n'envoie pas de pré-requête, ce que l'Atelier (Apps Script) exige.
    fetch(CONFIG.endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(Object.assign({ action: 'collecte', consentement: true }, d)) })
      .then(function (r) { return r.json(); })
      .then(function (rep) {
        if (rep && rep.ok) return merci('service');
        if (rep && rep.err === 'patienter') { erreur.textContent = 'Le service est très sollicité. Réessayez dans un moment, ou réservez un échange.'; bouton.disabled = false; bouton.textContent = 'Envoyer ma demande'; return; }
        repli();
      })
      .catch(repli);
  });
})();
