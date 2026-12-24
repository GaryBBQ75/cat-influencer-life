import base64,sys
from playwright.sync_api import sync_playwright as P
s=open('/home/claude/cat-influencer-life/www/index.html',encoding='utf8').read()
a="  else { li(limb, 9, -12, -32, -17 - sw * .4, -20);"
assert s.count(a)==1
s=s.replace(a,"  else if (o.bras) { for (const b of o.bras) if (!b.dev) window.BRAS(b, limb, C); }\n"+a)
a="  c.save(); c.translate(2, -37); collar(o.wear && o.wear.neck); c.restore();\n  if (o.wear && o.wear.bag) { li(o.wear.bag === 'sacor' ? '#ffc83d' : '#d96a35', 2,"
assert s.count(a)==1
s=s.replace(a,"  if (o.bras) { for (const b of o.bras) if (b.dev) window.BRAS(b, limb, C); }\n"+a)
a="if (o.air) c.rotate(-.08); head("
assert s.count(a)==1
s=s.replace(a,"if (o.air) c.rotate(-.08); if (o.tilt) c.rotate(o.tilt); head(")
a="c.moveTo(-12, -16); c.bezierCurveTo("
assert s.count(a)==1,s.count(a)
s=s.replace(a,"c.moveTo(-12, -16); if (o.queue) c.bezierCurveTo(...o.queue); else c.bezierCurveTo(")
JS=r'''
const Q = { mimi: { coat: 'mimi', wear: { top: 'roi', head: 'couronne' } }, gizmo: { coat: 'gizmo', wear: { top: 'plage', face: 'ronde', head: 'casq' } }, bobo: { coat: 'bobo', wear: { top: 'pyj', head: 'fleurs' } } };
// téléphone du jeu, de dos, avec ses oreilles de chat
const tel = (x, y, s, r) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s);
  po('#c9304f', -17, -26, -15, -44, -2, -30); po('#c9304f', 17, -26, 15, -44, 2, -30); rr(-20, -32, 40, 66, 9, '#c9304f'); rr(-20, -34, 40, 66, 9, '#ff6b7f'); po('#ff6b7f', -17, -30, -14, -43, -3, -33); po('#ff6b7f', 17, -30, 14, -43, 3, -33);
  rr(-15, -29, 14, 20, 6, '#e2445f'); ci(-8, -23, 4.2, '#2a2235'); ci(-8, -14.5, 4.2, '#2a2235'); ci(-9.2, -24.2, 1.3, '#fff'); ci(-9.2, -15.7, 1.3, '#fff'); ci(8, -24, 2.4, '#fff3c9');
  ci(0, 9, 6.5, '#ffd3df', 5.2); for (const [a, b] of [[-7, 1], [-2.5, -2.5], [2.5, -2.5], [7, 1]]) ci(a, b, 2.4, '#ffd3df', 3); li('#ffffff66', 2.5, 15, -22, 15, 16); c.restore(); };
window.TEL = tel;
// bras plié : épaule, coude, main ; m = manche, v = V de la victoire, tel = tient le téléphone
window.BRAS = (b, f, C) => { const [x0, y0, x1, y1, x2, y2] = b.p, L = 9; if (b.tel) { window.TEL(x2 + 2, y2 - 9, .56, b.tel); }
  if (b.dev) { c.globalCompositeOperation = 'source-atop'; c.strokeStyle = '#6b1f1f3a'; c.lineCap = 'round'; c.lineWidth = L + 3; c.beginPath(); c.moveTo(x0, y0 + 1.6); c.quadraticCurveTo(x1, y1 + 1.6, x2, y2 + 1.6); c.stroke(); c.globalCompositeOperation = 'source-over'; }
  c.strokeStyle = f; c.lineWidth = L; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(x1, y1, x2, y2); c.stroke();
  if (b.m) { const t = b.t || .3, qx = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, qy = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2; c.strokeStyle = b.m; c.lineWidth = 11.4; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(x0 + (x1 - x0) * t * .9, y0 + (y1 - y0) * t * .9, qx, qy); c.stroke(); if (b.m === '#fff') { const dx = 2 * (1 - t) * (x1 - x0) + 2 * t * (x2 - x1), dy = 2 * (1 - t) * (y1 - y0) + 2 * t * (y2 - y1), n = Math.hypot(dx, dy); c.lineCap = 'butt'; for (const e of [2.6, -2.2]) { const X = qx + dx / n * e, Y = qy + dy / n * e, h = e > 0 ? 4.9 : 5.6; c.strokeStyle = '#2f6396'; c.lineWidth = 2; c.beginPath(); c.moveTo(X - dy / n * h, Y + dx / n * h); c.lineTo(X + dy / n * h, Y - dx / n * h); c.stroke(); } c.lineCap = 'round'; } }
  const P = C.paw || f, a = b.r || 0; c.save(); c.translate(x2, y2); c.rotate(a);
  if (b.v) { li(P, 4.6, -2, -3, -5, -12); li(P, 4.6, 2, -3, 5, -12); ci(0, 0, 6.4, P, 5.8); ci(-2.5, .6, 2, '#0000000f'); }
  else if (b.tel) { ci(1, 0, 6.6, P, 5.4); for (const k of [-3, 0, 3]) li(C.d, .9, k + 1.5, -3.8, k + 1.5, -1.2); }
  else if (b.pat) { ci(0, -2, 6.8, P, 6.4); ci(0, -.6, 3, '#ffb3bd', 2.4); for (const k of [-1, 0, 1]) ci(k * 3.4, -4.8 - (k ? 0 : .8), 1.25, '#ffb3bd', 1.5); }
  else ci(0, 0, 5.8, P); c.restore(); };
const buste = (q, x, y, s, rot, ex) => { const C = COATS[q.coat]; c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  c.fillStyle = C.a; c.beginPath(); c.ellipse(0, 62, 37, 42, 0, 0, TAU); c.fill(); ci(0, 66, 22, C.l, 34);
  c.save(); c.beginPath(); c.ellipse(0, 62, 38, 43, 0, 0, TAU); c.clip(); c.translate(0, 121); c.scale(2.35, 2.35); outfit(q.wear.top); c.restore();
  // ombre douce de la tête sur le corps
  c.save(); c.beginPath(); c.ellipse(0, 62, 38, 43, 0, 0, TAU); c.clip(); ci(0, 12, 33, '#3a1d3f2e', 25); c.restore();
  head(q.coat, ex, q.wear, false); c.restore(); };
const patte = (q, s, x0, y0, x1, y1) => { const C = COATS[q.coat]; li(C.a, 15 * s, x0, y0, x1, y1); };
const doigts = (q, s, x, y, r) => { const C = COATS[q.coat]; c.save(); c.translate(x, y); c.rotate(r); ci(0, 0, 11 * s, C.paw || C.a, 9.5 * s); for (const k of [-1, 0, 1]) li(q.coat === 'gizmo' ? '#cfc4dc' : C.d, 1.6 * s, k * 5 * s, -7 * s, k * 5 * s, -2.5 * s); c.restore(); };
const coeur = (x, y, s, f, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); ci(-5, -4, 6, f); ci(5, -4, 6, f); po(f, -10.4, -1.5, 10.4, -1.5, 0, 11); ci(-6, -6, 2, '#ffffffbb'); c.restore(); };
const halo = (x, y, r, a, b) => { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); };
const contour = (f, l, col = '#fff') => { const v = document.createElement('canvas'), w = c, K = 2048; v.width = w.canvas.width; v.height = w.canvas.height; c = v.getContext('2d'); c.setTransform(w.getTransform()); f(); { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-atop'; const M = w.getTransform(), g = c.createLinearGradient(0, M.f + 60 * M.a, 0, M.f + 500 * M.a); g.addColorStop(0, '#ffffff18'); g.addColorStop(.35, '#ffffff00'); g.addColorStop(.6, '#7a1f5a00'); g.addColorStop(1, '#7a2a5a26'); c.fillStyle = g; c.fillRect(0, 0, v.width, v.height); } c = w; // calque
  const t = document.createElement('canvas'); t.width = v.width; t.height = v.height; const x = t.getContext('2d'); for (let i = 0; i < 40; i++) x.drawImage(v, Math.cos(i / 40 * TAU) * l, Math.sin(i / 40 * TAU) * l); x.globalCompositeOperation = 'source-in'; x.fillStyle = col; x.fillRect(0, 0, t.width, t.height);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.shadowColor = '#7a1f3355'; c.shadowBlur = l * 2.4; c.shadowOffsetY = l * .9; c.shadowColor = '#6b1f3f66'; c.shadowBlur = l * 3.2; c.shadowOffsetY = l * .8; c.drawImage(v, 0, 0); c.shadowColor = 'transparent'; c.restore(); };
Q.mimi.wear.top = 'marin'; Q.bobo.wear.top = 'pois';
const K = { x: 0 };
const trio = (px) => {
  const pose = (x, y, r, f) => { c.save(); c.translate(x, y); c.rotate(r); f(); c.restore(); };
  contour(() => pose(122, 404, -.06, () => cat(0, 0, { ...Q.gizmo, s: 2.95, t: 1.1, dir: -1, ex: 'smile', tilt: .07, bras: [{ p: [12, -33, 30, -19, 35, -36], v: 1, r: .3, m: '#ff8a5c', t: .22, dev: 1 }, { p: [-13, -32, -24, -26, -18, -18], m: '#ff8a5c' }] })), px);
  contour(() => pose(394, 404, .06, () => cat(0, 0, { ...Q.bobo, s: 2.95, t: 1.1, dir: 1, ex: 'smile', tilt: .08, bras: [{ p: [12, -33, 31, -20, 34, -37], pat: 1, r: .25, m: '#e8345c', t: .2, dev: 1 }, { p: [-13, -32, -25, -24, -16, -17], m: '#e8345c' }] })), px);
  contour(() => pose(262, 496, -.03, () => cat(0, 0, { ...Q.mimi, s: 3.4, t: .6, dir: -1, queue: [-30, 2, -58, -2, -50, -30], ex: 'smile', tilt: -.05, bras: [{ p: [12, -33, 27, -13, 36, -29], tel: .16, m: '#fff', t: .13, dev: 1 }, { p: [-12, -33, -36, -24, -14, -15], m: '#fff', t: .11, dev: 1 }] })), px);
};
window.icone = (n, v) => inCanvas(n, n, () => { c.scale(n / 512, n / 512); const g = c.createLinearGradient(0, 0, 0, 512); (v ? ['#3aa5d8', '#bfeae6'] : ['#ffcf4a', '#ff7a6b']).forEach((f, i) => g.addColorStop(i, f)); c.fillStyle = g; c.fillRect(0, 0, 512, 512);
  c.save(); c.translate(256, 300); for (let i = 0; i < 16; i += 2) { c.rotate(TAU / 8); c.fillStyle = '#ffffff24'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-75, -560); c.lineTo(75, -560); c.fill(); } c.restore(); halo(256, 270, 300, '#fff6cc88', '#fff6cc00');
  c.translate(256, 256); c.scale(.91, .91); c.translate(-251, -268); trio(n / 512 * 7); coeur(70, 420, 1.8, '#ff5a7d', -.25); coeur(48, 378, 1.1, '#fff', .2); }).toDataURL('image/png');
window.banniere = (W) => { const k = W / 1024, d = S.tod, m = S.meteo; S.tod = .44; S.meteo = 'soleil'; const r = inCanvas(1024 * k, 500 * k, v => { render(v.getContext('2d'), 1024 * k, 500 * k, BX, BY, BZ, 3.1, { still: 1 }); c = v.getContext('2d'); c.setTransform(k, 0, 0, k, 0, 0);
  const g = c.createLinearGradient(0, 0, 700, 0); g.addColorStop(0, '#ea635080'); g.addColorStop(.6, '#ea635030'); g.addColorStop(1, '#ee6f6200'); c.fillStyle = g; c.fillRect(0, 0, 1024, 500); halo(740, 260, 380, '#ffe9a855', '#ffe9a800');
  c.save(); c.translate(482, 0); c.scale(1, 1); c.translate(2, -6); trio(k * 6); c.restore();
  
  const T = (t, x, y, z) => { c.font = z + 'px "Lilita One"'; c.textAlign = 'left'; c.lineJoin = 'round'; c.fillStyle = '#c93f35'; c.fillText(t, x, y + z * .06); c.shadowColor = '#6b1f2f66'; c.shadowBlur = 24 * k; c.shadowOffsetY = 10 * k; c.fillText(t, x, y + z * .06); c.shadowColor = 'transparent'; c.fillStyle = '#fff'; c.fillText(t, x, y); };
  T('Cat', 46, 116, 86); T('Influencer', 46, 197, 86); T('Life', 46, 278, 86);
  c.shadowOffsetY = 0; c.shadowBlur = 0; rr(46, 306, 398, 44, 14, '#3a1d3f'); c.font = '800 20px Nunito'; c.textAlign = 'left'; c.fillStyle = '#ffc83d'; c.fillText('Mission', 62, 335); c.fillStyle = '#fff'; c.fillText('Avoir le plus d\'amis de la ville', 140, 335); coeur(470, 222, 1.3, '#ff5a7d', -.3); coeur(486, 186, .85, '#fff', .2);
 }); S.tod = d; S.meteo = m; return r.toDataURL('image/png'); };
let BX = 1560, BY = -318, BZ = .86; window.cadre = (a, b, z) => { BX = a; BY = b; BZ = z; };
'''
s=s.replace("window.jeu = {","{"+JS+"}\nwindow.jeu = {",1)
open('/home/claude/cat-influencer-life/www/_t.html','w',encoding='utf8').write(s)
with P() as p:
    g=p.chromium.launch().new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.goto('file:///home/claude/cat-influencer-life/www/_t.html'); g.wait_for_timeout(1500)
    g.evaluate("document.fonts.load('80px \"Lilita One\"')")
    sv=lambda n,d:open('/home/claude/visuels/'+n,'wb').write(base64.b64decode(d.split(',')[1]))
    sv('icone-jeu-1.png',g.evaluate("icone(1024,0)")); sv('icone-jeu-2.png',g.evaluate("icone(1024,1)")); sv('banniere-jeu.png',g.evaluate("banniere(2048)"))
