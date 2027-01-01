/// <reference path="../pb_data/types.d.ts" />
// Réglages au démarrage, lus dans les variables de Coolify. Aucun secret dans le code.
onBootstrap((e) => {
  e.next()
  const s = e.app.settings(), cle = $os.getenv('RESEND_API_KEY'), de = $os.getenv('MAIL_FROM')
  s.meta.appName = 'Cat Influencer Life'
  s.meta.appURL = 'https://cat.garylegrill.com'
  s.meta.senderName = 'Cat Influencer Life'
  s.meta.hideControls = true
  if (de) s.meta.senderAddress = de
  s.smtp.enabled = !!(cle || $os.getenv('SMTP_HOST'))
  if (s.smtp.enabled) {
    s.smtp.host = $os.getenv('SMTP_HOST') || 'smtp.resend.com'
    s.smtp.port = +($os.getenv('SMTP_PORT') || 465)
    s.smtp.tls = s.smtp.port === 465
    s.smtp.username = $os.getenv('SMTP_USER') || (cle ? 'resend' : '')
    s.smtp.password = cle || $os.getenv('SMTP_PASS')
  }
  s.trustedProxy.headers = ['X-Forwarded-For']
  s.trustedProxy.useLeftmostIP = false
  s.logs.maxDays = 7
  s.logs.logIP = false
  s.backups.cron = '20 3 * * *'
  s.backups.cronMaxKeep = 7
  s.rateLimits.enabled = true
  s.rateLimits.rules = [
    { label: '*:requestOTP', maxRequests: 5, duration: 600, audience: '' },
    { label: '/api/cat/google', maxRequests: 12, duration: 600, audience: '' },
    { label: '*:authWithOTP', maxRequests: 12, duration: 600, audience: '' },
    { label: '/api/', maxRequests: 240, duration: 60, audience: '' }
  ]
  e.app.save(s)
  const u = e.app.findCollectionByNameOrId('users')
  u.otp.emailTemplate.subject = '{OTP} : ton code Cat Influencer Life'
  u.otp.emailTemplate.body = '<p>Bonjour !</p><p>Voici le code pour garder les parties de Cat Influencer Life en ligne :</p><p style="font-size:32px;letter-spacing:6px"><strong>{OTP}</strong></p><p>Il marche pendant 10 minutes. Si personne ne l\'a demandé chez vous, ignorez ce message.</p>'
  e.app.save(u)
})

// Premier code demandé : le compte est créé, seulement si l'adulte a donné son accord
onRecordRequestOTPRequest((e) => {
  const b = e.requestInfo().body
  if (b.accord !== true) throw new BadRequestError("Il faut l'accord d'un adulte.")
  if (!e.record) {
    const mail = String(b.email || '').trim().toLowerCase(), r = new Record(e.collection)
    r.set('email', mail); r.set('accord', new DateTime()); r.setRandomPassword()
    e.app.save(r); e.record = r
  } else if (e.record.getDateTime('accord').isZero()) { e.record.set('accord', new DateTime()); e.app.save(e.record) }
  e.next()
}, 'users')

// Continuer avec Google : le jeu apporte le jeton signé par Google, on le fait vérifier par Google. Aucun secret nécessaire
routerAdd('POST', '/api/cat/google', (e) => {
  const b = e.requestInfo().body, id = $os.getenv('GOOGLE_CLIENT_ID'), jeton = String(b.jeton || '')
  if (!id || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(jeton)) throw new BadRequestError('Connexion Google impossible.')
  const r = $http.send({ url: ($os.getenv('GOOGLE_VERIF') || 'https://oauth2.googleapis.com/tokeninfo') + '?id_token=' + jeton, timeout: 10 }), t = r.json || {}
  const sur = r.statusCode === 200 && t.aud === id && ['accounts.google.com', 'https://accounts.google.com'].includes(t.iss) && String(t.email_verified) === 'true' && +t.exp * 1000 > Date.now() && t.email && b.nonce && t.nonce === b.nonce
  if (!sur) throw new BadRequestError('Connexion Google refusée.')
  const mail = String(t.email).trim().toLowerCase(); let u = null; try { u = e.app.findAuthRecordByEmail('users', mail) } catch { }
  if (!u) { if (b.accord !== true) throw new BadRequestError("Il faut l'accord d'un adulte."); u = new Record(e.app.findCollectionByNameOrId('users')); u.set('email', mail); u.setRandomPassword() }
  if (u.getDateTime('accord').isZero()) u.set('accord', new DateTime())
  u.set('verified', true); e.app.save(u)
  return $apis.recordAuthResponse(e, u, 'google')
}, $apis.bodyLimit(16 * 1024))

routerAdd('GET', '/api/cat/etat', (e) => e.json(200, { ok: !!($os.getenv('RESEND_API_KEY') || ($os.getenv('SMTP_HOST') && ($os.getenv('SMTP_PASS') || !$os.getenv('SMTP_USER')))), android: $os.getenv('COMPTE_ANDROID') === '1', google: $os.getenv('GOOGLE_CLIENT_ID') || '' }))

routerAdd('GET', '/api/cat/parties', (e) => e.json(200, e.app.findRecordsByFilter('parties', 'joueur = {:j}', 'cree', 50, 0, { j: e.auth.id }).map((r) => ({ cle: r.get('cle'), nom: r.get('nom'), rev: r.getInt('rev'), maj: r.getString('maj') }))), $apis.requireAuth('users'))

routerAdd('GET', '/api/cat/partie/{cle}', (e) => {
  let r; try { r = e.app.findFirstRecordByFilter('parties', 'joueur = {:j} && cle = {:c}', { j: e.auth.id, c: e.request.pathValue('cle') }) } catch { throw new NotFoundError('Partie absente.') }
  return e.json(200, { cle: r.get('cle'), rev: r.getInt('rev'), donnees: r.get('donnees'), maj: r.getString('maj') })
}, $apis.requireAuth('users'))

// Enregistrer : refusé (409) si la partie a avancé ailleurs. L'ancienne version est gardée à part, jamais jetée tout de suite
routerAdd('POST', '/api/cat/partie', (e) => {
  const b = e.requestInfo().body, j = e.auth.id, cle = String(b.cle || ''), base = +b.base || 0, d = String(b.donnees || '')
  if (!/^[a-z0-9-]{8,60}$/.test(cle)) throw new BadRequestError('Partie inconnue.')
  let ok; try { const o = JSON.parse(d); ok = o && typeof o === 'object' && o.started } catch { }
  if (!ok) throw new BadRequestError('Partie illisible.')
  let rev = 0, conflit = 0
  e.app.runInTransaction((tx) => {
    let r = null; try { r = tx.findFirstRecordByFilter('parties', 'joueur = {:j} && cle = {:c}', { j, c: cle }) } catch { }
    if (r) {
      if (r.getInt('rev') !== base) { conflit = r.getInt('rev'); return }
      const v = tx.findRecordsByFilter('versions', 'joueur = {:j} && cle = {:c}', '-rev', 60, 0, { j, c: cle })
      const vieux = !v.length || Date.now() - new Date(v[0].getString('cree').replace(' ', 'T')).getTime() > 36e5
      if ((b.garder === true || vieux) && r.get('donnees') !== d) {
        const a = new Record(tx.findCollectionByNameOrId('versions')); a.set('joueur', j); a.set('cle', cle); a.set('rev', r.getInt('rev')); a.set('donnees', r.get('donnees')); tx.save(a)
        for (const q of v.slice(29)) tx.delete(q)
      }
    } else {
      if (tx.countRecords('parties', $dbx.hashExp({ joueur: j })) >= 20) throw new BadRequestError('Trop de parties sur ce compte.')
      r = new Record(tx.findCollectionByNameOrId('parties')); r.set('joueur', j); r.set('cle', cle); r.set('rev', 0)
    }
    rev = r.getInt('rev') + 1; r.set('rev', rev); r.set('nom', String(b.nom || '').slice(0, 30)); r.set('donnees', d); tx.save(r)
  })
  return conflit ? e.json(409, { rev: conflit }) : e.json(200, { rev })
}, $apis.requireAuth('users'), $apis.bodyLimit(6 * 1024 * 1024))

// Les petites images sont rangées une seule fois, à part des parties
routerAdd('POST', '/api/cat/images/manque', (e) => {
  const l = (e.requestInfo().body.cles || []).slice(0, 3000), a = new Set()
  const q = arrayOf(new DynamicModel({ cle: '' })); e.app.db().newQuery('SELECT cle FROM images WHERE joueur = {:j}').bind({ j: e.auth.id }).all(q)
  for (const x of q) a.add(x.cle)
  return e.json(200, { cles: l.filter((k) => !a.has(k)) })
}, $apis.requireAuth('users'), $apis.bodyLimit(1024 * 1024))

routerAdd('POST', '/api/cat/images', (e) => {
  const o = e.requestInfo().body.images || {}, j = e.auth.id, l = Object.keys(o).slice(0, 200)
  if (e.app.countRecords('images', $dbx.hashExp({ joueur: j })) > 8000) throw new BadRequestError("Trop d'images sur ce compte.")
  e.app.runInTransaction((tx) => {
    const c = tx.findCollectionByNameOrId('images')
    for (const k of l) {
      const d = String(o[k]); if (!/^[0-9]+\.[a-z0-9]+\.[a-z0-9]+$/.test(k) || !/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(d)) continue
      try { tx.findFirstRecordByFilter('images', 'joueur = {:j} && cle = {:c}', { j, c: k }); continue } catch { }
      const r = new Record(c); r.set('joueur', j); r.set('cle', k); r.set('donnees', d); tx.save(r)
    }
  })
  return e.json(200, { ok: true })
}, $apis.requireAuth('users'), $apis.bodyLimit(6 * 1024 * 1024))

routerAdd('POST', '/api/cat/images/lire', (e) => {
  const out = {}
  for (const k of (e.requestInfo().body.cles || []).slice(0, 200)) try { out[k] = e.app.findFirstRecordByFilter('images', 'joueur = {:j} && cle = {:c}', { j: e.auth.id, c: String(k) }).get('donnees') } catch { }
  return e.json(200, out)
}, $apis.requireAuth('users'), $apis.bodyLimit(1024 * 1024))

// Chaque nuit : les images dont plus aucune partie ni ancienne version ne se sert, et les comptes jamais confirmés
cronAdd('menage', '50 3 * * *', () => {
  const ligne = () => arrayOf(new DynamicModel({ id: '', cle: '' })), js = arrayOf(new DynamicModel({ joueur: '' }))
  $app.db().newQuery('SELECT DISTINCT joueur FROM images').all(js)
  for (const { joueur } of js) {
    const sert = new Set()
    for (const t of ['parties', 'versions']) { const d = arrayOf(new DynamicModel({ donnees: '' })); $app.db().newQuery(`SELECT donnees FROM ${t} WHERE joueur = {:j}`).bind({ j: joueur }).all(d); for (const x of d) for (const m of x.donnees.match(/img:[0-9]+\.[a-z0-9]+\.[a-z0-9]+/g) || []) sert.add(m.slice(4)) }
    const l = ligne(); $app.db().newQuery("SELECT id, cle FROM images WHERE joueur = {:j} AND cree < datetime('now', '-2 days')").bind({ j: joueur }).all(l)
    for (const x of l) if (!sert.has(x.cle)) $app.db().newQuery('DELETE FROM images WHERE id = {:i}').bind({ i: x.id }).execute()
  }
  $app.db().newQuery("DELETE FROM users WHERE verified = FALSE AND created < datetime('now', '-2 days')").execute()
})
