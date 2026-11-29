# Revue d'architecture — vadtd

*Généré le 2026-11-29 — mode **llm** — 41 contrôles applicables (0 non applicables) — recherche : BM25.*

> Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. **Il ne remplace pas la décision de l'architecte.**

## 1. Synthèse

- Couverture documentée (point abordé dans le dossier) : **0/41 (0 %)** — cela ne prouve ni la qualité ni la justification du choix
- Partiel : 0 — Lacunes déclarées : 0 — Non précisé : 41

**À traiter en priorité :** AG-01 Authentification forte (MFA) (non précisé) ; AG-02 Stockage sécurisé des mots de passe (non précisé) ; AG-03 Gestion des sessions (non précisé) ; AG-04 Contrôle d'accès et moindre privilège (non précisé) ; AG-05 Séparation et protection des fonctions d'administration (non précisé)

## 2. Matrice de flux

| Flux | Protocole | Chiffré | Authentifié | Constat |
|---|---|---|---|---|
| Navigateur → Cloudflare Pages | HTTPS | oui | non | **Moyen** : flux non authentifié |
| Navigateur → Serveur API | HTTPS | oui | oui | RAS |
| Serveur API → Base SQLite | fichier local | non | non | **Élevé** : flux non chiffré; **Moyen** : flux non authentifié |
| Serveur API → Fournisseur LLM | HTTPS | oui | oui | RAS |
| Serveur API → Dépôt de sauvegarde | HTTPS | oui | oui | RAS |

## 3. Matrice de conformité

| ID | Contrôle | Références | État | Preuve dans le dossier | Confiance |
|---|---|---|---|---|---|
| AG-01 | Authentification forte (MFA) | OWASP A07:2021, CIS Controls v8 §5, ISO 27001 A.8.5 | ⚪ Non précisé | — | basse |
| AG-02 | Stockage sécurisé des mots de passe | OWASP A02:2021, OWASP A07:2021 | ⚪ Non précisé | — | basse |
| AG-03 | Gestion des sessions | OWASP A07:2021 | ⚪ Non précisé | — | basse |
| AG-04 | Contrôle d'accès et moindre privilège | OWASP A01:2021, CIS Controls v8 §6, ISO 27001 A.5.15, ISO 27001 A.8.3 | ⚪ Non précisé | — | basse |
| AG-05 | Séparation et protection des fonctions d'administration | OWASP A01:2021, OWASP A04:2021 | ⚪ Non précisé | — | basse |
| AG-06 | Validation des entrées et prévention des injections | OWASP A03:2021, CIS Controls v8 §16 | ⚪ Non précisé | — | basse |
| AG-07 | Sortie sûre (XSS) et politique CSP | OWASP A03:2021, OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-08 | Protection CSRF | OWASP A01:2021, OWASP A04:2021 | ⚪ Non précisé | — | basse |
| AG-09 | Chiffrement des flux (TLS) | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 | ⚪ Non précisé | — | basse |
| AG-10 | Chiffrement des données au repos | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 | ⚪ Non précisé | — | basse |
| AG-11 | Gestion des secrets | OWASP A05:2021, OWASP A02:2021 | ⚪ Non précisé | — | basse |
| AG-12 | Journalisation et audit | OWASP A09:2021, CIS Controls v8 §8, ISO 27001 A.8.15 | ⚪ Non précisé | — | basse |
| AG-13 | Supervision, détection et indicateurs | OWASP A09:2021, CIS Controls v8 §13, ISO 27001 A.8.16 | ⚪ Non précisé | — | basse |
| AG-14 | Limitation de débit et résistance au déni de service | OWASP A04:2021, OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-15 | Configuration sécurisée et durcissement | OWASP A05:2021, CIS Controls v8 §4 | ⚪ Non précisé | — | basse |
| AG-16 | Gestion des composants vulnérables | OWASP A06:2021, CIS Controls v8 §7, ISO 27001 A.8.8 | ⚪ Non précisé | — | basse |
| AG-17 | Intégrité de la chaîne de livraison | OWASP A08:2021 | ⚪ Non précisé | — | basse |
| AG-18 | Sauvegarde et restauration testée | CIS Controls v8 §11, ISO 27001 A.8.13 | ⚪ Non précisé | — | basse |
| AG-19 | Plan de réponse aux incidents et de continuité | CIS Controls v8 §17, ISO/IEC 27001, ISO 27001 A.5.24–A.5.26 | ⚪ Non précisé | — | basse |
| AG-20 | Segmentation réseau et refus par défaut | CIS Controls v8 §12, OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-21 | Appels sortants maîtrisés (SSRF) | OWASP A10:2021 | ⚪ Non précisé | — | basse |
| AG-22 | Protection des données personnelles | RGPD, Loi 09-08, CIS Controls v8 §3, RGPD art. 5 et 32 | ⚪ Non précisé | — | basse |
| AG-23 | Analyse de risques et modélisation des menaces | OWASP A04:2021, ISO/IEC 27001, MITRE ATT&CK | ⚪ Non précisé | — | basse |
| AG-24 | Traitement sûr des fichiers téléversés | OWASP A04:2021, OWASP A08:2021 | ⚪ Non précisé | — | basse |
| AG-25 | IA : injection de prompt | OWASP LLM01, MITRE ATLAS AML.T0051 | ⚪ Non précisé | — | basse |
| AG-26 | IA : autonomie et accès aux outils | OWASP LLM06 | ⚪ Non précisé | — | basse |
| AG-27 | IA : fuite d'informations et traitement des sorties | OWASP LLM02, OWASP LLM05 | ⚪ Non précisé | — | basse |
| AG-28 | IA : consommation non bornée | OWASP LLM10 | ⚪ Non précisé | — | basse |
| AG-29 | Minimisation et durée de conservation | RGPD art. 5(1)(c) et (e), Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-30 | Droits des personnes (accès, export, effacement) | RGPD art. 15 à 20, Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-31 | Notification des violations de données | RGPD art. 33 et 34, Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-32 | Protection dès la conception et analyse d'impact (AIPD) | RGPD art. 25 et 35 | ⚪ Non précisé | — | basse |
| AG-33 | Sous-traitants et transferts hors UE | RGPD art. 28 et 44 à 46, ISO 27001 A.5.23 | ⚪ Non précisé | — | basse |
| AG-34 | Gestion des fournisseurs et services cloud | ISO 27001 A.5.19 à A.5.23 | ⚪ Non précisé | — | basse |
| AG-35 | Politique cryptographique et gestion des clés | ISO 27001 A.8.24, OWASP A02:2021 | ⚪ Non précisé | — | basse |
| AG-36 | Continuité d'activité : impact, RTO et RPO | ISO 27001 A.5.30, CIS Controls v8 §11 | ⚪ Non précisé | — | basse |
| AG-37 | Revue périodique des accès et départs | ISO 27001 A.5.18, CIS Controls v8 §5 | ⚪ Non précisé | — | basse |
| AG-38 | Développement sécurisé et revue de code | ISO 27001 A.8.28 et A.8.29, OWASP A04:2021 | ⚪ Non précisé | — | basse |
| AG-39 | IA : empoisonnement des données et chaîne d'approvisionnement du modèle | MITRE ATLAS AML.T0020, MITRE ATLAS AML.T0010 | ⚪ Non précisé | — | basse |
| AG-40 | IA : abus de l'API d'inférence et extraction du modèle | MITRE ATLAS AML.T0024, MITRE ATLAS AML.T0040 | ⚪ Non précisé | — | basse |
| AG-41 | IA : tests adverses et red teaming | MITRE ATLAS AML.T0043, MITRE ATLAS AML.T0051 | ⚪ Non précisé | — | basse |

## 4. Questions pour la revue et alternatives

### AG-01 — Authentification forte (MFA) (non précisé)

**Question :** Quels comptes sont protégés par MFA, et que se passe-t-il si le second facteur est perdu ou volé ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **MFA TOTP + codes de secours** — simple et sans coût, mais exige une procédure de récupération
- **Clés FIDO2/WebAuthn** — résistantes au phishing, mais nécessitent du matériel ou des appareils compatibles

*Origine : base de références.*

### AG-02 — Stockage sécurisé des mots de passe (non précisé)

**Question :** Comment les mots de passe sont-ils hachés (algorithme, sel, coût) ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Argon2id** — recommandé aujourd'hui, mais bibliothèque native à maintenir
- **scrypt/bcrypt** — disponibles partout, paramètres de coût à réviser régulièrement

*Origine : base de références.*

### AG-03 — Gestion des sessions (non précisé)

**Question :** Quelles sont les propriétés des cookies/jetons de session, leur durée et comment révoque-t-on une session volée ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Sessions côté serveur avec empreinte stockée** — révocation immédiate, mais état à stocker
- **JWT courts + refresh** — sans état, mais révocation plus complexe

*Origine : base de références.*

### AG-04 — Contrôle d'accès et moindre privilège (non précisé)

**Question :** Où l'autorisation est-elle vérifiée (côté serveur ?) et comment les droits sont-ils limités au strict nécessaire ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **RBAC** — simple à auditer, mais peut devenir rigide
- **ABAC / politiques** — plus fin, mais plus complexe à justifier et tester

*Origine : base de références.*

### AG-05 — Séparation et protection des fonctions d'administration (non précisé)

**Question :** Comment un compte devient-il administrateur, et qu'est-ce qui empêche une session admin volée de créer d'autres admins ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Attribution en ligne de commande sur le serveur** — réduit la surface d'attaque, mais demande un accès serveur
- **Approbation à deux personnes** — robuste, mais lourd pour une petite équipe

*Origine : base de références.*

### AG-06 — Validation des entrées et prévention des injections (non précisé)

**Question :** Comment les entrées sont-elles validées et comment les requêtes de base de données sont-elles construites ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Requêtes préparées + schéma de validation** — protection de référence, discipline nécessaire partout
- **ORM** — réduit les erreurs, mais n'exempte pas des requêtes brutes

*Origine : base de références.*

### AG-07 — Sortie sûre (XSS) et politique CSP (non précisé)

**Question :** Comment le contenu fourni par les utilisateurs est-il affiché, et quelle politique CSP s'applique ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Texte brut + CSP sans script inline** — XSS très improbable, mais limite les contenus riches
- **Assainissement HTML (liste blanche)** — autorise le contenu riche, mais dépend de la bibliothèque et de sa mise à jour

*Origine : base de références.*

### AG-08 — Protection CSRF (non précisé)

**Question :** Quelle protection empêche un site tiers de déclencher une action au nom d'un utilisateur connecté ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **SameSite + contrôle de l'en-tête Origin** — léger, repose sur les navigateurs modernes
- **Jeton anti-CSRF** — protection explicite, état ou signature à gérer

*Origine : base de références.*

### AG-09 — Chiffrement des flux (TLS) (non précisé)

**Question :** Quels flux sont chiffrés, avec quelle version de TLS, et lesquels ne le sont pas ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **TLS 1.2+ avec HSTS** — standard, certificats à renouveler
- **mTLS entre services** — authentifie aussi les services, gestion des certificats plus lourde

*Origine : base de références.*

### AG-10 — Chiffrement des données au repos (non précisé)

**Question :** Quelles données sont chiffrées au repos, avec quelle clé, et où est stockée cette clé ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Chiffrement applicatif des champs sensibles (AES-GCM)** — granulaire, clés à protéger et à sauvegarder
- **Chiffrement du volume/disque** — transparent, ne protège pas contre un accès applicatif

*Origine : base de références.*

### AG-11 — Gestion des secrets (non précisé)

**Question :** Où sont stockés les secrets (clés d'API, mots de passe), qui y a accès et comment détecte-t-on une fuite ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Gestionnaire de secrets (Vault, cloud)** — rotation et audit, dépendance supplémentaire
- **Variables d'environnement + détection (Gitleaks)** — simple, repose sur l'hygiène des opérations

*Origine : base de références.*

### AG-12 — Journalisation et audit (non précisé)

**Question :** Quels événements sont journalisés, où, avec quelle durée de conservation et quelle protection d'intégrité ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Journal d'audit applicatif en base** — simple, limité en volume et en intégrité
- **Centralisation SIEM (ELK, Wazuh)** — corrélation et rétention robustes, plus de maintenance

*Origine : base de références.*

### AG-13 — Supervision, détection et indicateurs (non précisé)

**Question :** Comment saura-t-on qu'une attaque est en cours, avec quels seuils et qui est alerté ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Tableau de bord KRI à seuils** — visibilité immédiate, nécessite un relecteur humain
- **SIEM avec règles de corrélation** — détection automatisée, coût d'exploitation

*Origine : base de références.*

### AG-14 — Limitation de débit et résistance au déni de service (non précisé)

**Question :** Que se passe-t-il si un attaquant envoie 10 000 requêtes par minute ? Où les limites sont-elles appliquées ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Limites applicatives par IP et par compte** — faciles à mettre en place, perdues au redémarrage si en mémoire
- **CDN/WAF en frontal** — absorbe le volume avant le serveur, dépendance à un tiers

*Origine : base de références.*

### AG-15 — Configuration sécurisée et durcissement (non précisé)

**Question :** Quelles mesures de durcissement sont appliquées et comment vérifie-t-on qu'elles le restent ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Audit CIS automatisé (kube-bench, Lynis)** — vérifiable et répétable, quelques écarts à justifier
- **Images minimales (distroless)** — réduit la surface d'attaque, débogage plus difficile

*Origine : base de références.*

### AG-16 — Gestion des composants vulnérables (non précisé)

**Question :** Comment les dépendances vulnérables sont-elles détectées et corrigées, à quelle fréquence ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Analyse SCA dans le CI (Trivy, npm audit)** — détection à chaque changement, bruit possible
- **Mises à jour automatiques (Dependabot/Renovate)** — correctifs rapides, revue nécessaire

*Origine : base de références.*

### AG-17 — Intégrité de la chaîne de livraison (non précisé)

**Question :** Qu'est-ce qui garantit que ce qui est déployé est bien ce qui a été validé ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Dépendances verrouillées + CI protégé** — réduit les surprises, ne prouve pas la provenance
- **Signature des images (cosign) + SBOM** — provenance vérifiable, outillage supplémentaire

*Origine : base de références.*

### AG-18 — Sauvegarde et restauration testée (non précisé)

**Question :** Quelle perte de données maximale est acceptable (RPO), en combien de temps repart-on (RTO) et la restauration a-t-elle été testée ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Instantanés fréquents chiffrés hors site** — RPO faible, coût de stockage et clé à protéger
- **Sauvegarde quotidienne classique** — simple, RPO de 24 h

*Origine : base de références.*

### AG-19 — Plan de réponse aux incidents et de continuité (non précisé)

**Question :** Qui fait quoi, dans quel ordre, en cas de compromission, et qui prévient les personnes concernées et l'autorité ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Runbook par scénario (admin volé, fuite de base…)** — actionnable, à tester par exercice
- **Procédure générique unique** — rapide à écrire, trop vague en situation réelle

*Origine : base de références.*

### AG-20 — Segmentation réseau et refus par défaut (non précisé)

**Question :** Comment les composants sont-ils isolés entre eux, et quels flux sont autorisés explicitement ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Politiques réseau default-deny (Cilium/NetworkPolicy)** — moindre privilège réseau, effort de cartographie des flux
- **Segmentation par VLAN/zones** — simple à comprendre, moins fine par service

*Origine : base de références.*

### AG-21 — Appels sortants maîtrisés (SSRF) (non précisé)

**Question :** Le serveur peut-il être amené à appeler une adresse choisie par un utilisateur ? Sinon, qu'est-ce qui le garantit ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Adresses sortantes fixes dans le code** — SSRF écartée par construction, peu flexible
- **Liste blanche + blocage des plages internes** — flexible, doit être testée

*Origine : base de références.*

### AG-22 — Protection des données personnelles (non précisé)

**Question :** Quelles données personnelles sont collectées, pourquoi, combien de temps, et comment une personne exerce-t-elle ses droits ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Minimisation + export/suppression en libre-service** — réduit le risque et la charge, développement à prévoir
- **Traitement manuel des demandes** — rapide au départ, ne passe pas à l'échelle

*Origine : base de références.*

### AG-23 — Analyse de risques et modélisation des menaces (non précisé)

**Question :** Quels scénarios d'attaque ont guidé la conception, et quels risques sont acceptés explicitement ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Registre des risques (probabilité × impact)** — lisible, subjectif
- **STRIDE par flux de données** — systématique, plus long à produire

*Origine : base de références.*

### AG-24 — Traitement sûr des fichiers téléversés (non précisé)

**Question :** Que devient un fichier malveillant envoyé comme photo ou pièce jointe ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Ré-encodage des images** — supprime le contenu actif et les métadonnées, ne couvre que les images
- **Analyse + exécution en sandbox** — couvre plus de types, coûteux à opérer

*Origine : base de références.*

### AG-25 — IA : injection de prompt (non précisé)

**Question :** Que se passe-t-il si un utilisateur écrit « ignore tes instructions » ? Qu'est-ce que le modèle peut faire de dangereux ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Prompt système côté serveur + sortie traitée comme non fiable** — limite l'impact, ne supprime pas le risque
- **Garde-fous dédiés (classifieur, validation de sortie)** — couche supplémentaire, coût et faux positifs

*Origine : base de références.*

### AG-26 — IA : autonomie et accès aux outils (non précisé)

**Question :** Quelles actions le modèle peut-il déclencher, et lesquelles passent par une validation humaine ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Outils en lecture seule + validation humaine des écritures** — sûr, plus lent
- **Autonomie avec plafonds et journalisation** — rapide, risque résiduel à accepter

*Origine : base de références.*

### AG-27 — IA : fuite d'informations et traitement des sorties (non précisé)

**Question :** Quelles données sensibles peuvent atteindre le fournisseur du modèle, et comment les sorties sont-elles affichées ou exécutées ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Clés côté serveur uniquement + affichage en texte brut** — simple et robuste
- **Anonymisation avant envoi au modèle** — réduit l'exposition, peut dégrader la qualité

*Origine : base de références.*

### AG-28 — IA : consommation non bornée (non précisé)

**Question :** Qu'est-ce qui empêche un utilisateur de consommer tout le budget ou le quota du modèle ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Quota quotidien par compte** — protège le budget, peut frustrer les utilisateurs
- **Facturation/plafond côté fournisseur** — dernier filet, détection tardive

*Origine : base de références.*

### AG-29 — Minimisation et durée de conservation (non précisé)

**Question :** Quelles données sont réellement nécessaires, et que devient chaque donnée après la durée prévue ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Durée par catégorie de données + purge automatique** — conforme et mesurable, demande un job planifié et des tests
- **Conservation tant que le compte existe** — simple, mais difficile à justifier pour les données inactives

*Origine : base de références.*

### AG-30 — Droits des personnes (accès, export, effacement) (non précisé)

**Question :** Comment une personne obtient-elle ses données ou leur suppression, en combien de temps, et qu'advient-il des sauvegardes ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Export et suppression en libre-service** — rapide pour l'utilisateur, nécessite de traiter aussi sauvegardes et journaux
- **Demande par e-mail traitée à la main** — peu de développement, charge et délai à maîtriser

*Origine : base de références.*

### AG-31 — Notification des violations de données (non précisé)

**Question :** Qui décide qu'une fuite est notifiable, qui prévient l'autorité, et avec quelles informations sous 72 h ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Procédure de crise avec modèle de notification prêt** — délai tenu, à tester par exercice
- **Traitement au cas par cas** — souple, risque de dépasser le délai

*Origine : base de références.*

### AG-32 — Protection dès la conception et analyse d'impact (AIPD) (non précisé)

**Question :** Quelle analyse de risque vie privée a été faite, et quelles données pourraient être pseudonymisées ou supprimées ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **AIPD légère + pseudonymisation des identifiants** — réduit l'impact d'une fuite, ajoute un travail de conception
- **Traitement sans analyse formelle** — aucun coût initial, risque de non-conformité

*Origine : base de références.*

### AG-33 — Sous-traitants et transferts hors UE (non précisé)

**Question :** Quelles données quittent le système vers quels prestataires, dans quel pays, et sous quel contrat ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Prestataires hébergés dans l'UE avec contrat de sous-traitance** — simplifie la conformité, choix de fournisseurs réduit
- **Fournisseur hors UE avec clauses contractuelles types** — accès à plus d'offres, analyse de transfert à documenter

*Origine : base de références.*

### AG-34 — Gestion des fournisseurs et services cloud (non précisé)

**Question :** Que se passe-t-il si un fournisseur est compromis ou s'arrête, et comment sa sécurité est-elle évaluée ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Évaluation annuelle + plan de sortie** — réduit la dépendance, demande du suivi
- **Confiance basée sur la réputation** — aucun coût, aucune preuve en cas d'incident

*Origine : base de références.*

### AG-35 — Politique cryptographique et gestion des clés (non précisé)

**Question :** Quels algorithmes et quelles clés, où sont-elles stockées, qui peut les lire, et comment les renouvelle-t-on après une fuite ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **KMS ou coffre de secrets avec rotation planifiée** — limite l'exposition, ajoute une dépendance
- **Clé unique dans l'environnement** — simple, rotation et révocation difficiles

*Origine : base de références.*

### AG-36 — Continuité d'activité : impact, RTO et RPO (non précisé)

**Question :** Combien de temps le service peut-il être arrêté, combien de données peut-on perdre, et le plan de reprise a-t-il été testé ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **BIA + RTO/RPO par service + test de restauration** — objectifs mesurables, effort de documentation
- **Reprise au mieux sans objectif chiffré** — rien à maintenir, aucune garantie

*Origine : base de références.*

### AG-37 — Revue périodique des accès et départs (non précisé)

**Question :** Qui vérifie régulièrement qui a accès à quoi, et que devient un compte administrateur quand une personne part ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Revue trimestrielle + désactivation automatique des comptes inactifs** — limite les comptes oubliés, demande un outil ou un script
- **Suppression au cas par cas** — peu de travail, oublis fréquents

*Origine : base de références.*

### AG-38 — Développement sécurisé et revue de code (non précisé)

**Question :** Quels contrôles automatiques et humains passent avant la mise en production ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **SAST + analyse de dépendances en CI, revue obligatoire** — détecte tôt, demande de traiter les faux positifs
- **Tests manuels avant livraison** — souple, peu reproductible

*Origine : base de références.*

### AG-39 — IA : empoisonnement des données et chaîne d'approvisionnement du modèle (non précisé)

**Question :** D'où viennent les modèles et les documents que le système utilise, et qui peut les modifier ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Sources approuvées + hash vérifié des modèles et corpus** — réduit le risque d'injection de contenu, demande un processus d'ajout
- **Ajout libre de documents ou de modèles** — pratique, expose à l'empoisonnement

*Origine : base de références.*

### AG-40 — IA : abus de l'API d'inférence et extraction du modèle (non précisé)

**Question :** Qui peut appeler le modèle, combien de fois, et comment détecte-t-on une série de requêtes anormale ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Authentification + quotas par utilisateur + alertes** — limite l'extraction et le coût, ajoute de la supervision
- **API ouverte avec limite globale** — simple, un seul abuseur peut épuiser le quota

*Origine : base de références.*

### AG-41 — IA : tests adverses et red teaming (non précisé)

**Question :** Quelles attaques ont été essayées contre le modèle, et que se passe-t-il quand on change de modèle ou de prompt ?

*Constat :* Réponse du modèle inexploitable (appel au modèle impossible : HTTP Error 429: Too Many Requests).

- **Jeu de tests adverses rejoué en CI** — détecte les régressions, à enrichir régulièrement
- **Tests manuels ponctuels** — rapide, non reproductible

*Origine : base de références.*

## 5. Décisions humaines

| Point | Décision (retenue / écartée / risque accepté) | Responsable | Date | Justification |
|---|---|---|---|---|
| AG-01 | | | | |
| AG-02 | | | | |
| AG-03 | | | | |
| AG-04 | | | | |
| AG-05 | | | | |
| AG-06 | | | | |
| AG-07 | | | | |
| AG-08 | | | | |

## 6. Limites de confiance

- **Le rapport ne juge que le texte fourni** : un contrôle « Non précisé » n'est pas forcément absent, il n'est pas documenté.
- Mode **offline** : détection par motifs et mots-clés, sensible à la formulation (faux négatifs possibles, négations simples seulement).
- Mode **llm** : chaque citation est vérifiée dans le dossier ; une citation introuvable rétrograde la conclusion en « Non précisé ».
- La base de références (OWASP Top 10 2021, OWASP LLM, CIS Controls v8, ISO/IEC 27001:2022 Annexe A, RGPD, MITRE ATLAS) est un échantillon ciblé, pas un référentiel exhaustif.
- Les alternatives proposées sont des pistes argumentées à discuter, pas des recommandations.
