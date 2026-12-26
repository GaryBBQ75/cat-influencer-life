# Cat Influencer Life

Jeu de chats. Tout le jeu est dans `www/index.html` (un seul fichier). La créatrice décrit ce qu'elle veut, Claude s'occupe du reste.
En ligne : https://cat.garylegrill.com (GitHub Pages). L'app Android (dossier `android/`) ouvre cette adresse, donc elle se met à jour toute seule.

## Avec la créatrice
- Parler français, simplement, sans mots techniques. Elle n'a jamais à toucher à GitHub.
- Quand elle demande un changement : récupérer la dernière version de `main`, modifier `www/index.html`, lancer `python tests/controle.py`, envoyer sur `main`, attendre que « Mise en ligne » soit verte, puis lui dire que c'est en ligne et quoi essayer.
- Si un contrôle échoue, réparer avant d'envoyer. Ne jamais supprimer un contrôle pour que ça passe.
- « Reviens en arrière » : annuler le dernier changement avec `git revert`, jamais en réécrivant l'historique.
- Demander d'abord à Gary pour : publicité, achats, comptes, messagerie entre vrais joueurs, collecte d'informations, liens vers d'autres sites, tout ce qui touche à `android/` ou `.github/`.

## Ce dépôt est public
- Ne jamais y écrire d'information personnelle (prénom, nom, âge, école), une photo réelle ou une vraie partie. Pareil dans les messages de commit. `tests/partie-temoin.json` est une fausse partie.

## Les parties sauvegardées : ne jamais les casser
- Elles sont dans le navigateur de chaque joueur (localStorage), pas ici. Clés : `chat-1` (première partie), `chat-1-2`, `-3`… (autres joueurs), `chat-parties`, `chat-qui`, `chat-courrier`.
- Les grandes images nettes des photos sont à part (base `chat-photos` du navigateur) ; la partie garde toujours la petite, qui suffit si la grande manque.
- Ne jamais renommer ces clés ni les vider. Une nouvelle donnée a une valeur par défaut dans `fresh()` ; un changement de format passe par une étape dans `load()` avec un numéro `v` plus grand.
- Garder le bouton « Mes sauvegardes » et pouvoir toujours relire les anciennes copies (le contrôle le vérifie).
- Changer l'adresse du jeu fait repartir de zéro.
- Pas de police, image ou programme chargé depuis un autre site : tout reste dans `www/`.
