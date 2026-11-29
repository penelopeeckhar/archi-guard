# Architecture — site communautaire vadtd

Application web publique avec comptes utilisateurs, communauté et chat avec des personnages animés par un LLM.
Le front statique est hébergé sur Cloudflare Pages ; le serveur Node.js/Express tourne dans un conteneur Docker avec une base SQLite.

## Authentification et accès
- Les mots de passe font 10 à 128 caractères et sont hachés avec scrypt (N=32768) et un sel.
- La MFA TOTP avec 10 codes de secours est obligatoire pour l'administrateur : le serveur refuse les outils admin sans MFA.
- Les sessions utilisent un jeton aléatoire de 256 bits dans un cookie HttpOnly et SameSite=Lax ; seule l'empreinte SHA-256 est stockée. Une session dure 1 jour ou 30 jours et peut être révoquée sur tous les appareils.
- Le rôle admin est donné uniquement en ligne de commande sur le serveur, jamais depuis le site : une session admin volée ne peut pas créer d'autres admins.
- Le rôle est relu dans la base à chaque requête côté serveur ; un client ne peut modifier que son propre contenu (moindre privilège, RBAC).
- Le compte est verrouillé 15 minutes après 5 échecs, avec 20 tentatives maximum par IP toutes les 15 minutes (limite de débit).

## Données et protection
- Toutes les requêtes SQL sont préparées ; les entrées ont une longueur maximale et le contenu est du texte brut affiché avec textContent, avec une CSP sans script inline.
- Le contrôle de l'en-tête Origin, Sec-Fetch-Site et SameSite=Lax protègent contre le CSRF.
- Le trafic passe en HTTPS avec HSTS en production.
- Les secrets MFA sont chiffrés en AES-256-GCM ; les secrets restent dans server/.env, hors de Git (gitignore).
- Les photos sont ré-encodées en WebP 256x256, avec un nom aléatoire et l'en-tête nosniff.
- Le serveur n'appelle que Google, Facebook et le fournisseur de LLM, à des adresses fixes ; il n'existe pas d'URL fournie par l'utilisateur.
- Données personnelles : e-mail et adresse IP ; minimisation, export JSON et suppression du compte en cascade ; conformité RGPD et loi 09-08 (déclaration CNDP prévue).

## Exploitation
- Le journal d'audit enregistre connexions, échecs, verrouillages, MFA et modération, conservé 180 jours.
- Un tableau de bord administrateur affiche 8 KPI et 11 KRI avec seuils (échecs de connexion, credential stuffing, pics de trafic) et des alertes e-mail sont envoyées.
- Les sauvegardes sont des instantanés chiffrés envoyés toutes les 2 minutes dans un dépôt privé ; la restauration a été testée avec succès.
- Un plan de réponse aux incidents, un BIA et un PCA/PRA sont documentés, avec objectifs RTO et RPO.
- Les dépendances sont verrouillées (package-lock.json) et vérifiées avec npm audit tous les mois.
- Helmet applique les en-têtes de sécurité ; le dossier server/ n'est jamais servi.
- Un registre de 14 risques (probabilité x impact, risque résiduel) guide les choix de conception.

## Chat IA
- Le chat est réservé aux membres connectés ; le prompt système et le persona restent côté serveur et la clé d'API n'est jamais envoyée au navigateur.
- Un quota quotidien par compte limite la consommation du modèle ; les réponses sont affichées en texte brut.
- Le modèle n'a accès à aucun outil : il ne fait que générer du texte.

## Flux

| Source | Destination | Protocole | Chiffré | Authentifié | Données |
|---|---|---|---|---|---|
| Navigateur | Cloudflare Pages | HTTPS | oui | non | pages statiques |
| Navigateur | Serveur API | HTTPS | oui | oui | comptes, messages |
| Serveur API | Base SQLite | fichier local | non | non | données applicatives |
| Serveur API | Fournisseur LLM | HTTPS | oui | oui | messages du chat |
| Serveur API | Dépôt de sauvegarde | HTTPS | oui | oui | instantané chiffré |
