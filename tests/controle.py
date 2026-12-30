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
    # La toute première fois, le film de la naissance passe ; on peut le sauter, et la partie est déjà gardée
    g = page(); g.click('#go'); g.wait_for_timeout(1000); assert g.is_visible('#filmX') and not g.is_visible('#bPhone'), 'le film du début ne se lance pas'
    for i in range(g.evaluate('jeu.FILMS.length')): g.evaluate('i => { jeu.FILM.i = i; jeu.FILM.t = jeu.FILMS[i].d / 2; }', i); g.wait_for_timeout(150)
    g.evaluate('jeu.FILM.t = 99'); g.wait_for_timeout(300); assert not g.evaluate('jeu.FILM') and g.is_visible('#bPhone'), 'le film du début ne finit pas'
    g.evaluate('jeu.film()'); g.wait_for_timeout(200); g.click('#filmX'); g.wait_for_timeout(1000)
    assert g.is_visible('#bPhone'), 'le jeu ne démarre pas'
    assert g.evaluate("JSON.parse(localStorage.getItem('chat-1')).started"), 'la partie ne se sauvegarde plus'
    g = page(); g.click('#bSauv'); g.set_input_files('#sauvB input[type=file]', str(TEMOIN)); g.wait_for_timeout(800)
    for cle, texte in json.loads(TEMOIN.read_text())['donnees'].items():
        assert g.evaluate('k => localStorage.getItem(k)', cle.replace('vieux-jeu', 'chat')) == texte.replace('vieux-jeu', 'chat'), f'partie mal remise : {cle}'
    g.click('#sauvX'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(2000); assert not g.evaluate('jeu.FILM'), 'le film revient à chaque partie'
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
    # Changer de joueur depuis le jeu : on arrive dans la bonne partie, et celle qu'on quitte est gardée
    g.evaluate("() => { jeu.close(); jeu.S.cash = 4444; }"); g.click('#bQui'); g.wait_for_timeout(300); g.click('text=Jouer avec Voisin'); g.wait_for_timeout(900)
    assert g.evaluate("[jeu.KEY, jeu.S.name, jeu.mode, JSON.parse(localStorage.getItem('chat-1')).cash >= 4400]") == ['chat-1-2', 'Voisin', 'play', True], 'changer de joueur se trompe de partie'
    g.evaluate("jeu.close(); jeu.passerA('chat-1')"); g.wait_for_timeout(900); assert g.evaluate("[jeu.KEY, jeu.S.name, jeu.S.cash >= 4400]") == ['chat-1', 'Minou', True], 'on ne retrouve pas sa partie'
    g.evaluate("k => localStorage.setItem('chat-1-2', k)", voisin); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1000)
    # Publier rapporte des poissons, et n'efface pas le message du nouveau jour
    r = g.evaluate("""() => { const j = jeu; j.S.loi = j.S.vote = null; j.S.jour = 9; j.newDay(); const c0 = j.S.cash, cv = document.createElement('canvas'); cv.width = 480; cv.height = 600;
      j.publish('photo', 1, ['Test'], [cv], 'Test', cv.toDataURL('image/jpeg')); return [j.S.cash - c0, j.WAITING.some(n => n.n === 'Nouveau jour')]; }""")
    assert r[0] > 0, 'une photo fait perdre des poissons'
    assert r[1], 'le message du nouveau jour disparaît après une photo'
    # La photo se juge là où était le trait quand le doigt se pose ; jamais plus de trois floues de suite
    r = g.evaluate("""() => { const j = jeu, S = j.S, o = [], b = document.querySelector('#shoot'), prend = p => { j.close(); j.goTo(1330); document.querySelector('#bSelfie').click(); j.step(.3); document.querySelector('#dressGo').click(); j.step(.3); if (j.mode !== 'view') return 'pas de photo : ' + j.mode;
        j.SELF.t = Math.asin((p - .5) * 2); j.step(.0001); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); for (let i = 0; i < 12; i++) j.step(.05); b.click(); const n = S.flou; j.close(); return n; };
      S.flou = 2; o.push(prend(.5)); S.flou = 0; for (let i = 0; i < 4; i++) o.push(prend(.01)); S.flou = 0; j.close(); return o; }""")
    assert r == [1, 1, 2, 3, 2], f'les photos sont toujours floues : {r}'
    # Après une image lente, les chats en trottinette et les taxis font demi-tour une seule fois : ils ne tremblent pas sur place
    r = g.evaluate("""() => { const j = jeu; j.close(); j.goTo(1330); const n = j.NPC.find(n => n.sc), t = j.TAX[0]; n.wave = 0; n.x = n.a + 1; n.dir = -1; t.x = -299; t.d = -1; j.step(.05); let d = n.dir, e = t.d, k = 0; for (let i = 0; i < 40; i++) { j.step(.016); if (n.dir !== d || t.d !== e) k++; d = n.dir; e = t.d; } return [k, n.dir, t.d]; }""")
    assert r == [0, 1, 1], f'des chats tremblent dans la rue : {r}'
    # Dormir : on voit le joueur allongé, dans son lit comme dehors
    r = g.evaluate("""() => { const j = jeu, cv = document.createElement('canvas'); cv.width = cv.height = 400; const x = cv.getContext('2d', { willReadFrequently: true }), S = j.S, o = [S.coat, S.mais]; S.coat = 'roux';
      const large = (s, X) => { j.close(); j.P.act = null; j.goTo(X); const vue = () => { x.setTransform(1, 0, 0, 1, 0, 0); j.render(x, 400, 400, j.P.x, -60, 1, 1, { me: 1 }); return x.getImageData(0, 0, 400, 400).data; }; j.dormir(1, s); const a = vue(); j.P.act = null; const b = vue(); let l = 400, r = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60) { const p = i / 4 % 400; l = Math.min(l, p); r = Math.max(r, p); } return r - l; };
      const a = large(undefined, 1330); j.enter(j.rm('home')); const s = j.SPOTS.find(s => s.id === 'hlit' && (!s.if || s.if())), b = large(s, s.x); j.P.act = null; [S.coat, S.mais] = o; j.goTo(1330); return [a, b]; }""")
    assert r[0] > 110 and r[1] > 90, f"on ne voit pas le joueur allongé : {r}"
    # Plus d'impôts du tout : un nouveau jour ne coûte rien, même avec la plus belle maison, et les vieilles feuilles disparaissent
    clic = "t => { const b = [...document.querySelectorAll('#boxB button')].find(b => b.textContent.includes(t)); if (!b) throw Error('bouton absent : ' + t); b.click(); }"
    r = g.evaluate("""() => { const j = jeu, o = JSON.parse(JSON.stringify(j.S)); j.load({ ...o, own: [...o.own, 'h1', 'h2', 'h3', ...j.ITEMS.filter(i => i.k === 'car').map(i => i.id)], mais: 5, love: null, imp: [{ j: 8, t: 20, l: [['Loyer du carton', 20]] }] }); const S = j.S, n = S.imp.length;
      S.loi = S.vote = null; S.jour = 9; S.cash = 500; j.newDay(); const r = [n, S.imp.length, S.cash]; j.load(o); return r; }""")
    assert r == [0, 0, 500], f'il reste des impôts : {r}'
    # Le Bureau des cadeaux : un tampon gratuit par jour, un cadeau au cinquième
    r = g.evaluate("() => { const j = jeu, S = j.S; S.loi = S.vote = null; S.jour = 9; S.impJ = 8; S.impN = 4; S.cash = 500; j.close(); j.tamponJour(); return Object.values(S.sac).reduce((a, b) => a + b, 0); }"); g.evaluate(clic, 'Recevoir mon tampon')
    assert g.evaluate("[jeu.S.cash, jeu.S.impN, jeu.S.impJ, Object.values(jeu.S.sac).reduce((a, b) => a + b, 0)]") == [500, 5, 9, r + 1], 'le tampon du jour ou son cadeau ne marche pas'
    g.evaluate("jeu.close(); jeu.tamponJour()"); g.evaluate(clic, 'Merci, Monsieur Tampon')
    # Le potager : planter, arroser, cueillir, vendre
    g.evaluate("jeu.close(); jeu.S.cash = 100; jeu.S.herb = {}; jeu.potager()")
    for bouton_p in ('Terre libre', 'Arroser'): g.evaluate(clic, bouton_p)
    assert g.evaluate("jeu.S.pot[0].eau") == 1, "l'herbe à chat ne s'arrose pas"
    g.evaluate("jeu.S.pot[0].t0 -= 9999; jeu.potager()"); g.evaluate(clic, 'Cueillir'); g.evaluate(clic, 'Vendre mes bouquets'); g.evaluate(clic, '1 pour 3')
    assert g.evaluate("jeu.S.cash") == 102, "l'herbe à chat ne se vend pas"
    # La colline aux lettres de Miaouwood reste là tant qu'on la voit ; la nuit est bien plus sombre que le jour
    pix = "([x, y, t]) => { const v = document.createElement('canvas'); v.width = v.height = 200; const q = v.getContext('2d'), m = jeu.S.meteo, d = jeu.S.tod; jeu.S.meteo = 'soleil'; jeu.S.tod = t; jeu.render(q, 200, 200, x, y, .5, 1, { still: 1 }); jeu.S.tod = d; jeu.S.meteo = m; return [...q.getImageData(4, 100, 1, 1).data].slice(0, 3); }"
    assert g.evaluate(pix, [15300, -60, .15]) == [154, 138, 90], 'la colline de Miaouwood disparaît'
    assert sum(g.evaluate(pix, [15300, -60, .15])) > 1.8 * sum(g.evaluate(pix, [15300, -60, .75])), 'la nuit ressemble au jour'
    # Une photo est gardée en grand, sert de fond d'écran, et retrouve tout après avoir fermé le jeu
    g.evaluate("""() => { const j = jeu, cv = document.createElement('canvas'), p = document.createElement('canvas'); cv.width = 960; cv.height = 1200; p.width = 240; p.height = 300; p.getContext('2d').fillRect(9, 9, 99, 99);
      j.publish('photo', 1, ['Test'], [cv], 'Test', p.toDataURL('image/jpeg')); j.S.fond = 'photo'; j.S.fondP = j.S.album[0].i; j.close(); j.save(); }"""); g.wait_for_timeout(500)
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(700)
    assert g.evaluate("async () => { await jeu.menage(); const l = await jeu.nette(jeu.S.album[0].i), i = new Image(); if (!l) return 0; i.src = l[0]; await i.decode(); return i.naturalWidth; }") == 960, 'la photo nette est perdue'
    g.evaluate("jeu.close(); jeu.open('phone')"); g.wait_for_timeout(500); assert 'url(' in g.evaluate("document.querySelector('#pScreen').style.backgroundImage"), "le fond d'écran est perdu"
    assert g.evaluate("jeu.FONDS.every(q => jeu.fondPic(q).length > 5000)"), 'un fond est vide'
    # Un numéro supprimé ne revient pas tout seul, et l'amitié est gardée
    assert g.evaluate("() => { const j = jeu; j.avoirNum('Pistou').p = 42; j.effacer('Pistou'); j.dire('Pistou', 'Coucou'); return !j.ct('Pistou') && j.avoirNum('Pistou').p === 42; }"), 'numéro mal supprimé'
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
    # Sans le château en carton, la maison est petite dehors comme dedans, quoi qu'on possède ; avec lui, elle est grande
    r = g.evaluate("""() => { const j = jeu, f = o => ({ ...JSON.parse(localStorage.getItem('chat-1')), mais: 5, tai: 5, kids: [], cop: [], obj: [], own: [], adr: 0, guest: null, bout: null, cle: 'chat-1', ...o });
      return [f(), f({ mais: 1 }), f({ mais: 0 }), f({ kids: [{}], own: ['h1', 'h2', 'c1', 'c3', 'd_jacu', 'd_glit'] }), f({ own: ['h3'] }), f({ own: ['h3', 'c1'], mais: 2 })].map(s => [j.taille(s), j.planDe(s).k, j.planDe(s).r - j.planDe(s).l, j.coinDe(s).l.map(q => q.k).join(' ')]); }""")
    assert r == [[2, 'petit', 336, ''], [1, 'petit', 336, ''], [0, 'mini', 336, ''], [2, 'petit', 636, 'kids jacu glit'], [5, 'grand', 522, ''], [5, 'grand', 672, '']], f'maison et façade ne vont pas ensemble : {r}'
    # Les meubles gardés servent encore dans la petite maison, et le château la rend grande sans rien perdre
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1000)
    r = g.evaluate("""() => { const j = jeu, S = j.S; S.own = S.own.filter(i => i !== 'h3'); S.own.push('d_jacu', 'c1'); S.mais = 5; S.cash = 1500; j.placeHome(); j.inviteStar(0); const sans = /il faut une chambre d'amis/.test(document.querySelector('#box').textContent); j.close();
      const H = j.rm('home'), sp = () => j.SPOTS.filter(s => s.id === 'hjac' && s.x > H.x && s.x < H.x + H.w && s.if()).length, a = [sans, H.w < 3000, sp()], n = S.own.length; j.agrandir();
      [...document.querySelectorAll('#box button')].find(b => /Construire/.test(b.textContent)).click(); return [...a, S.cash, S.own.length - n, H.w, sp()]; }""")
    assert r == [True, True, 1, 500, 1, 7700, 1], f'château ou meubles gardés : {r}'
    # Même avec le château, la voiture est dehors, sous l'abri, et on la prend là
    r = g.evaluate("() => { const j = jeu; j.close(); if (j.ROOM) j.leave(); j.P.car = false; j.goTo(j.autoX()); return [j.S.own.includes('h3'), j.planDe(j.S).ab]; }"); g.wait_for_timeout(500)
    assert r == [True, 112] and 'Prendre ma voiture' in g.evaluate("document.querySelector('#bDo').textContent"), f'pas de voiture sous son abri : {r}'
    # Toutes les maisons ont leur porte de sortie, même le minuscule carton
    r = g.evaluate("""() => { const j = jeu, S = j.S, o = [S.own, S.mais], H = j.rm('home'), l = [[0, 0], [1, 0], [2, 0], [5, 1]].map(([m, h]) => { S.own = o[0].filter(i => i !== 'h3').concat(h ? ['h3'] : []); S.mais = m; j.placeHome();
      const v = document.createElement('canvas'); v.width = v.height = 200; j.render(v.getContext('2d'), 200, 200, H.x + 90, -198, 2, 1, { still: 1 }); return [...v.getContext('2d').getImageData(20, 100, 1, 1).data].slice(0, 3).join(); }); [S.own, S.mais] = o; j.placeHome(); return l; }""")
    assert r == ['47,158,107'] * 4, f'une maison sans porte : {r}'
    # Un tableau : on l'achète, on le fait glisser, il reste où on l'a mis, et il rentre dans une maison plus petite
    g.evaluate("() => { const j = jeu; j.close(); j.S.tabx = []; j.S.cash = 100; j.enter(j.rm('home')); j.tabSheet(); }"); g.click('#boxB .item >> nth=0'); q = g.locator('#boxB canvas.big').bounding_box(); av = g.evaluate('({ ...jeu.S.tabx[0] })')
    g.mouse.move(q['x'] + q['width'] / 2, q['y'] + q['height'] / 2); g.mouse.down(); g.mouse.move(q['x'] + q['width'] * .8, q['y'] + q['height'] * .3, steps=4); g.mouse.up(); g.click('text=Accrocher ici')
    ap = g.evaluate("JSON.parse(localStorage.getItem(jeu.KEY)).tabx[0]"); assert g.evaluate('jeu.S.cash') < 100 and ap['x'] > av['x'], f'le tableau ne se place pas : {av} {ap}'
    assert g.evaluate("() => { const j = jeu, S = j.S, o = [S.own, S.mais]; S.own = S.own.filter(i => i !== 'h3'); S.mais = 0; const x = j.tabX({ x: 6000, w: 140 }); [S.own, S.mais] = o; return x < 640; }"), 'un tableau sort de la petite maison'
    # La rue Moustache est remplie jusqu'au bout, sans trou ; on sonne chez les voisins et chaque jardin a son jeu
    r = g.evaluate("""() => { const j = jeu, essai = own => { j.S.own = own; j.placeHome(); const l = j.VOIS, d = j.RUEX(j.KEY); return l.every((q, i) => !i || Math.abs(l[i - 1].x + l[i - 1].l - q.x - q.r) < 1) && l.at(-1).x + l.at(-1).l <= -7460; }; return [essai(['h3']), essai([]), essai(['c1', 'c2', 'c3'])]; }""")
    assert r == [True] * 3, f'un trou dans la rue Moustache : {r}'
    # Au bout de la rue, plus de maisons : que des endroits où jouer, tous là, chacun avec son jeu
    assert g.evaluate("jeu.JARDQ.every((q, i) => jeu.VOIS.filter(v => v.j === i).length >= 1 && jeu.SPOTS.find(s => s.vois === i).x > -9000)"), 'un endroit manque au bout de la rue'
    g.evaluate("jeu.close(); jeu.goTo(jeu.VOIS[0].x)"); g.wait_for_timeout(400); assert g.evaluate("jeu.JARDQ[jeu.VOIS[0].j].t") in g.evaluate(bouton), 'on ne peut pas jouer au bout de la rue'
    for i in range(g.evaluate('jeu.JARDQ.length')):
        g.evaluate('i => { jeu.close(); jeu.goTo(jeu.SPOTS.find(s => s.vois === i).x); jeu.jeuJardin(i); }', i); g.wait_for_timeout(150)
        if i == 7: g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(800)
        elif g.evaluate('i => !!jeu.JARDQ[i].f', i): assert g.evaluate("!!jeu.TRAMP || !document.querySelector('#box').hidden"), f'endroit où il ne se passe rien : {i}'
        else: assert g.evaluate("!!document.querySelector('#boxB').jeu"), f'endroit sans jeu : {i}'
    # Le bout de la rue : le trampoline fait vraiment sauter, la sardine nourrit une fois par jour, et le labyrinthe a toujours une sortie
    g.evaluate("jeu.close(); jeu.goTo(jeu.VOIS.find(q => q.j === 0).x); jeu.rebondir()"); g.wait_for_timeout(500); assert g.evaluate('jeu.P.y') < -150, 'le trampoline ne fait pas sauter'
    assert g.evaluate("() => { const j = jeu, S = j.S; j.close(); S.ventre = 20; delete S.last.jp1; j.plaisir(1); const a = S.ventre; j.close(); j.plaisir(1); return [a, S.ventre]; }") == [45, 45], 'la sardine ne nourrit pas, ou nourrit sans fin'
    assert g.evaluate("() => { for (let i = 0; i < 20; i++) { jeu.close(); jeu.labyrinthe(); const l = document.querySelector('#boxB').labo, vu = new Set([0]), f = [0]; while (f.length) { const n = f.pop(); l.ou[n].forEach((o, d) => { const m = l.va(n, d); if (o && !vu.has(m)) { vu.add(m); f.push(m); } }); } if (vu.size !== 64) return false; } return true; }"), 'un labyrinthe sans sortie'
    # Un bébé ressemble à ses deux parents, quel que soit l'animal : dessiné sans erreur, et différent de chacun d'eux
    r = g.evaluate("""() => { const j = jeu, im = k => j.kidPic({ coat: k, top: '', head: '' }, 120, 120).toDataURL(), mal = []; for (const b of [...Object.keys(j.ESPECES), 'noir', 'creme', 'pie']) for (let n = 0; n < 6; n++) { const k = j.mixte('roux', b, n), q = im(k); if (q === im('roux') || q === im(b)) mal.push(k); if (j.ESPECES[b] && !/^mi-chat mi-/.test(j.miQuoi(k))) mal.push(b); } return mal; }""")
    assert not r, f'des bébés ne ressemblent pas à leurs parents : {r}'
    # Les poils : chaque sorte et chaque petit plus se voit sur le chaton (toutes les couleurs, et les mélanges), et une ancienne couleur ne change pas
    r = g.evaluate("""() => { const j = jeu, mal = [], im = k => j.kidPic({ coat: k, top: '', head: '' }, 120, 120, { ex: '' }).toDataURL(), l = [...Object.keys(j.COATS).filter(k => !['bois', 'or'].includes(k)), j.mixte('roux', 'ours', 3), j.mixte('gris', 'cani', 1)];
      for (const b of l) { const nu = im(b); for (const p of ['l', 'f', 'e']) if (im(j.robe(b, p)) === nu) mal.push(b + p); for (const q in j.PLUSP) if (j.PLUSP[q].ok(j.COATS[b]) && im(j.robe(b, '', [q])) === nu) mal.push(b + q); }
      if (j.robe('roux') !== 'roux' || j.miQuoi(j.robe(j.mixte('roux', 'ours', 3), 'f')) !== 'mi-chat mi-ours' || j.mixte('roux+f', 'gris', 2) !== 'mix~roux~gris~2') mal.push('nom'); return mal; }""")
    assert r == [], f'des poils ne se voient pas : {r}'
    # On les choisit en pondant, on peut changer tant que l'œuf n'a pas éclos, et le chaton les garde après avoir fermé le jeu
    choisir = "t => { const b = [...document.querySelectorAll('#boxB button')].find(b => b.textContent.includes(t)); if (!b) throw Error('bouton absent : ' + t); b.click(); }"
    g.evaluate("() => { const S = jeu.S; jeu.close(); S.mais = 5; S.kids = []; S.couv = []; S.love = S.oeuf = null; jeu.pondre('gris'); }")
    for q in ('Frisés', 'Yeux de deux couleurs', 'Oreilles repliées', 'Pinceaux', 'Pondre mon œuf'): g.evaluate(choisir, q)
    assert g.evaluate('jeu.S.oeuf.c') == 'gris+fvp', "l'œuf n'a pas les poils choisis"
    g.evaluate('jeu.close(); jeu.poilsSheet()'); g.evaluate(choisir, 'Longs'); g.evaluate('jeu.close(); jeu.adopt(jeu.S.oeuf.c)'); g.evaluate(choisir, 'son prénom'); g.evaluate('jeu.close(); jeu.save()')
    g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(700); assert g.evaluate('[jeu.S.kids[0].coat, jeu.poilTxt(jeu.S.kids[0].coat)]') == ['gris+lvp', 'Poils longs, yeux de deux couleurs, pinceaux aux oreilles'], 'le chaton a perdu ses poils'
    g.evaluate('jeu.close(); jeu.S.kids = []')
    # Avec un amoureux ours : l'œuf est un mélange, on le dépose à la couveuse géante (8 poissons), il éclot, et la partie s'en souvient
    appuie = "t => { const b = [...document.querySelectorAll('#boxB button')].find(b => b.textContent.includes(t)); if (!b) throw Error('bouton absent : ' + t); b.click(); }"
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); S.mais = 5; S.kids = []; S.couv = []; S.oeuf = null; S.cash = 100; S.jour = 4; while (j.pleinC(S.jour)) S.jour++; S.love = { i: Object.keys(j.GENS).find(i => j.GENS[i].coat === 'ours'), p: 90, st: 2, at: 'ville', j: 80 }; j.pondre(); }""")
    g.evaluate(appuie, 'Pondre mon œuf'); assert g.evaluate("jeu.miQuoi(jeu.S.oeuf.c)") == 'mi-chat mi-ours', "le bébé ne ressemble pas à l'ours"
    g.evaluate('jeu.close(); jeu.couvSheet()'); g.evaluate(appuie, 'Déposer mon œuf'); assert g.evaluate('[jeu.S.cash, jeu.S.oeuf, jeu.S.couv.length]') == [92, None, 1], "l'œuf n'est pas déposé pour 8 poissons"
    g.evaluate('jeu.close(); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(700); assert g.evaluate('jeu.S.couv.length') == 1, "l'œuf de la couveuse est perdu"
    g.evaluate('jeu.close(); jeu.couvStep(1000); jeu.couvStep(.1)'); assert g.evaluate("jeu.WAITING.some(n => /venir le voir/.test(n.t))"), 'la couveuse géante ne prévient pas'
    g.evaluate('jeu.S.oeuf = { c: "gris", h: 5 }; jeu.adopt(jeu.S.couv[0].c, jeu.S.couv[0])'); g.evaluate(appuie, 'son prénom'); assert g.evaluate("[jeu.S.couv.length, jeu.S.oeuf.c, jeu.S.kids.length, jeu.miQuoi(jeu.S.kids[0].coat)]") == [0, 'gris', 1, 'mi-chat mi-ours'], "le chaton ne sort pas de la couveuse"
    # Certains jours, c'est complet : on ne paye rien, on est prévenu le lendemain. Et la couveuse de la maison chauffe plus vite
    r = g.evaluate("() => { const j = jeu, S = j.S, l = Array.from({ length: 200 }, (_, i) => j.pleinC(i)), n = l.filter(Boolean).length; S.jour = l.findIndex((p, i) => p && i > 5); j.close(); j.couvSheet(); const t = document.querySelector('#boxB').textContent; S.couvA = 1; S.jour++; j.couvJour(); return [n > 20 && n < 90, l.some((p, i) => p && l[i + 1]), /Déposer/.test(t), S.couvA]; }")
    assert r == [True, False, False, 0], f'la couveuse complète se trompe : {r}'
    r = g.evaluate("() => { const j = jeu, S = j.S, h = own => { S.own = S.own.filter(i => i !== 'd_couv').concat(own); S.oeuf = { c: 'gris', h: 0 }; j.oeufStep(10); return S.oeuf.h; }, a = h([]), b = h(['d_couv']); h([]); S.oeuf = S.love = null; S.kids = []; j.close(); return b / a; }")
    assert r > 2.5, 'la couveuse de la maison ne sert à rien'
    # L'œuf poilu : on le pond, il chauffe tout seul et quand on le couve, il prévient, il éclot, et il survit à la fermeture du jeu
    r = g.evaluate("""() => { const j = jeu, S = j.S; j.close(); S.mais = S.tai = 5; S.kids = []; S.oeuf = null; S.cash = 50; j.pondre('gris'); [...document.querySelectorAll('#boxB button')].find(b => /Pondre mon œuf/.test(b.textContent)).click(); return [S.oeuf.c, S.oeuf.h, S.cash]; }""")
    assert r == ['gris', 0, 50], f"l'œuf n'est pas pondu : {r}"
    # Un œuf ne coûte jamais rien, même le quatrième
    assert g.evaluate("() => { const j = jeu, S = j.S, o = S.oeuf, k = S.kids; let ok = 1; for (let n = 0; n < 4; n++) { j.close(); S.oeuf = null; S.kids = Array.from({ length: n }, (_, i) => ({ n: 'K' + i, coat: 'roux' })); S.cash = 0; j.pondre('gris'); [...document.querySelectorAll('#boxB button')].find(b => /Pondre mon œuf/.test(b.textContent)).click(); ok = ok && S.oeuf && S.cash === 0; } j.close(); S.oeuf = o; S.kids = k; S.cash = 50; return !!ok; }"), 'un œuf poilu coûte des poissons'
    g.evaluate('jeu.close(); jeu.oeufStep(jeu.DAY / 2); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(800); assert g.evaluate('jeu.S.oeuf.h') > 10, "l'œuf est perdu après avoir fermé le jeu"
    # Il n'éclot pas trop vite : trois jours tout seul, un jour en couveuse, chaque attention compte une fois par jour, et un œuf déjà chaud (ancienne partie) garde sa chaleur
    r = g.evaluate("""() => { const j = jeu, S = j.S, o0 = S.oeuf, jour = S.jour; const o = S.oeuf = { c: 'gris', h: 0 }; j.oeufStep(j.DAY * 2.9); const seul = o.h; o.h = 73; o.par = 5; j.oeufStep(1); const garde = o.h >= 73 && o.h < 74; o.h = 0; for (let n = 0; n < 9; n++) for (const [k, v] of [['couve', 10], ['chante', 10], ['raconte', 5], ['coucou', 5]]) j.attention(o, k, v); const un = o.h; S.jour++; j.attention(o, 'couve', 10); const deux = o.h; S.jour = jour; S.oeuf = o0; return [seul > 90 && seul < 100, garde, un, deux, Math.round(j.COUVV * j.DAY)]; }""")
    assert r == [True, True, 30, 40, 100], f"l'œuf n'éclot pas au bon moment : {r}"
    r = g.evaluate("() => { const j = jeu, S = j.S, o = S.oeuf; S.oeuf = { c: 'gris', h: 0 }; S.own = S.own.filter(i => i !== 'd_couv'); j.passe(j.DAY / 3); const h = S.oeuf.h; S.oeuf = o; return Math.round(h); }")
    assert r == 11, f"une nuit de sommeil fait mal avancer l'œuf : {r}"
    g.evaluate('jeu.close(); jeu.S.oeuf.h = 100; jeu.oeufStep(.1)'); assert g.evaluate("jeu.WAITING.some(n => n.n === 'Ton œuf poilu')"), "l'œuf ne prévient pas"
    g.evaluate("jeu.close(); jeu.adopt(jeu.S.oeuf.c)"); g.evaluate(clic, 'son prénom'); assert g.evaluate("[jeu.S.oeuf, jeu.S.kids.length, jeu.S.kids[0].coat]") == [None, 1, 'gris'], "le chaton ne sort pas de l'œuf"
    # Le lit suit la taille de la maison : on peut toujours y dormir, et la télé se voit même dans le minuscule carton
    avant = g.evaluate('[jeu.S.own, jeu.S.mais]')
    for m, o in ((0, []), (2, []), (2, ['h3'])):
        g.evaluate("([m, o]) => { const j = jeu, S = j.S; j.close(); S.own = S.own.filter(x => x !== 'h3').concat(o); S.mais = m; j.enter(j.rm('home')); const q = j.SPOTS.find(s => s.id === 'hlit'); j.goTo(q.x); }", [m, o]); g.wait_for_timeout(500)
        assert g.evaluate("jeu.SPOTS.find(s => s.id === 'hlit').x < jeu.rm('home').x + jeu.rm('home').w") and 'dodo' in g.evaluate("document.querySelector('#bDo').textContent"), f'pas de lit dans la maison {m} {o}'
    g.evaluate("([o, m]) => { jeu.close(); jeu.S.own = o; jeu.S.mais = m; jeu.enter(jeu.rm('home')); }", avant); g.wait_for_timeout(300)
    # Le Miaou Laser est interdit aux chatons, et ses jeux démarrent
    g.evaluate("jeu.close(); jeu.goTo(33689); jeu.enter(jeu.rm('lase'))"); assert g.evaluate("!jeu.ROOM && /Interdit/.test(document.querySelector('#boxT').textContent)"), 'un chaton entre au Miaou Laser'
    g.evaluate(clic, 'Raccompagner'); assert g.evaluate("jeu.ROOM.id === 'lase' && jeu.S.kids[0].at === 'maison'"), 'on ne peut pas entrer au Miaou Laser'
    for i in range(3): g.evaluate('i => { jeu.close(); jeu.jeuLaser(i); }', i); assert g.evaluate("!!document.querySelector('#boxB').jeu"), f'jeu laser absent : {i}'
    # Les écrans : on paye, on y passe deux jours, puis ça s'arrête et on nous prévient
    g.evaluate("jeu.close(); jeu.goTo(1830); jeu.S.cash = 10; jeu.S.ecr = null; jeu.ecrans(0)"); g.evaluate(clic, 'Cet écran, ici'); assert g.evaluate('[jeu.S.cash, jeu.ecrN()]') == [4, 1], "l'écran n'est pas loué"
    g.evaluate("jeu.close(); jeu.S.ecr.l[0] = jeu.S.clock - 1; jeu.ecransStep(99)"); assert g.evaluate('jeu.S.ecr') is None, "l'écran ne s'arrête jamais"
    assert g.evaluate('jeu.FORMC.length') == 16, 'des formes de colis ont disparu'
    g.evaluate('jeu.close(); jeu.S.kids = []; jeu.goTo(2400)')
    # Un animal qui n'est pas un chat ne dit jamais qu'il en est un
    r = g.evaluate("""() => { const j = jeu, mal = []; for (const id in j.GENS) { const q = j.GENS[id]; if (!j.animal(q)) continue; j.close(); j.rencontre(id); const b = document.querySelector('#boxB'); [...b.querySelectorAll('button')].find(x => /dans la vie/.test(x.textContent)).click(); if (/un chat (qui|très|un peu|toujours)/i.test(b.textContent) || !b.textContent.includes('Je suis ' + j.animal(q))) mal.push(q.n + ' : ' + b.textContent); } j.close(); return mal; }""")
    assert not r, f'des animaux se prennent pour des chats : {r}'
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
    # L'amoureux qui vit avec nous : il travaille, on le voit à l'école, et il rapporte sa paye
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); window.K = (n, at, tab) => ({ n, coat: 'roux', at, top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab, tabEc: 0, ote: 0, ecr: 0, lim: 60, bloc: 1 });
      window.avance = (n, stop) => { for (let i = 0; i < n * 10; i++) { j.step(.1); if (stop()) return 1; } return 0; };
      S.jour = 5; S.vac0 = 4; S.loi = S.vote = null; S.imp = []; S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 99 }; S.kids = [K('Un', 'maison', 1), K('Deux', 'maison', 0)]; S.tod = j.hA(9.4); S.cash = 100; j.goTo(j.rm('ecol').door); }""")
    assert g.evaluate("avance(30, () => { const r = jeu.S.love.tr; return r && r.q === 'ecole' && jeu.posA(r).la > .5; })"), "on ne le voit pas arriver à l'école"
    assert g.evaluate("Math.abs(jeu.ouA() - jeu.P.x) < 200 && jeu.S.kids.every(k => k.at === 'papa')"), "il dépose les chatons sans qu'on le voie"
    assert g.evaluate("avance(60, () => jeu.S.love.bou != null) && jeu.S.kids.every(k => k.at === 'ecole') && jeu.TRV.includes(jeu.S.love.bou)"), 'il ne va pas laver les vitres'
    assert g.evaluate("avance(450, () => jeu.S.kids.every(k => k.at === 'maison'))"), "il ne ramène pas les chatons de l'école"
    r = g.evaluate("() => { const j = jeu, S = j.S, c = S.cash; S.loi = S.vote = null; j.newDay(); return S.cash - c; }")
    assert r == 10, f'sa paye est fausse : {r}'
    # Ses services : il demande, on accepte, et il remercie quand c'est vraiment fait
    g.evaluate("() => { const j = jeu, S = j.S; j.close(); S.kids = []; S.tod = .28; S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 0, dn: 1, bou: 2395 }; S.jour = 5; j.goTo(300); }")
    assert g.evaluate("avance(60, () => jeu.S.love.dem && jeu.S.love.dem.k === 'venir')"), 'il ne demande jamais rien'
    g.evaluate('jeu.ouiA()'); clic('À pied'); assert g.evaluate("jeu.S.love.at === 'maison' && Math.abs(jeu.P.x - 300) < 60"), 'on se téléporte à son travail'
    g.evaluate('jeu.goTo(jeu.S.love.bou)'); assert g.evaluate("avance(2, () => jeu.S.love.at === 'moi' && !jeu.S.love.dem)"), 'il ne rentre pas avec nous'
    # Des heures fixes : il part au travail même s'il se promène avec nous, change d'immeuble, et rentre après 17 h
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); j.APPELS.length = 0; S.kids = []; S.jour = 5; S.tod = j.hA(8.9); S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'moi', j: 80, dj: 99 }; j.goTo(700); window.jusqua = (h, stop) => { for (let i = 0; i < 9000 && jeu.S.tod < jeu.hA(h); i++) { jeu.S.ventre = jeu.S.forme = 90; jeu.APPELS.length = 0; if (jeu.mode !== 'play') jeu.close(); jeu.step(.1); if (stop && stop()) return 1; } return 0; }; }""")
    r = g.evaluate("() => { const L = jeu.S.love, a = jusqua(11, () => L.bou != null), x = L.bou, y = jusqua(16, () => L.bou != null && L.bou !== x); jusqua(18.9); return [a, L.at, y, L.bou, jeu.chezNous()]; }")
    assert r == [1, 'maison', 1, None, True], f'ses heures de travail ne sont pas respectées : {r}'
    # « Va chercher les chatons » : partout où on lui parle ; il promet avant la sortie, part même pendant son travail, puis le reprend
    r = g.evaluate("""() => { const j = jeu, S = j.S, V = q => [...document.querySelectorAll(q)].some(b => b.textContent === j.VACH); j.close(); j.APPELS.length = 0; S.vac0 = 2; S.cong.j = []; S.jour = 3; S.tod = j.hA(15); S.kids = [K('Un', 'ecole', 1)]; S.kids[0].t0 = S.clock - 200; S.kids[0].t = S.clock + 1.5 * j.H1; S.love = { i: 0, p: 80, st: 2, ens: 1, at: 'maison', j: 80, dj: 99, bou: 2395, ocm: 3, oc: 3 }; j.goTo(300);
      const vu = []; j.parler(0); vu.push(V('#boxB button')); j.close(); j.demander(); vu.push(V('#boxB button')); j.close(); j.voirTravail(); vu.push(V('#boxB button')); j.close(); S.love.i = 0;
      const p = j.ordreCh('amo0', 'Tu peux aller chercher les chatons ?'), L = S.love; const a = jusqua(18, () => S.kids[0].at === 'papa'), h = j.heureN(), b = jusqua(18.9, () => S.kids[0].at === 'maison'); return [vu.join(), /Promis.*16 h 30/.test(p), L.prom === 3, a, h > 16.4 && h < 17.3, b, /Personne/.test(j.vaChercher())]; }""")
    assert r == ['true,true,true', True, True, 1, True, 1, True], f'il ne va pas chercher les chatons quand on le demande : {r}'
    # Une journée chargée : il prévient la veille, on répond, et il s'arrange quand on ne peut pas
    for jour, sorte in ((3, 'soir'), (7, 'matin')):
        r = g.evaluate("""jour => { const j = jeu, S = j.S; j.close(); j.APPELS.length = 0; if (j.SONNE) { j.SONNE.t = 99; j.step(.01); j.close(); j.APPELS.length = 0; } S.vac0 = jour - 1; S.cong.j = []; S.kids = [K('Un', 'maison', 1)]; S.jour = jour - 1; S.tod = j.hA(20); S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 99 }; if (j.SONNE) return 'sonne';
          j.occStep(); const q = j.APPELS.find(a => a.occ), v = !!q && /^Demain/.test(q.txt) && !!j.qr(q.txt); j.APPELS.length = 0; S.jour = jour; const o = j.occA(); S.love.arr = jour; return [v, o, j.occA()]; }""", jour)
        assert r == [True, sorte, ''], f'il ne prévient pas quand il ne peut pas garder les chatons : {r}'
    # Ses courses changent de repas et de boutique, et on les mange avec lui
    assert g.evaluate("jeu.MENUS.length > 9 && jeu.MENUS.every((m, i, l) => { const f = m[1].map(id => jeu.FOOD.find(f => f.id === id)); return m[2] && f.every(q => q && q.s === f[0].s) && f[0].s !== jeu.FOOD.find(q => q.id === l[(i + 1) % l.length][1][0]).s; })"), 'ses courses se répètent, ou demandent deux boutiques'
    r = g.evaluate("""() => { const j = jeu, S = j.S; j.close(); j.APPELS.length = 0; S.kids = []; S.vac0 = 4; S.jour = 5; S.tod = j.hA(17.5); S.sac = { su0: 1, su1: 1 }; S.love = { i: 0, p: 80, st: 2, ens: 1, at: 'maison', j: 40, dj: 99, dem: { k: 'courses', m: 1, l: ['su0', 'su1'], a: ['su0', 'su1'], j: 5, ok: 1, t: S.clock + 999 } };
      j.enter(j.rm('home')); const vu = avance(20, () => { const t = document.querySelector('#boxT').textContent; if (j.mode !== 'play' && !/À table/.test(t)) j.close(); return j.mode === 'box' && /cuisin/.test(document.querySelector('#boxB').textContent) && /À table/.test(t); }), L = S.love; j.close(); j.leave(); return [vu, L.dem, L.pan, L.mid.id, S.sac.su0, S.ventre > 95]; }""")
    assert r == [1, None, None, 'su0', 0, True], f'il ne profite pas des courses : {r}'
    # L'heure : l'école se dépose le matin, jamais le soir ; la sortie est à 16 h 30, même si on a dormi entre-temps
    g.evaluate("() => { const j = jeu, S = j.S; j.close(); S.love = null; S.jour = 5; S.vac0 = 4; S.kids = [K('Un', 'maison', 1), K('Deux', 'maison', 1)]; S.kids[1].club = 'foot'; S.tod = .4375; }")
    assert g.evaluate("jeu.heure()") == '18:30' and g.evaluate("(jeu.emmener(jeu.S.kids[0]), jeu.S.kids[0].at === 'maison' && /18 h 30, l'école est fermée/.test(document.querySelector('#boxB').textContent))"), "on emmène encore les chatons à l'école le soir"
    g.evaluate("jeu.close(); jeu.S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 99 }"); assert not g.evaluate("avance(5, () => jeu.S.kids.some(k => k.at === 'papa'))"), "l'amoureux part à l'école le soir"
    g.evaluate("jeu.S.love = null; jeu.S.tod = jeu.hA(9.6); jeu.S.kids.forEach(k => jeu.deposer(k, 1, 1))")
    r = g.evaluate("jeu.S.kids.map(k => (jeu.heureN() + (k.t - jeu.S.clock) / jeu.H1).toFixed(2) + jeu.resteT(k))"); assert r == ['16.50 Sortie à 16 h 30.', '18.50 Sortie à 18 h 30.'], f"la sortie de l'école est à la mauvaise heure : {r}"
    r = g.evaluate("() => { const j = jeu, S = j.S, t = S.tod * j.DAY - S.clock; j.auLit(); [...document.querySelectorAll('#boxB button')].find(b => /jusqu/.test(b.textContent)).click(); avance(6, () => !j.P.act); return [j.heure() >= '22:00', S.kids.every(k => S.clock > k.t), Math.abs(S.tod * j.DAY - S.clock - t) < 1]; }")
    assert r == [True, True, True], f"dormir dérègle l'heure : {r}"
    r = g.evaluate("() => { const j = jeu, S = j.S, n = S.jour; j.close(); j.auLit(); [...document.querySelectorAll('#boxB button')].find(b => /jusqu/.test(b.textContent)).click(); avance(6, () => !j.P.act); return [j.heure().slice(0, 2), S.jour - n]; }"); assert r == ['08', 1], f'le réveil sonne à la mauvaise heure : {r}'
    r = g.evaluate("() => { const j = jeu, o = JSON.parse(JSON.stringify(j.S)); j.load({ ...o, v: 6, jour: 9, tod: .5, pot: [{ k: 0, t0: 9.5 * 300 - 60, eau: 0 }, null] }); const r = [Math.round(9.5 * j.DAY - j.S.pot[0].t0), j.S.pot[1], j.S.v]; j.load(o); j.S.tod = .28; return r; }"); assert r == [60, None, 8], f'le potager des anciennes parties a bougé : {r}'
    # Un chaton sans écran n'appelle jamais : un frère ou une sœur, sinon l'école
    g.evaluate("() => { const S = jeu.S; jeu.close(); S.love = null; S.kids = [K('Un', 'ecole', 0), K('Deux', 'maison', 1)]; S.kids[0].t0 = S.clock - 100; S.kids[0].t = S.clock - 1; }")
    assert g.evaluate("(() => { const a = jeu.quiAppelle().i; jeu.S.kids.pop(); return [a, jeu.quiAppelle().i.slice(0, 2)]; })()") == ['k:Deux', 'p:'], 'un chaton sans écran appelle encore'
    # Chaque question de la liste a de vraies réponses, et une réponse ne repose pas une question sans réponse
    assert g.evaluate("jeu.QR.every(q => q.length > 2 && q.slice(1).every(a => a[0] && a[1]))"), 'une question sans vraie réponse'
    r = g.evaluate("""() => { const j = jeu, S = j.S; S.kids = []; S.own = S.own.filter(i => i !== 'foulr'); S.love = { i: 0, p: 90, st: 1, at: 'ville', j: 80, cad: { c: 'rouge', t: 0 } }; j.step(.05); j.ouvreCad(); return [S.own.includes('foulr'), S.love.cad]; }""")
    assert r == [True, None], 'le cadeau rouge est perdu'
    # Famille recomposée : on le sait avant, ses chatons arrivent après le mariage, aucun des nôtres ne disparaît, et ils repartent avec lui
    amour = """([n, mais]) => { const j = jeu, S = j.S, k = i => ({ n: ['Un', 'Deux', 'Timbre', 'Quatre'][i], coat: 'roux', at: i ? 'maison' : 'ecole', top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecom', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1, t0: S.clock, t: S.clock + 500 });
      j.close(); S.beaux = {}; S.papi = []; S.grands = []; S.adr = 0; S.guest = null; S.mais = mais; S.tai = mais; S.kids = [0, 1, 2, 3].slice(0, n).map(k); S.love = { i: %d, p: 100, st: 2, at: 'ville', j: 90 }; S.co = {}; }"""
    noces = "() => { jeu.close(); jeu.S.love.st = 2; jeu.marier(0); }"; texte = "document.querySelector('#boxB').textContent.replace(/\\u00a0/g, ' ')"; qui = "jeu.S.kids.map(k => k.n).join()"
    g.evaluate(amour % 0, [4, 5]); g.evaluate('jeu.parler(0)'); assert 'a déjà deux chatons : Mie et Levain' in g.evaluate(texte), "on ne sait pas qu'il a des chatons"
    g.evaluate(noces); g.wait_for_timeout(5500); assert g.evaluate(qui) == 'Un,Deux,Timbre,Quatre,Mie,Levain' and 'Mie et Levain viennent vivre' in g.evaluate(texte), 'famille mal réunie'
    g.evaluate('jeu.close(); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1000); assert g.evaluate(qui) == 'Un,Deux,Timbre,Quatre,Mie,Levain', 'la famille est perdue après avoir fermé le jeu'
    g.evaluate("jeu.S.kids[4].top = 'pylun'; jeu.S.papi.push(jeu.S.kids.pop()); jeu.close(); jeu.seSeparer()"); assert 'Mie et Levain repartent' in g.evaluate(texte) and 'Un, Deux, Timbre et Quatre restent' in g.evaluate(texte).replace('Timbre, Quatre', 'Timbre et Quatre'), 'la séparation ne prévient pas'
    clic('on se sépare'); assert g.evaluate(qui) == 'Un,Deux,Timbre,Quatre' and not g.evaluate('jeu.S.papi.length') and g.evaluate("jeu.petitsA(0).map(k => k.n + k.top).join()") == 'Miepylun,Levainpate', 'séparation : les chatons se mélangent'
    # Les invités du mariage : je choisis les miens, l'amoureux les siens, sans doublon, et on ne dépasse pas
    g.evaluate(amour % 1, [0, 5]); r = g.evaluate("""() => { const j = jeu, L = j.S.love; L.st = 2; j.listeInv(0); const x = () => [...document.querySelectorAll('#boxB .invit')[0].children]; for (const n of [0, 1, 2]) x()[n].click(); const a = [...L.inv.moi], l = j.invites(); x()[0].click(); const b = L.inv.moi.length; j.close(); return [a.length, L.inv.lui.length, new Set(l).size, l.length, b]; }""")
    assert r == [2, 2, 4, 4, 1], f'invités du mariage : {r}'
    g.evaluate("jeu.S.love.st = 3; jeu.S.love.ens = 1; jeu.S.kids = jeu.S.kids.slice(0, 1); jeu.mariage()"); g.evaluate("[...document.querySelectorAll('#boxB button')].find(b => /Refaire notre mariage/.test(b.textContent)).click()"); assert g.evaluate("document.querySelectorAll('#boxB .lieu').length") == 3, 'on ne peut pas refaire son mariage'
    g.evaluate('jeu.close()')
    # On sait toujours où est l'amoureux : en haut de l'écran et sur la carte. Ma famille est une appli à part
    r = g.evaluate("""() => { const j = jeu, L = j.S.love; L.st = 3; L.ens = 1; L.at = 'maison'; L.tr = null; L.bou = 5000; j.step(.02); const t = document.querySelector('#kidbar').textContent; j.open('phone'); j.app('local'); const u = document.querySelector('#pScreen').textContent; j.app('home'); const f = /Ma famille/.test(document.querySelector('#pScreen').textContent); L.bou = null; j.close(); return [t.includes('vitres'), /lave les vitres/.test(u), f]; }""")
    assert r == [True, True, True], f"où est l'amoureux : {r}"
    # Ce qui est écrit en haut de l'écran est vrai : centre aéré, Papi et Mamie, copain, et l'amoureux appelé pour se balader n'est qu'à un endroit
    r = g.evaluate("""() => { window.K = (n, at, tab) => ({ n, coat: 'roux', at, top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab, tabEc: 0, ote: 0, ecr: 0, lim: 60, bloc: 1 }); const j = jeu, S = j.S, bar = () => { j.step(.02); return [...document.querySelectorAll('#kidbar small')].map(e => e.textContent).join(); }; j.close(); j.APPELS.length = 0; S.sej = null; S.cong.j = []; S.jour = 5; S.vac0 = 4; S.tod = j.hA(19); S.love = { i: 0, p: 90, st: 3, ens: 1, at: 'maison', j: 80, dj: 99 }; j.goTo(700);
      const o = []; for (const n of [2, 3]) for (const chez of [j.CENTRE, 'Papi et Mamie', j.CLASSE.ecol[0][0]]) { S.kids = ['Un', 'Deux', 'Trois'].slice(0, n).map(n => ({ ...K(n, 'copain', 1), chez, t: S.clock + 99 })); o.push(bar().split(',')[0]); }
      S.kids = []; const a = bar(); j.voir('amo0'); const b = bar(), seul = !j.BUD && S.love.at === 'moi'; S.love.at = 'maison'; S.tod = j.hA(10); j.step(.02); j.voir('amo0'); const c = S.love.at, d = j.pasLibre(0); return [o, a, b, seul, c, /travaille/.test(d), j.CLASSE.ecol[0][0]]; }""")
    assert r[0] == ['centre aéré', 'Papi', 'chez ' + r[6], 'centre', 'Papi', 'copain'] and r[1:6] == ['maison', 'ici', True, 'maison', True], f"le haut de l'écran se trompe : {r}"
    # Une partie où un chaton était bloqué ailleurs : il revient tout seul
    r = g.evaluate("() => { const j = jeu, d = JSON.parse(JSON.stringify(j.S)); d.kids = [{ ...K('Un', 'copain', 1), chez: 'Papi et Mamie' }, { ...K('Deux', 'copain', 1), chez: j.CENTRE, t: d.clock + 1e6, vient: d.clock + 1e6 }]; d.love.at = 'ville'; j.load(d); j.goTo(700); for (let i = 0; i < 5; i++) j.step(.1); return [...j.S.kids.map(k => k.at), j.S.love.at]; }")
    assert r == ['maison', 'maison', 'maison'], f'un chaton reste bloqué ailleurs : {r}'
    # Même prénom : les deux chatons restent différents. Maison trop petite : ils attendent leur chambre
    g.evaluate(amour % 4, [3, 5]); g.evaluate(noces); g.wait_for_timeout(5500); assert g.evaluate(qui) == "Un,Deux,Timbre,P'tit Timbre", 'deux chatons ont le même prénom'
    g.evaluate(amour % 8, [0, 1]); g.evaluate(noces); g.wait_for_timeout(5500); assert g.evaluate(qui) == '' and g.evaluate("jeu.petitsA(8).length") == 1, 'un chaton arrive sans chambre'
    g.evaluate("jeu.S.mais = jeu.S.tai = 5; jeu.close(); jeu.parler(8)"); clic('Accueillir Mousse'); assert g.evaluate(qui) == 'Mousse', 'le chaton attend toujours'
    # Chaque habit de chaton se voit : aucun dessin vide, aucun prénom de dessin en double
    vides = g.evaluate("""() => { const f = q => { const v = jeu.kidPic({ coat: 'roux', ...q }, 200, 200); return [...v.getContext('2d').getImageData(0, 0, v.width, v.height).data]; }, nu = f({}); return jeu.BABY.filter(b => { const d = f({ [b.k]: b.id }); return d.filter((x, i) => x !== nu[i]).length < 300; }).map(b => b.id); }""")
    assert vides == [] and g.evaluate("new Set(jeu.BABY.map(b => b.id)).size === jeu.BABY.length"), f'habits sans dessin : {vides}'
    # Au doigt : deux pouces qui se chevauchent écrivent toutes les lettres, le champ reste visible, et chaque appli a son autocollant
    d = nav.new_context(viewport={'width': 393, 'height': 760}, is_mobile=True, has_touch=True).new_page(); d.on('pageerror', lambda e: erreurs.append(str(e)))
    d.goto(PAGE); d.wait_for_timeout(1500); d.tap('#go'); d.wait_for_timeout(1500); d.evaluate("jeu.close(); jeu.S.mais = 5; jeu.S.tai = 5; jeu.adopt('roux')"); d.tap('#boxB input'); d.evaluate("document.querySelector('#boxB input').select()"); d.wait_for_timeout(400)
    doigt = d.context.new_cdp_session(d); touche = lambda t: d.evaluate("t => { const r = document.querySelector(`.clav [data-t='${t}']`).getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }", t)
    def poser(quoi, *l): doigt.send('Input.dispatchTouchEvent', {'type': quoi, 'touchPoints': [{**touche(t), 'id': i} for i, t in l]})
    for a, b in ('lu', 'na'): poser('touchStart', (1, a)); poser('touchStart', (1, a), (2, b)); poser('touchEnd')
    assert d.evaluate("document.querySelector('#boxB input').value").lower() == 'luna', 'le clavier perd des lettres'
    assert d.evaluate("() => { const i = document.querySelector('#boxB input'), r = i.getBoundingClientRect(); return document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === i; }"), 'le clavier cache ce qu\'on écrit'
    d.tap(".clav [data-t='ok']"); d.wait_for_timeout(300); assert d.is_visible('#box') and not d.query_selector('.clav'), 'fermer le clavier touche un bouton caché dessous'
    assert d.evaluate("Object.keys(jeu.DESSIN).length >= 26"), 'des icônes ont disparu'
    # Les animaux perdus : très rares, un à la fois, tous finissent par venir. On les trouve et on les adopte même avec six animaux et sans poissons
    g.evaluate("() => { const j = jeu; j.close(); j.S.perd = { t: 0, k: '', vus: [] }; j.S.cash = 0; j.S.pets = Array.from({ length: 6 }, () => ({ k: 'pou', n: 'Piou', f: 80, j: 90, at: 'maison' })); j.goTo(2400); }")
    g.wait_for_timeout(600); assert g.evaluate("!jeu.S.perd.k && jeu.S.perd.t > jeu.S.clock + 500"), 'un animal perdu vient trop vite'
    vus = []
    for tour in range(6):
        g.evaluate("jeu.close(); jeu.goTo(2400); jeu.S.perd.t = 1"); g.wait_for_timeout(400); vus.append(g.evaluate("jeu.S.perd.k")); g.evaluate('jeu.chercherCan()')
        assert g.evaluate("jeu.S.way.x === jeu.CAN.x"), 'la flèche ne mène pas à l\'animal perdu'
        g.evaluate('jeu.goTo(jeu.CAN.x)'); g.wait_for_timeout(500); assert 'Aider un' in g.evaluate("document.querySelector('#bDo').textContent"), 'on ne peut pas aider l\'animal perdu'
        g.evaluate('jeu.act()'); clic("L'adopter" if vus[-1] == 'can' else 'rentrer à la maison'); assert g.evaluate("!jeu.CAN && !jeu.S.perd.k && jeu.S.perd.t > jeu.S.clock + 1500"), 'le suivant vient trop vite'
    assert sorted(vus) == sorted(g.evaluate("jeu.PERDUS.map(q => q.id)")), f'un animal perdu ne vient jamais : {vus}'
    g.evaluate("jeu.close(); jeu.S.perd.k = 'ecu'")
    for x in (-4000, 700, 6700, 20000, 42000, 62000): assert g.evaluate("x => { jeu.goTo(x); jeu.placeCan(); const c = jeu.CAN.x; return c > 300 && c < 62200 && Math.abs(c - Math.min(61800, Math.max(600, x))) < 5000 && !jeu.SPOTS.some(s => Math.abs(s.x - c) < 80); }", x), f'animal perdu introuvable depuis {x}'
    g.evaluate('jeu.goTo(2400); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(1000)
    assert g.evaluate("[jeu.S.pets.filter(q => q.k === 'can').length, jeu.S.pets.length, jeu.CAN && jeu.CAN.q.id]") == [1, 7, 'ecu'], 'un animal trouvé ou perdu a disparu'
    # Les vacances s'annoncent avant de commencer ; trois congés par période, payés, sans boulot, et l'amoureux pose les mêmes jours
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); window.avance = (n, stop) => { for (let i = 0; i < n * 10; i++) { j.step(.1); if (stop()) return 1; } return 0; };
      S.kids = ['Un', 'Deux'].map(n => ({ n, coat: 'roux', at: 'maison', top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1 })); S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 99 }; S.vac0 = 0; S.jour = 8; S.evc = 8; S.evv = 8; S.tod = .2; S.jobs = {}; S.loi = S.vote = null;
      S.cong = { j: [], a: -1, f: { j: -1, l: [] } }; j.APPELS.length = 0; j.goTo(3980); j.step(.1); }""")
    assert g.evaluate("/dans deux jours/.test(jeu.S.mots[0].t)"), "les vacances ne s'annoncent pas à l'avance"
    # Les mots du prof ne se répètent pas, il y a plusieurs notes par jour, et l'amoureux en parle, content ou non
    r = g.evaluate("""() => { const j = jeu, S = j.S, G = JSON.stringify([S.mots, S.kids, S.love, S.contacts, S.cade, S.obj, S.bown, S.cash]); S.mots = []; j.mot('ecol', 'Demain : fête. Venez !'); j.mot('ecol', "Aujourd'hui : fête. Venez !"); j.mot('ecol', 'Les vacances commencent dans deux jours.'); j.mot('ecol', 'Demain, ce sont les vacances !'); j.mot('ecol', 'Un : Il débute, mais il est curieux de tout.');
      for (let i = 0; i < 9; i++) j.mot('ecol', j.HISTM[i % 2]); const m = S.mots.map(q => q.t); S.kids.forEach(k => { k.nts = []; j.noteDe(k); }); const n = S.kids.every(k => k.nts.length > 1 && new Set(k.nts.map(q => q.m)).size === k.nts.length), dit = [19, 15, 11, 5].map(v => { S.kids.forEach(k => k.nts = [{ j: S.jour, m: 'Lecture', v, c: '' }]); const a = j.WAITING.length; S.cade = null; return j.ecoleAmo() && !!S.cade === v > 13 && j.WAITING.length === a + 1 && j.WAITING.pop().t.includes(v + ' sur 20 en lecture'); });
      S.missions = []; const k = S.kids[0], av = [S.obj.length, S.cash]; S.cade = { n: k.n, m: 'Lecture', v: 18 }; k.j = 10; j.cadeauE(k); document.querySelector('#boxB .item').click(); S.jour += 3; k.nts = [{ j: S.jour, m: 'Lecture', v: 18, c: '' }]; j.proposeCad(k); const pro = !!S.cade && S.cade.n === k.n; S.cade = null; S.jour -= 3; const cad = pro && k.j === 100 && S.obj.length === av[0] + 1 && S.cash === av[1]; j.close();
      [S.mots, S.kids, S.love, S.contacts, S.cade, S.obj, S.bown, S.cash] = JSON.parse(G); return [m.length === new Set(m).size && m.length === 4, n, dit.every(Boolean), cad]; }""")
    assert r == [True, True, True, True], f"mots du prof, notes ou messages de l'amoureux : {r}"
    g.evaluate("jeu.S.jour = jeu.S.evc = 9; jeu.S.tod = .41"); assert g.evaluate("avance(5, () => jeu.SONNE && /Demain, ce sont les vacances/.test(jeu.SONNE.txt))"), "personne n'appelle la veille des vacances"
    r = g.evaluate("() => { const j = jeu, S = j.S, n = j.poserVac(), t = [n, j.resteC(), j.poserC(13), S.cong.j.join()]; j.newDay(); return [...t, j.enConge()]; }")
    assert r == [3, 0, 0, '10,11,12', True], f'les congés sont mal comptés : {r}'
    g.evaluate("jeu.S.kids.forEach(k => k.at = 'maison'); jeu.S.love.at = 'maison'; jeu.S.love.bou = jeu.S.love.tr = null; jeu.S.tod = .05; jeu.close()"); assert not g.evaluate("avance(5, () => jeu.S.love.bou != null || jeu.S.love.tr)"), "l'amoureux travaille pendant son congé"
    g.evaluate("jeu.jobSheet(jeu.JOBS[0])"); assert g.evaluate("/en congé/.test(document.querySelector('#boxB').textContent) && !/Travailler \\(/.test(document.querySelector('#boxB').textContent)"), 'on travaille pendant un congé'
    for a in g.evaluate("Object.keys(jeu.CONGA)"):
        g.evaluate("a => { jeu.close(); jeu.jouerC(a); }", a); g.wait_for_timeout(200); assert g.evaluate("!!document.querySelector('#box canvas') && jeu.famC().k.length === 2 && jeu.famC().a"), f'activité sans la famille : {a}'
    r = g.evaluate("() => { const j = jeu, S = j.S; j.close(); const c = S.cash, al = Math.random; S.love = S.loi = S.vote = null; Math.random = () => .99; j.newDay(); Math.random = al; const p = S.cash - c; S.jour = 14; return [p, j.resteC()]; }")
    assert r == [10, 3], f'congé mal payé, ou pas rendu à la rentrée : {r}'
    # La photo de classe : une fois tous les 56 jours, jamais juste après une autre, et l'appli annonce la bonne date
    photos = "() => Array.from({ length: 168 }, (_, d) => d).filter(d => (jeu.evDu(jeu.S.jour + d) || [])[0] === 'photo')"
    g.evaluate("() => { const S = jeu.S; S.phc = []; S.jour = 100; S.vac0 = 94; }"); r = g.evaluate(photos)
    assert r == [9, 65, 121], f'la photo de classe revient trop souvent : {r}'
    g.evaluate("() => { jeu.S.phc = [{ i: '', j: 101, t: 'École' }]; }"); assert g.evaluate(photos) == [65, 121], 'une photo de classe revient juste après une autre'
    assert g.evaluate("(jeu.S.phc = [], [0, 1, 2, 3].map(c => jeu.evDu(94 + 14 * c + 3)[0]).join())") == 'kerm,kerm,kerm,kerm', 'les autres fêtes de l\'école ont disparu'
    g.evaluate("() => { if (!jeu.S.kids.length) throw Error('il faut un chaton pour cet essai'); jeu.close(); jeu.open('phone'); jeu.app('clas'); }")
    assert 'dans 9 jours' in g.inner_text('#pScreen'), "l'appli annonce une mauvaise date de photo"
    # Le lait : un tout-petit boit au biberon ; on verse, on mélange au doigt ou en secouant, et rien n'est perdu
    g.evaluate('''() => { const j = jeu, S = j.S; j.close(); S.lait = { pou: 2, pr: 0, liv: 0, vu: 0 }; S.kids.length = 1; const k = S.kids[0]; k.at = 'maison'; k.veut = ''; k.f = 20; k.bib = 1; k.bbr = 0; j.preparerB(k); }''')
    for _ in range(3): g.wait_for_timeout(350); g.evaluate("document.querySelector('#boxB').jeu.tap(240, 170)")
    g.wait_for_timeout(1100); cadre = g.evaluate("() => { const r = document.querySelector('canvas.jeu').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")
    g.mouse.move(*cadre); g.mouse.down(); g.wait_for_function("document.querySelector('#boxB').jeu.e > .76"); g.mouse.up(); g.wait_for_timeout(1100)
    g.evaluate('''async () => { const q = document.querySelector('#boxB').jeu; for (let i = 0; i < 25; i++) { dispatchEvent(Object.assign(new Event('devicemotion'), { accelerationIncludingGravity: { x: i % 6 < 3 ? 14 : -14, y: 9.8, z: 0 } })); await new Promise(r => setTimeout(r, 16)); } }''')
    assert g.evaluate("document.querySelector('#boxB').jeu.m") > .02, 'secouer le téléphone ne mélange pas'
    g.mouse.down()
    for i in range(70): g.mouse.move(cadre[0], cadre[1] + (80 if i % 2 else -80))
    g.mouse.up(); g.wait_for_timeout(1300); assert g.evaluate('[jeu.S.lait.pou, jeu.S.lait.pr]') == [1, 1], 'le biberon préparé est perdu'
    g.evaluate("jeu.S.kids[0].f = 20, [...document.querySelectorAll('#boxB button')].find(b => /Donner le biberon/.test(b.textContent)).click()"); assert g.evaluate('jeu.S.lait.pr === 0 && jeu.S.kids[0].f > 79'), 'le chaton ne boit pas'
    # La livraison du matin : payée seulement si on l'a demandée, jamais sans message, jamais à moitié
    r = g.evaluate('''() => { const j = jeu, S = j.S, dit = () => j.WAITING.filter(w => w.n === 'Laitier Doudou').length, jour = c => { S.cash = c; const n = dit(); j.laitJour(); return [S.cash, S.lait.pr, dit() - n]; };
      j.close(); const a = jour(50); S.lait.liv = 1; const b = jour(50); S.lait.pr = 0; const d = jour(1); S.lait.pr = 2; const e = jour(50); S.kids[0].bib = 0; return [a, b, d, e, jour(50), S.lait.liv]; }''')
    assert r == [[50, 0, 0], [46, 2, 1], [1, 0, 1], [50, 2, 1], [50, 2, 1], 0], f'livraison du lait : {r}'
    # La poussette : on l'achète, l'œuf monte dedans et se réchauffe plus vite en marchant ; une fois éclos, le bébé prend sa place
    r = g.evaluate('''() => { const j = jeu, S = j.S; j.close(); S.kids = []; S.couv = []; S.love = null; S.pous = null; S.mais = 5; S.own = S.own.filter(q => q !== 'd_couv'); S.oeuf = { c: 'gris', h: 10 }; S.cash = 29; j.goTo(2400); j.pousSheet(); window.clicP = t => { const b = [...document.querySelectorAll('#boxB button')].find(b => b.textContent.includes(t)); if (!b) throw Error('bouton absent : ' + t); b.click(); };
      clicP('Acheter la poussette'); const sans = [S.cash, S.pous]; S.cash = 50; clicP('Acheter la poussette'); if (S.pous.on || j.oeufP()) throw Error('la poussette achetée doit arriver à la maison'); clicP('La prendre avec moi'); const h = f => { const a = S.oeuf.h; f(); return S.oeuf.h - a; }, pas = () => { for (let i = 0; i < 20; i++) j.step(.05); };
      const paye = S.cash >= 20 && S.cash < 24, repos = h(pas); dispatchEvent(new KeyboardEvent('keydown', { code: 'ArrowRight', key: 'ArrowRight' })); const marche = h(pas); dispatchEvent(new KeyboardEvent('keyup', { code: 'ArrowRight', key: 'ArrowRight' })); return [sans, paye, marche > repos * 2, j.oeufP() === S.oeuf]; }''')
    assert r == [[29, None], True, True, True], f'poussette et œuf : {r}'
    r = g.evaluate('''() => { const j = jeu, S = j.S; j.close(); S.oeuf.h = 100; j.adopt(S.oeuf.c); clicP("C'est son prénom"); for (let i = 0; i < 5; i++) j.step(.05); const k = S.kids[0], dedans = j.petitsP()[0] === k && !j.oeufP() && !S.oeuf; k.s = 40; for (let i = 0; i < 20; i++) j.step(.05); const dort = k.s > 40;
      j.pousSheet(); clicP(k.n); const pied = !j.petitsP().length && k.at === 'moi'; clicP(k.n); clicP('La ranger'); const range = !j.passP().length && k.at === 'moi'; clicP('La prendre avec moi'); j.pousSheet(); clicP('Jouer à coucou'); j.close(); j.save(); return [dedans, dort, pied, range, JSON.parse(localStorage.getItem(j.KEY)).pous.on]; }''')
    assert r == [True, True, True, True, 1], f'poussette et bébé : {r}'
    # Elle a sa place chez soi, dans toutes les tailles de maison : on la voit, on la prend, on la repose
    r = g.evaluate('''() => { const j = jeu, S = j.S, am = S.mais, own = S.own, l = []; for (const t of [0, 1, 2, 5]) { S.mais = t; S.own = t > 4 ? [...own, 'h1', 'h2', 'h3'] : own; S.pous.on = 0; j.voirPousH(); j.step(.02); const v = document.createElement('canvas'); v.width = v.height = 200;
      const pix = c => { S.pous.c = c; j.render(v.getContext('2d'), 200, 200, j.rm('home').x + j.pousH(), -60, 1, 1, { still: 1 }); return v.toDataURL(); }, vue = pix(0) !== pix(1), dit = () => { j.goTo(j.rm('home').x + j.pousH()); j.step(.02); return j.near && j.near.t; }, a = dit(); j.act(); const b = S.pous.on, d = dit(); const cachee = pix(0) === pix(1); j.act(); l.push([vue, a, b, d, cachee, S.pous.on]); }
      S.mais = am; S.own = own; j.close(); j.goTo(2400); return l; }''')
    assert r == [[True, 'Prendre la poussette', 1, 'Ranger la poussette ici', True, 0]] * 4, f'poussette à la maison : {r}'
    # Dans les bras : on voit le chaton, il y reste jusqu'à ce qu'on le pose. Le porte-œuf et le porte-chaton coûtent moins cher que la poussette et ont leur place chez soi
    r = g.evaluate('''() => { const j = jeu, S = j.S, G = JSON.stringify([S.kids, S.oeuf, S.pous, S.cash, S.mais, S.love]), pas = n => { for (let i = 0; i < n; i++) j.step(.05); }; j.close(); S.love = null; S.pous = null; S.oeuf = { c: 'gris', h: 10 }; j.goTo(2400); S.kids = ['Un', 'Deux'].map(n => ({ n, coat: 'noir', at: 'moi', top: '', head: '', lv: 0, f: 90, s: 80, j: 80, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1 }));
      const v = document.createElement('canvas'); v.width = v.height = 200; const vue = () => { const t = j.P.x; j.render(v.getContext('2d'), 200, 200, t, -50, 1.5, 1, { me: 1 }); return v.toDataURL(); }; pas(4); const k = S.kids[0]; j.dansBras(k); S.clock += 5000; pas(4); const av = vue(); k.coat = 'mimi'; const vu = vue() !== av; k.coat = 'noir'; const reste = j.brasK() === k;
      j.dansBras(S.kids[1]); const un = S.kids.filter(q => q.porte).length === 1; j.poser(S.kids[1]); const pose = !j.brasK() && S.kids[1].at === 'moi';
      S.cash = 7; j.portSheet(); clicP('8'); const sans = S.porto === null && S.cash === 7; S.cash = 22; clicP('8'); clicP('14'); const paye = S.cash === 0 && !S.porto.on && !S.portk.on; clicP('Mettre le porte-œuf'); const oeuf = j.sacO() === S.oeuf && !j.oeufP(); clicP('Mettre le porte-chaton'); const chat = j.sacK() === k && j.portes().length === 2, plein = !j.dansBras(S.kids[1]);
      S.oeuf.h = 100; j.close(); j.adopt('gris'); clicP("C'est son prénom"); pas(4); const ne = !S.oeuf && !S.porto.on && S.kids.length === 3; for (const t of [0, 1]) { S.mais = t; j.enter(j.rm('home')); j.close(); j.goTo(j.rm('home').x + j.portX()); pas(1); if (!j.near || j.near.t !== 'Porte-œuf et porte-chaton') throw Error('porte-œuf introuvable à la maison ' + t); }
      j.close(); j.goTo(2400); S.porto = S.portk = null; [S.kids, S.oeuf, S.pous, S.cash, S.mais, S.love] = JSON.parse(G); return [vu, reste, un, pose, sans, paye, oeuf, chat, plein, ne]; }''')
    assert r == [True] * 10, f'dans les bras, porte-œuf et porte-chaton : {r}'
    # Toutes les maisons ont un numéro ; un copain invite, et l'adresse de l'invitation mène à sa porte
    r = g.evaluate("""() => { const j = jeu, S = j.S, m = j.MAISONN.map(m => j.numero(j.porteM(m))), rue = j.MAISONN.map(m => j.adresse(j.porteM(m))); j.close(); S.sej = null; S.anv = null; S.anvJ = -9; S.jour = 20; S.tod = .2; S.cop = [];
      S.kids = ['Un', 'Deux'].map(n => ({ n, coat: 'roux', at: 'maison', top: '', head: '', lv: 1, f: 70, s: 80, j: 50, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1 }));
      return [m.every(n => n > 0), new Set(rue).size === rue.length, j.COPM.length, j.numero(j.maisX(S)) > 0 || S.adr > 0, new Set(j.COPM.map(q => q.x)).size, j.COPM.every(q => j.copX({ ec: q.e, chez: j.CLASSE[q.e][q.i][0] }) === q.x + 100)]; }""")
    assert r == [True, True, 15, True, 15, True], f'numéros des maisons : {r}'
    assert g.evaluate("() => { for (let i = 0; i < 900 && !jeu.S.anv; i++) { jeu.close(); jeu.anvStep(.1); } return !!jeu.S.anv; }"), "personne n'invite les chatons"
    g.evaluate("jeu.close(); jeu.open('phone'); jeu.app('inv')"); assert g.evaluate("document.querySelector('#pScreen').textContent.includes(jeu.adresse(jeu.anvX()))"), "l'adresse n'est pas sur l'invitation"
    g.evaluate("jeu.close(); jeu.cartonAnv()"); assert g.evaluate("document.querySelector('#boxB').textContent.includes(jeu.adresse(jeu.anvX()))"), "l'adresse n'est pas sur le carton"
    g.evaluate("jeu.close(); jeu.goTo(jeu.anvX())"); g.wait_for_timeout(600); g.keyboard.press('e'); g.wait_for_timeout(300); assert g.evaluate("/On ne commence pas sans/.test(document.querySelector('#boxB').textContent)"), 'on entre à la fête sans les invités, ou la porte ne marche pas'
    g.evaluate("jeu.close(); jeu.S.kids.forEach(k => k.at = 'moi'); jeu.porteAnv()")
    for t in g.evaluate("Object.values(jeu.JEUXA)"): assert t in g.inner_text('#boxB'), f'il manque à la fête : {t}'
    r = g.evaluate("() => { const j = jeu, S = j.S; j.finAnv(0); const a = S.kids.every(k => k.j === 100 && /anniversaire/.test(k.log[0].t)), f = S.anv.fini; S.clock = S.anv.t + 1; j.anvStep(.1); j.anvStep(99); return [a, f, S.anv]; }")
    assert r == [True, 1, None], f"l'anniversaire finit mal, ou recommence aussitôt : {r}"
    # Au téléphone, on répond à ce qui est dit, et chaque question a ses réponses
    for dit, attendu in [("J'ai faim", 'ventre'), ('Je suis triste', 'câlin'), ('Raconte une histoire', ''), ("J'ai raté mon gâteau", 'cuillère'), ('Tu habites où ?', 'Villa'), ("J'ai trouvé une pièce dorée", 'pièce'), ('Tu es moche', 'paix')]:
        for i in range(12):
            r = g.evaluate("t => { const v = jeu.cvDe(3); v.s = ''; v.vus = []; return [jeu.causer(3, t)[0], jeu.suites(3), jeu.mechant(t)]; }", dit)
            assert attendu in r[0] and len(r[1]) > 2 and r[2] == (dit == 'Tu es moche'), f'réponse au hasard à « {dit} » : {r}'
    r = g.evaluate("""() => { const j = jeu, l = [], ids = [3, j.S.contacts[0] && j.S.contacts[0].id].filter(x => x !== undefined); for (const id of ids) for (const k in j.SUJ) j.SUJ[k].n.forEach((_, e) => { const v = j.cvDe(id), n = () => { v.s = k; v.e = e; v.vus = [k]; v.ch = 0; return j.noeud(id); }, q = n(), rs = typeof q.r === 'function' ? q.r() : q.r;
      for (const a of rs) { n(); const r = j.causer(id, a[0])[0], z = typeof a[2] === 'function' ? '' : a[2]; if (!r || /undefined|=>|[[]object/.test(r) || !r.startsWith(z.slice(0, 9))) l.push([k, a[0], r]); } }); return l; }""")
    assert not r, f'réponses qui ne suivent pas : {r}'
    # Le bus scolaire : un grand message, il prend ceux qui sont à l'arrêt, il part sans les autres, et il les ramène le soir
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); window.KB = (n, o) => ({ n, coat: 'roux', at: 'maison', top: 'body', head: '', lv: 1, f: 50, s: 80, j: 50, veut: '', ec: 'ecol', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, tabEc: 0, ote: 0, ecr: 0, lim: 60, bloc: 1, ...o });
      window.jusqua = h => { let n = 0; while (jeu.S.tod * 24 < h && n++ < 20000) { if (jeu.mode !== 'play') jeu.close(); jeu.COINS.forEach(k => k.t = 1e9); jeu.RAIN.length = 0; jeu.step(.1); } }; // sans les poissons trouvés dans la rue, qui fausseraient les prix
      S.jour = 5; S.vac0 = 4; S.adr = 0; S.love = null; S.loi = S.vote = null; S.grands = []; S.papi = []; S.beaux = {}; S.cash = 50; S.bown = ['uecol']; S.bus = { m: 4, r: 9, rj: -1, s: -1, a: [] }; S.tod = .3 / 24; j.goTo(2400);
      S.kids = [KB('Un', { bus: 1, cant: 'c', ten: 'uecol' }), KB('Deux', { bus: 1, cant: 'p' }), KB('Trois', { bus: 1, cant: 'p' })]; }""")
    g.evaluate('jusqua(.4)'); assert g.is_visible('#busB') and 'à l\'arrêt' in g.inner_text('#busB'), 'le message du bus ne se voit pas'
    g.evaluate("jeu.S.cash = 50; jeu.panier(jeu.S.kids[2])"); [g.click(f'#boxB .item:has-text("{t}")') for t in ('Onigiri', 'Myrtilles', 'Brioche')]; clic('Fermer la boîte')
    assert g.evaluate("[jeu.S.cash, jeu.S.kids[2].pan.j]") == [49, 5], 'le panier repas ne se prépare pas'
    g.evaluate('() => { jeu.close(); jeu.envoieBus([jeu.S.kids[0], jeu.S.kids[2]]); jusqua(1.3); }')
    assert g.evaluate("[jeu.S.cash, jeu.S.kids.map(k => k.at).join(), jeu.S.kids[0].top]") == [42, 'ecole,maison,ecole', 'uecol'], 'le bus se trompe de chatons, de prix ou de tenue'
    assert 'Deux' in g.inner_text('#busB'), "on ne sait pas qui a raté le bus"
    t = g.viewport_size; g.set_viewport_size({'width': 412, 'height': 860}); g.evaluate("jusqua(1.4)"); g.wait_for_timeout(700)
    r = g.evaluate("(() => { const b = document.querySelector('#busB').getBoundingClientRect(), n = document.querySelector('#notifs').getBoundingClientRect(); return b.height > 20 && n.top >= b.bottom || JSON.stringify([b, n, document.querySelector('#notifs').style.top, document.querySelector('#hud').className, jeu.mode, document.querySelector('#busB').innerText]); })()"); assert r is True, f"les petites annonces cachent le message du bus sur téléphone : {r}"
    g.set_viewport_size(t)
    # Le bus part avant l'ouverture de l'école, et ses chatons y sont dès qu'elle ouvre ; avant, la porte est fermée, mais on peut se mettre en route
    assert g.evaluate("!jeu.ecoleOuv() && /bus/i.test(jeu.ouEst(jeu.S.kids[0]))"), "le bus part après l'ouverture de l'école"
    g.evaluate("jusqua(1.55)"); assert g.evaluate("jeu.ecoleOuv() && !/bus/i.test(jeu.ouEst(jeu.S.kids[0])) && jeu.S.kids[0].log.some(l => /juste à l'ouverture/.test(l.t))"), "le bus n'arrive pas à l'ouverture de l'école"
    # Le matin, on a le temps : au moins deux minutes et demie avant le départ ; on laisse son chaton à l'arrêt, on s'en va, et le bus le prend
    r = g.evaluate("() => { const j = jeu, S = j.S, k = S.kids[1], t = S.tod, m = S.bus.m; j.close(); S.tod = 0; S.bus.m = -1; k.at = 'moi'; k.busR = -1; let n = 0; while (S.bus.m !== S.jour && n++ < 9000) { if (j.mode !== 'play') j.close(); j.step(.1); } const seul = k.at; S.tod = 0; S.bus.m = -1; k.at = 'moi'; k.acc = S.jour; S.cash = 50; j.goTo(j.busX()); j.step(.02); const q = document.querySelector('#bDo').textContent; const etat = JSON.stringify([j.mode, j.P.x, j.P.y, !!j.P.act, !!j.SONNE, j.near && j.near.id, !!j.S.sej, S.kids.map(k => [k.n, k.at, k.bus]), S.bus.m, S.jour, document.querySelector('#boxT').textContent]); j.act(); const la = [k.arr === S.jour, j.matinBus()]; j.close(); j.goTo(9000); let i = 0; while (S.bus.m !== S.jour && i++ < 900) { if (j.mode !== 'play') j.close(); j.step(.1); } const l = [n > 1500, seul, /Laisser Deux à l'arrêt/.test(q) || [q, etat], ...la, k.at, i < 600]; j.goTo(2400); k.at = 'maison'; k.ret = null; k.jEc = -1; k.arr = null; S.tod = t; S.bus.m = m; return l; }")
    assert r == [True, 'moi', True, True, False, 'ecole', True], f"pas le temps de déposer son chaton à l'arrêt : {r}"
    r = g.evaluate("() => { const j = jeu, S = j.S, k = S.kids[1], t = S.tod, m = S.bus.m; S.tod = .5 / 24; S.bus.m = -1; const a = j.aPrendre().includes(k); j.emmener(k); const l = [a, k.at, j.aPrendre().includes(k)]; j.close(); jeu.school('ecol'); l.push(/ouvre à 9 h 30/.test(document.querySelector('#boxB').textContent)); [...document.querySelectorAll('#boxB button')].find(b => /Attendre/.test(b.textContent)).click(); l.push(j.heure(), /Déposer Deux/.test(document.querySelector('#boxB').textContent)); j.close(); k.at = 'maison'; k.acc = -1; S.bus.m = m; S.tod = t; return l; }")
    assert r == [True, 'moi', False, True, '09:30', True], f"emmener son chaton avant l'ouverture : {r}"
    g.evaluate('jusqua(4.2)'); r = g.evaluate("jeu.S.kids.map(k => k.log.map(l => l.t).join(' '))"); assert 'à la cantine' in r[0] and 'son panier' in r[2] and g.evaluate('!jeu.S.kids[2].pan && jeu.S.kids[0].f > 95'), f'cantine ou panier : {r}'
    g.evaluate('jeu.close(); jeu.save()'); g.reload(); g.wait_for_timeout(1500); g.click('#go'); g.wait_for_timeout(800)
    g.evaluate('() => { window.jusqua = h => { let n = 0; while (jeu.S.tod * 24 < h && n++ < 20000) { if (jeu.mode !== "play") jeu.close(); jeu.step(.1); } }; jusqua(9.3); }')
    assert g.evaluate("[jeu.S.kids[0].at, jeu.S.kids[0].top, jeu.S.kids[2].at]") == ['maison', 'body', 'maison'], 'le bus ne ramène pas les chatons, ou garde leur tenue'
    # L'uniforme donne un bon point par jour d'école, jamais deux ; sans uniforme, rien ; et la carte pleine donne le cadeau annoncé
    r = g.evaluate("() => { const j = jeu, S = j.S, [a, b] = S.kids, o = JSON.stringify([a, b]), p = [a.bonp, b.bonp || 0]; j.close(); a.ten = 'uecol'; b.ten = b.top = ''; const c = S.cash; for (let d = 0; d < 5; d++) { S.jour++; j.bonPoint(a); j.bonPoint(a); j.bonPoint(b); } const un = [a.bonp - p[0], a.bonc, S.cash - c]; S.jour -= 5; for (let d = 0; d < 5; d++) { S.jour += 1; a.bonj = -1; j.bonPoint(a); } S.jour -= 5; const l = [p[0], un, a.bonc, S.sac.th2 > 0, b.bonp || 0]; Object.assign(a, JSON.parse(o)[0]); Object.assign(b, JSON.parse(o)[1]); return l; }")
    assert r == [1, [0, 1, 6], 2, True, 0], f'bons points des uniformes : {r}'
    # Sans assez de poissons, on ne monte pas ; pendant les vacances, pas de bus ; et la carte ne montre pas un bus qui ne passe pas
    r = g.evaluate("() => { const j = jeu, S = j.S; j.close(); S.jour++; S.tod = 1.6 / 24; S.cash = 1; const n = j.embarque([S.kids[0]])[1].length, a = [n, S.cash, S.kids[0].at]; S.vac0 = S.jour - 11; return [...a, j.aPrendre().length, j.busOu().length]; }"); assert r == [1, 1, 'maison', 0, 0], f'bus sans poissons ou en vacances : {r}'
    for a in ('bus', 'cant', 'tenu'): g.evaluate("a => { jeu.close(); jeu.open('phone'); jeu.app(a); }", a); assert g.evaluate("document.querySelector('#pScreen').children.length") > 3, f'page vide : {a}'
    g.evaluate('jeu.close(); jeu.S.kids = []; jeu.goTo(2400)')
    # La crèche : les bébés y vont, l'école les attend, et quand l'âge est passé, c'est le joueur qui choisit son école
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); j.WAITING.length = 0; window.BB = (n, o) => ({ n, coat: 'roux', top: 'body', head: '', at: 'moi', lv: 0, f: 40, s: 40, j: 40, veut: '', ec: 'crec', sav: 0, club: '', cl: {}, log: [], pics: [], tab: 0, ecr: 0, lim: 60, bloc: 1, bus: 0, cant: '', ne: S.jour, ...o });
      S.love = null; S.loi = null; S.cash = 50; S.tod = .06; S.vac0 = S.jour - 4; S.kids = [BB('Bébé'), BB('Grand', { ec: 'ecol', lv: 2, ne: -99 })]; }""")
    r = g.evaluate("() => { const j = jeu, S = j.S, k = S.kids[0]; j.inscrire(k, 'ecol'); const e = k.ec; j.deposer(k, 1); return [e, S.cash, k.at, j.ouEst(k).startsWith('À la crèche'), j.courtOu(k), S.kids[1].ec]; }")
    assert r == ['crec', 45, 'ecole', True, 'crèche', 'ecol'], f'le bébé ne va pas à la crèche : {r}'
    r = g.evaluate("() => { const j = jeu, S = j.S, k = S.kids[0]; S.clock = k.t + 1; j.goTo(j.rm('crec').x + 380); j.reprendre([k]); return [k.at, k.f > 60, k.s > 60, k.lv, !!k.carn]; }")
    assert r == ['moi', True, True, 0, True], f'le bébé rentre mal de la crèche : {r}'
    r = g.evaluate("() => { const j = jeu, S = j.S, k = S.kids[0]; j.close(); for (let i = 0; i < 3; i++) j.newDay(); S.tod = .06; const w = j.WAITING.some(q => /Bébé a passé l'âge/.test(q.t)), c = S.cash, d = j.deposer(k, 1); return [w, d, S.cash === c, k.at !== 'ecole', k.ec]; }")
    assert r == [True, False, True, True, 'crec'], f"l'âge passé, la crèche ne prévient pas, ou décide toute seule : {r}"
    g.evaluate("jeu.close(); jeu.emmener(jeu.S.kids[0])"); g.click('#boxB button:has-text("Inscrire ici") >> nth=0')
    r = g.evaluate("[jeu.S.kids[0].ec, jeu.aCrec(jeu.S.kids[0])]"); assert r == ['ecol', False] and 'est grand' in g.inner_text('#box'), f"le changement d'école ne marche pas : {r}"
    # Les anciennes parties : seuls les bébés qui n'ont jamais été à l'école passent à la crèche
    r = g.evaluate("""() => { const j = jeu; j.close(); const o = JSON.parse(JSON.stringify(j.S)), b = (n, q) => BB(n, { ec: 'ecol', at: 'maison', ne: 8, ...q }); j.load({ ...o, v: 7, jour: 9, kids: [b('A'), b('B', { ne: 1 }), b('C', { at: 'ecole', t: 1e9 }), b('D', { lv: 1 }), b('E', { bus: 1 }), b('F', { ec: 'mont' })] }); const r = j.S.kids.map(k => k.n + k.ec); j.load(o); return r; }""")
    assert r == ['Acrec', 'Becol', 'Cecol', 'Decol', 'Eecol', 'Fmont'], f'une ancienne partie change un chaton de place : {r}'
    # Rester petit, au choix pour chaque chaton : le bébé garde crèche, lait et taille ; on change d'avis et son âge repart d'où il était
    r = g.evaluate("""() => { const j = jeu, S = j.S; j.close(); j.WAITING.length = 0; const avant = JSON.stringify(S); S.kids = [BB('Reste'), BB('Grandit'), BB('Classe', { ec: 'ecol', lv: 2, sav: 4, ne: -99 }), BB('Depasse', { ne: S.jour - 6 })]; const [a, b, c, d] = S.kids; for (const k of [a, c, d]) j.resterP(k, 1);
      for (let i = 0; i < 20; i++) j.newDay(); for (let i = 0; i < 9; i++) j.apprend(c, 1); const f = k => [j.petitC(k), j.finiC(k), j.bb(k)], l = [f(a), f(b), c.lv, f(d), j.WAITING.some(q => /Reste .*(passé|attend)/.test(q.t))];
      j.load(JSON.parse(JSON.stringify(S))); const q = j.S.kids; l.push(q.map(k => k.petit)); j.resterP(q[0], 0); j.resterP(q[2], 0); for (let i = 0; i < 2; i++) j.newDay(); l.push(f(q[0])); j.newDay(); l.push(f(q[0]), j.apprend(q[2], 1), q[2].lv); j.load(JSON.parse(avant)); j.WAITING.length = j.APPELS.length = 0; return l; }""")
    assert r == [[True, False, True], [False, True, False], 2, [True, False, True], False, [1, 0, 1, 1], [True, False, True], [False, True, False], True, 3], f'rester petit ne marche pas : {r}'
    # L'amoureux emmène le bébé à la crèche, même pendant les vacances de l'école, mais pas celui qui a passé l'âge
    g.evaluate("""() => { const j = jeu, S = j.S; j.close(); S.kids = [BB('Petit', { at: 'maison' }), BB('Passé', { at: 'maison', ne: S.jour - 5 })]; S.love = { i: 0, p: 90, st: 2, ens: 1, at: 'maison', j: 80, dj: 99 }; S.cash = 50; S.tod = .03; j.goTo(2400); }""")
    r = g.evaluate("() => { const j = jeu, S = j.S; let n = 0; while (S.kids[0].at !== 'ecole' && S.tod < .3 && n++ < 9000) { if (j.mode !== 'play') j.close(); j.step(.1); } return S.kids.map(k => k.at); }")
    assert r == ['ecole', 'maison'], f"l'amoureux se trompe pour la crèche : {r}"
    g.evaluate("jeu.S.love = null; jeu.S.kids = []; jeu.goTo(2400)")
    # Les petits boulots : la paye dépend du travail, jamais de poissons perdus, trois missions qui tournent et deviennent plus dures
    r = g.evaluate("""() => { const j = jeu, S = j.S, J = j.JOBS[1]; j.close(); S.loi = S.vote = null; S.jobs = {}; const essai = (pts, f) => { j.close(); j.lanceJob(J); const q = document.querySelector('#boxB').jeu, c = S.cash; q.tot = 10; q.pts = pts; for (let i = 0; i < f; i++) q.faute('Oups', 'erreur'); q.finir(); const t = document.querySelector('#boxB').textContent; return [S.cash - c, S.jobs[J.id].d, /Erreur, 3 fois/.test(t)]; };
      const m = j.missJ(J), l = [essai(10, 0), essai(10, 3), essai(5, 9), essai(0, 5)], n = j.missJ({ ...J, id: J.id }); S.jobs = {}; const suite = [0, 1, 2, 3].map(n => { S.jobs[J.id] = { n, j: 0, d: n }; return j.missJ(J); }); S.jobs[J.id] = { n: 30, j: 0 }; const vieux = j.NVJ(j.dureJ(J)); S.jobs[J.id].d = 12; const dur = j.NVJ(j.dureJ(J)); S.jobs = {}; return [l, new Set(suite.slice(0, 3)).size, suite[0] === suite[3], vieux, dur]; }""")
    assert r == [[[12, 1, False], [9, 2, True], [1, 2, False], [0, 1, False]], 3, True, 1, 3], f'la paye ou la difficulté des boulots se trompe : {r}'
    for b, v, nv in g.evaluate("jeu.JOBS.flatMap(j => [0, 1, 2].flatMap(v => [0, 3].map(n => [j.id, v, n])))"):
        g.evaluate("([b, v, n]) => { jeu.close(); jeu.lanceJob(jeu.JOBS.find(j => j.id === b), v, n); const q = document.querySelector('#boxB').jeu; for (let i = 0; i < 9; i++) q.tap(30 + i * 52, 60 + i * 33 % 270); }", [b, v, nv]); g.wait_for_timeout(60); assert g.evaluate("!!document.querySelector('#boxB').jeu"), f'boulot sans jeu : {b} {v}'
    g.evaluate("jeu.close(); jeu.S.jobs = {}; jeu.goTo(2400)")
    # Les prochaines vacances sont toujours écrites en haut de l'écran, et le calendrier montre les bons jours
    r = g.evaluate("""() => { const j = jeu, S = j.S, o = [S.vac0, S.jour]; j.close(); S.vac0 = 0; const l = [2, 9, 10, 13, 16].map(n => { S.jour = n; j.step(.01); j.calVac(); const r = [document.querySelector('#vacB').textContent.replace(/^.*(dans|encore|Demain|dernier).*?(\\d*)[^\\d]*$/, '$1$2'), document.querySelectorAll('.cal p').length, document.querySelectorAll('.cal .vac').length]; j.close(); return r; }); [S.vac0, S.jour] = o; return l; }""")
    assert r == [['dans8', 12, 4], ['Demain', 5, 4], ['encore4', 4, 4], ['dernier', 1, 1], ['dans8', 12, 4]], f'les vacances sont mal annoncées en haut : {r}'
    assert not erreurs, erreurs
print('Tout va bien.')
