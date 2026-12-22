# Revue d'architecture — boutique-faible

*Généré le 2026-12-22 — mode **offline** — 37 contrôles applicables (23 non applicables) — recherche : BM25.*

> Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. **Il ne remplace pas la décision de l'architecte.**

## 1. Synthèse

- Couverture documentée (point abordé dans le dossier) : **0/37 (0 %)** — cela ne prouve ni la qualité ni la justification du choix
- Partiel : 2 — Lacunes déclarées : 12 — Non précisé : 23

**À traiter en priorité :** AG-01 Authentification forte (MFA) (lacune déclarée) ; AG-02 Stockage sécurisé des mots de passe (lacune déclarée) ; AG-04 Contrôle d'accès et moindre privilège (lacune déclarée) ; AG-05 Séparation et protection des fonctions d'administration (lacune déclarée) ; AG-06 Validation des entrées et prévention des injections (lacune déclarée)

## 2. Matrice de flux

| Flux | Protocole | Chiffré | Authentifié | Constat |
|---|---|---|---|---|
| Navigateur → Serveur web | HTTP | non | non | **Élevé** : flux non chiffré; **Moyen** : flux non authentifié |
| Serveur web → Base MySQL | MySQL | non | oui | **Élevé** : flux non chiffré |
| Serveur web → Passerelle de paiement | HTTPS | oui | oui | RAS |

## 3. Matrice de conformité

| ID | Contrôle | Références | État | Preuve dans le dossier | Confiance |
|---|---|---|---|---|---|
| AG-01 | Authentification forte (MFA) | OWASP A07:2021, CIS Controls v8 §5, ISO 27001 A.8.5 / ISO 27002 §8.5, NIS2 art. 21(2)(j), OWASP ASVS (authentification) | 🔴 Lacune déclarée | « Il n'y a pas de MFA, y compris pour l'administrateur. » | basse |
| AG-02 | Stockage sécurisé des mots de passe | OWASP A02:2021, OWASP A07:2021, OWASP ASVS (authentification) | 🔴 Lacune déclarée | « Les clients se connectent avec un e-mail et un mot de passe stockés en MD5 dans la base. » | moyenne |
| AG-04 | Contrôle d'accès et moindre privilège | OWASP A01:2021, CIS Controls v8 §6, ISO 27001 A.5.15 / ISO 27002 §5.15, ISO 27001 A.8.3 / ISO 27002 §8.3, OWASP ASVS (contrôle d'accès) | 🔴 Lacune déclarée | « Les rôles sont gérés dans le navigateur : un champ « role » est envoyé avec chaque requête. » | moyenne |
| AG-05 | Séparation et protection des fonctions d'administration | OWASP A01:2021, OWASP A04:2021 | 🔴 Lacune déclarée | « Il n'y a pas de MFA, y compris pour l'administrateur. » | basse |
| AG-06 | Validation des entrées et prévention des injections | OWASP A03:2021, CIS Controls v8 §16, OWASP ASVS (validation, assainissement) | 🔴 Lacune déclarée | « Les requêtes SQL sont construites par concaténation de chaînes. » | moyenne |
| AG-07 | Sortie sûre (XSS) et politique CSP | OWASP A03:2021, OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-08 | Protection CSRF | OWASP A01:2021, OWASP A04:2021 | ⚪ Non précisé | — | basse |
| AG-09 | Chiffrement des flux (TLS) | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 / ISO 27002 §8.24, NIS2 art. 21(2)(j), OWASP ASVS (communications) | 🔴 Lacune déclarée | « Le site est servi en HTTP ; » | moyenne |
| AG-10 | Chiffrement des données au repos | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 / ISO 27002 §8.24, OWASP ASVS (protection des données) | ⚪ Non précisé | — | basse |
| AG-11 | Gestion des secrets | OWASP A05:2021, OWASP A02:2021 | 🔴 Lacune déclarée | « Les identifiants de la base sont dans le fichier config.php versionné dans Git. » | moyenne |
| AG-12 | Journalisation et audit | OWASP A09:2021, CIS Controls v8 §8, ISO 27001 A.8.15 / ISO 27002 §8.15, OWASP ASVS (erreurs et journalisation) | 🔴 Lacune déclarée | « Les journaux sont écrits sur le serveur, sans conservation définie. » | basse |
| AG-13 | Supervision, détection et indicateurs | OWASP A09:2021, CIS Controls v8 §13, ISO 27001 A.8.16 / ISO 27002 §8.16 | ⚪ Non précisé | — | basse |
| AG-14 | Limitation de débit et résistance au déni de service | OWASP A04:2021, OWASP A05:2021, OWASP ASVS (logique métier) | ⚪ Non précisé | — | basse |
| AG-15 | Configuration sécurisée et durcissement | OWASP A05:2021, CIS Controls v8 §4, OWASP ASVS (configuration), ISO 27002 §8.9 | ⚪ Non précisé | — | basse |
| AG-16 | Gestion des composants vulnérables | OWASP A06:2021, CIS Controls v8 §7, ISO 27001 A.8.8 / ISO 27002 §8.8 | ⚪ Non précisé | — | basse |
| AG-18 | Sauvegarde et restauration testée | CIS Controls v8 §11, ISO 27001 A.8.13 / ISO 27002 §8.13 | 🟡 Partiel | « Une sauvegarde de la base est faite à la main de temps en temps. » | basse |
| AG-19 | Plan de réponse aux incidents et de continuité | CIS Controls v8 §17, ISO/IEC 27001, ISO 27001 A.5.24–A.5.26, NIS2 art. 21(2)(b)(c) | ⚪ Non précisé | — | basse |
| AG-22 | Protection des données personnelles | RGPD, Loi 09-08, CIS Controls v8 §3, RGPD art. 5 et 32 | 🔴 Lacune déclarée | « Les commandes et adresses des clients (données personnelles) sont conservées sans limite de durée. » | moyenne |
| AG-23 | Analyse de risques et modélisation des menaces | OWASP A04:2021, ISO/IEC 27001, MITRE ATT&CK, NIS2 art. 21(2)(a) | ⚪ Non précisé | — | basse |
| AG-24 | Traitement sûr des fichiers téléversés | OWASP A04:2021, OWASP A08:2021, OWASP ASVS (fichiers et ressources) | 🔴 Lacune déclarée | « Les clients peuvent téléverser une photo de profil, enregistrée telle quelle. » | moyenne |
| AG-29 | Minimisation et durée de conservation | RGPD art. 5(1)(c) et (e), Loi 09-08 | 🔴 Lacune déclarée | « Les commandes et adresses des clients (données personnelles) sont conservées sans limite de durée. » | moyenne |
| AG-30 | Droits des personnes (accès, export, effacement) | RGPD art. 15 à 20, Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-31 | Notification des violations de données | RGPD art. 33 et 34, Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-32 | Protection dès la conception et analyse d'impact (AIPD) | RGPD art. 25 et 35 | ⚪ Non précisé | — | basse |
| AG-33 | Sous-traitants et transferts hors UE | RGPD art. 28 et 44 à 46, ISO 27001 A.5.23 / ISO 27002 §5.23 | ⚪ Non précisé | — | basse |
| AG-34 | Gestion des fournisseurs et services cloud | ISO 27001 A.5.19 à A.5.23, NIS2 art. 21(2)(d) | 🟡 Partiel | « Un serveur PHP et une base MySQL sont hébergés chez un prestataire. » | basse |
| AG-35 | Politique cryptographique et gestion des clés | ISO 27001 A.8.24 / ISO 27002 §8.24, OWASP A02:2021, NIS2 art. 21(2)(h) | 🔴 Lacune déclarée | « Les clients se connectent avec un e-mail et un mot de passe stockés en MD5 dans la base. » | moyenne |
| AG-36 | Continuité d'activité : impact, RTO et RPO | ISO 27001 A.5.30 / ISO 27002 §5.30, CIS Controls v8 §11 | ⚪ Non précisé | — | basse |
| AG-37 | Revue périodique des accès et départs | ISO 27001 A.5.18 / ISO 27002 §5.18, CIS Controls v8 §5, NIS2 art. 21(2)(i) | ⚪ Non précisé | — | basse |
| AG-38 | Développement sécurisé et revue de code | ISO 27001 A.8.28 et A.8.29, OWASP A04:2021, NIS2 art. 21(2)(e) | ⚪ Non précisé | — | basse |
| AG-43 | Politique de sécurité, rôles et responsabilités | NIS2 art. 21(2)(a), ISO 27002 §5.1 et §5.2, ISO 27001 clause 5 | ⚪ Non précisé | — | basse |
| AG-44 | Sensibilisation et formation à la sécurité | NIS2 art. 21(2)(g), ISO 27002 §6.3 | ⚪ Non précisé | — | basse |
| AG-45 | Évaluation de l'efficacité des mesures de sécurité | NIS2 art. 21(2)(f), ISO 27002 §5.35 et §5.36 | ⚪ Non précisé | — | basse |
| AG-46 | Inventaire des actifs et classification des données | ISO 27002 §5.9 et §5.12, CIS Controls v8 §1 et §3, NIS2 art. 21(2)(i) | ⚪ Non précisé | — | basse |
| AG-47 | Séparation des environnements et gestion des changements | ISO 27002 §8.31 et §8.32 | ⚪ Non précisé | — | basse |
| AG-49 | Gestion des erreurs et fuite d'information | OWASP ASVS (erreurs et journalisation), OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-50 | Logique métier et résistance à l'abus | OWASP ASVS (logique métier), OWASP API Top 10 | ⚪ Non précisé | — | basse |

## 4. Questions pour la revue et alternatives

### AG-01 — Authentification forte (MFA) (lacune déclarée)

**Question :** Quels comptes sont protégés par MFA, et que se passe-t-il si le second facteur est perdu ou volé ?

*Constat :* Le texte décrit une absence ou une limite sur ce point.

- **MFA TOTP + codes de secours** — simple et sans coût, mais exige une procédure de récupération
- **Clés FIDO2/WebAuthn** — résistantes au phishing, mais nécessitent du matériel ou des appareils compatibles

*Origine : base de références.*

### AG-02 — Stockage sécurisé des mots de passe (lacune déclarée)

**Question :** Comment les mots de passe sont-ils hachés (algorithme, sel, coût) ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Argon2id** — recommandé aujourd'hui, mais bibliothèque native à maintenir
- **scrypt/bcrypt** — disponibles partout, paramètres de coût à réviser régulièrement

*Origine : base de références.*

### AG-04 — Contrôle d'accès et moindre privilège (lacune déclarée)

**Question :** Où l'autorisation est-elle vérifiée (côté serveur ?) et comment les droits sont-ils limités au strict nécessaire ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **RBAC** — simple à auditer, mais peut devenir rigide
- **ABAC / politiques** — plus fin, mais plus complexe à justifier et tester

*Origine : base de références.*

### AG-05 — Séparation et protection des fonctions d'administration (lacune déclarée)

**Question :** Comment un compte devient-il administrateur, et qu'est-ce qui empêche une session admin volée de créer d'autres admins ?

*Constat :* Le texte décrit une absence ou une limite sur ce point.

- **Attribution en ligne de commande sur le serveur** — réduit la surface d'attaque, mais demande un accès serveur
- **Approbation à deux personnes** — robuste, mais lourd pour une petite équipe

*Origine : base de références.*

### AG-06 — Validation des entrées et prévention des injections (lacune déclarée)

**Question :** Comment les entrées sont-elles validées et comment les requêtes de base de données sont-elles construites ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Requêtes préparées + schéma de validation** — protection de référence, discipline nécessaire partout
- **ORM** — réduit les erreurs, mais n'exempte pas des requêtes brutes

*Origine : base de références.*

### AG-09 — Chiffrement des flux (TLS) (lacune déclarée)

**Question :** Quels flux sont chiffrés, avec quelle version de TLS, et lesquels ne le sont pas ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **TLS 1.2+ avec HSTS** — standard, certificats à renouveler
- **mTLS entre services** — authentifie aussi les services, gestion des certificats plus lourde

*Origine : base de références.*

### AG-11 — Gestion des secrets (lacune déclarée)

**Question :** Où sont stockés les secrets (clés d'API, mots de passe), qui y a accès et comment détecte-t-on une fuite ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Gestionnaire de secrets (Vault, cloud)** — rotation et audit, dépendance supplémentaire
- **Variables d'environnement + détection (Gitleaks)** — simple, repose sur l'hygiène des opérations

*Origine : base de références.*

### AG-12 — Journalisation et audit (lacune déclarée)

**Question :** Quels événements sont journalisés, où, avec quelle durée de conservation et quelle protection d'intégrité ?

*Constat :* Le texte décrit une absence ou une limite sur ce point.

- **Journal d'audit applicatif en base** — simple, limité en volume et en intégrité
- **Centralisation SIEM (ELK, Wazuh)** — corrélation et rétention robustes, plus de maintenance

*Origine : base de références.*

### AG-22 — Protection des données personnelles (lacune déclarée)

**Question :** Quelles données personnelles sont collectées, pourquoi, combien de temps, et comment une personne exerce-t-elle ses droits ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Minimisation + export/suppression en libre-service** — réduit le risque et la charge, développement à prévoir
- **Traitement manuel des demandes** — rapide au départ, ne passe pas à l'échelle

*Origine : base de références.*

### AG-24 — Traitement sûr des fichiers téléversés (lacune déclarée)

**Question :** Que devient un fichier malveillant envoyé comme photo ou pièce jointe ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Ré-encodage des images** — supprime le contenu actif et les métadonnées, ne couvre que les images
- **Analyse + exécution en sandbox** — couvre plus de types, coûteux à opérer

*Origine : base de références.*

### AG-29 — Minimisation et durée de conservation (lacune déclarée)

**Question :** Quelles données sont réellement nécessaires, et que devient chaque donnée après la durée prévue ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **Durée par catégorie de données + purge automatique** — conforme et mesurable, demande un job planifié et des tests
- **Conservation tant que le compte existe** — simple, mais difficile à justifier pour les données inactives

*Origine : base de références.*

### AG-35 — Politique cryptographique et gestion des clés (lacune déclarée)

**Question :** Quels algorithmes et quelles clés, où sont-elles stockées, qui peut les lire, et comment les renouvelle-t-on après une fuite ?

*Constat :* Le texte décrit une pratique contraire à l'exigence.

- **KMS ou coffre de secrets avec rotation planifiée** — limite l'exposition, ajoute une dépendance
- **Clé unique dans l'environnement** — simple, rotation et révocation difficiles

*Origine : base de références.*

### AG-18 — Sauvegarde et restauration testée (partiel)

**Question :** Quelle perte de données maximale est acceptable (RPO), en combien de temps repart-on (RTO) et la restauration a-t-elle été testée ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Instantanés fréquents chiffrés hors site** — RPO faible, coût de stockage et clé à protéger
- **Sauvegarde quotidienne classique** — simple, RPO de 24 h

*Origine : base de références.*

### AG-34 — Gestion des fournisseurs et services cloud (partiel)

**Question :** Que se passe-t-il si un fournisseur est compromis ou s'arrête, et comment sa sécurité est-elle évaluée ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Évaluation annuelle + plan de sortie** — réduit la dépendance, demande du suivi
- **Confiance basée sur la réputation** — aucun coût, aucune preuve en cas d'incident

*Origine : base de références.*

### AG-07 — Sortie sûre (XSS) et politique CSP (non précisé)

**Question :** Comment le contenu fourni par les utilisateurs est-il affiché, et quelle politique CSP s'applique ?

*Constat :* Le texte ne mentionne pas ce point.

- **Texte brut + CSP sans script inline** — XSS très improbable, mais limite les contenus riches
- **Assainissement HTML (liste blanche)** — autorise le contenu riche, mais dépend de la bibliothèque et de sa mise à jour

*Origine : base de références.*

### AG-08 — Protection CSRF (non précisé)

**Question :** Quelle protection empêche un site tiers de déclencher une action au nom d'un utilisateur connecté ?

*Constat :* Le texte ne mentionne pas ce point.

- **SameSite + contrôle de l'en-tête Origin** — léger, repose sur les navigateurs modernes
- **Jeton anti-CSRF** — protection explicite, état ou signature à gérer

*Origine : base de références.*

### AG-10 — Chiffrement des données au repos (non précisé)

**Question :** Quelles données sont chiffrées au repos, avec quelle clé, et où est stockée cette clé ?

*Constat :* Le texte ne mentionne pas ce point.

- **Chiffrement applicatif des champs sensibles (AES-GCM)** — granulaire, clés à protéger et à sauvegarder
- **Chiffrement du volume/disque** — transparent, ne protège pas contre un accès applicatif

*Origine : base de références.*

### AG-13 — Supervision, détection et indicateurs (non précisé)

**Question :** Comment saura-t-on qu'une attaque est en cours, avec quels seuils et qui est alerté ?

*Constat :* Le texte ne mentionne pas ce point.

- **Tableau de bord KRI à seuils** — visibilité immédiate, nécessite un relecteur humain
- **SIEM avec règles de corrélation** — détection automatisée, coût d'exploitation

*Origine : base de références.*

### AG-14 — Limitation de débit et résistance au déni de service (non précisé)

**Question :** Que se passe-t-il si un attaquant envoie 10 000 requêtes par minute ? Où les limites sont-elles appliquées ?

*Constat :* Le texte ne mentionne pas ce point.

- **Limites applicatives par IP et par compte** — faciles à mettre en place, perdues au redémarrage si en mémoire
- **CDN/WAF en frontal** — absorbe le volume avant le serveur, dépendance à un tiers

*Origine : base de références.*

### AG-15 — Configuration sécurisée et durcissement (non précisé)

**Question :** Quelles mesures de durcissement sont appliquées et comment vérifie-t-on qu'elles le restent ?

*Constat :* Le texte ne mentionne pas ce point.

- **Audit CIS automatisé (kube-bench, Lynis)** — vérifiable et répétable, quelques écarts à justifier
- **Images minimales (distroless)** — réduit la surface d'attaque, débogage plus difficile

*Origine : base de références.*

### AG-16 — Gestion des composants vulnérables (non précisé)

**Question :** Comment les dépendances vulnérables sont-elles détectées et corrigées, à quelle fréquence ?

*Constat :* Le texte ne mentionne pas ce point.

- **Analyse SCA dans le CI (Trivy, npm audit)** — détection à chaque changement, bruit possible
- **Mises à jour automatiques (Dependabot/Renovate)** — correctifs rapides, revue nécessaire

*Origine : base de références.*

### AG-19 — Plan de réponse aux incidents et de continuité (non précisé)

**Question :** Qui fait quoi, dans quel ordre, en cas de compromission, et qui prévient les personnes concernées et l'autorité ?

*Constat :* Le texte ne mentionne pas ce point.

- **Runbook par scénario (admin volé, fuite de base…)** — actionnable, à tester par exercice
- **Procédure générique unique** — rapide à écrire, trop vague en situation réelle

*Origine : base de références.*

### AG-23 — Analyse de risques et modélisation des menaces (non précisé)

**Question :** Quels scénarios d'attaque ont guidé la conception, et quels risques sont acceptés explicitement ?

*Constat :* Le texte ne mentionne pas ce point.

- **Registre des risques (probabilité × impact)** — lisible, subjectif
- **STRIDE par flux de données** — systématique, plus long à produire

*Origine : base de références.*

### AG-30 — Droits des personnes (accès, export, effacement) (non précisé)

**Question :** Comment une personne obtient-elle ses données ou leur suppression, en combien de temps, et qu'advient-il des sauvegardes ?

*Constat :* Le texte ne mentionne pas ce point.

- **Export et suppression en libre-service** — rapide pour l'utilisateur, nécessite de traiter aussi sauvegardes et journaux
- **Demande par e-mail traitée à la main** — peu de développement, charge et délai à maîtriser

*Origine : base de références.*

### AG-31 — Notification des violations de données (non précisé)

**Question :** Qui décide qu'une fuite est notifiable, qui prévient l'autorité, et avec quelles informations sous 72 h ?

*Constat :* Le texte ne mentionne pas ce point.

- **Procédure de crise avec modèle de notification prêt** — délai tenu, à tester par exercice
- **Traitement au cas par cas** — souple, risque de dépasser le délai

*Origine : base de références.*

### AG-32 — Protection dès la conception et analyse d'impact (AIPD) (non précisé)

**Question :** Quelle analyse de risque vie privée a été faite, et quelles données pourraient être pseudonymisées ou supprimées ?

*Constat :* Le texte ne mentionne pas ce point.

- **AIPD légère + pseudonymisation des identifiants** — réduit l'impact d'une fuite, ajoute un travail de conception
- **Traitement sans analyse formelle** — aucun coût initial, risque de non-conformité

*Origine : base de références.*

### AG-33 — Sous-traitants et transferts hors UE (non précisé)

**Question :** Quelles données quittent le système vers quels prestataires, dans quel pays, et sous quel contrat ?

*Constat :* Le texte ne mentionne pas ce point.

- **Prestataires hébergés dans l'UE avec contrat de sous-traitance** — simplifie la conformité, choix de fournisseurs réduit
- **Fournisseur hors UE avec clauses contractuelles types** — accès à plus d'offres, analyse de transfert à documenter

*Origine : base de références.*

### AG-36 — Continuité d'activité : impact, RTO et RPO (non précisé)

**Question :** Combien de temps le service peut-il être arrêté, combien de données peut-on perdre, et le plan de reprise a-t-il été testé ?

*Constat :* Le texte ne mentionne pas ce point.

- **BIA + RTO/RPO par service + test de restauration** — objectifs mesurables, effort de documentation
- **Reprise au mieux sans objectif chiffré** — rien à maintenir, aucune garantie

*Origine : base de références.*

### AG-37 — Revue périodique des accès et départs (non précisé)

**Question :** Qui vérifie régulièrement qui a accès à quoi, et que devient un compte administrateur quand une personne part ?

*Constat :* Le texte ne mentionne pas ce point.

- **Revue trimestrielle + désactivation automatique des comptes inactifs** — limite les comptes oubliés, demande un outil ou un script
- **Suppression au cas par cas** — peu de travail, oublis fréquents

*Origine : base de références.*

### AG-38 — Développement sécurisé et revue de code (non précisé)

**Question :** Quels contrôles automatiques et humains passent avant la mise en production ?

*Constat :* Le texte ne mentionne pas ce point.

- **SAST + analyse de dépendances en CI, revue obligatoire** — détecte tôt, demande de traiter les faux positifs
- **Tests manuels avant livraison** — souple, peu reproductible

*Origine : base de références.*

### AG-43 — Politique de sécurité, rôles et responsabilités (non précisé)

**Question :** Qui est responsable de la sécurité de ce système, et quelle politique approuvée s'applique ?

*Constat :* Le texte ne mentionne pas ce point.

- **Politique courte approuvée + rôles nommés** — simple à maintenir, doit être connue et appliquée
- **Règles implicites dans l'équipe** — aucun document, aucune preuve en audit

*Origine : base de références.*

### AG-44 — Sensibilisation et formation à la sécurité (non précisé)

**Question :** Comment les utilisateurs et administrateurs apprennent-ils à reconnaître et signaler une attaque ?

*Constat :* Le texte ne mentionne pas ce point.

- **Sensibilisation annuelle + campagne de phishing simulé** — mesurable, demande un suivi des résultats
- **Charte lue à l'arrivée** — peu coûteux, peu efficace dans le temps

*Origine : base de références.*

### AG-45 — Évaluation de l'efficacité des mesures de sécurité (non précisé)

**Question :** Comment sait-on que les mesures fonctionnent, et qui suit la correction des écarts ?

*Constat :* Le texte ne mentionne pas ce point.

- **Audit annuel + indicateurs KPI/KRI + plan d'actions** — preuve continue, demande du temps
- **Contrôle ponctuel avant la mise en production** — rapide, la dérive n'est pas détectée

*Origine : base de références.*

### AG-46 — Inventaire des actifs et classification des données (non précisé)

**Question :** Quels sont les actifs et les données du système, qui en est responsable, et quel est leur niveau de sensibilité ?

*Constat :* Le texte ne mentionne pas ce point.

- **Inventaire maintenu + 3 niveaux de classification** — base des mesures proportionnées, effort de mise à jour
- **Connaissance informelle de l'équipe** — aucun coût, angles morts après un départ

*Origine : base de références.*

### AG-47 — Séparation des environnements et gestion des changements (non précisé)

**Question :** Où sont testés les changements, avec quelles données, et qui les valide avant la production ?

*Constat :* Le texte ne mentionne pas ce point.

- **Environnement de préproduction + données fictives + validation** — réduit les incidents, demande une infrastructure de plus
- **Tests directement en production** — rapide, risque pour les données et la disponibilité

*Origine : base de références.*

### AG-49 — Gestion des erreurs et fuite d'information (non précisé)

**Question :** Que voit un utilisateur quand une erreur se produit, et où sont les détails techniques ?

*Constat :* Le texte ne mentionne pas ce point.

- **Message générique + identifiant de corrélation + détails dans les journaux** — aucune fuite, demande un middleware d'erreurs
- **Erreurs détaillées affichées** — pratique en développement, révèle la structure interne

*Origine : base de références.*

### AG-50 — Logique métier et résistance à l'abus (non précisé)

**Question :** Quelles règles métier un attaquant pourrait-il contourner en rejouant ou en réordonnant les requêtes ?

*Constat :* Le texte ne mentionne pas ce point.

- **Règles vérifiées côté serveur + limites par utilisateur** — bloque l'abus, à tester par cas d'usage
- **Contrôles dans l'interface seulement** — simple, contournable par un script

*Origine : base de références.*

## 5. Décisions humaines

| Point | Décision (retenue / écartée / risque accepté) | Responsable | Date | Justification |
|---|---|---|---|---|
| AG-01 | | | | |
| AG-02 | | | | |
| AG-04 | | | | |
| AG-05 | | | | |
| AG-06 | | | | |
| AG-09 | | | | |
| AG-11 | | | | |
| AG-12 | | | | |

## 6. Limites de confiance

- **Le rapport ne juge que le texte fourni** : un contrôle « Non précisé » n'est pas forcément absent, il n'est pas documenté.
- Mode **offline** : détection par motifs et mots-clés, sensible à la formulation (faux négatifs possibles, négations simples seulement).
- Mode **llm** : chaque citation est vérifiée dans le dossier ; une citation introuvable rétrograde la conclusion en « Non précisé ».
- La base de références (OWASP Top 10 2021, OWASP LLM, CIS Controls v8, ISO/IEC 27001:2022 Annexe A, RGPD, MITRE ATLAS, EU AI Act, NIST AI RMF, ISO/IEC 42001) est un échantillon ciblé, pas un référentiel exhaustif.
- Les alternatives proposées sont des pistes argumentées à discuter, pas des recommandations.

## 7. Trace d'exécution des agents

| Agent | Durée (ms) | Détail |
|---|---|---|
| Extractor | 4.7 | sentences = 16, flows = 3, injections = 0, masked = 0 |
| Retrieval | 0.2 | controls = 37, method = BM25 |
| Judge | 7.1 | verdicts = 37 |
| Verifier | 0.2 | corrected = 0 |
| Challenger | 0.0 | challenges = 37 |
