# Assistant IA de support client (exemple)

L'assistant est un agent IA basé sur un LLM hébergé chez un fournisseur externe et sur un corpus RAG de la base de connaissances.
Le registre des systèmes d'IA recense l'assistant avec son niveau de risque : risque limité (classification interne).
Chaque réponse sensible est soumise à une validation humaine par un conseiller avant envoi ; un kill switch désactive l'assistant en un clic.
Le corpus RAG est documenté : provenance de chaque document, licence et contrôle qualité mensuel.
Un journal d'audit chaîné enregistre la version du modèle, la version du prompt, les sources utilisées et la sortie.
L'interface affiche la mention « Vous parlez avec une IA » et propose de demander un avis humain.
Les e-mails et numéros de téléphone sont masqués avant l'envoi au fournisseur ; un contrat de sous-traitance (DPA) prévoit un hébergement dans l'UE.
Le modèle n'est pas évalué en continu pour le moment.
L'agent n'a qu'un droit de lecture sur la base clients et une liste blanche de trois actions autorisées.

| Source | Destination | Protocole | Chiffré | Authentifié | Données |
|---|---|---|---|---|---|
| Navigateur | API | HTTPS | oui | oui | questions client |
| API | Fournisseur LLM | HTTPS | oui | oui | passages masqués |
