"""Contrôle avant mise en ligne : le jeu démarre, et une ancienne partie s'ouvre sans rien perdre."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
ICI = pathlib.Path(__file__).parent
PAGE = (ICI.parent / 'www' / 'index.html').resolve().as_uri()
TEMOIN = ICI / 'partie-temoin.json'
with sync_playwright() as p:
    nav = p.chromium.launch(); erreurs = []
    def page():
        g = nav.new_context(viewport={'width': 412, 'height': 860}).new_page()
        g.on('pageerror', lambda e: erreurs.append(str(e))); g.goto(PAGE); g.wait_for_timeout(1500); return g
    g = page(); g.click('#go'); g.wait_for_timeout(3000)
    assert g.is_visible('#bPhone'), 'le jeu ne démarre pas'
    assert g.evaluate("JSON.parse(localStorage.getItem('chat-1')).started"), 'la partie ne se sauvegarde plus'
    g = page(); g.click('#bSauv'); g.set_input_files('#sauvB input[type=file]', str(TEMOIN)); g.wait_for_timeout(800)
    for cle, texte in json.loads(TEMOIN.read_text())['donnees'].items():
        assert g.evaluate('k => localStorage.getItem(k)', cle.replace('vieux-jeu', 'chat')) == texte.replace('vieux-jeu', 'chat'), f'partie mal remise : {cle}'
    g.click('#sauvX'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(2000)
    s = g.evaluate("JSON.parse(localStorage.getItem('chat-1'))")
    assert s['name'] == 'Minou' and s['cash'] >= 4321 and s['fans'] >= 777, 'ancienne partie abîmée'
    assert not erreurs, erreurs
print('Tout va bien.')
