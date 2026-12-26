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
    # En visite chez un autre joueur, on ne retrouve ni sa propre fête ni sa propre maison
    g.evaluate("() => { const d = JSON.parse(localStorage.getItem('chat-1')); d.name = 'Voisin'; d.mais = 1; localStorage.setItem('chat-1-2', JSON.stringify(d)); localStorage.setItem('chat-parties', '[\"chat-1-2\"]'); }")
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1500); voisin = g.evaluate("localStorage.getItem('chat-1-2')")
    fete = "() => { const x = jeu.rm('home').x + 660; jeu.setSHOW({ n: 'Ma fête', me: 1, x, t: 150, o: 'gateau', nb: 10, cit: [1, 5] }); %s; jeu.goTo(x - 60); }"
    g.evaluate(fete % "jeu.enter(jeu.rm('home'))"); g.wait_for_timeout(700)
    assert g.evaluate('jeu.SHOW.in') == 1, 'ma fête a disparu de ma maison'
    for taille in (0, 1, 5):
        g.evaluate(fete % f'jeu.CLAN[0].mais = {taille}; jeu.allerChez(jeu.CLAN[0])'); g.wait_for_timeout(700)
        assert g.evaluate("jeu.HOTE.name") == 'Voisin' and not g.evaluate('jeu.SHOW.in'), 'ma fête me suit chez un autre joueur'
    # Par la porte de la rue, on arrive chez la bonne personne, et ce sont ses meubles qui servent
    bouton = "document.querySelector('#bDo').textContent"; piano = "jeu.goTo(jeu.rm('home').x + 1010)"
    g.evaluate('jeu.goTo(jeu.maisX(jeu.CLAN[0]))'); g.wait_for_timeout(500); assert 'Entrer chez Voisin' in g.evaluate(bouton), 'mauvaise porte'
    g.evaluate('jeu.act()'); g.wait_for_timeout(300); assert g.evaluate('jeu.HOTE.name') == 'Voisin', 'mauvaise maison'
    g.evaluate(piano); g.wait_for_timeout(400); assert 'piano' not in g.evaluate(bouton), 'un piano invisible'
    g.evaluate("jeu.CLAN[0].own.push('d_piano')"); g.evaluate(piano); g.wait_for_timeout(400); assert 'piano' in g.evaluate(bouton), "le piano de l'autre joueur ne marche pas"
    assert g.evaluate("localStorage.getItem('chat-1-2')") == voisin, "la partie de l'autre joueur a changé"
    # Publier rapporte des poissons, et n'efface pas le message du loyer
    r = g.evaluate("""() => { const j = jeu; j.S.jour = 9; j.newDay(); const c0 = j.S.cash, cv = document.createElement('canvas'); cv.width = 480; cv.height = 600;
      j.publish('photo', 1, ['Test'], [cv], 'Test', cv.toDataURL('image/jpeg')); return [j.S.cash - c0, j.WAITING.some(n => /loyer/.test(n.t))]; }""")
    assert r[0] > 0, 'une photo fait perdre des poissons'
    assert r[1], 'le message du loyer disparaît après une photo'
    # Une photo est gardée en grand, sert de fond d'écran, et retrouve tout après avoir fermé le jeu
    g.evaluate("""() => { const j = jeu, cv = document.createElement('canvas'), p = document.createElement('canvas'); cv.width = 960; cv.height = 1200; p.width = 240; p.height = 300; p.getContext('2d').fillRect(9, 9, 99, 99);
      j.publish('photo', 1, ['Test'], [cv], 'Test', p.toDataURL('image/jpeg')); j.S.fond = 'photo'; j.S.fondP = j.S.album[0].i; j.close(); j.save(); }"""); g.wait_for_timeout(500)
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(700)
    assert g.evaluate("async () => { await jeu.menage(); const l = await jeu.nette(jeu.S.album[0].i), i = new Image(); if (!l) return 0; i.src = l[0]; await i.decode(); return i.naturalWidth; }") == 960, 'la photo nette est perdue'
    g.evaluate("jeu.close(); jeu.open('phone')"); g.wait_for_timeout(500); assert 'url(' in g.evaluate("document.querySelector('#pScreen').style.backgroundImage"), "le fond d'écran est perdu"
    assert g.evaluate("jeu.FONDS.every(q => jeu.fondPic(q).length > 5000)"), 'un fond est vide'
    # Un numéro supprimé ne revient pas tout seul, et l'amitié est gardée
    assert g.evaluate("() => { const j = jeu; j.avoirNum('Pistou').p = 42; j.effacer('Pistou'); j.dire('Pistou', 'Coucou'); return !j.ct('Pistou') && j.avoirNum('Pistou').p === 42; }"), 'numéro mal supprimé'
    assert not erreurs, erreurs
print('Tout va bien.')
