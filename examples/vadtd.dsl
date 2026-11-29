workspace "site communautaire vadtd" "Application web publique avec comptes, communauté et chat avec des personnages animés par un LLM." {
    model {
        visiteur = person "Membre" "Utilise le site et discute avec les personnages."
        admin = person "Administrateur" "Modère la communauté et consulte le tableau de bord KPI/KRI." {
            properties {
                "mfa" "TOTP avec 10 codes de secours, obligatoire : le serveur refuse les outils admin sans MFA"
            }
        }

        vadtd = softwareSystem "vadtd" "Site communautaire avec chat IA." {
            properties {
                "durcissement" "Helmet applique les en-têtes de sécurité ; le dossier server/ n'est jamais servi"
                "continuité" "un plan de réponse aux incidents, un BIA et un PCA/PRA sont documentés, avec objectifs RTO et RPO"
                "analyse de risques" "un registre de 14 risques (probabilité x impact, risque résiduel) guide les choix de conception"
            }
            front = container "Front statique" "Pages HTML, CSS et JS servies avec une CSP sans script inline." "Cloudflare Pages"
            api = container "Serveur API" "Comptes, sessions, communauté, chat, tableau de bord administrateur." "Node.js / Express, Docker" {
                properties {
                    "mots de passe" "hachés avec scrypt (N=32768) et un sel, 10 à 128 caractères"
                    "sessions" "jeton aléatoire de 256 bits dans un cookie HttpOnly et SameSite=Lax, seule l'empreinte SHA-256 est stockée, révocation possible sur tous les appareils"
                    "contrôle d'accès" "rôle relu dans la base à chaque requête (RBAC), moindre privilège ; le rôle admin n'est donné qu'en ligne de commande sur le serveur"
                    "limitation de débit" "compte verrouillé 15 minutes après 5 échecs, 20 tentatives maximum par IP toutes les 15 minutes"
                    "validation" "requêtes SQL préparées, longueurs maximales, texte brut affiché avec textContent"
                    "CSRF" "contrôle de l'en-tête Origin et Sec-Fetch-Site, SameSite=Lax"
                    "secrets" "dans server/.env hors de Git (gitignore) ; secrets MFA chiffrés en AES-256-GCM"
                    "journalisation" "journal d'audit des connexions, échecs, verrouillages, MFA et modération, conservé 180 jours"
                    "supervision" "tableau de bord administrateur de 8 KPI et 11 KRI avec seuils, alertes e-mail"
                    "photos" "ré-encodées en WebP 256x256 avec un nom aléatoire et l'en-tête nosniff"
                    "chat IA" "réservé aux membres connectés, prompt système et persona côté serveur, clé d'API jamais envoyée au navigateur, quota quotidien par compte, aucun outil accessible au modèle"
                    "appels sortants" "uniquement Google, Facebook et le fournisseur de LLM à des adresses fixes, aucune URL fournie par l'utilisateur"
                    "dépendances" "verrouillées avec package-lock.json et vérifiées avec npm audit tous les mois"
                    "données personnelles" "e-mail et adresse IP ; minimisation, export JSON et suppression du compte en cascade ; RGPD et loi 09-08, déclaration CNDP prévue"
                }
            }
            db = container "Base de données" "Données applicatives." "SQLite"
        }
        llm = softwareSystem "Fournisseur LLM" "Génère les réponses des personnages (OpenRouter ou Gemini)."
        backup = softwareSystem "Dépôt de sauvegarde" "Dépôt GitHub privé qui reçoit des instantanés chiffrés toutes les 2 minutes ; restauration testée avec succès."

        visiteur -> front "Consulte les pages" "HTTPS" {
            properties {
                "encrypted" "true"
                "authenticated" "false"
                "data" "pages statiques"
            }
        }
        visiteur -> api "Se connecte et discute" "HTTPS, cookie de session" {
            properties {
                "encrypted" "true"
                "authenticated" "true"
                "data" "comptes, messages"
            }
        }
        admin -> api "Administre" "HTTPS, session + MFA TOTP"
        api -> db "Lit et écrit" "fichier local" {
            properties {
                "encrypted" "false"
                "authenticated" "false"
                "data" "données applicatives"
            }
        }
        api -> llm "Envoie les messages du chat" "HTTPS, clé d'API" {
            properties {
                "encrypted" "true"
                "authenticated" "true"
                "data" "messages du chat"
            }
        }
        api -> backup "Envoie des instantanés chiffrés" "HTTPS, jeton" {
            properties {
                "encrypted" "true"
                "authenticated" "true"
                "data" "instantané chiffré AES-256-GCM"
            }
        }
    }
    views {
        systemContext vadtd { include * autolayout lr }
    }
}
