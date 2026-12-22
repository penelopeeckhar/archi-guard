# Revue d'architecture — vadtd

*Généré le 2026-12-22 — mode **offline** — 58 contrôles applicables (2 non applicables) — recherche : BM25.*

> Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. **Il ne remplace pas la décision de l'architecte.**

## 1. Synthèse

- Couverture documentée (point abordé dans le dossier) : **32/58 (55 %)** — cela ne prouve ni la qualité ni la justification du choix
- Partiel : 8 — Lacunes déclarées : 0 — Non précisé : 18

**À traiter en priorité :** AG-29 Minimisation et durée de conservation (partiel) ; AG-34 Gestion des fournisseurs et services cloud (partiel) ; AG-35 Politique cryptographique et gestion des clés (partiel) ; AG-51 Sécurité des API (authentification, schéma, versions) (partiel) ; AG-55 Gouvernance IA : journalisation et traçabilité des décisions (partiel)

> ⚠️ **Tentative d'injection de prompt détectée dans le dossier** : ligne 25 (révélation du prompt). En mode llm ces lignes sont neutralisées avant l'envoi au modèle ; à faire examiner.

## 2. Matrice de flux

| Flux | Protocole | Chiffré | Authentifié | Constat |
|---|---|---|---|---|
| Membre → Front statique | HTTPS | oui | non | **Moyen** : flux non authentifié |
| Membre → Serveur API | HTTPS, cookie de session | oui | oui | RAS |
| Administrateur → Serveur API | HTTPS, session + MFA TOTP | oui | oui | RAS |
| Serveur API → Base de données | fichier local | non | non | **Élevé** : flux non chiffré; **Moyen** : flux non authentifié |
| Serveur API → Fournisseur LLM | HTTPS, clé d'API | oui | oui | RAS |
| Serveur API → Dépôt de sauvegarde | HTTPS, jeton | oui | oui | RAS |

## 3. Matrice de conformité

| ID | Contrôle | Références | État | Preuve dans le dossier | Confiance |
|---|---|---|---|---|---|
| AG-01 | Authentification forte (MFA) | OWASP A07:2021, CIS Controls v8 §5, ISO 27001 A.8.5 / ISO 27002 §8.5, NIS2 art. 21(2)(j), OWASP ASVS (authentification) | ✅ Couvert | « Administrateur — mfa : TOTP avec 10 codes de secours, obligatoire : le serveur refuse les outils admin sans MFA. » | moyenne |
| AG-02 | Stockage sécurisé des mots de passe | OWASP A02:2021, OWASP A07:2021, OWASP ASVS (authentification) | ✅ Couvert | « Serveur API — mots de passe : hachés avec scrypt (N=32768) et un sel, 10 à 128 caractères. » | moyenne |
| AG-03 | Gestion des sessions | OWASP A07:2021, OWASP ASVS (gestion des sessions) | ✅ Couvert | « Serveur API — sessions : jeton aléatoire de 256 bits dans un cookie HttpOnly et SameSite=Lax, seule l'empreinte SHA-256 est stockée, révocation possible sur tous les appareils. » | moyenne |
| AG-04 | Contrôle d'accès et moindre privilège | OWASP A01:2021, CIS Controls v8 §6, ISO 27001 A.5.15 / ISO 27002 §5.15, ISO 27001 A.8.3 / ISO 27002 §8.3, OWASP ASVS (contrôle d'accès) | ✅ Couvert | « Serveur API — contrôle d'accès : rôle relu dans la base à chaque requête (RBAC), moindre privilège ; » | moyenne |
| AG-05 | Séparation et protection des fonctions d'administration | OWASP A01:2021, OWASP A04:2021 | ✅ Couvert | « Administrateur — mfa : TOTP avec 10 codes de secours, obligatoire : le serveur refuse les outils admin sans MFA. » | moyenne |
| AG-06 | Validation des entrées et prévention des injections | OWASP A03:2021, CIS Controls v8 §16, OWASP ASVS (validation, assainissement) | ✅ Couvert | « Serveur API — validation : requêtes SQL préparées, longueurs maximales, texte brut affiché avec textContent. » | moyenne |
| AG-07 | Sortie sûre (XSS) et politique CSP | OWASP A03:2021, OWASP A05:2021 | ✅ Couvert | « Front statique (conteneur, Cloudflare Pages) : Pages HTML, CSS et JS servies avec une CSP sans script inline. » | moyenne |
| AG-08 | Protection CSRF | OWASP A01:2021, OWASP A04:2021 | ✅ Couvert | « Serveur API — sessions : jeton aléatoire de 256 bits dans un cookie HttpOnly et SameSite=Lax, seule l'empreinte SHA-256 est stockée, révocation possible sur tous les appareils. » | moyenne |
| AG-09 | Chiffrement des flux (TLS) | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 / ISO 27002 §8.24, NIS2 art. 21(2)(j), OWASP ASVS (communications) | ✅ Couvert | « Flux Membre vers Front statique : HTTPS, chiffré : oui, authentifié : non. pages statiques » | moyenne |
| AG-10 | Chiffrement des données au repos | OWASP A02:2021, CIS Controls v8 §3, ISO 27001 A.8.24 / ISO 27002 §8.24, OWASP ASVS (protection des données) | ✅ Couvert | « secrets MFA chiffrés en AES-256-GCM. » | moyenne |
| AG-11 | Gestion des secrets | OWASP A05:2021, OWASP A02:2021 | ✅ Couvert | « Serveur API — secrets : dans server/.env hors de Git (gitignore) ; » | moyenne |
| AG-12 | Journalisation et audit | OWASP A09:2021, CIS Controls v8 §8, ISO 27001 A.8.15 / ISO 27002 §8.15, OWASP ASVS (erreurs et journalisation) | ✅ Couvert | « Serveur API — journalisation : journal d'audit des connexions, échecs, verrouillages, MFA et modération, conservé 180 jours. » | moyenne |
| AG-13 | Supervision, détection et indicateurs | OWASP A09:2021, CIS Controls v8 §13, ISO 27001 A.8.16 / ISO 27002 §8.16 | ✅ Couvert | « Administrateur (personne) : Modère la communauté et consulte le tableau de bord KPI/KRI. » | moyenne |
| AG-14 | Limitation de débit et résistance au déni de service | OWASP A04:2021, OWASP A05:2021, OWASP ASVS (logique métier) | ✅ Couvert | « Serveur API — journalisation : journal d'audit des connexions, échecs, verrouillages, MFA et modération, conservé 180 jours. » | moyenne |
| AG-15 | Configuration sécurisée et durcissement | OWASP A05:2021, CIS Controls v8 §4, OWASP ASVS (configuration), ISO 27002 §8.9 | ✅ Couvert | « vadtd — durcissement : Helmet applique les en-têtes de sécurité ; » | moyenne |
| AG-16 | Gestion des composants vulnérables | OWASP A06:2021, CIS Controls v8 §7, ISO 27001 A.8.8 / ISO 27002 §8.8 | ✅ Couvert | « Serveur API — dépendances : verrouillées avec package-lock.json et vérifiées avec npm audit tous les mois. » | moyenne |
| AG-17 | Intégrité de la chaîne de livraison | OWASP A08:2021 | ✅ Couvert | « Serveur API — dépendances : verrouillées avec package-lock.json et vérifiées avec npm audit tous les mois. » | moyenne |
| AG-18 | Sauvegarde et restauration testée | CIS Controls v8 §11, ISO 27001 A.8.13 / ISO 27002 §8.13 | ✅ Couvert | « vadtd — continuité : un plan de réponse aux incidents, un BIA et un PCA/PRA sont documentés, avec objectifs RTO et RPO. » | moyenne |
| AG-19 | Plan de réponse aux incidents et de continuité | CIS Controls v8 §17, ISO/IEC 27001, ISO 27001 A.5.24–A.5.26, NIS2 art. 21(2)(b)(c) | ✅ Couvert | « vadtd — continuité : un plan de réponse aux incidents, un BIA et un PCA/PRA sont documentés, avec objectifs RTO et RPO. » | moyenne |
| AG-20 | Segmentation réseau et refus par défaut | CIS Controls v8 §12, OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-21 | Appels sortants maîtrisés (SSRF) | OWASP A10:2021 | ✅ Couvert | « Serveur API — appels sortants : uniquement Google, Facebook et le fournisseur de LLM à des adresses fixes, aucune URL fournie par l'utilisateur. » | moyenne |
| AG-22 | Protection des données personnelles | RGPD, Loi 09-08, CIS Controls v8 §3, RGPD art. 5 et 32 | ✅ Couvert | « minimisation, export JSON et suppression du compte en cascade ; » | moyenne |
| AG-23 | Analyse de risques et modélisation des menaces | OWASP A04:2021, ISO/IEC 27001, MITRE ATT&CK, NIS2 art. 21(2)(a) | ✅ Couvert | « vadtd — analyse de risques : un registre de 14 risques (probabilité x impact, risque résiduel) guide les choix de conception. » | moyenne |
| AG-24 | Traitement sûr des fichiers téléversés | OWASP A04:2021, OWASP A08:2021, OWASP ASVS (fichiers et ressources) | ✅ Couvert | « Serveur API — photos : ré-encodées en WebP 256x256 avec un nom aléatoire et l'en-tête nosniff. » | moyenne |
| AG-25 | IA : injection de prompt | OWASP LLM01, MITRE ATLAS AML.T0051 | ✅ Couvert | « Serveur API — chat ia : réservé aux membres connectés, prompt système et persona côté serveur, clé d'API jamais envoyée au navigateur, quota quotidien par compte, aucun outil accessible au modèle. » | moyenne |
| AG-26 | IA : autonomie et accès aux outils | OWASP LLM06 | ✅ Couvert | « Serveur API — chat ia : réservé aux membres connectés, prompt système et persona côté serveur, clé d'API jamais envoyée au navigateur, quota quotidien par compte, aucun outil accessible au modèle. » | moyenne |
| AG-27 | IA : fuite d'informations et traitement des sorties | OWASP LLM02, OWASP LLM05 | ✅ Couvert | « Serveur API — validation : requêtes SQL préparées, longueurs maximales, texte brut affiché avec textContent. » | moyenne |
| AG-28 | IA : consommation non bornée | OWASP LLM10 | ✅ Couvert | « Serveur API — chat ia : réservé aux membres connectés, prompt système et persona côté serveur, clé d'API jamais envoyée au navigateur, quota quotidien par compte, aucun outil accessible au modèle. » | moyenne |
| AG-29 | Minimisation et durée de conservation | RGPD art. 5(1)(c) et (e), Loi 09-08 | 🟡 Partiel | « minimisation, export JSON et suppression du compte en cascade ; » | basse |
| AG-30 | Droits des personnes (accès, export, effacement) | RGPD art. 15 à 20, Loi 09-08 | ✅ Couvert | « minimisation, export JSON et suppression du compte en cascade ; » | moyenne |
| AG-31 | Notification des violations de données | RGPD art. 33 et 34, Loi 09-08 | ⚪ Non précisé | — | basse |
| AG-32 | Protection dès la conception et analyse d'impact (AIPD) | RGPD art. 25 et 35 | ⚪ Non précisé | — | basse |
| AG-33 | Sous-traitants et transferts hors UE | RGPD art. 28 et 44 à 46, ISO 27001 A.5.23 / ISO 27002 §5.23 | ⚪ Non précisé | — | basse |
| AG-34 | Gestion des fournisseurs et services cloud | ISO 27001 A.5.19 à A.5.23, NIS2 art. 21(2)(d) | 🟡 Partiel | « Serveur API — appels sortants : uniquement Google, Facebook et le fournisseur de LLM à des adresses fixes, aucune URL fournie par l'utilisateur. » | basse |
| AG-35 | Politique cryptographique et gestion des clés | ISO 27001 A.8.24 / ISO 27002 §8.24, OWASP A02:2021, NIS2 art. 21(2)(h) | 🟡 Partiel | « Serveur API — mots de passe : hachés avec scrypt (N=32768) et un sel, 10 à 128 caractères. » | basse |
| AG-36 | Continuité d'activité : impact, RTO et RPO | ISO 27001 A.5.30 / ISO 27002 §5.30, CIS Controls v8 §11 | ✅ Couvert | « vadtd — continuité : un plan de réponse aux incidents, un BIA et un PCA/PRA sont documentés, avec objectifs RTO et RPO. » | moyenne |
| AG-37 | Revue périodique des accès et départs | ISO 27001 A.5.18 / ISO 27002 §5.18, CIS Controls v8 §5, NIS2 art. 21(2)(i) | ⚪ Non précisé | — | basse |
| AG-38 | Développement sécurisé et revue de code | ISO 27001 A.8.28 et A.8.29, OWASP A04:2021, NIS2 art. 21(2)(e) | ⚪ Non précisé | — | basse |
| AG-39 | IA : empoisonnement des données et chaîne d'approvisionnement du modèle | MITRE ATLAS AML.T0020, MITRE ATLAS AML.T0010 | ⚪ Non précisé | — | basse |
| AG-40 | IA : abus de l'API d'inférence et extraction du modèle | MITRE ATLAS AML.T0024, MITRE ATLAS AML.T0040 | ✅ Couvert | « Serveur API — limitation de débit : compte verrouillé 15 minutes après 5 échecs, 20 tentatives maximum par IP toutes les 15 minutes. » | moyenne |
| AG-41 | IA : tests adverses et red teaming | MITRE ATLAS AML.T0043, MITRE ATLAS AML.T0051 | ⚪ Non précisé | — | basse |
| AG-43 | Politique de sécurité, rôles et responsabilités | NIS2 art. 21(2)(a), ISO 27002 §5.1 et §5.2, ISO 27001 clause 5 | ⚪ Non précisé | — | basse |
| AG-44 | Sensibilisation et formation à la sécurité | NIS2 art. 21(2)(g), ISO 27002 §6.3 | ⚪ Non précisé | — | basse |
| AG-45 | Évaluation de l'efficacité des mesures de sécurité | NIS2 art. 21(2)(f), ISO 27002 §5.35 et §5.36 | ✅ Couvert | « Administrateur (personne) : Modère la communauté et consulte le tableau de bord KPI/KRI. » | moyenne |
| AG-46 | Inventaire des actifs et classification des données | ISO 27002 §5.9 et §5.12, CIS Controls v8 §1 et §3, NIS2 art. 21(2)(i) | ⚪ Non précisé | — | basse |
| AG-47 | Séparation des environnements et gestion des changements | ISO 27002 §8.31 et §8.32 | ⚪ Non précisé | — | basse |
| AG-49 | Gestion des erreurs et fuite d'information | OWASP ASVS (erreurs et journalisation), OWASP A05:2021 | ⚪ Non précisé | — | basse |
| AG-50 | Logique métier et résistance à l'abus | OWASP ASVS (logique métier), OWASP API Top 10 | ✅ Couvert | « Serveur API — limitation de débit : compte verrouillé 15 minutes après 5 échecs, 20 tentatives maximum par IP toutes les 15 minutes. » | moyenne |
| AG-51 | Sécurité des API (authentification, schéma, versions) | OWASP ASVS (API), OWASP API Top 10 2023 | 🟡 Partiel | « Serveur API — limitation de débit : compte verrouillé 15 minutes après 5 échecs, 20 tentatives maximum par IP toutes les 15 minutes. » | basse |
| AG-52 | Gouvernance IA : inventaire et classification des risques | EU AI Act art. 6 et annexe III, ISO/IEC 42001 (système de management de l'IA), NIST AI RMF (GOVERN, MAP) | ⚪ Non précisé | — | basse |
| AG-53 | Gouvernance IA : supervision humaine | EU AI Act art. 14, NIST AI RMF (GOVERN), ISO/IEC 42001 | ⚪ Non précisé | — | basse |
| AG-54 | Gouvernance IA : qualité et provenance des données | EU AI Act art. 10, NIST AI RMF (MAP), ISO/IEC 42001 | ⚪ Non précisé | — | basse |
| AG-55 | Gouvernance IA : journalisation et traçabilité des décisions | EU AI Act art. 12, ISO/IEC 42001, NIST AI RMF (MEASURE) | 🟡 Partiel | « Serveur API — journalisation : journal d'audit des connexions, échecs, verrouillages, MFA et modération, conservé 180 jours. » | basse |
| AG-56 | Gouvernance IA : transparence envers les utilisateurs | EU AI Act art. 50, NIST AI RMF (GOVERN), RGPD art. 13-14 et 22 | ⚪ Non précisé | — | basse |
| AG-57 | Gouvernance IA : analyse de risques et d'impact avant mise en service | EU AI Act art. 9, NIST AI RMF (MAP), ISO/IEC 42001, RGPD art. 35 (AIPD) | 🟡 Partiel | « vadtd — analyse de risques : un registre de 14 risques (probabilité x impact, risque résiduel) guide les choix de conception. » | basse |
| AG-58 | Gouvernance IA : évaluation continue (précision, biais, robustesse) | EU AI Act art. 15, NIST AI RMF (MEASURE, MANAGE), ISO/IEC 42001 | ⚪ Non précisé | — | basse |
| AG-59 | Gouvernance IA : fournisseurs de modèles et données transmises | ISO/IEC 42001 (tiers), RGPD art. 28 et 44-46, NIST AI RMF (GOVERN), EU AI Act art. 25 | 🟡 Partiel | « minimisation, export JSON et suppression du compte en cascade ; » | basse |
| AG-60 | Gouvernance IA : limites de l'agent et réponse aux incidents d'IA | EU AI Act art. 73 (incidents graves), NIST AI RMF (MANAGE), ISO/IEC 42001 | 🟡 Partiel | « Serveur API — contrôle d'accès : rôle relu dans la base à chaque requête (RBAC), moindre privilège ; » | basse |

## 4. Questions pour la revue et alternatives

### AG-29 — Minimisation et durée de conservation (partiel)

**Question :** Quelles données sont réellement nécessaires, et que devient chaque donnée après la durée prévue ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Durée par catégorie de données + purge automatique** — conforme et mesurable, demande un job planifié et des tests
- **Conservation tant que le compte existe** — simple, mais difficile à justifier pour les données inactives

*Origine : base de références.*

### AG-34 — Gestion des fournisseurs et services cloud (partiel)

**Question :** Que se passe-t-il si un fournisseur est compromis ou s'arrête, et comment sa sécurité est-elle évaluée ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Évaluation annuelle + plan de sortie** — réduit la dépendance, demande du suivi
- **Confiance basée sur la réputation** — aucun coût, aucune preuve en cas d'incident

*Origine : base de références.*

### AG-35 — Politique cryptographique et gestion des clés (partiel)

**Question :** Quels algorithmes et quelles clés, où sont-elles stockées, qui peut les lire, et comment les renouvelle-t-on après une fuite ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **KMS ou coffre de secrets avec rotation planifiée** — limite l'exposition, ajoute une dépendance
- **Clé unique dans l'environnement** — simple, rotation et révocation difficiles

*Origine : base de références.*

### AG-51 — Sécurité des API (authentification, schéma, versions) (partiel)

**Question :** Comment chaque API authentifie-t-elle l'appelant, valide-t-elle les requêtes et limite-t-elle les abus ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Jetons à portée limitée + schéma OpenAPI validé + quotas** — contrôles uniformes, demande de maintenir le schéma
- **Clé partagée sans validation de schéma** — simple, un secret compromis ouvre tout

*Origine : base de références.*

### AG-55 — Gouvernance IA : journalisation et traçabilité des décisions (partiel)

**Question :** Peut-on reconstituer pourquoi l'IA a rendu telle décision : quel modèle, quel prompt, quelles sources ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Journal d'audit signé ou chaîné (modèle, version du prompt, sources, sortie)** — reconstitution fiable, volume et données personnelles à gérer
- **Logs applicatifs standard sans versions ni sources** — simple, insuffisant pour justifier une décision

*Origine : base de références.*

### AG-57 — Gouvernance IA : analyse de risques et d'impact avant mise en service (partiel)

**Question :** Quelle analyse de risques a précédé la mise en service, et quand est-elle refaite ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Analyse de risques IA + AIPD avant déploiement, revue à chaque version majeure** — anticipation, demande du temps et des compétences
- **Analyse informelle en cours de projet** — rapide, non reproductible ni auditable

*Origine : base de références.*

### AG-59 — Gouvernance IA : fournisseurs de modèles et données transmises (partiel)

**Question :** Quelles données quittent votre périmètre vers le fournisseur du modèle, sous quel contrat, et avec quel masquage ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Masquage des données sensibles avant envoi + contrat de sous-traitance + hébergement UE** — exposition réduite, perte possible de contexte
- **Modèle auto-hébergé** — aucune donnée ne sort, coût d'exploitation et de matériel

*Origine : base de références.*

### AG-60 — Gouvernance IA : limites de l'agent et réponse aux incidents d'IA (partiel)

**Question :** Que peut faire l'agent au maximum, et que se passe-t-il le jour où il produit une sortie dangereuse ?

*Constat :* Une partie seulement des éléments attendus est mentionnée.

- **Droits minimaux + liste d'actions autorisées + procédure d'incident IA testée** — dommages limités, demande de maintenir la procédure
- **Agent avec les droits du compte de service** — simple, un détournement atteint tout ce que le compte peut faire

*Origine : base de références.*

### AG-20 — Segmentation réseau et refus par défaut (non précisé)

**Question :** Comment les composants sont-ils isolés entre eux, et quels flux sont autorisés explicitement ?

*Constat :* Le texte ne mentionne pas ce point.

- **Politiques réseau default-deny (Cilium/NetworkPolicy)** — moindre privilège réseau, effort de cartographie des flux
- **Segmentation par VLAN/zones** — simple à comprendre, moins fine par service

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

### AG-39 — IA : empoisonnement des données et chaîne d'approvisionnement du modèle (non précisé)

**Question :** D'où viennent les modèles et les documents que le système utilise, et qui peut les modifier ?

*Constat :* Le texte ne mentionne pas ce point.

- **Sources approuvées + hash vérifié des modèles et corpus** — réduit le risque d'injection de contenu, demande un processus d'ajout
- **Ajout libre de documents ou de modèles** — pratique, expose à l'empoisonnement

*Origine : base de références.*

### AG-41 — IA : tests adverses et red teaming (non précisé)

**Question :** Quelles attaques ont été essayées contre le modèle, et que se passe-t-il quand on change de modèle ou de prompt ?

*Constat :* Le texte ne mentionne pas ce point.

- **Jeu de tests adverses rejoué en CI** — détecte les régressions, à enrichir régulièrement
- **Tests manuels ponctuels** — rapide, non reproductible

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

### AG-52 — Gouvernance IA : inventaire et classification des risques (non précisé)

**Question :** Quels systèmes d'IA sont en service, quel est leur niveau de risque et qui en répond ?

*Constat :* Le texte ne mentionne pas ce point.

- **Registre central des systèmes d'IA avec niveau de risque et propriétaire** — visibilité complète, demande une mise à jour continue
- **Déclaration au cas par cas par chaque équipe** — léger, angles morts probables (IA fantôme)

*Origine : base de références.*

### AG-53 — Gouvernance IA : supervision humaine (non précisé)

**Question :** Quelles décisions de l'IA sont validées par un humain, et comment l'arrêter ou la contourner en cas de dérive ?

*Constat :* Le texte ne mentionne pas ce point.

- **Validation humaine obligatoire pour les décisions à impact + bouton d'arrêt** — contrôle fort, ralentit le traitement
- **Contrôle humain par échantillonnage a posteriori** — rapide, des erreurs passent avant d'être vues

*Origine : base de références.*

### AG-54 — Gouvernance IA : qualité et provenance des données (non précisé)

**Question :** D'où viennent les données du modèle ou du corpus RAG, et comment sont-elles contrôlées (qualité, droits, biais) ?

*Constat :* Le texte ne mentionne pas ce point.

- **Catalogue des sources avec propriétaire, licence et contrôles de qualité** — traçabilité nette, charge de maintenance
- **Corpus constitué librement sans suivi de provenance** — rapide, risque juridique et de biais non maîtrisé

*Origine : base de références.*

### AG-56 — Gouvernance IA : transparence envers les utilisateurs (non précisé)

**Question :** Comment l'utilisateur sait-il qu'il parle à une IA, et comment obtient-il un avis humain ?

*Constat :* Le texte ne mentionne pas ce point.

- **Mention explicite dans l'interface + lien vers un recours humain** — conforme et clair, ajoute un parcours de recours
- **Mention dans les conditions générales seulement** — peu coûteux, rarement lue donc peu protectrice

*Origine : base de références.*

### AG-58 — Gouvernance IA : évaluation continue (précision, biais, robustesse) (non précisé)

**Question :** Comment mesure-t-on que l'IA reste fiable : quels cas de test, quelles métriques, à quelle fréquence ?

*Constat :* Le texte ne mentionne pas ce point.

- **Jeu de cas annotés + métriques suivies à chaque version et en production** — détection précoce des régressions, coût d'annotation
- **Vérification manuelle ponctuelle** — peu coûteux, dérives détectées tard

*Origine : base de références.*

## 5. Décisions humaines

| Point | Décision (retenue / écartée / risque accepté) | Responsable | Date | Justification |
|---|---|---|---|---|
| AG-29 | | | | |
| AG-34 | | | | |
| AG-35 | | | | |
| AG-51 | | | | |
| AG-55 | | | | |
| AG-57 | | | | |
| AG-59 | | | | |
| AG-60 | | | | |

## 6. Limites de confiance

- **Le rapport ne juge que le texte fourni** : un contrôle « Non précisé » n'est pas forcément absent, il n'est pas documenté.
- Mode **offline** : détection par motifs et mots-clés, sensible à la formulation (faux négatifs possibles, négations simples seulement).
- Mode **llm** : chaque citation est vérifiée dans le dossier ; une citation introuvable rétrograde la conclusion en « Non précisé ».
- La base de références (OWASP Top 10 2021, OWASP LLM, CIS Controls v8, ISO/IEC 27001:2022 Annexe A, RGPD, MITRE ATLAS, EU AI Act, NIST AI RMF, ISO/IEC 42001) est un échantillon ciblé, pas un référentiel exhaustif.
- Les alternatives proposées sont des pistes argumentées à discuter, pas des recommandations.

## 7. Trace d'exécution des agents

| Agent | Durée (ms) | Détail |
|---|---|---|
| Extractor | 4.8 | sentences = 39, flows = 6, injections = 1, masked = 0 |
| Retrieval | 0.4 | controls = 58, method = BM25 |
| Judge | 23.3 | verdicts = 58 |
| Verifier | 0.6 | corrected = 0 |
| Challenger | 0.0 | challenges = 26 |
