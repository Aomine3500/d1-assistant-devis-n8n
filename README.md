# D1 – Assistant devis (n8n + IA)
 
> Vos demandes de devis traitées en 2 minutes, validées d'un clic.
 
**English summary:** an n8n workflow for trade businesses. It reads quote requests
(e-mail or web form), extracts the job details with an LLM, prices them from the
company's own catalogue, builds the PDF quote and the Gmail draft, then waits for the
owner's approval on Telegram before sending anything.
 
🎬 **Vidéo de démonstration (1 min 20) :** https://youtu.be/JCvAfYHYkqc
 
## Le problème
 
Un artisan reçoit 20 demandes de devis par semaine, par e-mail et par formulaire.
Il faut lire chaque message, retrouver les prix, rédiger le devis et la réponse,
puis suivre les relances. Tout cela se fait le soir, après les chantiers.
 
## Ce que fait le workflow
 
1. **Réception** : e-mail Gmail ou formulaire web (webhook).
2. **Extraction IA** : client, adresse du chantier, travaux, quantités, urgence,
   informations manquantes (JSON structuré, plusieurs chantiers par e-mail).
3. **Chiffrage** : prix et TVA lus dans le catalogue Google Sheets, jamais inventés
   par l'IA ; les travaux hors catalogue passent en « à chiffrer après visite ».
4. **Documents** : devis Google Docs → PDF, brouillon Gmail dans le fil du client
   (français ou arabe, de droite à gauche).
5. **Validation humaine** : message Telegram avec ✅ Envoyer / ✏️ À revoir.
   Rien ne part sans l'accord de l'artisan.
6. **Suivi** : statut de chaque dossier dans Google Sheets, relances rattachées
   au dossier d'origine, alertes d'erreur, rapport par e-mail chaque soir à 22 h.
 
## Cas gérés (test de 20 demandes)
 
| Cas | Réponse préparée |
|---|---|
| Demande complète | Devis PDF + e-mail |
| Demande incomplète | E-mail qui pose les bonnes questions |
| Travaux hors métier | Refus poli |
| Deux chantiers dans un e-mail | Deux devis séparés |
| Relance du client | Réponse rattachée au dossier d'origine |
| Message en arabe | Réponse en arabe, mise en page RTL |
 
Résultat du test : 20 demandes → 21 dossiers, 18 devis, 1 refus, 1 demande
d'informations, 1 relance rattachée ; moins d'une minute entre la réception
et le message de validation.
 
## Architecture
 
```
Gmail / Formulaire → Normaliser → Extraction IA (Groq) → Contrôles et statut
  → Suivi (Sheets) → Selon le statut
     ├ reçue       → Calcul du devis → Docs → PDF ┐
     ├ incomplète  → Questions                    ├→ Brouillon Gmail → Telegram ✅/✏️ → Envoi
     ├ hors métier → Refus poli                   │
     └ relance     → Dossier d'origine → Réponse ─┘
Workflows annexes : D1 – Erreurs (Error Trigger) · D1 – Rapport du soir (22 h)
```
 
## Outils
 
n8n (auto-hébergé) · Groq (`openai/gpt-oss-120b`) · Gmail API · Google Sheets ·
Google Docs · Google Drive · Telegram Bot API
 
## Contenu du dépôt
 
| Dossier | Contenu |
|---|---|
| `workflows/` | Les 4 workflows n8n (exports nettoyés) |
| `data/` | Catalogue de prix fictif et 20 demandes de test |
| `docs/` | Captures et modèle de devis |
| `scripts/` | `nettoyer_export.py` : retire les identifiants avant publication |
 
## Installation
 
1. Importer les 4 fichiers de `workflows/` dans n8n (menu **Import from File**).
2. Créer les credentials : Gmail OAuth2, Google Sheets, Google Docs, Google Drive,
   Groq, Telegram.
3. Importer `data/catalogue_exemple.csv` dans un Google Sheets (onglets
   `Catalogue_D1`, `Suivi_D1`, `Erreurs`) et copier le modèle de devis dans Drive.
4. Remplacer les valeurs `VOTRE_...` (documents, Chat ID) et `devis@exemple.com`.
5. Laisser `MODE_TEST = true` dans **Préparer le brouillon** : tous les envois
   partent alors vers l'adresse de test.
6. Lancer **D1 – Tests** pour rejouer les 20 demandes.
 
## Limites connues
 
- Quand un e-mail contient plusieurs chantiers, les validations Telegram
  arrivent l'une après l'autre.
- En local, les boutons Telegram ne fonctionnent que depuis le PC qui fait
  tourner n8n ; une instance en ligne (`WEBHOOK_URL`) lève cette limite.
- Les pièces jointes sont listées mais leur contenu n'est pas analysé.
 
## Auteur
 
**Ahmed Znouda** – Développeur Full-Stack & Automatisation IA
[ahmedznouda.info](https://ahmedznouda.info) ·
[LinkedIn](https://www.linkedin.com/in/ahmedznouda)
 
Les données de ce dépôt (entreprise, clients, prix) sont fictives.
