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
    # Un cadeau pour le chaton d'un autre joueur : celui qui offre paye, le chaton le reçoit, les parents ne payent rien
    g.evaluate("() => { const d = JSON.parse(localStorage.getItem('chat-1-2')); d.kids = [{ n: 'Plume', coat: 'gris', top: '', head: '', at: 'maison', lv: 0 }]; d.obj = []; localStorage.setItem('chat-1-2', JSON.stringify(d)); }")
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1500); voisin = json.loads(g.evaluate("localStorage.getItem('chat-1-2')")); avant = g.evaluate('jeu.S.cash')
    g.evaluate('jeu.close(); jeu.cadeauKid(jeu.CLAN[0])'); g.click('#boxB .item >> nth=0'); g.click('#boxB button.cta')
    assert g.evaluate('jeu.S.cash') < avant, "le cadeau n'est pas payé par celui qui offre"
    g.evaluate('jeu.close(); jeu.boiteSheet(jeu.CLAN[0])'); g.click('text=Déposer 20 poissons')
    g.evaluate("jeu.accueil(); jeu.choisir('chat-1-2')"); g.click('#go'); g.wait_for_timeout(1500)
    # trois surprises : les 5 poissons de la partie témoin (ancien format), le jouet et les 20 poissons
    lire = "JSON.parse(localStorage.getItem('chat-1-2'))"; assert len(g.evaluate(lire)['boite']) == 3, 'la boîte aux lettres a perdu des cadeaux'
    g.evaluate('for (let i = 0; i < 3; i++) { jeu.close(); jeu.ouvrirBoite(); }'); v = g.evaluate(lire)
    assert v['boite'] == [] and len(v['obj']) == 1 and v['cash'] >= voisin['cash'] + 25 and 'cadeau' in v['kids'][0]['log'][0]['t'], 'le cadeau du chaton est perdu'
    # La taille dedans suit la façade, sans jamais cacher la pièce d'un chaton ou d'un meuble acheté
    r = g.evaluate("""() => { const j = jeu, f = (n, o) => ({ ...JSON.parse(localStorage.getItem('chat-1')), mais: 5, tai: null, kids: [], own: [], adr: 0, guest: null, bout: null, cle: 'chat-1' + (n > 1 ? '-' + n : ''), ...o });
      return [f(1), f(2), f(3), f(4), f(4, { kids: [{}] }), f(4, { own: ['d_jacu'] }), f(4, { own: ['d_gbar'] }), f(4, { tai: 5 }), f(2, { mais: 1 })].map(s => [j.taille(s), Object.keys(j.PLANS).find(k => j.PLANS[k] === j.planDe(s))]); }""")
    assert r == [[5, 'grand'], [3, 'bas'], [4, 'tour'], [2, 'petit'], [4, 'tour'], [4, 'tour'], [5, 'grand'], [5, 'grand'], [1, 'petit']], f'maison et façade ne vont pas ensemble : {r}'
    # Une pièce déjà payée se rouvre sans rien payer, et un petit logement n'a pas de chambre d'amis
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1000)
    r = g.evaluate("""() => { const j = jeu; j.S.mais = 5; j.S.tai = 2; j.inviteStar(0); const sans = /il faut une chambre d'amis/.test(document.querySelector('#box').textContent);
      const c0 = j.S.cash; j.agrandir(); [...document.querySelectorAll('#box button')].find(b => /gratuit/.test(b.textContent)).click(); return [sans, j.S.cash - c0, j.S.tai, j.S.mais]; }""")
    assert r == [True, 0, 3, 5], f'agrandir ou chambre d\'amis : {r}'
    # Aller chercher un chaton : on fait le chemin, sans se téléporter
    def clic(t): g.evaluate("t => [...document.querySelectorAll('#boxB button')].find(b => b.textContent.includes(t)).click()", t); g.wait_for_timeout(200)
    g.evaluate("""() => { const j = jeu, k = (n, at) => ({ n, coat: 'roux', at, top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecom', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1 });
      j.close(); j.S.love = null; j.S.kids = [k('Un', 'ecole'), k('Deux', 'moi')]; j.S.papi = [k('Trois', 'papi')]; j.S.kids[0].t0 = j.S.clock - 100; j.S.kids[0].t = j.S.clock + 1; j.goTo(2400); }""")
    g.evaluate('jeu.chercher(jeu.S.kids[0])'); clic('À pied')
    assert g.evaluate("jeu.S.kids[0].at === 'ecole' && Math.abs(jeu.P.x - 2400) < 60 && jeu.S.way.x === jeu.rm('ecom').door"), 'on se téléporte à l\'école'
    g.evaluate('jeu.chercher(jeu.S.kids[0])'); clic('En métro'); g.evaluate('jeu.arriveM(jeu.SPOTS.find(s => s.metro && s.x === jeu.BUT.st))')
    assert g.evaluate("jeu.S.way && jeu.S.way.x === jeu.rm('ecom').door"), 'la flèche se perd après le métro'
    # Chaque jouet a son jeu
    for o in g.evaluate("jeu.OBJ.filter(o => o.g === 'jouet').map(o => o.id)"):
        g.evaluate('id => { jeu.close(); jeu.jouerAvec(jeu.OBJ.find(o => o.id === id), [jeu.S.kids[1]]); }', o); assert g.evaluate("!!document.querySelector('#boxB').jeu"), f'jouet sans jeu : {o}'
    # Les chatons grandissent : plus personne à la maison, et ils sont toujours là après avoir rouvert le jeu
    g.evaluate('jeu.close(); jeu.tousGrands()'); clic('Chacun sa maison'); g.evaluate('jeu.close(); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1500)
    assert g.evaluate("!jeu.S.kids.length && !jeu.S.papi.length && jeu.S.grands.length === 3 && jeu.S.grands.every((k, i) => k.gx && jeu.GENS['g:' + i].n === k.n && !jeu.gensAimable('g:' + i))"), 'les chatons devenus grands sont perdus'
    assert not g.is_visible('#kidbar'), 'les chatons partis restent en haut'
    assert not erreurs, erreurs
print('Tout va bien.')
