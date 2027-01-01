"""Essai du compte avec deux appareils : PocketBase sur le port 8090, et un faux serveur d'e-mails qui écrit chaque message dans /tmp/mail.txt"""
import pathlib,json,re,time,os,sys
from playwright.sync_api import sync_playwright
PAGE=(pathlib.Path(__file__).parents[1]/'www/index.html').as_uri()
def appareil(b,er):
    c=b.new_context(viewport={'width':412,'height':860}); c.add_init_script("window.NUAGE='http://127.0.0.1:8090'"); g=c.new_page(); g.on('pageerror',lambda e:er.append(str(e))); g.goto(PAGE); g.wait_for_timeout(1500); return g
def connecte(g,mail,shot=None):
    if os.path.exists('/tmp/mail.txt'): os.remove('/tmp/mail.txt')
    g.click('#bCompte'); g.evaluate("()=>[...document.querySelectorAll('#compteB button')].find(b=>/adresse e-mail/.test(b.textContent)&&!b.hidden)?.click()"); g.fill('#compteB input[type=email]',mail); g.check('#compteB input[type=checkbox]')
    if shot: g.screenshot(path=shot)
    g.click('text=Recevoir le code'); g.wait_for_selector('#compteB input[inputmode=numeric]'); g.wait_for_timeout(500)
    g.fill('#compteB input[inputmode=numeric]',re.search(r'\b\d{6}\b',open('/tmp/mail.txt').read()).group()); g.click('text=Me connecter'); fini(g)
def fini(g): g.wait_for_timeout(300); g.wait_for_function("jeu.NUlibre",timeout=30000); g.wait_for_timeout(200)
L="k=>JSON.parse(localStorage.getItem(k))"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-proxy-server']); er=[]; A=appareil(b,er); m=f'joueur{time.time():.0f}@exemple.fr'
    A.click('#go'); A.wait_for_timeout(1200)
    A.evaluate("""()=>{jeu.close();const S=jeu.S;S.name='Plume';S.coat='lilas';S.cash=77;const im=i=>{const c=document.createElement('canvas');c.width=c.height=60;const x=c.getContext('2d');x.fillStyle='hsl('+i*9+',80%,50%)';x.fillRect(0,0,60,60);x.fillText(i,9,20);return c.toDataURL('image/jpeg')};S.album=[1,2,3].map(i=>({i:im(i),l:3,k:'photo',t:'',com:[],f:i==2?[im(9),im(10)]:null}));S.co={'j:chat-1-2':4};jeu.save();const d={...jeu.S,name:'Papa',coat:'gris',cash:5,album:[],co:{'j:chat-1':2}};delete d.cid;localStorage.setItem('chat-1-2',JSON.stringify(d));localStorage.setItem('chat-parties','["chat-1-2"]');jeu.accueil()}""")
    avant=A.evaluate("jeu.parties().map(k=>{const d=jeu.lisJ(k);delete d.cid;return JSON.stringify(d)})")
    connecte(A,m,'/tmp/s1.png'); assert avant==A.evaluate("jeu.parties().map(k=>{const d=jeu.lisJ(k);delete d.cid;return JSON.stringify(d)})"),'se connecter a change une partie'; A.screenshot(path='/tmp/s2.png'); print('A',A.evaluate("[jeu.NUdit,Object.keys(jeu.NU.p)]"))
    B=appareil(b,er); connecte(B,m); v=B.evaluate("jeu.parties().map(k=>{const d=JSON.parse(localStorage.getItem(k));return [k,d.name,d.cash,d.album.length,JSON.stringify(d.co)]})"); print('B',v)
    assert sorted(x[1] for x in v)==['Papa','Plume'],v
    al=lambda g:g.evaluate("JSON.stringify(jeu.lisJ(jeu.parties().find(k=>jeu.lisJ(k).name=='Plume')).album)"); assert al(A)==al(B),'album different'
    ks=dict((x[1],x[0]) for x in v); co=B.evaluate("k=>jeu.lisJ(k).co",ks['Plume']); assert co=={'j:'+ks['Papa']:4},co
    # un appareil qui a deja sa partie se connecte au meme compte : sa partie reste, celles du compte arrivent a cote
    D=appareil(b,er); D.click('#go'); D.wait_for_timeout(1200); D.evaluate("()=>{jeu.close();jeu.S.name='Seule';jeu.S.cash=42;jeu.accueil()}"); connecte(D,m); r=D.evaluate("jeu.parties().map(k=>[k,jeu.lisJ(k).name,jeu.lisJ(k).cash])"); print('D',r); assert r[0]==['chat-1','Seule',42] and len(r)==3,r
    D.evaluate("localStorage.clear()")
    # B joue, A reprend : il reçoit l'avance de B
    B.click('#compteX'); B.evaluate("k=>{jeu.choisir(k)}",ks['Plume']); B.click('#go'); B.wait_for_timeout(1200); B.evaluate("()=>{jeu.close();jeu.S.cash=500;jeu.accueil();}"); B.evaluate("jeu.synchro()"); fini(B)
    A.reload(); A.wait_for_timeout(400); A.evaluate("jeu.choisir('chat-1')"); A.click('#go'); A.wait_for_timeout(2500); c=A.evaluate("[jeu.mode,jeu.S.name,jeu.S.cash]"); print('A apres B',c); assert c[1]=='Plume' and 500<=c[2]<=530,c
    # conflit : les deux jouent
    A.evaluate("()=>{jeu.close();jeu.S.cash=600;jeu.accueil()}"); A.evaluate("jeu.synchro()"); fini(A)
    for rep_,att in (('Garder celle-ci',[900]),('Prendre celle-là',[601]),('Garder les deux',[603,904])):
        B.evaluate("k=>{jeu.choisir(k);const d=jeu.lisJ(k);d.cash=%d;localStorage.setItem(k,JSON.stringify(d));jeu.choisir(k);jeu.synchro()}"%{'Garder celle-ci':900,'Prendre celle-là':902,'Garder les deux':904}[rep_],ks['Plume']); B.wait_for_selector('text='+rep_)
        if rep_=='Garder celle-ci': B.screenshot(path='/tmp/s3.png')
        B.click('text='+rep_); fini(B); r=B.evaluate("jeu.parties().map(k=>jeu.lisJ(k)).filter(d=>d.name=='Plume').map(d=>d.cash).sort()"); print(rep_,r); assert r==att,(r,att)
        n={'Garder celle-ci':601,'Prendre celle-là':603}.get(rep_)
        if n: A.evaluate("jeu.synchro()"); fini(A); A.evaluate("n=>{jeu.choisir('chat-1');const d=jeu.lisJ('chat-1');d.cash=n;localStorage.setItem('chat-1',JSON.stringify(d));jeu.choisir('chat-1')}",n); A.evaluate("jeu.synchro()"); fini(A); print(' A',A.evaluate("jeu.lisJ('chat-1').cash"))
    # serveur coupé : on joue quand même
    os.system('pkill -f "pocketbase serve"'); time.sleep(1); A.reload(); A.wait_for_timeout(700); assert A.is_visible('#bCompte'); A.click('#go'); A.wait_for_timeout(1500); assert A.evaluate("jeu.mode")=='play'; print('coupe',A.evaluate("[jeu.NUdit,jeu.S.cash]"))
    C=appareil(b,er); assert not C.is_visible('#bCompte'); print(er)
