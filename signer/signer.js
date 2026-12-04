/* Page de signature des devis.
   Lit ?s=<jeton>, puis affiche la page de signature de l’Atelier (<exec>?signer=<jeton>) en plein cadre.
   Le jeton de signature reste la seule protection : il est contrôlé par l’Atelier, jamais par cette page. */
(function () {
  'use strict';

  // Adresse d’une application web Apps Script : script.google.com, chemin /macros/s/<id>/exec
  // (ou /a/macros/<domaine>/s/<id>/exec pour un compte Workspace). Rien d’autre n’est accepté.
  var ADRESSE_ATELIER = /^https:\/\/script\.google\.com\/(?:a\/macros\/[A-Za-z0-9.-]{1,100}\/|macros\/)s\/[A-Za-z0-9_-]{20,200}\/exec$/;
  // Forme prudente du jeton : lettres, chiffres et . _ ~ - ; à confirmer avec urlSign_ (Atelier).
  var FORME_JETON = /^[A-Za-z0-9._~-]{8,300}$/;

  var zone = document.getElementById('zone');
  var message = document.getElementById('message');
  var secours = document.getElementById('secours');
  var lienSecours = document.getElementById('lien-secours');

  function dire(texte, erreur) {
    message.textContent = texte;
    message.className = 'message' + (erreur ? ' message-erreur' : '');
  }

  function lireJeton() {
    var valeur = new URLSearchParams(window.location.search).get('s');
    return valeur && FORME_JETON.test(valeur) ? valeur : null;
  }

  function lireAdresse() {
    var meta = document.querySelector('meta[name="atelier-exec"]');
    var valeur = meta ? meta.getAttribute('content').trim() : '';
    return ADRESSE_ATELIER.test(valeur) ? valeur : null;
  }

  var jeton = lireJeton();
  var adresse = lireAdresse();

  if (!adresse) {
    dire('La signature en ligne n’est pas encore disponible. Répondez à l’e-mail reçu pour obtenir de l’aide.', true);
    return;
  }
  if (!jeton) {
    dire('Ce lien de signature est incomplet. Ouvrez de nouveau le lien reçu par e-mail.', true);
    return;
  }

  var cible = adresse + '?signer=' + encodeURIComponent(jeton);
  var cadre = document.createElement('iframe');
  cadre.title = 'Signature du devis';
  cadre.setAttribute('referrerpolicy', 'no-referrer');
  cadre.setAttribute('allow', 'clipboard-write');
  cadre.addEventListener('load', function () { message.hidden = true; });
  cadre.src = cible;
  zone.appendChild(cadre);

  lienSecours.href = cible;
  secours.hidden = false;
})();
