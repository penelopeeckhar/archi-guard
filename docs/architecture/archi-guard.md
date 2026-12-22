# Architecture d'archi-guard (relue par archi-guard)

archi-guard est un outil de revue d'architecture avec un mode hors ligne et un mode LLM facultatif.
L'API REST exige une clé d'API dans l'en-tête X-API-Key, comparée en temps constant, et refuse tout si aucune clé n'est configurée.
Les requêtes sont validées selon un schéma OpenAPI, la taille du document est bornée et une limitation de débit s'applique par clé.
Le dossier analysé est une entrée non fiable : les tentatives d'injection de prompt sont détectées et neutralisées avant l'appel au modèle.
Les e-mails, adresses IP, téléphones, IBAN, jetons et clés sont masqués avant tout envoi au fournisseur du modèle.
La sortie du modèle est un JSON validé ; la citation est vérifiée mot pour mot et la validation humaine reste obligatoire.
Un journal d'audit à chaîne de hachage enregistre le modèle, la version du prompt et l'empreinte de l'entrée.
L'image Docker s'exécute avec un utilisateur non-root ; la CI lance les tests, Gitleaks, Semgrep et Trivy.

| Source | Destination | Protocole | Chiffré | Authentifié | Données |
|---|---|---|---|---|---|
| Client | API | HTTPS | oui | oui | document d'architecture |
| API | Fournisseur LLM | HTTPS | oui | oui | passages masqués |
