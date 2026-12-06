#!/usr/bin/env python3
"""Fabrique l'accueil « formateur » de pierrickbriand.fr, les pages des formations, robots.txt et sitemap.xml.

Usage : python3 src/fabriquer_accueil.py   (depuis la racine du dépôt « cours »)

Les textes des formations sont ici, dans FORMATIONS : pour en corriger une, modifier ce fichier puis relancer.
Ce dossier « src » n'est pas mis en ligne (voir .assetsignore).
"""
import html
import json
import os
import re

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://pierrickbriand.fr"
RDV = "https://calendar.app.google/65meyYWGSbjqdfsQA"
LETTRE = "https://www.linkedin.com/newsletters/p%C3%A9dagogie-ia-et-terrain-6907701356967424000/"
LINKEDIN = "https://www.linkedin.com/in/pierrickbriand/"
MAJ = "2026-12-06"
NB = " "  # espace insécable


def t(texte):
    """Texte vers HTML, avec les espaces insécables de la typographie française."""
    x = html.escape(texte, quote=False)
    for signe in (":", ";", "!", "?", "»"):
        x = x.replace(" " + signe, "&nbsp;" + signe)
    x = x.replace("« ", "«&nbsp;")
    x = re.sub(r"(\d) (h|jours|ans|minutes)\b", r"\1&nbsp;\2", x)
    return x.replace(NB, "&nbsp;")


ETABLISSEMENTS = [
    "Nantes Université", "Groupe Talis", "Audencia", "IONIS Education Group", "UCO", "Eduservices", "CNAM",
    "Vatel", "Eureka Education", "CCI Pays de la Loire", "Groupe Sup de Vinci", "ISO Nantes", "iA Sup'",
]

DUREE_LIBRE = "D'une demi-journée à deux jours, selon votre équipe"
MODALITES = ("Un ordinateur par participant. Nous fixons ensemble la taille du groupe, les prérequis "
             "et les exemples, tirés de votre secteur et de vos propres cas.")

FORMATIONS = [
    {
        "cle": "ia-formateurs",
        "public_court": "Formateurs",
        "titre": "L'IA au service de la mission de formateur",
        "carte": "Préparer ses séances, créer des supports et évaluer avec l'IA. Animée pour la CCI en 2026.",
        "intro": "Deux jours pour préparer ses séances, créer ses supports et publier un cours avec l'IA générative. Chaque formateur travaille sur sa propre formation.",
        "public": "Formateurs et responsables pédagogiques",
        "duree": "2 jours, de 9 h à 17 h",
        "format": "En salle, ateliers pratiques",
        "titre_objectifs": "À la fin des deux jours, chaque formateur sait :",
        "objectifs": [
            "choisir l'outil d'IA générative adapté à chaque étape de son travail de formateur",
            "créer vite des contenus et des supports adaptés à son public",
            "concevoir des activités qui font participer les apprenants",
            "alléger ses tâches administratives et la promotion de sa formation",
            "constituer sa propre boîte à outils d'IA pour la formation",
        ],
        "titre_programme": "Quatre parties, de la découverte à la publication",
        "programme": [
            ("Jour 1 · matin", "Découvrir Claude", "Comprendre ce que fait une IA générative et ce qu'elle ne fait pas. Rédiger ses premières consignes et les améliorer."),
            ("Jour 1 · après-midi", "Travailler avec Claude", "Joindre ses documents, créer un projet avec ses instructions et enregistrer une compétence, par exemple son style d'écriture."),
            ("Jour 2 · matin", "Concevoir sa formation", "Formuler ses objectifs avec la taxonomie de Bloom, puis bâtir le déroulé et les activités de sa propre formation."),
            ("Jour 2 · après-midi", "Fabriquer et publier son cours", "Produire une page de cours interactive avec Claude et la mettre en ligne."),
        ],
        "emporte": ("Le dossier du formateur", "Un cahier de commande de sa formation et une feuille de route pour la suite, rédigés pendant les deux jours."),
        "methode": ("Un guide pas à pas, sans diaporama", "Les participants suivent une page interactive que j'ai conçue pour cette formation. Elle reste accessible après la session."),
        "reference": ("La CCI Pays de la Loire", "Formation proposée aux formateurs des centres de la CCI. Dernière session : Angers, 26 et 27 octobre 2026."),
        "appel": "Parlons de vos formateurs et de vos dates",
    },
    {
        "cle": "decouvrir-ia-generative",
        "public_court": "Tous publics",
        "titre": "Découvrir l'IA générative",
        "carte": "Comprendre le fonctionnement, rédiger des consignes efficaces, connaître les limites et les risques.",
        "intro": "Une première formation pour une équipe qui débute. Vos collaborateurs comprennent l'outil, rédigent de bonnes consignes et repartent avec des usages sûrs.",
        "public": "Toute équipe qui débute avec l'IA",
        "duree": DUREE_LIBRE,
        "format": "En salle ou à distance, ateliers pratiques",
        "titre_objectifs": "À la fin de la formation, chaque participant sait :",
        "objectifs": [
            "expliquer simplement comment fonctionnent les modèles de texte et d'image",
            "rédiger une consigne précise : rôle, contexte, tâche, ton et format",
            "améliorer un résultat par essais successifs, en expliquant chaque correction",
            "produire des textes pour plusieurs canaux et des visuels fidèles à une charte",
            "repérer les limites : erreurs, biais, droits d'auteur",
            "placer l'IA dans son travail de façon mesurée et responsable",
        ],
        "titre_programme": "Quatre temps, de la compréhension à la mise en pratique",
        "programme": [
            ("Temps 1", "Comprendre", "Ce que font les modèles, ce qu'ils ne font pas, et une première consigne."),
            ("Temps 2", "Écrire", "Un laboratoire éditorial : un même message décliné pour plusieurs canaux, corrigé pas à pas."),
            ("Temps 3", "Créer", "Des visuels cohérents avec une charte graphique, et le contrôle de ce qui est produit."),
            ("Temps 4", "Mettre en pratique", "Une production complète sur un cas de votre entreprise, présentée au groupe."),
        ],
        "emporte": ("Ses consignes types", "Chaque participant repart avec ses consignes testées et une production complète sur un cas réel."),
        "methode": ("Faire d'abord, expliquer ensuite", "Chaque notion passe par un exercice sur ordinateur, dans une page interactive qui guide le travail."),
        "reference": ("Des écoles de commerce et de communication", "Formation animée du Bachelor au Mastère, avec une campagne complète comme fil rouge."),
        "appel": "Parlons de votre équipe et de ses usages",
    },
    {
        "cle": "ia-fonctions-entreprise",
        "public_court": "Services de l'entreprise",
        "titre": "L'IA dans les fonctions de l'entreprise",
        "carte": "Prospection des commerciaux, contenus du service communication, études du service marketing : un atelier par métier.",
        "intro": "Chaque service a ses tâches et ses contraintes. La formation avance fonction par fonction : chacun travaille sur les cas de son métier.",
        "public": "Services commercial, communication, marketing, ressources humaines, gestion",
        "duree": DUREE_LIBRE,
        "format": "En salle, un atelier par fonction",
        "titre_objectifs": "À la fin de la formation, chaque service sait :",
        "objectifs": [
            "repérer, dans son métier, les tâches que l'IA accélère ou améliore",
            "optimiser la prospection des commerciaux : veille, ciblage, messages",
            "produire les contenus du service communication, notamment pour les réseaux sociaux",
            "appuyer le service marketing dans ses études et ses plans",
            "appliquer des règles d'usage communes à toute l'entreprise",
        ],
        "titre_programme": "Un atelier par fonction, puis un projet commun",
        "programme": [
            ("Atelier 1", "Marketing, communication et relation client", "Étude d'un marché, contenus, réponses aux clients."),
            ("Atelier 2", "Ressources humaines et juridique", "Rédaction, synthèse de documents, points de vigilance sur les données personnelles."),
            ("Atelier 3", "Finance et opérations", "Lecture de tableaux, contrôle des chiffres, suivi de l'activité."),
            ("Atelier 4", "Le projet commun", "Un cas qui mobilise plusieurs services, pour fixer des habitudes de travail partagées."),
        ],
        "emporte": ("Un projet par service", "Chaque service repart avec ses instructions rédigées et un cas traité de bout en bout."),
        "methode": ("Vos cas, vos documents", "Les ateliers partent des tâches réelles de vos équipes. Vous choisissez les fonctions à couvrir."),
        "reference": ("Des écoles de management", "Module animé en quatre séances, avec une marque comme fil rouge pour tous les ateliers."),
        "appel": "Parlons de vos services et de leurs priorités",
    },
    {
        "cle": "strategie-gouvernance-ia",
        "public_court": "Dirigeants et encadrants",
        "titre": "Stratégie et gouvernance de l'IA",
        "carte": "Cadrer un projet d'IA, estimer ses coûts et son retour, fixer les règles et rester conforme au RGPD.",
        "intro": "Pour ceux qui décident et qui répondent des choix. La formation donne une méthode pour cadrer un projet d'IA, le chiffrer avec prudence et fixer les règles.",
        "public": "Dirigeants, encadrants, responsables de projet",
        "duree": DUREE_LIBRE,
        "format": "En salle, étude de cas et mise en situation",
        "titre_objectifs": "À la fin de la formation, chaque participant sait :",
        "objectifs": [
            "cadrer un projet d'IA en sept composants",
            "décomposer les coûts d'une solution d'IA en cinq postes",
            "estimer un retour sur investissement prudent : gains divisés par deux, coûts doublés",
            "situer les parties prenantes selon leur intérêt et leur pouvoir",
            "poser les repères de gouvernance : politique d'IA, registre des systèmes, comité",
            "respecter le RGPD et le règlement européen sur l'IA, avec un humain dans la boucle",
            "garder un regard critique sur les promesses des éditeurs",
        ],
        "titre_programme": "Du cadrage à la décision",
        "programme": [
            ("Temps 1", "Piloter un projet d'IA", "Cadrage, parties prenantes, conduite du changement."),
            ("Temps 2", "Gouverner un projet d'IA", "Politique d'IA, registre des systèmes, systèmes à haut risque, responsabilité."),
            ("Temps 3", "Du cadrage au dossier défendable", "Coûts, retour sur investissement prudent, risques et parades."),
            ("Temps 4", "Décider en comité", "Chaque groupe instruit un dossier et motive sa décision."),
        ],
        "emporte": ("Un dossier de cadrage", "Chaque participant repart avec un dossier de cadrage et une décision motivée, sur un projet de son entreprise."),
        "methode": ("Une décision à prendre", "La formation se termine par un comité de gouvernance simulé : on y défend un projet, chiffres à l'appui."),
        "reference": ("Une école de management", "Formation animée en Bachelor 3, en séminaires et en cours, sur des cas d'entreprises."),
        "appel": "Parlons de vos projets d'IA et de vos règles",
    },
    {
        "cle": "ia-metiers-vente",
        "public_court": "Équipes commerciales",
        "titre": "L'IA dans les métiers de la vente",
        "carte": "Prospecter, préparer un rendez-vous et suivre ses clients avec l'IA.",
        "intro": "Pour des commerciaux qui vendent à des entreprises. Ils gagnent du temps sur la prospection et construisent un outil de suivi adapté à leur cycle de vente.",
        "public": "Commerciaux, ingénieurs d'affaires, responsables commerciaux",
        "duree": DUREE_LIBRE,
        "format": "En salle, ateliers pratiques",
        "titre_objectifs": "À la fin de la formation, chaque commercial sait :",
        "objectifs": [
            "repérer les tâches commerciales que l'IA accélère ou améliore",
            "rédiger une consigne structurée et l'améliorer par essais successifs",
            "mener une veille, qualifier des prospects et personnaliser ses messages",
            "rédiger le cahier de commande d'un outil : utilisateurs, fonctions, données",
            "suivre son activité : objectifs, relances, tableau de bord",
            "respecter le RGPD et le règlement européen sur l'IA dans un outil commercial",
        ],
        "titre_programme": "De la prospection à l'outil de suivi",
        "programme": [
            ("Temps 1", "L'IA et le métier de commercial", "Ce qui change dans le métier, ce qui ne change pas."),
            ("Temps 2", "Optimiser sa prospection", "Veille, ciblage, messages personnalisés, préparation du rendez-vous."),
            ("Temps 3", "Cadrer son outil et protéger les données", "Le cahier de commande d'une application d'aide à la vente."),
            ("Temps 4", "Construire et piloter", "Une première version de l'outil, reliée à la messagerie, à l'agenda et à un tableau de suivi."),
        ],
        "emporte": ("Un kit de prospection", "Ses consignes de veille et de messages, et le cahier de commande de son outil de suivi."),
        "methode": ("La preuve par l'exemple", "Je montre mon propre outil de prospection, construit avec l'IA, puis chacun adapte la méthode à son activité."),
        "reference": ("Des Mastères d'ingénieurs d'affaires", "Formation animée auprès de futurs ingénieurs d'affaires en alternance."),
        "appel": "Parlons de votre équipe commerciale",
    },
    {
        "cle": "ia-strategie-marketing",
        "public_court": "Équipes marketing",
        "titre": "Intégrer l'IA dans sa stratégie marketing",
        "carte": "Étude de marché, positionnement, contenus : l'IA à chaque étape du plan.",
        "intro": "L'IA au service d'une stratégie marketing existante : comprendre les outils, analyser ses données clients, puis placer l'IA dans le plan de la marque, avec méthode.",
        "public": "Responsables et chargés de marketing",
        "duree": DUREE_LIBRE,
        "format": "En salle ou à distance, ateliers pratiques",
        "titre_objectifs": "À la fin de la formation, chaque participant sait :",
        "objectifs": [
            "expliquer les notions clés de l'IA et leur rôle en marketing",
            "choisir un outil adapté à une tâche marketing et justifier ce choix",
            "rédiger une consigne efficace, la tester et l'améliorer",
            "analyser des données clients, segmenter et personnaliser, en contrôlant les résultats",
            "intégrer l'IA dans une stratégie marketing existante, avec ses indicateurs",
            "repérer les risques éthiques et juridiques : RGPD, règlement européen sur l'IA",
        ],
        "titre_programme": "Trois temps, des outils à la stratégie",
        "programme": [
            ("Temps 1", "Comprendre l'IA et ses outils marketing", "Les notions, les outils, la rédaction de consignes."),
            ("Temps 2", "L'IA au service du client", "Données clients, segmentation, personnalisation, contrôle des résultats."),
            ("Temps 3", "Intégrer l'IA dans la stratégie", "La place de l'IA dans le plan de la marque, ses indicateurs et ses limites."),
        ],
        "emporte": ("Un journal d'usage", "Les consignes testées, les résultats obtenus et la place de l'IA dans le plan marketing de la marque."),
        "methode": ("Un regard critique", "Chaque résultat produit par l'IA est vérifié : qualité, erreurs repérées, limites."),
        "reference": ("Des Bachelors en marketing et commerce", "Module animé auprès de responsables commerciaux et marketing en formation."),
        "appel": "Parlons de votre marque et de votre plan",
    },
    {
        "cle": "creer-application-metier",
        "public_court": "Fonctions support",
        "titre": "Créer son application métier avec l'IA",
        "carte": "Sans savoir coder, construire un outil de suivi ou de gestion dans Google Workspace.",
        "intro": "Aucune connaissance en programmation n'est demandée. Chaque participant part d'un besoin de son service et construit, avec l'IA, un outil qui fonctionne.",
        "public": "Ressources humaines, gestion, administration, toute fonction support",
        "duree": DUREE_LIBRE,
        "format": "En salle, un projet par participant ou par groupe",
        "titre_objectifs": "À la fin de la formation, chaque participant sait :",
        "objectifs": [
            "cadrer une idée d'application : utilisateurs, fonctions, données",
            "construire une page avec l'IA, sans écrire de code soi-même",
            "tester son outil et le corriger",
            "le relier à une base de données simple, dans un tableur",
            "présenter son application et prévoir la suite",
        ],
        "titre_programme": "Cinq étapes, de l'idée à la présentation",
        "programme": [
            ("Étape 1", "Cadrer son application", "Le besoin, les utilisateurs, les données nécessaires."),
            ("Étape 2", "Construire sa page", "Une première version produite avec l'IA, à partir du cahier de commande."),
            ("Étape 3", "Tester et améliorer", "Les essais, les erreurs, les corrections."),
            ("Étape 4", "Brancher ses données", "L'outil lit et enregistre dans un tableur partagé."),
            ("Étape 5", "Présenter", "Chaque projet est présenté au groupe, avec ses limites et ses prochaines étapes."),
        ],
        "emporte": ("Une application qui fonctionne", "Un outil utilisable dès le lendemain, et la méthode pour en construire d'autres."),
        "methode": ("Je ne suis pas développeur", "J'ai construit ainsi mon propre outil de gestion. Je transmets une méthode que j'utilise chaque jour."),
        "reference": ("Des Mastères en ressources humaines et en hôtellerie", "En atelier, un groupe a conçu une application de suivi du budget formation de son entreprise."),
        "appel": "Parlons de l'outil qui manque à votre service",
    },
]


def entete(accueil):
    p = "" if accueil else "/"
    return f"""<a class="lien-evitement" href="#contenu">Aller au contenu</a>

<header class="entete sombre">
  <div class="conteneur entete-interieur">
    <a class="marque" href="/" aria-label="Pierrick Briand, accueil">Pierrick Briand</a>
    <nav class="nav" aria-label="Navigation principale">
      <a class="lien-nav" href="{p}#formations">Formations IA</a>
      <a class="lien-nav" href="{p}#preuves">Mes outils</a>
      <a class="lien-nav" href="{p}#parcours">Parcours</a>
      <a class="lien-nav" href="/simulations">Simulations</a>
      <a class="bouton bouton-fantome" href="/connexion">S'identifier</a>
      <a class="bouton bouton-clair" href="{p}#contact">Réserver un échange</a>
    </nav>
  </div>
</header>
"""


PIED = f"""<footer class="pied sombre">
  <div class="conteneur pied-interieur">
    <span>© 2026 Pierrick Briand. Tous droits réservés.<br>Déclaration d'activité n°&nbsp;52&nbsp;44&nbsp;08717&nbsp;44. Cet enregistrement ne vaut pas agrément de l'État.</span>
    <span>Exonération de TVA, article 261-4-4°&nbsp;a du CGI · <a href="/mentions">Mentions légales</a> · <a href="/mentions#donnees">Vos données</a></span>
  </div>
</footer>
"""


# Preuve de propriété demandée par Bing Webmaster Tools (6 décembre 2026) : accueil seulement.
BING = '<meta name="msvalidate.01" content="6AD6CED30D2794359431FBF83917B643">\n'


def tete(titre, description, chemin, donnees):
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titre)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{SITE}{chemin}">
{BING if chemin == "/" else ""}<meta name="theme-color" content="#14213B">
<meta property="og:title" content="{html.escape(titre)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{chemin}">
<meta property="og:image" content="{SITE}/assets/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="Formations à l'IA générative – Pierrick Briand">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="fr_FR">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%231F3D66'/%3E%3Ccircle cx='32' cy='26' r='12' fill='%23C9E2F7'/%3E%3Cpath d='M12 56v-8a20 20 0 0 1 40 0v8z' fill='%23fff'/%3E%3C/svg%3E">
<link rel="preload" href="/assets/fonts/poppins-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/poppins-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/accueil.css">
<script type="application/ld+json">{json.dumps(donnees, ensure_ascii=False)}</script>
</head>
"""


PERSONNE = {
    "@type": "Person", "@id": SITE + "/#pierrick-briand", "name": "Pierrick Briand", "url": SITE + "/",
    "image": SITE + "/assets/portrait-2026.webp", "jobTitle": "Ingénieur pédagogique, formateur en intelligence artificielle",
    "description": "Formateur indépendant en intelligence artificielle générative et en marketing, pour les entreprises et l'enseignement supérieur.",
    "knowsAbout": ["Intelligence artificielle générative", "Ingénierie pédagogique", "Marketing digital", "Gouvernance de l'IA", "Formation professionnelle"],
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Université de Rennes 1"},
    "address": {"@type": "PostalAddress", "addressRegion": "Pays de la Loire", "addressCountry": "FR"},
    "sameAs": [LINKEDIN],
}


def page_accueil():
    cartes = "\n".join(
        f"""        <article class="carte formation">
          <p class="public">{t(f['public_court'])}</p>
          <h3><a href="/formations/{f['cle']}">{t(f['titre'])}</a></h3>
          <p>{t(f['carte'])}</p>
          <a class="lien-carte" href="/formations/{f['cle']}" aria-label="Voir le programme détaillé : {html.escape(f['titre'])}">Voir le programme détaillé</a>
        </article>""" for f in FORMATIONS)
    options = "\n".join(f"""              <option data-cle="{f['cle']}">{t(f['titre'])}</option>""" for f in FORMATIONS)
    puces = "\n".join(f"        <li>{t(n)}</li>" for n in ETABLISSEMENTS) + "\n" + "\n".join(f'        <li aria-hidden="true">{t(n)}</li>' for n in ETABLISSEMENTS)
    donnees = {"@context": "https://schema.org", "@graph": [
        PERSONNE,
        {"@type": "ProfessionalService", "@id": SITE + "/#formations-ia", "name": "Pierrick Briand – Formations en intelligence artificielle",
         "url": SITE + "/", "image": SITE + "/assets/portrait-2026.webp", "founder": {"@id": SITE + "/#pierrick-briand"},
         "areaServed": [{"@type": "AdministrativeArea", "name": "Pays de la Loire"}, {"@type": "AdministrativeArea", "name": "Bretagne"}],
         "address": {"@type": "PostalAddress", "addressRegion": "Pays de la Loire", "addressCountry": "FR"},
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Formations IA", "itemListElement": [
             {"@type": "Offer", "itemOffered": {"@type": "Course", "name": f["titre"], "url": f"{SITE}/formations/{f['cle']}"}} for f in FORMATIONS]}},
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Pierrick Briand", "inLanguage": "fr-FR"},
    ]}
    return tete("Formateur IA à Nantes – Pierrick Briand, ingénieur pédagogique",
                "Formateur IA à Nantes\u00a0: des formations pratiques à l'IA générative pour les entreprises, les écoles et les organismes de formation. Pays de la Loire, Bretagne.",
                "/", donnees) + f"""<body data-accueil>
{entete(True)}
<main id="contenu">
  <section class="hero sombre" id="top">
    <div class="bulles" aria-hidden="true"></div>
    <div class="conteneur hero-grille">
      <div class="hero-texte">
        <p class="etiquette">Formateur en intelligence artificielle · Pays de la Loire et Bretagne</p>
        <h1>Formez vos équipes et vos étudiants à l'IA, par la pratique</h1>
        <p class="hero-intro">Je suis Pierrick Briand, ingénieur pédagogique. Je forme salariés et étudiants à l'IA générative, sur leurs propres cas. Chaque participant construit un outil utile à son métier.</p>
        <div class="hero-actions">
          <a class="bouton bouton-clair bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Réserver un échange de 30&nbsp;minutes</a>
          <a class="bouton bouton-fantome bouton-grand" href="/presentation-pierrick-briand.pdf" download>Télécharger ma présentation (PDF)</a>
        </div>
        <div class="hero-chiffres">
          <div><strong>20&nbsp;ans</strong>de formation</div>
          <div><strong>684,5&nbsp;h</strong>dispensées en 2025</div>
          <div><strong>276</strong>apprenants en 2025</div>
        </div>
      </div>
      <aside class="carte-portrait" aria-label="Pierrick Briand">
        <img src="/assets/portrait-2026.webp" alt="Portrait de Pierrick Briand" width="220" height="220" fetchpriority="high">
        <div>
          <p class="nom">Pierrick Briand</p>
          <p class="role">Ingénieur pédagogique depuis 2016</p>
        </div>
        <div class="dispos">
          <p class="etiquette">Prochaines disponibilités</p>
          <div id="dispos" hidden>
            <ul id="dispos-liste"></ul>
            <p class="note">Dates à confirmer lors de notre échange.</p>
          </div>
          <p id="dispos-attente">Choisissez un créneau de 30&nbsp;minutes dans mon agenda.</p>
          <a class="bouton bouton-clair" href="{RDV}" target="_blank" rel="noopener" data-rdv>Voir les créneaux</a>
        </div>
      </aside>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-publics">
    <p class="etiquette">Deux publics, deux réponses</p>
    <h2 class="titre-section" id="t-publics">Vous dirigez une entreprise ou un centre de formation&nbsp;?</h2>
    <div class="rangee">
      <article class="carte carte-large">
        <h3>Entreprises et collectivités</h3>
        <p>Vos équipes testent l'IA chacune de leur côté. Il leur manque une méthode, des règles de prudence et des cas d'usage adaptés à leur métier.</p>
        <ul>
          <li>une demi-journée pour découvrir et cadrer les usages&nbsp;;</li>
          <li>une journée d'atelier sur vos propres documents&nbsp;;</li>
          <li>deux jours pour construire un outil métier&nbsp;;</li>
          <li>dans vos locaux ou dans une école partenaire.</li>
        </ul>
        <a class="bouton bouton-marine" href="#contact">Demander une proposition</a>
      </article>
      <article class="carte carte-large">
        <h3>Écoles, CFA et organismes de formation</h3>
        <p>Vous cherchez un intervenant qui tient une classe et suit chaque étudiant. Mes cours sont interactifs et je vous rends une progression lisible.</p>
        <ul>
          <li>IA générative, de l'initiation au projet d'application&nbsp;;</li>
          <li>IA appliquée au marketing et à la vente&nbsp;;</li>
          <li>marketing digital et marketing stratégique&nbsp;;</li>
          <li>suivi d'alternants et coordination pédagogique.</li>
        </ul>
        <a class="bouton bouton-turquoise" href="#contact">Voir mes disponibilités</a>
      </article>
    </div>
  </section>

  <section class="conteneur section" id="formations" aria-labelledby="t-formations">
    <p class="etiquette">Formations IA</p>
    <h2 id="t-formations">Sept formations, adaptées à votre métier</h2>
    <p class="chapeau">Chaque formation part de vos cas réels et de vos outils. Durée et tarif dépendent de votre public&nbsp;: demandez le programme, je vous réponds sous 48&nbsp;heures ouvrées.</p>
    <div class="grille-formations">
{cartes}
        <article class="carte carte-nuit formation sombre">
          <p class="public">Sur mesure</p>
          <h3>Votre besoin n'est pas dans la liste&nbsp;?</h3>
          <p>Je construis la formation à partir de vos métiers, de vos outils et de vos contraintes.</p>
          <a class="lien-carte" href="#contact">Parler de mon projet</a>
        </article>
    </div>
  </section>

  <section class="conteneur section" id="preuves" aria-labelledby="t-preuves">
    <p class="etiquette">La preuve par les outils</p>
    <h2 id="t-preuves">Je ne commente pas l'IA&nbsp;: je construis avec elle, chaque jour</h2>
    <p class="chapeau">Je ne suis pas développeur. J'ai conçu ces trois outils avec l'IA, pour mon propre métier. C'est cette méthode que je transmets.</p>
    <div class="rangee">
      <article class="carte carte-nuit tiers sombre">
        <h3>L'Atelier du formateur</h3>
        <p>Mon application de gestion&nbsp;: agenda, suivi des étudiants, prospection, devis et préparation de la facturation.</p>
        <a class="lien-carte" href="/atelier-du-formateur">Lire comment je l'ai construit</a>
      </article>
      <article class="carte carte-nuit tiers sombre">
        <h3>Des cours interactifs</h3>
        <p>Chaque étudiant répond dans la page du cours. Je suis sa progression et j'évalue ses travaux critère par critère.</p>
        <p class="note-carte">Dix minutes, sans inscription. Vos réponses restent dans votre navigateur.</p>
        <a class="lien-carte" href="/decouvrir-un-cours-interactif/" target="_blank" rel="noopener" aria-label="Essayer un cours (nouvel onglet)">Essayer un cours</a>
      </article>
      <article class="carte carte-nuit tiers sombre">
        <h3>Des simulations de gestion</h3>
        <p>Les apprenants décident, mesurent les conséquences et progressent, guidés par un coach IA.</p>
        <a class="lien-carte" href="/simulations">Découvrir les simulations</a>
      </article>
    </div>
    <div class="bandeau">
      <p class="etiquette">Écoles et groupes où j'ai enseigné</p>
      <ul class="defile">
{puces}
      </ul>
    </div>
  </section>

  <section class="conteneur section" id="parcours" aria-labelledby="t-parcours">
    <p class="etiquette">Parcours</p>
    <h2 class="titre-section" id="t-parcours">Vingt ans de formation, dont onze en IUT</h2>
    <div class="parcours">
      <div class="parcours-etapes">
        <div class="etape">
          <p class="date">Depuis 2016</p>
          <h3>Ingénieur pédagogique et formateur indépendant</h3>
          <p>Marketing et IA générative, du Bachelor au MBA. Dix ans de partenariat avec Apolearn&nbsp;: conception de parcours de formation en ligne avec les équipes pédagogiques.</p>
        </div>
        <div class="etape">
          <p class="date">2005 – 2016</p>
          <h3>Responsable de formation et enseignant en marketing</h3>
          <p>IUT de Saint-Nazaire, Nantes Université. Onze ans en DUT Techniques de commercialisation&nbsp;: programmes, coordination des intervenants.</p>
        </div>
      </div>
      <div class="parcours-diplomes carte">
        <h3>Diplômes et certifications</h3>
        <p class="diplome"><strong>Master d'ingénierie pédagogique, mention bien</strong><br>Intitulé du diplôme&nbsp;: métiers de la formation en économie-gestion. Université Rennes&nbsp;1, 2016.</p>
        <p class="diplome"><strong>Certification marketing digital et automatisation</strong><br>LiveMentor, 2026 (RS6710).</p>
        <p class="diplome"><strong>Conception et évaluation de dispositifs</strong><br>CNAM Nantes, 2012.</p>
      </div>
    </div>
    <div class="lettre sombre">
      <div>
        <p class="etiquette">Lettre d'information</p>
        <h3>«&nbsp;Pédagogie, IA et terrain&nbsp;»</h3>
        <p>Ma veille sur l'IA générative appliquée à la formation, suivie par 9&nbsp;500 abonnés sur LinkedIn.</p>
      </div>
      <a class="bouton bouton-clair bouton-grand" href="{LETTRE}" target="_blank" rel="noopener">S'abonner sur LinkedIn</a>
    </div>
  </section>

  <section class="conteneur section" id="contact" aria-labelledby="t-contact">
    <div class="contact sombre">
      <div class="contact-texte">
        <p class="etiquette">Parlons de votre besoin</p>
        <h2 id="t-contact">Demandez un programme, un tarif ou une date</h2>
        <p>Je vous réponds sous 48&nbsp;heures ouvrées, avec une proposition adaptée.</p>
        <a class="bouton bouton-clair bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Réserver un échange de 30&nbsp;minutes</a>
        <a class="bouton bouton-fantome bouton-grand" href="/presentation-pierrick-briand.pdf" download>Télécharger ma présentation (PDF)</a>
      </div>
      <form class="formulaire" id="demande" novalidate>
        <p class="etiquette">Qui êtes-vous&nbsp;?</p>
        <div class="champs">
          <div class="champ"><label for="c-prenom">Prénom</label><input id="c-prenom" type="text" autocomplete="given-name" maxlength="40" required></div>
          <div class="champ"><label for="c-nom">Nom</label><input id="c-nom" type="text" autocomplete="family-name" maxlength="60" required></div>
          <div class="champ"><label for="c-fonction">Fonction</label><input id="c-fonction" type="text" autocomplete="organization-title" maxlength="80"></div>
          <div class="champ"><label for="c-org">Organisme</label><input id="c-org" type="text" autocomplete="organization" maxlength="100" required></div>
          <div class="champ"><label for="c-ville">Ville</label><input id="c-ville" type="text" autocomplete="address-level2" maxlength="60"></div>
          <div class="champ"><label for="c-mail">Adresse e-mail</label><input id="c-mail" type="email" autocomplete="email" maxlength="120" required></div>
          <div class="champ"><label for="c-tel">Téléphone (facultatif)</label><input id="c-tel" type="tel" autocomplete="tel" maxlength="30"></div>
        </div>
        <p class="etiquette">Quel est votre besoin&nbsp;?</p>
        <div class="champs">
          <div class="champ"><label for="c-besoin">Formation souhaitée</label>
            <select id="c-besoin">
{options}
              <option data-cle="intervenant">Un intervenant pour mes étudiants</option>
              <option data-cle="simulation">Une simulation de gestion</option>
              <option data-cle="autre">Autre demande</option>
            </select></div>
          <div class="champ"><label for="c-public">Public et nombre de participants</label><input id="c-public" type="text" maxlength="160"></div>
          <div class="champ"><label for="c-lieu">Lieu de la formation</label>
            <select id="c-lieu"><option>Dans nos locaux</option><option>À distance</option><option>À définir</option></select></div>
          <div class="champ"><label for="c-periode">Période souhaitée</label><input id="c-periode" type="text" maxlength="80"></div>
        </div>
        <div class="champ"><label for="c-msg">Précisions (facultatif)</label><textarea id="c-msg" rows="3" maxlength="600"></textarea></div>
        <div class="piege" aria-hidden="true"><label for="c-site">Ne remplissez pas ce champ</label><input id="c-site" type="text" tabindex="-1" autocomplete="off"></div>
        <fieldset class="canal">
          <legend>Je préfère être recontacté</legend>
          <label><input type="radio" name="c-canal" value="e-mail" checked> par e-mail</label>
          <label><input type="radio" name="c-canal" value="téléphone"> par téléphone</label>
        </fieldset>
        <p class="erreur" id="demande-erreur" role="alert"></p>
        <button class="bouton bouton-clair bouton-grand" id="demande-envoyer" type="submit">Envoyer ma demande</button>
        <p class="mention">En envoyant, vous acceptez d'être recontacté au sujet de votre demande. Vous recevez aussitôt un e-mail de confirmation qui explique la suite. Vos données sont conservées 12&nbsp;mois au plus et effacées sur simple demande. <a href="/mentions#donnees">Vos données</a>.</p>
      </form>
    </div>
  </section>
</main>

{PIED}
<script src="/accueil.js" defer></script>
</body>
</html>
"""


def page_formation(f):
    objectifs = "\n".join(f"      <li>{t(o)}{'.' if i == len(f['objectifs']) - 1 else '&nbsp;;'}</li>" for i, o in enumerate(f["objectifs"]))
    parties = "\n".join(
        f"""      <article class="carte partie">
        <p class="moment">{t(m)}</p>
        <h3>{t(ti)}</h3>
        <p>{t(x)}</p>
      </article>""" for m, ti, x in f["programme"])
    blocs = "\n".join(
        f"""      <article class="carte tiers">
        <p class="etiquette">{etq}</p>
        <h3>{t(b[0])}</h3>
        <p>{t(b[1])}</p>
      </article>""" for etq, b in (("Ce que chacun emporte", f["emporte"]), ("Méthode", f["methode"]), ("Déjà animée pour", f["reference"])))
    chemin = f"/formations/{f['cle']}"
    donnees = {"@context": "https://schema.org", "@graph": [
        {"@type": "Course", "name": f["titre"], "description": f["intro"], "url": SITE + chemin, "inLanguage": "fr-FR",
         "provider": {"@type": "Person", "@id": SITE + "/#pierrick-briand", "name": "Pierrick Briand", "url": SITE + "/"},
         "audience": {"@type": "Audience", "audienceType": f["public"]}, "teaches": f["objectifs"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Formations IA", "item": SITE + "/#formations"},
            {"@type": "ListItem", "position": 2, "name": f["titre"], "item": SITE + chemin}]},
    ]}
    contact = f"/?formation={f['cle']}#contact"
    return tete(f"{f['titre']} – Formation IA | Pierrick Briand", f["intro"], chemin, donnees) + f"""<body>
{entete(False)}
<main id="contenu">
  <section class="hero-formation sombre">
    <div class="conteneur">
      <p class="fil"><a href="/#formations">Formations IA</a> · {t(f['public_court'])}</p>
      <h1>{t(f['titre'])}</h1>
      <p class="hero-intro">{t(f['intro'])}</p>
      <dl class="faits">
        <div><dt>Public</dt><dd>{t(f['public'])}</dd></div>
        <div><dt>Durée</dt><dd>{t(f['duree'])}</dd></div>
        <div><dt>Format</dt><dd>{t(f['format'])}</dd></div>
        <div><dt>Outil principal</dt><dd>Claude</dd></div>
      </dl>
      <div class="hero-actions">
        <a class="bouton bouton-clair bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Réserver un échange de 30&nbsp;minutes</a>
        <a class="bouton bouton-fantome bouton-grand" href="{contact}">Demander le programme et le tarif</a>
      </div>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-objectifs">
    <p class="etiquette">Objectifs</p>
    <h2 class="titre-section" id="t-objectifs">{t(f['titre_objectifs'])}</h2>
    <ul class="objectifs">
{objectifs}
    </ul>
  </section>

  <section class="conteneur section" id="programme" aria-labelledby="t-programme">
    <p class="etiquette">Programme</p>
    <h2 class="titre-section" id="t-programme">{t(f['titre_programme'])}</h2>
    <div class="rangee">
{parties}
    </div>
  </section>

  <section class="conteneur section" aria-label="Méthode et références">
    <div class="rangee">
{blocs}
    </div>
    <div class="modalites">
      <p><strong>Modalités pratiques.</strong> {t(MODALITES)}</p>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-appel">
    <div class="appel sombre">
      <div>
        <p class="etiquette">Cette formation pour votre équipe</p>
        <h2 id="t-appel">{t(f['appel'])}</h2>
        <p>Trente minutes en visio suffisent pour cadrer le besoin. Vous recevez ensuite le programme adapté et le devis.</p>
      </div>
      <div class="appel-actions">
        <a class="bouton bouton-clair bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Réserver un échange de 30&nbsp;minutes</a>
        <a class="bouton bouton-fantome bouton-grand" href="{contact}">Demander le programme et le tarif</a>
      </div>
    </div>
  </section>
</main>

{PIED}
<script src="/accueil.js" defer></script>
</body>
</html>
"""

ATELIER_FAIT = [
    ("Agenda et séances", "Il lit mon agenda, repère les séances de chaque école et signale les écarts de planning."),
    ("Suivi des étudiants", "Il rassemble la progression, les travaux rendus et les notes, critère par critère."),
    ("Prospection et clients", "Il garde la trace de chaque contact, de chaque échange et de la prochaine action."),
    ("Devis et facturation", "Il prépare les devis et les éléments de facturation à partir des séances faites."),
    ("Alertes", "Il me prévient quand un travail manque, quand une séance approche ou quand une relance attend."),
    ("Lien avec ce site", "Une demande de programme ou une réservation crée la fiche du contact, sans ressaisie."),
]
ATELIER_ETAPES = [
    ("Étape 1", "Je décris le besoin", "En français, avec mes mots et un cas réel de ma semaine."),
    ("Étape 2", "Je valide une maquette", "L'IA dessine l'écran. Rien n'est codé avant mon accord."),
    ("Étape 3", "L'IA code et teste", "Chaque version passe des essais automatiques avant la livraison."),
    ("Étape 4", "J'installe et j'essaie", "Je vérifie sur mes vraies données. Je signale ce qui ne va pas."),
]
ATELIER_RETIENS = [
    ("Le métier passe avant la technique", "Je sais ce qu'un formateur doit suivre. C'est cette connaissance qui guide l'IA."),
    ("De petites livraisons", "Une fonction à la fois, essayée le jour même. Les grandes refontes échouent."),
    ("L'IA se trompe, je vérifie", "Je relis chaque écran et je protège mes données. Elles restent dans mon espace Google."),
]
# Écrans réels de l'Atelier, fabriqués hors ligne à partir de son code, avec un jeu de données entièrement inventé (6 décembre 2026).
ATELIER_RUBRIQUES = [
    ("Semaine et agenda", "Ma semaine se lit en un coup d'œil.", [
        ("semaine", "La semaine.", "L'Atelier lit mon agenda et reconnaît chaque cours. Un point rouge signale ce qui manque avant une séance.", "Agenda de la semaine avec trois cours et un rendez-vous client"),
    ]),
    ("Cours et suivi des étudiants", "Chaque cours a sa fiche, chaque étudiant sa progression.", [
        ("cours", "La fiche d'un cours.", "Les gestes du jour sont au même endroit : écrire aux étudiants avant la séance, ouvrir le direct, partager le lien.", "Fiche du cours Marketing digital avec les actions rapides"),
        ("suivi", "Le suivi des étudiants.", "Je vois qui a ouvert le cours, qui est à jour et qui décroche. Un clic prépare le message.", "Situation des huit étudiants d'un cours"),
    ]),
    ("Notes et évaluation par critères", "Corriger, publier et relancer depuis un seul écran.", [
        ("notes", "Les notes d'une promotion.", "Chaque copie a son état : en attente, corrigée, publiée. L'export pour l'école se fait en un clic.", "Tableau des notes de huit étudiants avec leur état"),
        ("correction", "La correction critère par critère.", "La grille guide la note. L'étudiant reçoit ses points par critère et un commentaire.", "Fenêtre de correction d'une copie avec quatre critères notés"),
    ]),
    ("Prospection, devis et factures", "Du premier contact à la facture, sans ressaisie.", [
        ("prospection", "Les contacts.", "Écoles et entreprises, avec leur statut et la prochaine action à mener.", "Liste de six contacts avec leur statut"),
        ("contact", "La fiche d'un contact.", "Une demande de programme ou une réservation sur ce site crée la fiche, sans ressaisie.", "Fiche détaillée d'un organisme"),
        ("affaires", "Les affaires en cours.", "Chaque affaire porte un montant, une étape et une date de relance.", "Affaires ouvertes avec les montants par étape"),
        ("devis", "Les devis.", "Le client signe en ligne. Le devis accepté prépare la facture.", "Liste des devis par état, avec leurs montants"),
    ]),
]
ATELIER_APERCU = [
    ("9 h 00", "Séance · Marketing digital · groupe B"),
    ("3", "travaux à évaluer"),
    ("1", "devis à relancer"),
    ("2", "étudiants sans rendu cette semaine"),
]


def page_atelier():
    chemin = "/atelier-du-formateur"
    intro = "L'application qui gère mon activité de formateur. Je l'ai conçue avec l'IA, sans être développeur."
    cartes = lambda liste: "\n".join(f"""      <article class="carte tiers">
        <h3>{t(a)}</h3>
        <p>{t(b)}</p>
      </article>""" for a, b in liste)
    etapes = "\n".join(f"""      <article class="carte etape">
        <p class="moment">{t(m)}</p>
        <h3>{t(a)}</h3>
        <p>{t(b)}</p>
        <a class="lien-carte" href="/methode/{cle}" aria-label="Lire le récit : {t(a)}">Lire le récit</a>
      </article>""" for (m, a, b), cle in zip(ATELIER_ETAPES, [x["cle"] for x in METHODE]))
    def ecran(fichier, titre, texte, alt):
        return f"""          <figure class="ecran">
            <a href="/assets/atelier/{fichier}.webp" target="_blank" rel="noopener"><img src="/assets/atelier/{fichier}.webp" alt="{t(alt)}" width="1440" height="900" loading="lazy"></a>
            <figcaption><strong>{t(titre)}</strong> {t(texte)}</figcaption>
          </figure>"""
    rubriques = "\n".join(f"""      <details class="rubrique"{' open' if i == 0 else ''}>
        <summary><span class="rubrique-titre">{t(titre)}</span><span class="rubrique-resume">{t(resume)}</span></summary>
        <div class="rubrique-corps">
{chr(10).join(ecran(*e) for e in ecrans)}
        </div>
      </details>""" for i, (titre, resume, ecrans) in enumerate(ATELIER_RUBRIQUES))
    formation = "/formations/creer-application-metier"
    donnees = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": "L'Atelier du formateur", "description": intro, "url": SITE + chemin, "inLanguage": "fr-FR",
         "author": {"@type": "Person", "@id": SITE + "/#pierrick-briand", "name": "Pierrick Briand", "url": SITE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Mes outils", "item": SITE + "/#preuves"},
            {"@type": "ListItem", "position": 2, "name": "L'Atelier du formateur", "item": SITE + chemin}]},
    ]}
    return tete("L'Atelier du formateur – une application conçue avec l'IA | Pierrick Briand", intro, chemin, donnees) + f"""<body>
{entete(False)}
<main id="contenu">
  <section class="hero-formation sombre">
    <div class="conteneur">
      <p class="fil"><a href="/#preuves">Mes outils</a> · La preuve par les outils</p>
      <div class="hero-atelier">
        <div class="hero-atelier-texte">
          <h1>L'Atelier du formateur</h1>
          <p class="hero-intro">{t(intro)}</p>
          <dl class="faits">
            <div><dt>Version</dt><dd>5.315, au 5&nbsp;décembre&nbsp;2026</dd></div>
            <div><dt>Code</dt><dd>26&#8239;000 lignes, aucune écrite à la main</dd></div>
            <div><dt>Contrôle</dt><dd>28 bancs d'essais automatiques</dd></div>
          </dl>
        </div>
        <figure class="apercu-image">
          <a href="/assets/atelier/semaine.webp" target="_blank" rel="noopener"><img src="/assets/atelier/semaine.webp" alt="Écran « Semaine » de l'Atelier : agenda de la semaine avec trois cours et un rendez-vous client" width="1440" height="900"></a>
          <figcaption>Écran réel, données inventées</figcaption>
        </figure>
      </div>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-pourquoi">
    <p class="etiquette">Le point de départ</p>
    <h2 class="titre-section" id="t-pourquoi">Pourquoi je l'ai construit</h2>
    <div class="recit">
      <p>J'interviens dans une dizaine d'établissements. Chacun a son planning, ses groupes et ses règles de facturation.</p>
      <p>Je passais d'un tableur à un agenda, puis à ma messagerie. Aucun outil du marché ne couvrait mon métier en entier.</p>
      <p>J'ai donc décrit mon besoin à une IA. Nous avons construit l'outil pas à pas, une fonction après l'autre.</p>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-fait">
    <p class="etiquette">Au quotidien</p>
    <h2 class="titre-section" id="t-fait">Ce qu'il fait, écran par écran</h2>
    <p class="section-intro">Ouvrez une rubrique pour voir l'Atelier au travail. Ce sont ses vrais écrans. Les écoles, les étudiants, les entreprises et les montants affichés sont inventés.</p>
    <div class="ecrans">
{rubriques}
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-comment">
    <p class="etiquette">La méthode</p>
    <h2 class="titre-section" id="t-comment">Comment je l'ai construit</h2>
    <div class="rangee">
{etapes}
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-retiens">
    <p class="etiquette">Les leçons</p>
    <h2 class="titre-section" id="t-retiens">Ce que j'en retiens</h2>
    <div class="rangee">
{cartes(ATELIER_RETIENS)}
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-appel">
    <div class="appel sombre">
      <div>
        <p class="etiquette">Et pour votre métier</p>
        <h2 id="t-appel">Vous voulez la vôtre&nbsp;?</h2>
        <p>{t("Deux chemins. Vous apprenez à la construire, avec ma formation « Créer son application métier avec l'IA ». Ou vous me confiez sa création, à partir de votre métier.")}</p>
      </div>
      <div class="appel-actions">
        <a class="bouton bouton-clair bouton-grand" href="{formation}">Voir la formation</a>
        <a class="bouton bouton-fantome bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Me confier la création de votre application</a>
      </div>
    </div>
  </section>
</main>

{PIED}
<script src="/accueil.js" defer></script>
</body>
</html>
"""

# Pages « Ma méthode » (6 décembre 2026) : une page par étape de la carte « Comment je l'ai construit ».
# Chaque page raconte ce que Pierrick a vécu, puis ce qu'il fera avec les participants. Le pourquoi et les étapes, jamais la recette détaillée.
# Les faits et les dates viennent des journaux du projet ; aucune école ni aucun étudiant n'est nommé.
METHODE_CIBLES = [
    ("Vous dirigez une entreprise ou un service",
     "Vos équipes recopient les mêmes informations d'un fichier à l'autre. Un outil sur mesure supprime ces ressaisies.",
     ["un suivi qui colle à votre façon de travailler, pas l'inverse ;", "des données qui restent dans votre espace ;", "une équipe qui sait faire évoluer son outil."]),
    ("Vous êtes indépendant",
     "Vous gérez seul vos clients, vos devis et votre agenda. C'était mon cas.",
     ["un seul endroit pour vos contacts, vos devis et vos relances ;", "moins de temps passé à l'administratif ;", "un outil qui grandit avec votre activité."]),
    ("Vous êtes formateur",
     "Vous n'avez peut-être besoin que d'une partie de mon outil : suivre vos cours et vos étudiants.",
     ["la progression de chaque étudiant, séance après séance ;", "des corrections guidées par une grille ;", "un périmètre choisi : pas de fonction dont vous n'avez pas l'usage."]),
]
METHODE = [
    {
        "cle": "decrire-le-besoin", "etape": "Étape 1", "titre": "Je décris le besoin",
        "intro": "Tout a commencé par un problème précis, pas par une envie d'application.",
        "description": "Étape 1 de ma méthode : comment j'ai décrit mon besoin à l'IA avant de construire l'Atelier du formateur, et ce que nous ferons ensemble en formation.",
        "recit_titre": "Le 21 octobre 2026, j'avais un problème",
        "recit": [
            "Je n'avais aucun projet d'application. J'avais des travaux d'étudiants qui arrivaient de partout, et aucun endroit pour suivre la progression de chacun.",
            "J'ai décrit ce problème à l'IA en français, avec un cas réel : un cours, un groupe, un travail à rendre. Je n'ai parlé ni de code ni de technique.",
            "L'IA m'a répondu par des questions. Où ranger les travaux ? Qui peut les voir ? Que deviennent les données en fin d'année ? J'ai tranché le jour même : les travaux vont dans mon espace, à mon seul accès, et les données s'effacent en fin d'année.",
            "J'ai aussi dit ce que je ne voulais pas. Pas de fichier technique à manipuler. Pas d'abonnement de plus. Et surtout pas une « usine à gaz ».",
            "Le lendemain, le besoin avait déjà grandi. L'outil de suivi des travaux a pris un nouveau nom : l'Atelier du formateur. Six semaines plus tard, il gérait aussi mon agenda, mes notes, ma prospection et mes devis.",
        ],
        "aveu": ("La règle que j'ai oubliée", "« Pas d'usine à gaz » : j'ai posé cette règle le premier jour. Un mois plus tard, je l'avais perdue de vue. Je le raconte à l'étape 2."),
        "retiens": [
            ("Un problème, pas une solution", "Je décris ce qui me fait perdre du temps. Le choix de l'outil vient après."),
            ("Un cas réel", "Un vrai cours, un vrai groupe, une vraie échéance. L'IA comprend mieux un exemple qu'une idée générale."),
            ("Dire ce qu'on ne veut pas", "Les limites posées au départ protègent l'outil pendant tout le projet."),
        ],
        "ensemble_intro": "En formation, cette étape s'appelle « Cadrer son application ». Vous la vivez sur votre propre besoin.",
        "ensemble": [
            "vous arrivez avec une tâche qui vous fait perdre du temps chaque semaine ;",
            "nous l'écrivons en une page : qui l'utilise, pour quoi faire, avec quelles données ;",
            "nous fixons vos limites : ce que l'outil ne fera pas ;",
            "vous repartez avec un besoin écrit, prêt pour la maquette.",
        ],
        "suivante": ("valider-une-maquette", "Je valide une maquette"),
    },
    {
        "cle": "valider-une-maquette", "etape": "Étape 2", "titre": "Je valide une maquette",
        "intro": "Rien n'est codé avant mon accord. Je l'ai appris à mes dépens.",
        "description": "Étape 2 de ma méthode : comment mon outil est devenu une « usine à gaz », comment je l'ai allégé, et pourquoi je valide désormais une maquette avant tout codage.",
        "recit_titre": "Le 23 novembre 2026, je me suis perdu dans mon propre outil",
        "recit": [
            "Début novembre, j'avais dit ce que je voulais : un outil « comme un jouet pour un enfant ». Facile, pratique, avec de gros boutons.",
            "Puis l'Atelier a grandi très vite. Chaque idée devenait un écran. Chaque écran gagnait un bouton. Chacun me semblait utile.",
            "Le 23 novembre, j'ai écrit que l'outil était devenu une « usine à gaz ». Trop d'écrans, trop de boutons : je m'y perdais moi-même.",
            "J'avais pourtant posé la règle le premier jour. Je l'avais oubliée, une demande après l'autre. L'IA exécute ce qu'on lui demande. C'est à moi de dire non.",
            "J'ai demandé à faire le vide, en commençant par l'écran d'accueil. Et j'ai exigé de voir une maquette avant toute modification.",
            "Six écrans ont été redessinés sur un même principe : de petites cartes d'état, qui ouvrent une seule grande carte. Une ligne et un bouton par élément.",
            "Le soir même, j'ai fait passer l'outil en revue, écran par écran. Cinquante-deux points sont sortis de cet examen. Je les ai tous retenus.",
        ],
        "aveu": ("Depuis ce jour, une règle", "Aucun écran ne change sans une maquette que j'ai validée. Elle coûte peu. Elle évite de tout refaire."),
        "retiens": [
            ("Voir avant de construire", "Je juge un écran en le regardant, pas en lisant sa description."),
            ("Quatre critères", "Simple, fonctionnel, pratique, intelligent. Chaque écran passe ces quatre contrôles."),
            ("Savoir enlever", "Ajouter est facile avec l'IA. Enlever demande une décision humaine."),
        ],
        "ensemble_intro": "En formation, vous ne partez pas dans le code. Vous validez d'abord l'écran, puis l'IA le construit : c'est l'étape « Construire sa page ».",
        "ensemble": [
            "vous décrivez l'écran dont vous avez besoin ;",
            "l'IA le dessine, vous le corrigez jusqu'à ce qu'il vous convienne ;",
            "vous le passez au crible des quatre critères ;",
            "l'IA construit alors la première version, à partir de votre cahier de commande.",
        ],
        "suivante": ("coder-et-tester", "L'IA code et teste"),
    },
    {
        "cle": "coder-et-tester", "etape": "Étape 3", "titre": "L'IA code et teste",
        "intro": "Je ne lis pas le code. J'organise le travail et je choisis le bon modèle.",
        "description": "Étape 3 de ma méthode : comment j'organise un projet construit avec l'IA, quel modèle je choisis pour quelle tâche, et comment chaque version est testée avant de m'arriver.",
        "recit_titre": "Le 28 octobre 2026, à 21 h 04, une mise à jour s'est installée seule",
        "recit": [
            "Au début, je recopiais chaque fichier à la main dans mon outil. C'était long.",
            "Ce soir-là, la première mise à jour s'est installée par un simple bouton. L'outil sauvegarde d'abord son code, puis installe la nouvelle version. Si elle ne convient pas, je reviens à la précédente.",
            "Le code vit à un seul endroit, qui fait foi. Je n'en garde aucune copie ailleurs.",
            "Chaque version passe des essais automatiques avant de m'arriver. Il en existe une trentaine aujourd'hui.",
            "Mes projets ne se mélangent pas. L'un gère mon activité, un autre fabrique mes cours. Ils se parlent par une boîte aux lettres : un simple fichier, que chacun lit avant de travailler.",
            "Chaque séance importante se termine par un journal. Il note ce qui a été livré, ce que j'ai décidé et ce qui reste ouvert. C'est ma mémoire, et celle de l'IA.",
        ],
        "bloc": ("Mes modèles", "Le bon modèle pour la bonne tâche",
                 "Ma règle : plus la tâche est floue ou longue, plus je monte en gamme. Voici un exemple tiré de mon travail pour chaque modèle de Claude.",
                 [("Haiku", "Une tâche courte et répétitive, comme raccourcir une annotation ou trier des réponses de quiz."),
                  ("Sonnet", "Une tâche bien cadrée, comme réécrire un écran de cours selon mes règles."),
                  ("Opus", "Le travail courant qui demande du jugement, comme bâtir un cours depuis un syllabus ou passer l'outil en revue."),
                  ("Fable", "Le chantier technique le plus dur, comme une panne qui traverse plusieurs parties de l'outil.")],
                 "J'utilise aussi Gemini : pour ma veille, pour préparer un syllabus et pour obtenir un avis contraire."),
        "aveu": ("Le jour où l'installation a refusé", "Le 24 novembre, une mise à jour a échoué. J'avais atteint la limite de 200 versions fixée par Google. J'ai fait le ménage à la main. Depuis, un compteur me prévient avant la limite."),
        "retiens": [
            ("Un seul endroit pour le code", "Une seule source, qui fait foi. Le reste n'est que copie."),
            ("Des essais avant chaque livraison", "Je ne sais pas lire le code. Les essais le vérifient pour moi."),
            ("Tout écrire", "Le journal garde les décisions. Sans lui, l'IA et moi repartirions de zéro."),
        ],
        "ensemble_intro": "En formation, c'est l'étape « Tester et améliorer ». Vous apprenez à faire vérifier le travail de l'IA.",
        "ensemble": [
            "vous demandez à l'IA de tester ce qu'elle produit ;",
            "vous lisez le résultat des essais, sans lire le code ;",
            "vous corrigez par petites touches, une demande à la fois ;",
            "vous notez vos décisions, pour ne jamais repartir de zéro.",
        ],
        "suivante": ("installer-et-essayer", "J'installe et j'essaie"),
    },
    {
        "cle": "installer-et-essayer", "etape": "Étape 4", "titre": "J'installe et j'essaie",
        "intro": "Un outil n'est fini que lorsqu'il a servi. Mon essai a le dernier mot.",
        "description": "Étape 4 de ma méthode : le jour où des étudiants ont perdu leur travail, ce que j'en ai tiré, et comment j'essaie désormais chaque version comme un utilisateur.",
        "recit_titre": "Le 4 novembre 2026, des étudiants ont perdu leur travail",
        "recit": [
            "Ce jour-là, un groupe d'étudiants a changé de navigateur. Son travail a disparu : il n'était gardé que sur l'appareil.",
            "Je ne l'avais pas prévu. Dans mes essais, personne ne changeait d'appareil.",
            "J'ai décidé le jour même. Le travail de chaque étudiant est désormais sauvegardé automatiquement. Et chaque cours dit en une ligne où vont ses données.",
            "J'en ai tiré une habitude : essayer comme un utilisateur, pas comme l'auteur. J'ai aujourd'hui un compte d'essai, qui voit mes cours comme un étudiant.",
            "J'ai aussi un cours « bac à sable ». J'y essaie mes idées sans déranger les cours en route.",
            "Le 5 décembre, une démonstration annoncée prête ne s'ouvrait pas en ligne. C'est mon essai qui l'a montré, pas les contrôles automatiques. Nous avons changé de principe le soir même.",
        ],
        "aveu": ("Ce que les essais automatiques ne voient pas", "Ils vérifient que le code fait ce qui est prévu. Ils ignorent ce qu'un vrai utilisateur fera. Ce contrôle-là reste le mien."),
        "retiens": [
            ("Essayer comme un utilisateur", "Un autre appareil, un autre navigateur, une autre personne. C'est là que l'outil casse."),
            ("Un bac à sable", "Un endroit pour essayer sans risque, avec des données d'essai."),
            ("Signaler tout de suite", "Je décris ce que je vois, avec une capture. L'IA corrige, je réessaie."),
        ],
        "ensemble_intro": "En formation, ce sont les deux dernières étapes : « Brancher ses données » et « Présenter ».",
        "ensemble": [
            "vous branchez votre outil sur un tableur, avec des données d'essai d'abord ;",
            "vous l'essayez comme le ferait un de vos collègues ;",
            "vous notez ce qui casse et vous le faites corriger ;",
            "vous présentez votre outil au groupe, avec ses limites et ses prochaines étapes.",
        ],
        "suivante": None,
    },
]


def page_methode(m, numero):
    chemin = "/methode/" + m["cle"]
    recit = "\n".join(f"      <p>{t(x)}</p>" for x in m["recit"])
    retiens = "\n".join(f"""      <article class="carte tiers">
        <h3>{t(a)}</h3>
        <p>{t(b)}</p>
      </article>""" for a, b in m["retiens"])
    ensemble = "\n".join(f"        <li>{t(x)}</li>" for x in m["ensemble"])
    cibles = "\n".join(f"""      <details class="rubrique">
        <summary><span class="rubrique-titre">{t(a)}</span></summary>
        <div class="rubrique-texte">
          <p>{t(b)}</p>
          <ul class="objectifs">
{chr(10).join(f"            <li>{t(x)}</li>" for x in L)}
          </ul>
        </div>
      </details>""" for a, b, L in METHODE_CIBLES)
    bloc = ""
    if m.get("bloc"):
        e, ti, intro_b, items, note = m["bloc"]
        lignes_b = "\n".join(f"""        <div><dt>{t(a)}</dt><dd>{t(b)}</dd></div>""" for a, b in items)
        bloc = f"""
  <section class="conteneur section" aria-labelledby="t-bloc">
    <p class="etiquette">{t(e)}</p>
    <h2 class="titre-section" id="t-bloc">{t(ti)}</h2>
    <div class="recit">
      <p>{t(intro_b)}</p>
      <dl class="gamme">
{lignes_b}
      </dl>
      <p>{t(note)}</p>
    </div>
  </section>
"""
    suite = (f'<a class="bouton bouton-fantome-clair" href="/methode/{m["suivante"][0]}">Étape suivante : {t(m["suivante"][1])}</a>' if m["suivante"]
             else '<a class="bouton bouton-fantome-clair" href="/atelier-du-formateur">Retour à l\'Atelier du formateur</a>')
    formation = "/formations/creer-application-metier"
    donnees = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": m["titre"], "description": m["description"], "url": SITE + chemin, "inLanguage": "fr-FR",
         "author": {"@type": "Person", "@id": SITE + "/#pierrick-briand", "name": "Pierrick Briand", "url": SITE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "L'Atelier du formateur", "item": SITE + "/atelier-du-formateur"},
            {"@type": "ListItem", "position": 2, "name": m["titre"], "item": SITE + chemin}]},
    ]}
    return tete(f"{m['titre']} – ma méthode, étape {numero} sur 4 | Pierrick Briand", m["description"], chemin, donnees) + f"""<body>
{entete(False)}
<main id="contenu">
  <section class="hero-formation sombre">
    <div class="conteneur">
      <p class="fil"><a href="/atelier-du-formateur">L'Atelier du formateur</a> · Ma méthode, étape {numero} sur 4</p>
      <h1>{t(m["titre"])}</h1>
      <p class="hero-intro">{t(m["intro"])}</p>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-recit">
    <p class="etiquette">Ce que j'ai vécu</p>
    <h2 class="titre-section" id="t-recit">{t(m["recit_titre"])}</h2>
    <div class="recit">
{recit}
    </div>
    <aside class="aveu">
      <h3>{t(m["aveu"][0])}</h3>
      <p>{t(m["aveu"][1])}</p>
    </aside>
  </section>

{bloc}  <section class="conteneur section" aria-labelledby="t-retiens">
    <p class="etiquette">Les leçons</p>
    <h2 class="titre-section" id="t-retiens">Ce que j'en retiens</h2>
    <div class="rangee">
{retiens}
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-ensemble">
    <p class="etiquette">En formation</p>
    <h2 class="titre-section" id="t-ensemble">Ce que nous ferons ensemble</h2>
    <div class="recit">
      <p>{t(m["ensemble_intro"])}</p>
      <ul class="objectifs">
{ensemble}
      </ul>
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-cibles">
    <p class="etiquette">Et pour vous</p>
    <h2 class="titre-section" id="t-cibles">Ce que vous y gagnez</h2>
    <div class="ecrans">
{cibles}
    </div>
  </section>

  <section class="conteneur section" aria-labelledby="t-appel">
    <div class="appel sombre">
      <div>
        <p class="etiquette">La suite</p>
        <h2 id="t-appel">Vous voulez la vôtre&nbsp;?</h2>
        <p>{t("Apprenez à la construire avec ma formation, ou confiez-moi sa création.")}</p>
        <p>{suite}</p>
      </div>
      <div class="appel-actions">
        <a class="bouton bouton-clair bouton-grand" href="{formation}">Voir la formation</a>
        <a class="bouton bouton-fantome bouton-grand" href="{RDV}" target="_blank" rel="noopener" data-rdv>Me confier la création de votre application</a>
      </div>
    </div>
  </section>
</main>

{PIED}
<script src="/accueil.js" defer></script>
</body>
</html>
"""


def ecrire(chemin, contenu):
    cible = os.path.join(RACINE, chemin)
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    assert chr(8212) not in contenu, "tiret cadratin dans " + chemin
    with open(cible, "w", encoding="utf-8") as fic:
        fic.write(contenu)


def main():
    ecrire("index.html", page_accueil())
    for f in FORMATIONS:
        ecrire(f"formations/{f['cle']}.html", page_formation(f))
    ecrire("atelier-du-formateur.html", page_atelier())
    for i, m in enumerate(METHODE):
        ecrire(f"methode/{m['cle']}.html", page_methode(m, i + 1))
    pages = ["/", "/simulations", "/atelier-du-formateur"] + ["/methode/" + m["cle"] for m in METHODE] + [f"/formations/{f['cle']}" for f in FORMATIONS]
    ecrire("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{MAJ}</lastmod></url>\n" for p in pages) + "</urlset>\n")
    ecrire("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /connexion\nDisallow: /compte\nDisallow: /signer/\n\nSitemap: {SITE}/sitemap.xml\n")
    print(len(pages), "pages publiques,", len(FORMATIONS), "formations")


if __name__ == "__main__":
    main()
