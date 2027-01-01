# Comptes du jeu

PocketBase : connexion par code envoyé par e-mail, parties en ligne, anciennes versions (30 par partie), petites images.
Le jeu marche sans lui : si ce serveur est coupé, tout reste sur l'appareil.

- Coolify : ce dépôt, dossier `/serveur`, Dockerfile, port 8090, volume persistant sur `/pb/pb_data` (à ne jamais supprimer).
- Variables : `MAIL_FROM`, puis `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` (ou `RESEND_API_KEY` seul). Facultatif : `PB_ADMIN_EMAIL`, `PB_ADMIN_PASSWORD`, `ORIGINES`.
- `GOOGLE_CLIENT_ID` : montre « Continuer avec Google ». Identifiant public du projet Google « Cat Influencer Life », retour sur `https://cat.garylegrill.com/`. Pas de secret à mettre.
- `COMPTE_ANDROID=1` montre le compte dans l'app Android. À mettre seulement après avoir mis à jour les déclarations Google Play (sécurité des données, création et suppression de compte).
- Aucun secret dans ce dossier : le dépôt est public.
- Essais : `python serveur/essais.py` avec un PocketBase local.
