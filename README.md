# Alerte Twitch → Discord (webhook + GitHub Actions)

Toutes les 5 minutes, GitHub vérifie si tes amis sont en live et poste un message
avec le lien de leur chaîne dans ton salon Discord. Ton PC peut être éteint.

## 1. Créer le webhook Discord
Paramètres du salon > **Intégrations** > **Webhooks** > **Nouveau webhook** > **Copier l'URL**.

## 2. Créer l'application Twitch
https://dev.twitch.tv/console > **Register Your Application**
(Redirect URL : `http://localhost`, type : Confidential). Récupère le **Client ID** et le **Client Secret**.

## 3. Mettre le projet sur GitHub
Crée un dépôt **public** et envoie-y ces fichiers (en gardant le dossier `.github/workflows/`).

> Pourquoi public ? Sur un dépôt public, GitHub Actions est gratuit et illimité.
> En privé, le quota gratuit serait dépassé en quelques jours (une exécution toutes les 5 min).
> Tes clés restent cachées : elles sont dans les *secrets*, pas dans le code.

## 4. Ajouter les clés
Dans le dépôt : **Settings > Secrets and variables > Actions**

Onglet **Secrets** → *New repository secret* :
- `DISCORD_WEBHOOK_URL`
- `TWITCH_CLIENT_ID`
- `TWITCH_CLIENT_SECRET`

Onglet **Variables** → *New repository variable* :
- `STREAMERS` : pseudos Twitch séparés par des virgules (ex : `pseudo1,pseudo2`)
- `MENTION` (optionnel) : `@everyone`, `@here` ou `<@&ID_DU_ROLE>`

## 5. Tester
Onglet **Actions** > **Alerte Twitch** > **Run workflow**. Regarde les logs pour vérifier que tout va bien.

## À savoir
- GitHub ne lance pas toujours pile à l'heure : l'alerte peut arriver avec 5 à 15 min de retard aux heures chargées.
- Si quelqu'un est déjà en live au premier lancement, il sera annoncé une fois (normal).
- GitHub peut désactiver les tâches programmées d'un dépôt public après 60 jours sans activité :
  si ça arrive, tu reçois un mail et il suffit de cliquer sur « Enable workflow » dans l'onglet Actions.
