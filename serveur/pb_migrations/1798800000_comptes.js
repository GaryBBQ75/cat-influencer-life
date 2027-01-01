/// Comptes (un e-mail, un code, pas de mot de passe), parties, anciennes versions et petites images.
migrate((app) => {
  const u = app.findCollectionByNameOrId('users')
  unmarshal({
    listRule: null, viewRule: 'id = @request.auth.id', createRule: null, updateRule: null, deleteRule: 'id = @request.auth.id', authRule: '',
    passwordAuth: { enabled: false }, oauth2: { enabled: false }, otp: { enabled: true, duration: 600, length: 6 }, mfa: { enabled: false }, authAlert: { enabled: false },
    authToken: { duration: 15552000 }
  }, u)
  for (const n of ['name', 'avatar']) if (u.fields.getByName(n)) u.fields.removeByName(n)
  u.fields.add(new DateField({ name: 'accord' }))
  app.save(u)
  const quand = () => [new AutodateField({ name: 'cree', onCreate: true }), new AutodateField({ name: 'maj', onCreate: true, onUpdate: true })]
  const faire = (name, fields, indexes) => {
    const c = new Collection({ type: 'base', name, listRule: null, viewRule: null, createRule: null, updateRule: null, deleteRule: null })
    c.fields.add(new RelationField({ name: 'joueur', collectionId: u.id, cascadeDelete: true, required: true, maxSelect: 1 }))
    for (const f of [...fields, ...quand()]) c.fields.add(f)
    c.indexes = indexes; app.save(c)
  }
  // Tout passe par les routes de pb_hooks : aucune collection n'est ouverte directement
  faire('parties', [new TextField({ name: 'cle', max: 60, required: true }), new TextField({ name: 'nom', max: 60 }), new NumberField({ name: 'rev', onlyInt: true }), new TextField({ name: 'donnees', max: 4000000, required: true })], ['CREATE UNIQUE INDEX idx_parties ON parties (joueur, cle)'])
  faire('versions', [new TextField({ name: 'cle', max: 60, required: true }), new NumberField({ name: 'rev', onlyInt: true }), new TextField({ name: 'donnees', max: 4000000, required: true })], ['CREATE INDEX idx_versions ON versions (joueur, cle, rev)'])
  faire('images', [new TextField({ name: 'cle', max: 60, required: true }), new TextField({ name: 'donnees', max: 600000, required: true })], ['CREATE UNIQUE INDEX idx_images ON images (joueur, cle)'])
}, (app) => { for (const n of ['images', 'versions', 'parties']) app.delete(app.findCollectionByNameOrId(n)) })
