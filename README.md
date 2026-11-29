# archi-guard

**Agent IA de revue d'architecture sécurité.** Il lit la description d'une architecture (texte libre, tableau de flux ou modèle C4/Structurizr), la confronte à **51 contrôles** issus de 9 référentiels, puis produit un rapport de revue : ce qui est couvert, ce qui manque, les questions à poser à l'équipe et des alternatives avec leurs compromis. **L'architecte garde la décision.**

> Python pur, **aucune dépendance** (ReportLab en option pour le PDF) · pipeline multi-agents · recherche hybride BM25 + embeddings (RAG) · mode LLM avec vérification anti-hallucination · rapports Markdown, HTML, PDF, JSON · 32 tests unitaires

Vidéo de démonstration : *(lien à ajouter)*

---

## Pourquoi cet outil

Une revue d'architecture se fait souvent à la main, sur un document que personne ne relit avec la même grille. Les oublis passent : un flux en HTTP, des mots de passe mal protégés, aucune durée de conservation, aucune procédure de notification d'incident. archi-guard applique **la même grille à chaque dossier**, cite la phrase du dossier qui justifie chaque verdict, et transforme les manques en questions concrètes pour la réunion de revue.

## Ce que l'outil produit

| Section du rapport | Contenu |
|---|---|
| 1. Synthèse | Couverture documentée, lacunes déclarées, points non précisés, priorités |
| 2. Matrice de flux | Chaque flux (protocole, chiffrement, authentification) avec ses constats |
| 3. Matrice de conformité | Un verdict par contrôle, la **preuve citée** dans le dossier, un niveau de confiance |
| 4. Questions et alternatives | Pour chaque point à traiter : la question à poser et 2 options avec leurs compromis |
| 5. Décisions humaines | Table à remplir : décision, responsable, date, justification |

Verdicts : **Couvert** · **Partiel** · **Lacune déclarée** (le dossier dit lui-même qu'il fait mal : MD5, SQL concaténé, HTTP, secrets dans Git…) · **Non précisé**.

## Architecture

```
description (.md / .dsl C4)
        │
        ▼
┌─────────────┐   phrases + matrice de flux
│  Extractor  │───────────────┐
└─────────────┘               ▼
                      ┌───────────────┐   BM25 (+ embeddings)
                      │   Retrieval   │◄── base de 51 contrôles (JSON)
                      └───────┬───────┘
                              ▼
                      ┌───────────────┐   verdict + preuve citée
                      │     Judge     │   (règles hors ligne ou LLM)
                      └───────┬───────┘
                              ▼
                      ┌───────────────┐   question + alternatives
                      │  Challenger   │   avec compromis
                      └───────┬───────┘
                              ▼
                      ┌───────────────┐
                      │   Reporter    │──► Markdown · HTML · PDF · JSON
                      └───────────────┘
```

- **Extractor** : découpe le texte en phrases, lit le tableau de flux, convertit un modèle C4 en éléments et en flux.
- **Retrieval** : BM25 écrit à la main, complété (option `--embeddings`) par des embeddings, fusionnés par *Reciprocal Rank Fusion*. Si l'API d'embeddings est indisponible, l'outil repasse sur BM25 seul et l'indique dans le rapport.
- **Judge** : en mode `offline`, règles à mots-clés avec détection des anti-patterns et des négations ; en mode `llm`, un modèle rend un verdict JSON.
- **Challenger** : question et alternatives tirées de la base, affinées par le LLM en mode `llm` (marquées « LLM (à valider) »).
- **Reporter** : génère les quatre formats de sortie.

## Fiabilité : le LLM n'a jamais le dernier mot

- **Garde anti-hallucination** : la preuve citée par le LLM doit exister **mot pour mot** dans le document. Sinon, le verdict est rétrogradé en « Non précisé ».
- **Température 0**, réponses JSON validées, réponse invalide traitée comme « Non précisé ».
- **Décisions humaines** : le rapport se termine par une table de décisions que l'architecte remplit.
- **Mode hors ligne** déterministe : mêmes entrées, mêmes résultats, sans réseau ni clé.
- **32 tests unitaires** : analyse, base de contrôles, recherche, garde anti-hallucination (citation inventée, réponse invalide), export HTML/PDF, modèle C4.

## Base de connaissances : 51 contrôles

Chaque contrôle porte son exigence, ses références, une question de revue et des alternatives avec compromis.

| Domaine | Référentiel | Contrôles liés |
|---|---|---|
| Sécurité applicative | OWASP Top 10 2021 | 26 |
| Sécurité applicative | OWASP ASVS (chapitres) | 14 |
| API | OWASP API Top 10 | 2 |
| Infrastructure | CIS Controls v8 | 16 |
| Gouvernance | ISO/IEC 27001:2022 Annexe A et 27002:2022 | 23 |
| Réglementation | NIS2 (art. 21 et 23) | 13 |
| Données personnelles | RGPD et loi 09-08 | 6 |
| IA / LLM | OWASP Top 10 for LLM | 4 |
| IA / LLM | MITRE ATLAS | 4 |

Un même contrôle peut porter plusieurs références. Les contrôles propres à l'IA (injection de prompt, empoisonnement, extraction de modèle, red teaming) ne s'appliquent que si le dossier mentionne un LLM, un agent ou du RAG ; le contrôle de notification NIS2 ne s'applique que si le contexte l'évoque (santé, énergie, banque…).

`python -m archiguard controls` affiche la liste complète.

## Installation et utilisation

Python 3 suffit.

```bash
git clone https://github.com/penelopeeckhar/archi-guard
cd archi-guard

python3 -m archiguard review examples/boutique-faible.md --out rapport.md
```

### Formats de sortie

```bash
python3 -m archiguard review examples/vadtd.md \
    --out rapport.md --html rapport.html --pdf rapport.pdf --json rapport.json
# le PDF demande : pip install reportlab
```

### Description en C4 / Structurizr DSL

```bash
python3 -m archiguard review examples/vadtd.dsl --out rapport-c4.md      # revue directe
python3 -m archiguard convert examples/vadtd.dsl --out vadtd-c4.md       # DSL -> description Markdown
```

Éléments reconnus : `person`, `softwareSystem`, `container`, `component`, `deploymentNode`. Relations : `a -> b "description" "technologie"`. Le chiffrement d'un flux est déduit de la technologie (HTTPS, TLS, SSH → oui ; HTTP, FTP → non) ou donné par des propriétés :

```
api -> db "Lit et écrit" "fichier local" {
    properties {
        "encrypted" "false"
        "authenticated" "false"
        "data" "données applicatives"
    }
}
```

Les propriétés d'un élément (`properties { "mfa" "TOTP obligatoire" }`) deviennent des phrases analysées par les contrôles.

### Mode LLM

Tout modèle compatible avec l'API OpenAI : OpenRouter, Gemini (endpoint compatible), Ollama en local…

```bash
export ARCHIGUARD_API_KEY=...                              # inutile pour localhost / Ollama
export ARCHIGUARD_MODEL=<nom-du-modèle>
export ARCHIGUARD_BASE_URL=https://openrouter.ai/api/v1    # valeur par défaut
python3 -m archiguard review mon-archi.md --mode llm --out rapport.md
```

PowerShell : `$env:ARCHIGUARD_API_KEY = "..."` et `$env:ARCHIGUARD_MODEL = "..."`.

### Recherche hybride (embeddings)

```bash
export ARCHIGUARD_EMBED_MODEL=<modèle-d-embeddings>
export ARCHIGUARD_EMBED_BASE_URL=http://localhost:11434/v1   # ex. Ollama ; défaut : même URL que le chat
python3 -m archiguard review mon-archi.md --embeddings --out rapport.md
```

Clés possibles : `ARCHIGUARD_EMBED_API_KEY` (sinon `ARCHIGUARD_API_KEY`).

### Écrire sa description d'architecture

Du Markdown libre. Des phrases simples suffisent ; un tableau de flux améliore l'analyse :

```markdown
- Les mots de passe sont hachés avec scrypt et un sel.
- La MFA TOTP est obligatoire pour l'administrateur.

| Source | Destination | Protocole | Chiffré | Authentifié | Données |
|---|---|---|---|---|---|
| Navigateur | Serveur API | HTTPS | oui | oui | comptes, messages |
```

## Exemples fournis

| Fichier | Description | Rapports |
|---|---|---|
| `examples/boutique-faible.md` | Boutique en ligne volontairement fragile (MD5, rôle côté navigateur, SQL concaténé, HTTP, secrets dans Git, pas de MFA, données sans durée de conservation…) | `reports/boutique-faible.*` : **12 lacunes déclarées** |
| `examples/vadtd.md` | Architecture réelle d'un site communautaire avec chat IA (Node.js, SQLite, MFA TOTP, sauvegardes chiffrées AES-256-GCM, LLM) | `reports/vadtd.*` : **32 contrôles sur 49 documentés** |
| `examples/vadtd.dsl` | Le même système en C4 / Structurizr DSL | `reports/vadtd-c4.*` : résultats quasi identiques |

## Organisation du code

```
archiguard/
├── agents.py        # Extractor, Judge (offline + LLM), Challenger, orchestration
├── kb.py            # chargement des contrôles, BM25
├── controls.json    # base de 51 contrôles
├── embed.py         # client d'embeddings, recherche hybride (RRF)
├── llm.py           # client API compatible OpenAI (urllib), extraction JSON
├── c4.py            # lecture Structurizr DSL -> Markdown
├── report.py        # rapport Markdown
├── report_html.py   # rapport HTML autonome
├── report_pdf.py    # rapport PDF (ReportLab)
└── cli.py           # python -m archiguard
tests/               # 32 tests unitaires (unittest)
examples/            # architectures d'exemple
reports/             # rapports générés
```

```bash
python3 -m unittest discover -s tests
```

## Choix de conception

- **Aucune dépendance** : la bibliothèque standard suffit (BM25, client HTTP, parseur C4, génération HTML). Le projet s'installe et se lit sans framework.
- **Agents explicites** : quatre rôles simples et testables séparément, plutôt qu'une chaîne opaque.
- **Preuve avant verdict** : un verdict sans phrase du dossier à l'appui n'est pas retenu comme « couvert ».
- **Base de contrôles en JSON** : on ajoute un contrôle sans toucher au code (exigence, références, motifs de détection, question, alternatives).
- **Rapport orienté revue** : questions et compromis plutôt qu'un score de conformité.

## Auteure

**Abir Majdi** : élève ingénieure Cybersécurité & IA, ENSA Fès. [GitHub](https://github.com/penelopeeckhar)
