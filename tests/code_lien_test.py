# Page « Mon compte » : lien de l'e-mail du code (« /compte#e=ADRESSE&c=CODE »). Code prérempli, aucune validation automatique, # effacé.
# Lancer depuis la racine du dépôt : python3 -I tests/code_lien_test.py  (Playwright installé). L'Atelier est simulé (aucun réseau).
import asyncio, json, os, sys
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
async def page(b, reponse):
    ctx = await b.new_context(viewport={'width': 390, 'height': 800}); pg = await ctx.new_page(); appels = []
    async def reseau(r):
        u = r.request.url
        if u.startswith('https://script.google.com/'):
            appels.append(json.loads(r.request.post_data or '{}'))
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(reponse))
        if not u.startswith(BASE): return await r.abort()
        ch = u[len(BASE):].split('?')[0].split('#')[0].lstrip('/') or 'index.html'
        if ch in ('connexion', 'compte'): ch += '.html'
        try: return await r.fulfill(status=200, content_type=TYPES.get(os.path.splitext(ch)[1], 'application/octet-stream'), body=lire(ch, 'rb'))
        except Exception: return await r.fulfill(status=404, body='')
    await pg.route(lambda u: True, reseau)
    return ctx, pg, appels
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        print('[lien valide : code prérempli, rien envoyé]')
        ctx, pg, appels = await page(b, {'ok': True})
        await pg.goto(BASE + '/compte#e=pierrick.briand%2Betudiant%40gmail.com&c=173833'); await pg.wait_for_timeout(800)
        ok(await pg.is_visible('#e-code') and not await pg.is_visible('#e-adresse'), 'l’écran « Votre code » s’affiche')
        ok(await pg.input_value('#code') == '173833', 'le code est déjà saisi')
        ok(await pg.input_value('#email') == 'pierrick.briand+etudiant@gmail.com', 'l’adresse est lue avec son « + »')
        ok(len(appels) == 0, 'aucun appel à l’Atelier à l’ouverture (rien n’est validé tout seul)')
        ok('#' not in pg.url, 'le # est effacé de la barre d’adresse : ' + pg.url)
        ok('Valider' in await pg.inner_text('#etat'), 'message : cliquer sur « Valider »')
        await pg.click('#ok-code'); await pg.wait_for_timeout(500)
        ok(len(appels) == 1 and appels[0].get('action') == 'compte_verifier' and appels[0].get('email') == 'pierrick.briand+etudiant@gmail.com' and appels[0].get('code') == '173833', 'au clic : une seule vérification, avec la bonne adresse et le bon code')
        print('[liens abîmés : retour à l’écran de l’adresse]')
        for h in ['#e=pas-une-adresse&c=173833', '#e=lea%40exemple.fr&c=12', '#e=lea%40exemple.fr&c=abcdef', '#c=173833', '#']:
            ctx2, pg2, appels2 = await page(b, {'ok': True})
            await pg2.goto(BASE + '/compte' + h); await pg2.wait_for_timeout(500)
            ok(await pg2.is_visible('#e-adresse') and await pg2.input_value('#code') == '' and not appels2, 'lien ' + h + ' : écran de l’adresse, code vide, aucun appel')
        await b.close()
    print(('\n' + str(len(fails)) + ' échec(s)') if fails else '\nTout est vert.'); sys.exit(1 if fails else 0)
asyncio.run(main())
