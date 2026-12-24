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
a="  if (ex === 'duck') { ci(0, 14, 6,"
assert s.count(a)==1
s=s.replace(a,"  if (ex === 'rire') { c.save(); c.beginPath(); c.moveTo(-6.2, 13.4); c.quadraticCurveTo(-2, 15.6, 0, 12); c.quadraticCurveTo(2, 15.6, 6.2, 13.4); c.bezierCurveTo(6, 19, 3.4, 22, 0, 22); c.bezierCurveTo(-3.4, 22, -6, 19, -6.2, 13.4); c.fillStyle = '#8b2740'; c.fill(); c.clip(); ci(0, 21, 4.6, '#ff8f9f', 3.4); c.restore(); cu(ink, 2.4, 0, 9, -2, 15, -8, 12); cu(ink, 2.4, 0, 9, 2, 15, 8, 12); }\n  else if (ex === 'duck') { ci(0, 14, 6,")
JS=r'''
const Q = { mimi: { coat: 'mimi', wear: { top: 'roi', head: 'couronne' } }, gizmo: { coat: 'gizmo', wear: { top: 'plage', face: 'ronde', head: 'casq' } }, bobo: { coat: 'bobo', wear: { top: 'pyj', head: 'fleurs' } } };
// téléphone du jeu, de dos, avec ses oreilles de chat
const tel = (x, y, s, r) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s);
  po('#c9304f', -17, -26, -15, -44, -2, -30); po('#c9304f', 17, -26, 15, -44, 2, -30); rr(-20, -32, 40, 66, 9, '#c9304f'); rr(-20, -34, 40, 66, 9, '#ff6b7f'); po('#ff6b7f', -17, -30, -14, -43, -3, -33); po('#ff6b7f', 17, -30, 14, -43, 3, -33);
  rr(-15, -29, 14, 20, 6, '#e2445f'); ci(-8, -23, 4.2, '#2a2235'); ci(-8, -14.5, 4.2, '#2a2235'); ci(-9.2, -24.2, 1.3, '#fff'); ci(-9.2, -15.7, 1.3, '#fff'); ci(8, -24, 2.4, '#fff3c9');
  ci(0, 9, 6.5, '#ffd3df', 5.2); for (const [a, b] of [[-7, 1], [-2.5, -2.5], [2.5, -2.5], [7, 1]]) ci(a, b, 2.4, '#ffd3df', 3); li('#ffffff66', 2.5, 15, -22, 15, 16); c.restore(); };
window.TEL = tel;
// bras plié : épaule, coude, main ; m = manche, v = V de la victoire, tel = tient le téléphone
window.BRAS = (b, f, C) => { // épaule, coude, poignet : deux segments courts qui s'affinent
  const [sx, sy, ex, ey, hx, hy] = b.p, P = C.paw || f, D = '#6b1f1f2e';
  const seg = (x0, y0, x1, y1, r0, r1, col) => { const d = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0); c.save(); c.translate(x0, y0); c.rotate(a); c.fillStyle = col; c.beginPath(); c.arc(0, 0, r0, Math.PI / 2, -Math.PI / 2); c.lineTo(d, -r1); c.arc(d, 0, r1, -Math.PI / 2, Math.PI / 2); c.closePath(); c.fill(); c.restore(); };
  if (b.dev) { c.globalCompositeOperation = 'source-atop'; seg(sx + .5, sy + 1.6, ex + .5, ey + 1.6, 6.2, 5.8, D); seg(ex + .5, ey + 1.6, hx + .5, hy + 1.6, 5.8, 5.4, D); c.globalCompositeOperation = 'source-over'; }
  if (b.tel) window.TEL(hx + b.tx, hy + b.ty, b.ts || .56, b.tel);
  seg(sx, sy, ex, ey, 5.6, 4.9, f); seg(ex, ey, hx, hy, 4.9, 4.3, f);
  if (b.m) { const k = b.k || .62, mx = sx + (ex - sx) * k, my = sy + (ey - sy) * k; seg(sx, sy, mx, my, 5.8, 6.2, b.m); const a = Math.atan2(ey - sy, ex - sx); c.save(); c.translate(mx, my); c.rotate(a); c.fillStyle = f; c.fillRect(1.2, -4.9, 6, 9.8); c.fillStyle = b.m; c.fillRect(-3, -6.2, 4.2, 12.4); if (b.ray) { c.fillStyle = '#2f6396'; c.fillRect(-1.2, -6.2, 2, 12.4); c.fillRect(-5.4, -6.05, 2, 12.1); } c.restore(); seg(mx + (ex - mx) * .55, my + (ey - my) * .55, ex, ey, 4.95, 4.9, f); }
  c.save(); c.translate(hx, hy); c.rotate(b.r || 0);
  if (b.v) { li(P, 5, -2, -3, -4.6, -11); li(P, 5, 2.2, -3, 4.8, -11); ci(0, 0, 6.6, P, 6); li('#0000001c', 1, -4, .5, 1, 1.6); }
  else if (b.tel) { ci(0, 0, 6.8, P, 5.6); for (const k of [-3, 0, 3]) li(C.d, 1, k + .5, -4, k + .5, -1.4); }
  else if (b.pat) { ci(0, -2, 7, P, 6.6); ci(0, -.4, 3.2, '#ffb3bd', 2.5); for (const k of [-1, 0, 1]) ci(k * 3.6, -4.9 - (k ? 0 : .9), 1.35, '#ffb3bd', 1.6); }
  else { ci(0, 0, 6, P, 5.4); for (const k of [-1.6, 1.6]) li(C.d, .9, 2.4, k, 5, k); } c.restore(); };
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
  contour(() => pose(116, 410, -.08, () => cat(0, 0, { ...Q.gizmo, s: 3.1, t: 1.1, dir: -1, ex: 'rire', tilt: .06, bras: [{ p: [13, -33, 25, -24, 34, -36], v: 1, r: .2, m: '#ff8a5c', dev: 1 }, { p: [-13, -33, -21, -25, -14, -18], m: '#ff8a5c' }] })), px);
  contour(() => pose(400, 410, .08, () => cat(0, 0, { ...Q.bobo, s: 3.1, t: 1.1, dir: 1, ex: 'rire', tilt: .06, bras: [{ p: [13, -33, 25, -24, 33, -36], pat: 1, r: .25, m: '#e8345c', dev: 1 }, { p: [-13, -33, -21, -25, -14, -18], m: '#e8345c' }] })), px);
  contour(() => pose(260, 520, 0, () => cat(0, 0, { ...Q.mimi, s: 3.75, t: .6, dir: -1, queue: [-30, 2, -56, -2, -46, -28], ex: 'rire', tilt: -.04, bras: [{ p: [13, -33, 24, -22, 34, -31], tel: .14, tx: 1, ty: -9, ts: .6, m: '#fff', ray: 1, dev: 1 }, { p: [-13, -33, -26, -24, -15, -16], m: '#fff', ray: 1, dev: 1, r: 0 }] })), px);
};
window.icone = (n, v) => inCanvas(n, n, () => { c.scale(n / 512, n / 512); const g = c.createLinearGradient(0, 0, 0, 512); (v ? ['#3aa5d8', '#bfeae6'] : ['#ffcf4a', '#ff7a6b']).forEach((f, i) => g.addColorStop(i, f)); c.fillStyle = g; c.fillRect(0, 0, 512, 512);
  c.save(); c.translate(256, 300); for (let i = 0; i < 16; i += 2) { c.rotate(TAU / 8); c.fillStyle = '#ffffff24'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-75, -560); c.lineTo(75, -560); c.fill(); } c.restore(); halo(256, 270, 300, '#fff6cc88', '#fff6cc00');
  c.translate(256, 256); c.scale(.9, .9); c.translate(-247, -286); trio(n / 512 * 7); coeur(66, 440, 1.8, '#ff5a7d', -.25); coeur(44, 398, 1.1, '#fff', .2); }).toDataURL('image/png');
window.banniere = (W) => { const k = W / 1024, d = S.tod, m = S.meteo; S.tod = .44; S.meteo = 'soleil'; const r = inCanvas(1024 * k, 500 * k, v => { render(v.getContext('2d'), 1024 * k, 500 * k, BX, BY, BZ, 3.1, { still: 1 }); c = v.getContext('2d'); c.setTransform(k, 0, 0, k, 0, 0);
  const g = c.createLinearGradient(0, 0, 700, 0); g.addColorStop(0, '#ea635080'); g.addColorStop(.6, '#ea635030'); g.addColorStop(1, '#ee6f6200'); c.fillStyle = g; c.fillRect(0, 0, 1024, 500); halo(740, 260, 380, '#ffe9a855', '#ffe9a800');
  c.save(); c.translate(482, 0); c.scale(1, 1); c.scale(.94, .94); c.translate(16, 4); trio(k * 6); c.restore();
  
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
