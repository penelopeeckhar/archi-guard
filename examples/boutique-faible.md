# Architecture — boutique en ligne (exemple volontairement fragile)

Application web de vente avec comptes clients et paiement. Un serveur PHP et une base MySQL sont hébergés chez un prestataire.

- Les clients se connectent avec un e-mail et un mot de passe stockés en MD5 dans la base.
- Il n'y a pas de MFA, y compris pour l'administrateur.
- Les rôles sont gérés dans le navigateur : un champ « role » est envoyé avec chaque requête.
- Les requêtes SQL sont construites par concaténation de chaînes.
- Le site est servi en HTTP ; le certificat TLS est prévu plus tard.
- Les identifiants de la base sont dans le fichier config.php versionné dans Git.
- Les commandes et adresses des clients (données personnelles) sont conservées sans limite de durée.
- Les journaux sont écrits sur le serveur, sans conservation définie.
- Une sauvegarde de la base est faite à la main de temps en temps.
- Les clients peuvent téléverser une photo de profil, enregistrée telle quelle.

## Flux

| Source | Destination | Protocole | Chiffré | Authentifié | Données |
|---|---|---|---|---|---|
| Navigateur | Serveur web | HTTP | non | non | comptes, commandes |
| Serveur web | Base MySQL | MySQL | non | oui | commandes, adresses |
| Serveur web | Passerelle de paiement | HTTPS | oui | oui | paiements |
