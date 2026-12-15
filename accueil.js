/* pierrickbriand.fr : accueil « formateur » et pages des formations.
   Quatre rôles : renvoyer les anciens liens vers la page des simulations, afficher les prochains
   jours libres (lus par l'Atelier du formateur), réserver un échange, envoyer la demande de formation à l'Atelier.
   Tant que le service ne répond pas, le formulaire ouvre la messagerie du visiteur. */
(function () {
  'use strict';

  var CONFIG = {
    email: 'formation@pierrickbriand.fr',
    rdv: 'https://calendar.app.google/65meyYWGSbjqdfsQA',
    // Planning de rendez-vous Google Agenda : repli affiché si l'Atelier ne donne pas les créneaux.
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

  /* ---------------- Origine d'une campagne ----------------
     Un lien de campagne porte une marque : pierrickbriand.fr/?de=linkedin. Elle suit le visiteur de page en page,
     ajoutée aux liens internes, sans rien écrire sur son appareil. Elle part avec une demande ou une réservation. */
  var origine = (new URLSearchParams(location.search).get('de') || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 20);
  if (origine) {
    Array.prototype.forEach.call(document.querySelectorAll('a[href]'), function (a) {
      var h = a.getAttribute('href');
      if (!h || h.charAt(0) !== '/' || h.charAt(1) === '/' || /[?&]de=/.test(h) || /\.pdf(\?|#|$)/.test(h)) return; // liens internes seulement
      var ancre = h.indexOf('#') >= 0 ? h.slice(h.indexOf('#')) : '', base = ancre ? h.slice(0, h.indexOf('#')) : h;
      a.setAttribute('href', base + (base.indexOf('?') >= 0 ? '&' : '?') + 'de=' + origine + ancre);
    });
  }

  /* ---------------- Réservation d'un échange, dans la page ----------------
     Les boutons « Réserver un échange » ouvrent une fenêtre en trois étapes : le créneau, les coordonnées, la confirmation.
     Les créneaux viennent de l'Atelier du formateur, qui les lit dans Google Agenda et y crée le rendez-vous.
     Si l'Atelier ne répond pas, la fenêtre affiche le planning Google Agenda. Sans JavaScript, le lien ouvre l'agenda. */
  var el = function (balise, classe, texte) { var n = document.createElement(balise); if (classe) n.className = classe; if (texte != null) n.textContent = texte; return n; };
  var bouton = function (classe, texte, action) { var b = el('button', classe, texte); b.type = 'button'; if (action) b.addEventListener('click', action); return b; };
  var ESP = ' ', JOURS_COURTS = ['lun.', 'mar.', 'mer.', 'jeu.', 'ven.'];
  var utc = function (iso) { var p = iso.split('-'); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2], 12)); };
  var isoDe = function (d) { return d.toISOString().slice(0, 10); };
  var decale = function (iso, n) { var d = utc(iso); d.setUTCDate(d.getUTCDate() + n); return isoDe(d); };
  var lundiDe = function (iso) { var d = utc(iso); return decale(iso, -((d.getUTCDay() + 6) % 7)); };
  var moisDe = function (iso) { return utc(iso).toLocaleDateString('fr-FR', { month: 'long', timeZone: 'UTC' }); };
  var numero = function (iso) { var n = +iso.slice(8); return n === 1 ? '1er' : String(n); };
  var jourEnClair = function (iso) { return utc(iso).toLocaleDateString('fr-FR', { weekday: 'long', timeZone: 'UTC' }) + ' ' + numero(iso) + ESP + moisDe(iso); };
  var heureEnClair = function (h) { return +h.slice(0, 2) + ESP + 'h' + ESP + h.slice(3); };
  var finDe = function (h, duree) { var m = +h.slice(0, 2) * 60 + +h.slice(3) + duree; return (m < 600 ? '0' : '') + Math.floor(m / 60) + ':' + (m % 60 < 10 ? '0' : '') + (m % 60); };
  var majuscule = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); };

  var rdv = { fenetre: null, corps: null, etapes: [], jours: [], duree: 30, semaine: '', jour: '', heure: '', avis: '', saisie: {} };

  function rdvEtape(n) { rdv.etapes.forEach(function (e, i) { e.classList.toggle('actif', i === n); if (i === n) e.setAttribute('aria-current', 'step'); else e.removeAttribute('aria-current'); }); }
  function rdvVider() { rdv.corps.textContent = ''; rdv.corps.className = 'rdv-corps'; }
  function rdvHeures(iso) { var j = rdv.jours.filter(function (x) { return x.jour === iso; })[0]; return j ? j.heures : []; }
  function rdvQuand() { return jourEnClair(rdv.jour) + ', de' + ESP + heureEnClair(rdv.heure) + ' à' + ESP + heureEnClair(finDe(rdv.heure, rdv.duree)); }

  function rdvGoogle() { // repli : le planning Google Agenda, comme avant
    rdvVider(); rdv.corps.classList.add('rdv-repli'); rdv.fenetre.classList.add('rdv-sans-etapes');
    var cadre = el('iframe'); cadre.title = 'Planning de rendez-vous de Pierrick Briand'; cadre.src = CONFIG.rdvIntegre;
    var secours = el('p', 'rdv-secours', 'Le planning ne s’affiche pas ? ');
    var lien = el('a', '', 'Ouvrir l’agenda dans un nouvel onglet'); lien.href = CONFIG.rdv; lien.target = '_blank'; lien.rel = 'noopener';
    secours.appendChild(lien); rdv.corps.appendChild(cadre); rdv.corps.appendChild(secours);
  }

  function rdvMessage(titre, texte, avecCourriel) {
    rdvVider(); rdv.corps.classList.add('rdv-centre');
    var bloc = el('div', 'rdv-message'); bloc.setAttribute('role', 'status'); bloc.tabIndex = -1;
    bloc.appendChild(el('h3', '', titre)); bloc.appendChild(el('p', '', texte));
    if (avecCourriel) { var a = el('a', 'bouton bouton-marine', 'Écrire à ' + CONFIG.email); a.href = 'mailto:' + CONFIG.email; bloc.appendChild(a); }
    rdv.corps.appendChild(bloc); bloc.focus();
  }

  function rdvCreneau() {
    rdvEtape(0); rdvVider();
    var premier = rdv.jours[0].jour, dernier = rdv.jours[rdv.jours.length - 1].jour;
    if (!rdv.semaine) rdv.semaine = lundiDe(rdv.jour || premier);
    var semaine = [0, 1, 2, 3, 4].map(function (i) { return decale(rdv.semaine, i); });
    if (semaine.indexOf(rdv.jour) < 0 || !rdvHeures(rdv.jour).length) { rdv.jour = semaine.filter(function (j) { return rdvHeures(j).length; })[0] || ''; rdv.heure = ''; }
    if (rdv.jour && rdvHeures(rdv.jour).indexOf(rdv.heure) < 0) rdv.heure = '';

    var cote = el('div', 'rdv-cote');
    var photo = el('img'); photo.src = '/assets/portrait-2026.webp'; photo.alt = 'Portrait de Pierrick Briand'; photo.width = 96; photo.height = 96;
    cote.appendChild(photo);
    cote.appendChild(el('h3', '', 'Parlons de votre projet de formation'));
    cote.appendChild(el('p', '', 'Nous verrons votre public, votre objectif, le format et les dates possibles.'));
    var points = el('ul');
    ['30' + ESP + 'minutes' + ESP + ';', 'en visio ou par téléphone, à votre choix' + ESP + ';', 'une proposition sous 48' + ESP + 'heures ouvrées.'].forEach(function (t) { points.appendChild(el('li', '', t)); });
    cote.appendChild(points);

    var choix = el('div', 'rdv-choix');
    if (rdv.avis) { var avis = el('p', 'rdv-avis', rdv.avis); avis.setAttribute('role', 'alert'); choix.appendChild(avis); rdv.avis = ''; }
    var tete = el('div', 'rdv-semaine');
    var d0 = semaine[0], d4 = semaine[4], memeMois = d0.slice(0, 7) === d4.slice(0, 7);
    var titre = el('h3', '', 'Semaine du ' + numero(d0) + (memeMois ? '' : ESP + moisDe(d0)) + ' au ' + numero(d4) + ESP + moisDe(d4) + ' ' + d4.slice(0, 4));
    titre.setAttribute('aria-live', 'polite');
    var fleches = el('div', 'rdv-fleches');
    var avant = bouton('rdv-fleche', '‹', function () { rdv.semaine = decale(rdv.semaine, -7); rdv.jour = ''; rdvCreneau(); rdv.corps.querySelector('.rdv-fleche').focus(); });
    avant.setAttribute('aria-label', 'Semaine précédente'); avant.disabled = rdv.semaine <= lundiDe(premier);
    var apres = bouton('rdv-fleche', '›', function () { rdv.semaine = decale(rdv.semaine, 7); rdv.jour = ''; rdvCreneau(); rdv.corps.querySelectorAll('.rdv-fleche')[1].focus(); });
    apres.setAttribute('aria-label', 'Semaine suivante'); apres.disabled = decale(rdv.semaine, 7) > dernier;
    fleches.appendChild(avant); fleches.appendChild(apres); tete.appendChild(titre); tete.appendChild(fleches); choix.appendChild(tete);

    var ligne = el('div', 'rdv-jours');
    semaine.forEach(function (iso, i) {
      var nb = rdvHeures(iso).length;
      var b = bouton('rdv-jour' + (iso === rdv.jour ? ' actif' : ''), null, function () { rdv.jour = iso; rdv.heure = ''; rdvCreneau(); var a = rdv.corps.querySelector('.rdv-jour.actif'); if (a) a.focus(); });
      b.appendChild(el('span', 'rdv-jour-nom', JOURS_COURTS[i])); b.appendChild(el('span', 'rdv-jour-num', String(+iso.slice(8)))); b.appendChild(el('span', 'rdv-jour-etat', nb ? 'libre' : 'complet'));
      b.setAttribute('aria-label', jourEnClair(iso) + (nb ? ', ' + nb + (nb > 1 ? ' créneaux libres' : ' créneau libre') : ', complet'));
      b.setAttribute('aria-pressed', iso === rdv.jour ? 'true' : 'false');
      b.disabled = !nb;
      ligne.appendChild(b);
    });
    choix.appendChild(ligne);

    var zone = el('div', 'rdv-zone');
    if (rdv.jour) {
      zone.appendChild(el('p', 'rdv-legende', majuscule(jourEnClair(rdv.jour)) + ' · heure de Paris'));
      var grille = el('div', 'rdv-heures');
      rdvHeures(rdv.jour).forEach(function (h) {
        var b = bouton('rdv-heure' + (h === rdv.heure ? ' actif' : ''), heureEnClair(h), function () { rdv.heure = h; rdvCreneau(); var a = rdv.corps.querySelector('.rdv-heure.actif'); if (a) a.focus(); });
        b.setAttribute('aria-pressed', h === rdv.heure ? 'true' : 'false');
        grille.appendChild(b);
      });
      zone.appendChild(grille);
    } else {
      zone.appendChild(el('p', 'rdv-legende', 'Aucun créneau libre cette semaine. Regardez la semaine suivante.'));
    }
    choix.appendChild(zone);

    var pied = el('div', 'rdv-pied');
    var resume = el('p', 'rdv-resume'); resume.setAttribute('aria-live', 'polite');
    if (rdv.heure) { resume.appendChild(document.createTextNode('Créneau choisi' + ESP + ': ')); resume.appendChild(el('strong', '', rdvQuand())); }
    else resume.textContent = 'Choisissez un jour, puis une heure.';
    var suite = bouton('bouton bouton-marine bouton-grand', 'Continuer', rdvCoordonnees); suite.disabled = !rdv.heure;
    pied.appendChild(resume); pied.appendChild(suite); choix.appendChild(pied);

    rdv.corps.appendChild(cote); rdv.corps.appendChild(choix);
  }

  function rdvCoordonnees() {
    rdvEtape(1); rdvVider();
    var cote = el('div', 'rdv-cote');
    cote.appendChild(el('p', 'rdv-surtitre', 'Votre rendez-vous'));
    var quand = el('h3'); quand.appendChild(document.createTextNode(majuscule(jourEnClair(rdv.jour)) + ' ' + rdv.jour.slice(0, 4))); quand.appendChild(el('br'));
    quand.appendChild(document.createTextNode('de' + ESP + heureEnClair(rdv.heure) + ' à' + ESP + heureEnClair(finDe(rdv.heure, rdv.duree))));
    cote.appendChild(quand);
    cote.appendChild(el('p', '', 'Heure de Paris. Vous recevrez une invitation d’agenda par e-mail.'));
    var changer = bouton('rdv-lien', 'Changer de créneau', function () { memoriser(); rdvCreneau(); });
    cote.appendChild(changer);

    var form = el('form', 'rdv-form'); form.noValidate = true;
    var modes = el('fieldset', 'rdv-modes'); modes.appendChild(el('legend', '', 'Comment souhaitez-vous échanger' + ESP + '?'));
    [['visio', 'En visio'], ['téléphone', 'Par téléphone']].forEach(function (m) {
      var l = el('label', 'rdv-mode'), r = el('input'); r.type = 'radio'; r.name = 'r-mode'; r.value = m[0]; r.checked = (rdv.saisie.mode || 'visio') === m[0];
      l.appendChild(r); l.appendChild(document.createTextNode(' ' + m[1])); modes.appendChild(l);
    });
    form.appendChild(modes);
    var champs = el('div', 'rdv-champs'), C = {};
    var champ = function (id, libelle, type, complet, large) {
      var c = el('div', 'rdv-champ' + (large ? ' large' : '')), l = el('label', '', libelle), i = el('input');
      i.id = id; i.type = type; l.htmlFor = id; if (complet) i.autocomplete = complet; i.value = rdv.saisie[id] || '';
      c.appendChild(l); c.appendChild(i); champs.appendChild(c); C[id] = i; return i;
    };
    champ('r-prenom', 'Prénom', 'text', 'given-name'); champ('r-nom', 'Nom', 'text', 'family-name');
    champ('r-fonction', 'Fonction', 'text', 'organization-title'); champ('r-org', 'Organisme', 'text', 'organization');
    champ('r-mail', 'Adresse e-mail', 'email', 'email'); champ('r-tel', 'Téléphone', 'tel', 'tel');
    champ('r-besoin', 'Votre besoin en une phrase', 'text', '', true);
    var piege = el('div', 'piege'); piege.setAttribute('aria-hidden', 'true');
    var lp = el('label', '', 'Site web'), ip = el('input'); ip.type = 'text'; ip.id = 'r-site'; ip.tabIndex = -1; ip.autocomplete = 'off'; lp.htmlFor = 'r-site';
    piege.appendChild(lp); piege.appendChild(ip); champs.appendChild(piege);
    form.appendChild(champs);
    var erreur = el('p', 'rdv-erreur'); erreur.setAttribute('role', 'alert'); form.appendChild(erreur);
    var pied = el('div', 'rdv-pied');
    pied.appendChild(el('p', 'rdv-note', 'En confirmant, vous acceptez d’être recontacté au sujet de ce rendez-vous. Vos données sont conservées 12' + ESP + 'mois au plus.'));
    var envoyer = el('button', 'bouton bouton-marine bouton-grand', 'Confirmer le rendez-vous'); envoyer.type = 'submit';
    pied.appendChild(envoyer); form.appendChild(pied);

    function memoriser() {
      Object.keys(C).forEach(function (k) { rdv.saisie[k] = C[k].value; });
      rdv.saisie.mode = (form.querySelector('input[name="r-mode"]:checked') || {}).value || 'visio';
    }
    form.addEventListener('input', function () { erreur.textContent = ''; });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault(); memoriser();
      var v = function (k) { return C[k].value.trim(); }, mode = rdv.saisie.mode;
      var manque = !v('r-prenom') ? 'r-prenom' : !v('r-nom') ? 'r-nom' : !v('r-org') ? 'r-org' : !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v('r-mail')) ? 'r-mail' : (mode === 'téléphone' && v('r-tel').replace(/\D/g, '').length < 9) ? 'r-tel' : '';
      if (manque) {
        erreur.textContent = manque === 'r-mail' ? 'Indiquez une adresse e-mail valide.' : manque === 'r-tel' ? 'Indiquez le numéro où vous appeler.' : 'Indiquez votre prénom, votre nom et votre organisme.';
        C[manque].focus(); return;
      }
      erreur.textContent = ''; envoyer.disabled = true; envoyer.textContent = 'Réservation en cours…';
      var reprendre = function (texte) { erreur.textContent = texte; envoyer.disabled = false; envoyer.textContent = 'Confirmer le rendez-vous'; };
      var corps = { action: 'collecte', type: 'rdv', consentement: true, debut: rdv.jour + 'T' + rdv.heure, mode: mode, prenom: v('r-prenom'), nom: v('r-nom'), fonction: v('r-fonction'),
        organisme: v('r-org'), email: v('r-mail'), tel: v('r-tel'), besoin: v('r-besoin'), piege: ip.value, de: origine };
      // Corps en texte brut : le navigateur n'envoie pas de pré-requête, ce que l'Atelier (Apps Script) exige.
      fetch(CONFIG.endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(corps) })
        .then(function (r) { return r.json(); })
        .then(function (rep) {
          if (rep && rep.ok) return rdvConfirme(mode, v('r-mail'), v('r-tel'));
          var err = rep && rep.err;
          if (err === 'créneau pris') {
            if (Array.isArray(rep.jours)) rdv.jours = rep.jours;
            if (!rdv.jours.length) return rdvMessage('Aucun créneau libre pour le moment', 'Écrivez-moi : je vous propose un horaire par retour.', true);
            rdv.avis = 'Ce créneau vient d’être réservé. Choisissez-en un autre : vos coordonnées sont gardées.'; rdv.heure = '';
            return rdvCreneau();
          }
          if (err === 'déjà réservé') return reprendre('Vous avez déjà réservé un échange aujourd’hui. Pour le déplacer, répondez à l’invitation reçue.');
          if (err === 'téléphone requis') { C['r-tel'].focus(); return reprendre('Indiquez le numéro où vous appeler.'); }
          if (err === 'e-mail invalide') { C['r-mail'].focus(); return reprendre('Indiquez une adresse e-mail valide.'); }
          reprendre('Le service est occupé. Réessayez dans un instant.');
        })
        .catch(function () { reprendre('La réservation n’a pas abouti. Vérifiez votre connexion, puis réessayez.'); });
    });
    rdv.corps.appendChild(cote); rdv.corps.appendChild(form);
    C['r-prenom'].focus();
  }

  function rdvConfirme(mode, mail, tel) {
    rdvEtape(2); rdvVider(); rdv.corps.classList.add('rdv-centre');
    var bloc = el('div', 'rdv-message'); bloc.setAttribute('role', 'status'); bloc.tabIndex = -1;
    bloc.appendChild(el('p', 'rdv-surtitre', 'Rendez-vous confirmé'));
    bloc.appendChild(el('h3', '', majuscule(rdvQuand())));
    bloc.appendChild(el('p', '', mode === 'téléphone' ? 'Je vous appelle au ' + tel + '.' : 'Nous échangerons en visio.'));
    bloc.appendChild(el('p', '', 'Une invitation d’agenda vient de partir à ' + mail + '. Pour déplacer ou annuler le rendez-vous, répondez à cette invitation.'));
    bloc.appendChild(bouton('bouton bouton-marine', 'Fermer', function () { rdv.fenetre.close(); }));
    rdv.corps.appendChild(bloc); bloc.focus();
    rdv.jours = []; rdv.heure = ''; // à la prochaine ouverture, l'agenda est relu
  }

  function ouvrirReservation() {
    if (!rdv.fenetre) {
      var f = rdv.fenetre = el('dialog', 'reservation'); f.setAttribute('aria-labelledby', 'reservation-titre');
      var tete = el('div', 'rdv-tete'), titres = el('div');
      titres.appendChild(el('p', 'rdv-surtitre', 'Pierrick Briand · ingénieur pédagogique'));
      var titre = el('h2', '', 'Réserver un échange de 30' + ESP + 'minutes'); titre.id = 'reservation-titre'; titres.appendChild(titre);
      tete.appendChild(titres); tete.appendChild(bouton('bouton bouton-fantome', 'Fermer', function () { f.close(); }));
      var fil = el('ol', 'rdv-etapes');
      ['Le créneau', 'Vos coordonnées', 'Confirmation'].forEach(function (t, i) { var li = el('li'); li.appendChild(el('span', '', String(i + 1))); li.appendChild(el('span', '', t)); fil.appendChild(li); rdv.etapes.push(li); });
      rdv.corps = el('div', 'rdv-corps');
      f.appendChild(tete); f.appendChild(fil); f.appendChild(rdv.corps);
      f.addEventListener('click', function (ev) { if (ev.target === f) f.close(); }); // clic sur le fond
      document.body.appendChild(f);
    }
    rdv.fenetre.showModal();
    if (rdv.jours.length) return; // déjà chargé : on retrouve l'écran laissé
    rdv.fenetre.classList.remove('rdv-sans-etapes'); rdvEtape(0); rdvVider(); rdv.corps.classList.add('rdv-centre');
    var attente = el('p', 'rdv-attente', 'Lecture de l’agenda…'); attente.setAttribute('role', 'status'); rdv.corps.appendChild(attente);
    if (!window.fetch) return rdvGoogle();
    fetch(CONFIG.endpoint + '?creneaux=1')
      .then(function (r) { return r.json(); })
      .then(function (rep) {
        if (!rep || !rep.ok || !Array.isArray(rep.jours)) return rdvGoogle(); // Atelier pas encore à jour : planning Google
        rdv.jours = rep.jours.filter(function (j) { return j && /^\d{4}-\d{2}-\d{2}$/.test(j.jour) && Array.isArray(j.heures) && j.heures.length; })
          .map(function (j) { return { jour: j.jour, heures: j.heures.filter(function (h) { return /^\d{2}:\d{2}$/.test(h); }) }; });
        rdv.duree = +rep.duree || 30; rdv.semaine = ''; rdv.jour = ''; rdv.heure = '';
        if (!rdv.jours.length) return rdvMessage('Aucun créneau libre pour le moment', 'Écrivez-moi : je vous propose un horaire par retour.', true);
        rdvCreneau();
      })
      .catch(rdvGoogle);
  }
  if (window.HTMLDialogElement) {
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('a[data-rdv]') : null;
      if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button) return; // clic modifié : le lien s'ouvre normalement
      ev.preventDefault();
      ouvrirReservation();
    });
    // Lien venu d'un PDF ou d'un e-mail : pierrickbriand.fr/#rdv ouvre la réservation dès l'arrivée sur la page.
    if (location.hash === '#rdv') ouvrirReservation();
    window.addEventListener('hashchange', function () { if (location.hash === '#rdv') ouvrirReservation(); });
  }

  /* ---------------- Demande de programme, de tarif ou de date : fenêtre ---------------- */
  var fenetreDemande = $('#fenetre-demande');
  function ouvrirDemande() {
    if (!fenetreDemande.open) fenetreDemande.showModal();
    var p = $('#c-prenom'); if (p && !p.value) p.focus();
  }
  if (fenetreDemande && window.HTMLDialogElement) {
    fenetreDemande.addEventListener('click', function (ev) { if (ev.target === fenetreDemande) fenetreDemande.close(); });
    var fermer = fenetreDemande.querySelector('[data-ferme]');
    if (fermer) fermer.addEventListener('click', function () { fenetreDemande.close(); });
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('a[data-demande], a[href="#contact"], a[href="/#contact"]') : null;
      if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button) return;
      ev.preventDefault();
      ouvrirDemande();
    });
    // Une page de formation renvoie ici avec ?formation=… ou #contact : la fenêtre s'ouvre, la liste est réglée plus bas.
    if (location.hash === '#contact' || new URLSearchParams(location.search).has('formation')) ouvrirDemande();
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

  var erreur = $('#demande-erreur'), envoi = $('#demande-envoyer');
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
      message: val('c-msg'), canal: (form.querySelector('input[name="c-canal"]:checked') || {}).value || 'e-mail', piege: val('c-site'), de: origine
    };
    var manque = !d.prenom ? 'c-prenom' : !d.nom ? 'c-nom' : !d.organisme ? 'c-org' : !emailValide(d.email) ? 'c-mail' : (d.canal === 'téléphone' && !d.tel) ? 'c-tel' : '';
    if (manque) {
      erreur.textContent = manque === 'c-mail' ? 'Indiquez une adresse e-mail valide.' : manque === 'c-tel' ? 'Indiquez un numéro de téléphone pour être rappelé.' : 'Indiquez votre prénom, votre nom et votre organisme.';
      $('#' + manque).focus();
      return;
    }
    erreur.textContent = '';
    envoi.disabled = true; envoi.textContent = 'Envoi en cours…';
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
        if (rep && rep.err === 'patienter') { erreur.textContent = 'Le service est très sollicité. Réessayez dans un moment, ou réservez un échange.'; envoi.disabled = false; envoi.textContent = 'Envoyer ma demande'; return; }
        repli();
      })
      .catch(repli);
  });
})();
