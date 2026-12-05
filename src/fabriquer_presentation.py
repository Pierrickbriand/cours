#!/usr/bin/env python3
"""Fabrique la présentation à télécharger (presentation-pierrick-briand.pdf, deux pages A4).

Usage : python3 src/fabriquer_presentation.py   (depuis la racine du dépôt « cours » ; demande Playwright et Chrome)
Les formations viennent de src/fabriquer_accueil.py : le PDF et le site disent la même chose.
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabriquer_accueil import FORMATIONS, ETABLISSEMENTS, RACINE, RDV, t  # noqa: E402

A = "file://" + RACINE + "/assets/"
formations = "\n".join(f'<div class="f"><p class="pub">{t(f["public_court"])}</p><h3>{t(f["titre"])}</h3><p>{t(f["carte"])}</p></div>' for f in FORMATIONS)
ecoles = " · ".join(t(n) for n in ETABLISSEMENTS)

PAGE = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Pierrick Briand – Formateur en intelligence artificielle</title>
<style>
@font-face{{font-family:"Poppins";font-weight:400;src:url("{A}fonts/poppins-latin-400-normal.woff2") format("woff2")}}
@font-face{{font-family:"Poppins";font-weight:500;src:url("{A}fonts/poppins-latin-500-normal.woff2") format("woff2")}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:"Poppins",Arial,sans-serif;font-size:9.1pt;line-height:1.4;color:#1B2740;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
p,h1,h2,h3{{margin:0}} h1,h2,h3{{font-weight:500;color:#1F3D66}}
.page{{width:210mm;height:297mm;padding:0;position:relative;page-break-after:always;overflow:hidden;background:#fff}}
.tete{{background:#14213B;color:#fff;padding:10mm 16mm 9mm;display:flex;gap:10mm;align-items:center}}
.tete img{{width:33mm;height:33mm;border-radius:50%;object-fit:cover;object-position:50% 30%;border:1mm solid rgba(255,255,255,.35);flex:none}}
.tete h1{{color:#fff;font-size:19pt;line-height:1.15;margin:1.5mm 0 2.5mm}}
.etq{{font-size:7.4pt;letter-spacing:.12em;text-transform:uppercase;color:#A8425A;margin-bottom:1.5mm}}
.tete .etq{{color:#F6B8C6}} .tete p.intro{{color:#DCE4F2;font-size:10.4pt}}
.corps{{padding:7mm 16mm 0}}
h2{{font-size:13pt;line-height:1.2;margin-bottom:3mm}}
.chiffres{{display:flex;gap:10mm;margin-top:3mm;color:#DCE4F2;font-size:8.6pt}} .chiffres strong{{display:block;color:#fff;font-size:12.5pt;font-weight:500}}
.deux{{display:flex;gap:5mm;margin-bottom:6mm}} .deux div{{flex:1;border:.3mm solid #D7DFEB;border-radius:4mm;padding:4mm 4.5mm}} .deux h3{{font-size:10.4pt;margin-bottom:1mm}} .deux p{{color:#3F4C66}}
.grille{{display:grid;grid-template-columns:1fr 1fr;gap:3mm}}
.f{{border:.3mm solid #D7DFEB;border-radius:4mm;padding:3mm 4.5mm}} .f h3{{font-size:10pt;margin-bottom:.6mm}} .f p{{color:#3F4C66;font-size:8.6pt}}
.pub{{font-size:7pt !important;letter-spacing:.08em;text-transform:uppercase;color:#1D6F69 !important;margin-bottom:.8mm}}
.f.nuit{{background:#14213B;border-color:#14213B}} .f.nuit h3{{color:#fff}} .f.nuit p{{color:#DCE4F2}} .f.nuit .pub{{color:#F6B8C6 !important}}
.trois{{display:flex;gap:5mm;margin-bottom:7mm}} .trois div{{flex:1;background:#14213B;border-radius:4mm;padding:5mm;color:#DCE4F2}} .trois h3{{color:#fff;font-size:10.6pt;margin-bottom:1.5mm}}
.cols{{display:flex;gap:6mm;margin-bottom:6mm}} .cols>div{{flex:1}} .et{{border:.3mm solid #D7DFEB;border-radius:4mm;padding:4mm 5mm;margin-bottom:3mm}} .et .d{{color:#1D6F69;font-size:8.6pt}} .et h3{{font-size:10.4pt}} .et p{{color:#3F4C66}}
.dip p{{color:#3F4C66;margin-bottom:2.5mm}} .dip strong{{color:#1B2740;font-weight:500}}
.ecoles{{background:#EEF0F4;border-radius:4mm;padding:5mm;margin-bottom:6mm}} .ecoles p.l{{color:#1F3D66;font-weight:500}}
.contact{{background:#14213B;border-radius:5mm;padding:6mm 7mm;color:#fff;display:flex;gap:8mm;align-items:center}} .contact h2{{color:#fff;margin-bottom:2mm}} .contact p{{color:#DCE4F2}} .contact .c{{flex:1}} .contact a{{color:#fff}}
.bouton{{display:inline-block;background:#fff;color:#1F3D66 !important;text-decoration:none;font-weight:500;border-radius:99mm;padding:3mm 6mm;white-space:nowrap}}
.pied{{position:absolute;left:16mm;right:16mm;bottom:8mm;font-size:7.4pt;color:#3F4C66;display:flex;justify-content:space-between;gap:6mm}}
</style></head><body>

<section class="page">
  <div class="tete">
    <img src="{A}portrait-2026.webp" alt="">
    <div>
      <p class="etq">Formateur en intelligence artificielle · Pays de la Loire et Bretagne</p>
      <h1>Pierrick Briand<br>Ingénieur pédagogique</h1>
      <p class="intro">Je forme salariés et étudiants à l'IA générative, par la pratique et sur leurs propres cas. Chaque participant construit un outil utile à son métier.</p>
      <div class="chiffres"><div><strong>20&nbsp;ans</strong>de formation</div><div><strong>684,5&nbsp;h</strong>dispensées en 2025</div><div><strong>276</strong>apprenants en 2025</div></div>
    </div>
  </div>
  <div class="corps">
    <div class="deux">
      <div><p class="etq">Entreprises et collectivités</p><h3>Une méthode, des règles, des cas d'usage</h3><p>Une demi-journée pour découvrir, une journée d'atelier sur vos documents, deux jours pour construire un outil métier. Dans vos locaux ou dans une école partenaire.</p></div>
      <div><p class="etq">Écoles, CFA, organismes de formation</p><h3>Un intervenant qui suit chaque étudiant</h3><p>IA générative, IA appliquée au marketing et à la vente, marketing digital et stratégique. Cours interactifs, progression lisible, suivi d'alternants.</p></div>
    </div>
    <p class="etq">Formations IA</p>
    <h2>Sept formations, adaptées à votre métier</h2>
    <div class="grille">
      {formations}
      <div class="f nuit"><p class="pub">Sur mesure</p><h3>Votre besoin n'est pas dans la liste&nbsp;?</h3><p>Je construis la formation à partir de vos métiers, de vos outils et de vos contraintes.</p></div>
    </div>
  </div>
  <div class="pied"><span>© 2026 Pierrick Briand. Tous droits réservés.</span><span>pierrickbriand.fr · 1/2</span></div>
</section>

<section class="page">
  <div class="corps" style="padding-top:13mm">
    <p class="etq">La preuve par les outils</p>
    <h2>Je ne commente pas l'IA&nbsp;: je construis avec elle, chaque jour</h2>
    <div class="trois">
      <div><h3>L'Atelier du formateur</h3><p>Mon application de gestion&nbsp;: agenda, suivi des étudiants, prospection, devis et préparation de la facturation.</p></div>
      <div><h3>Des cours interactifs</h3><p>Chaque étudiant répond dans la page du cours. Je suis sa progression et j'évalue ses travaux critère par critère.</p></div>
      <div><h3>Des simulations de gestion</h3><p>Les apprenants décident, mesurent les conséquences et progressent, guidés par un coach IA.</p></div>
    </div>
    <p class="etq">Parcours</p>
    <h2>Vingt ans de formation, dont onze en IUT</h2>
    <div class="cols">
      <div>
        <div class="et"><p class="d">Depuis 2016</p><h3>Ingénieur pédagogique et formateur indépendant</h3><p>Marketing et IA générative, du Bachelor au MBA. Dix ans de partenariat avec Apolearn&nbsp;: conception de parcours de formation en ligne.</p></div>
        <div class="et"><p class="d">2005 – 2016</p><h3>Responsable de formation et enseignant en marketing</h3><p>IUT de Saint-Nazaire, Nantes Université. Onze ans en DUT Techniques de commercialisation.</p></div>
      </div>
      <div class="dip">
        <p class="etq">Diplômes et certifications</p>
        <p><strong>Master d'ingénierie pédagogique, mention bien</strong><br>Intitulé du diplôme&nbsp;: métiers de la formation en économie-gestion. Université Rennes&nbsp;1, 2016.</p>
        <p><strong>Certification marketing digital et automatisation</strong><br>LiveMentor, 2026 (RS6710).</p>
        <p><strong>Conception et évaluation de dispositifs</strong><br>CNAM Nantes, 2012.</p>
        <p><strong>Lettre d'information «&nbsp;Pédagogie, IA et terrain&nbsp;»</strong><br>9&nbsp;500 abonnés sur LinkedIn.</p>
      </div>
    </div>
    <div class="ecoles"><p class="etq">Écoles et groupes où j'ai enseigné</p><p class="l">{ecoles}</p></div>
    <div class="contact">
      <div class="c"><p class="etq" style="color:#F6B8C6">Parlons de votre besoin</p><h2>Un programme, un tarif ou une date&nbsp;?</h2>
      <p>Trente minutes en visio suffisent pour cadrer le besoin. Je vous réponds ensuite sous 48&nbsp;heures ouvrées.</p>
      <p style="margin-top:3mm"><a href="https://pierrickbriand.fr/">pierrickbriand.fr</a> · <a href="mailto:formation@pierrickbriand.fr">formation@pierrickbriand.fr</a></p></div>
      <a class="bouton" href="{RDV}">Réserver un échange de 30&nbsp;minutes</a>
    </div>
  </div>
  <div class="pied"><span>© 2026 Pierrick Briand. Tous droits réservés. Déclaration d'activité n°&nbsp;52&nbsp;44&nbsp;08717&nbsp;44. Cet enregistrement ne vaut pas agrément de l'État.</span><span>pierrickbriand.fr · 2/2</span></div>
</section>
</body></html>"""


async def main():
    from playwright.async_api import async_playwright
    src = os.path.join(RACINE, "src", "presentation.html")
    assert chr(8212) not in PAGE
    with open(src, "w", encoding="utf-8") as f:
        f.write(PAGE)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto("file://" + src, wait_until="load")
        await pg.wait_for_timeout(600)
        await pg.pdf(path=os.path.join(RACINE, "presentation-pierrick-briand.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
        for i in range(2):
            await pg.screenshot(path=f"/tmp/presentation-{i + 1}.png", clip={"x": 0, "y": i * 1122.5, "width": 794, "height": 1122.5}, full_page=True)
        await b.close()
    os.remove(src)

asyncio.run(main())
