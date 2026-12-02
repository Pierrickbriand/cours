# Page « Mon compte » : le lien « Voir ma copie annotée » apparaît seulement si la note porte une copie, et télécharge le PDF remis par l'Atelier.
# Lancer depuis la racine du dépôt : python3 -I tests/copie_annotee_test.py  (Playwright installé). L'Atelier est simulé (aucun réseau).
import asyncio, base64, json, os
from playwright.async_api import async_playwright
RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def lire(n, mode='r'):
    with open(os.path.join(RACINE, n), mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as f: return f.read()
BASE = 'https://site.test'
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  ÉCHEC ') + m)
    if not c: fails.append(m)
TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.webp': 'image/webp'}
PDF = b'%PDF-1.4\n% copie annotee de test\n'
COURS = [{'slug': 'iag-vatel', 'titre': 'IAG', 'notes': [
    {'livrable': 'Projet final', 'note': 14, 'sur': 20, 'app': 'iag-vatel-2026', 'code': 'ORAL', 'copie': True, 'detail': [], 'commentaire': 'Bon travail.'},
    {'livrable': 'Quiz', 'note': 8, 'sur': 10, 'app': 'iag-vatel-2026', 'code': 'QUIZ', 'copie': False, 'detail': []}]}]

async def page(b, copie_reponse):
    ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True); pg = await ctx.new_page(); appels = []
    async def reseau(r):
        u = r.request.url
        if u.startswith('https://script.google.com/'):
            corps = json.loads(r.request.post_data or '{}'); appels.append(corps)
            rep = {'ok': True, 'cours': COURS} if corps.get('action') == 'compte_lire' else copie_reponse
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rep))
        if not u.startswith(BASE): return await r.abort()
        ch = u[len(BASE):].split('?')[0].lstrip('/') or 'index.html'
        if ch in ('connexion', 'compte'): ch += '.html'
        try: return await r.fulfill(status=200, content_type=TYPES.get(os.path.splitext(ch)[1], 'application/octet-stream'), body=lire(ch, 'rb'))
        except Exception: return await r.fulfill(status=404, body='')
    await pg.route(lambda u: True, reseau)
    await ctx.add_init_script("localStorage.setItem('compte-session',JSON.stringify({prenom:'Léa',nom:'MARTIN',e:'lea@exemple.fr',l:'x',cours:[{slug:'iag-vatel',titre:'IAG'}],t:Date.now()-3600000}))")
    await pg.goto(BASE + '/connexion'); await pg.wait_for_url(BASE + '/compte'); await pg.wait_for_timeout(800)
    return ctx, pg, appels

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        print('[note avec copie : le lien est proposé, le PDF se télécharge]')
        ctx, pg, appels = await page(b, {'ok': True, 'nom': 'Copie annotée MARTIN Léa', 'pdf': base64.b64encode(PDF).decode()})
        await pg.click('#liste-livrables details.note:first-of-type summary')
        boutons = await pg.query_selector_all('#liste-livrables .copie-annotee')
        ok(len(boutons) == 1, 'un seul lien, sur la note qui porte une copie (pas sur la note sans copie)')
        ok((await boutons[0].inner_text()) == 'Voir ma copie annotée', 'libellé exact, sans mention d’IA : ' + await boutons[0].inner_text())
        async with pg.expect_download() as dl:
            await boutons[0].click()
        d = await dl.value
        chemin = await d.path()
        ok(open(chemin, 'rb').read() == PDF, 'le PDF reçu est celui de l’Atelier')
        ok(d.suggested_filename == 'Copie annotée MARTIN Léa.pdf', 'nom du fichier : ' + d.suggested_filename)
        c = [a for a in appels if a.get('action') == 'compte_copie']
        ok(len(c) == 1 and c[0].get('app') == 'iag-vatel-2026' and c[0].get('livrable') == 'ORAL' and c[0].get('lecture') == 'x', 'appel : compte_copie, app, livrable et lecture : ' + json.dumps(c))
        ok(not await boutons[0].is_disabled(), 'le bouton redevient actif après le téléchargement')
        await ctx.close()
        print('[l’Atelier refuse : message clair, pas de téléchargement]')
        ctx, pg, appels = await page(b, {'ok': False, 'err': 'note non publiée'})
        await pg.click('#liste-livrables details.note:first-of-type summary')
        await pg.click('#liste-livrables .copie-annotee'); await pg.wait_for_timeout(600)
        txt = (await pg.inner_text('#etat-ajout')) + ' ' + (await pg.inner_text('#etat'))
        ok('pas disponible' in txt, 'message affiché : ' + txt.strip())
        ok(not await pg.is_disabled('#liste-livrables .copie-annotee'), 'le bouton redevient actif')
        await ctx.close(); await b.close()
    print('\nÉCHECS : %d' % len(fails) if fails else '\nTout est vert.')
    raise SystemExit(1 if fails else 0)
asyncio.run(main())
