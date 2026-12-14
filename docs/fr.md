# Outils d’IA dans Termux

[Guide complet en anglais](../GUIDE.md) · [Langues](README.md)

Utilisez une version à jour de Termux avec Bash, Git, un accès à Internet et de l’espace libre. Claude Code, Antigravity et OpenCode ciblent ARM64. DeepSeek Harness prend en charge ARM64 et x86-64. La disponibilité de Codex dépend du dépôt de paquets Termux.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Consultez le script avant de l’exécuter et regroupez les fichiers du dépôt. Après l’installation, ouvrez le dossier du projet et lancez la commande correspondante.

| Outil | Installer | Lancer | Mettre à jour |
| --- | --- | --- | --- |
| Codex | `bash codex-termux-setup` | `cdx` | `bash codex-termux-setup --update` |
| Claude Code | `bash claude-termux-setup` | `cld` | `bash claude-termux-setup` |
| Antigravity CLI | `bash antigravity-termux-setup` | `agy` | `bash antigravity-termux-setup` |
| DeepSeek Harness | `bash deepseek-termux-setup` | `deepseek` ou `dsh web` | `bash deepseek-termux-setup --update` |
| OpenCode | `bash opencode-termux-setup` | `opencode` | `bash opencode-termux-setup --update` |

Si le terminal ne trouve pas une commande installée dans `~/.local/bin`, exécutez `export PATH="$HOME/.local/bin:$PATH"` et ajoutez cette ligne au fichier de démarrage de votre shell. Pour mettre à jour les scripts, lancez `git pull` dans le dossier du dépôt.

DeepSeek utilise un conteneur Debian. Son dossier `/root` est distinct du dossier personnel de Termux. Les options `--source` et `--package` permettent de choisir le mode d’installation de DeepSeek et d’OpenCode. Dans les interfaces compatibles, **Teclado** ouvre le clavier Android et **Linha** insère un saut de ligne.

## Désinstaller Codex

Fermez les sessions ouvertes et lancez `bash codex-termux-setup --uninstall`. Saisissez `APAGAR` pour confirmer la suppression de l’installation et du dossier par défaut `~/.codex`, qui contient notamment les conversations, les réglages, les skills et les données de connexion. Sauvegardez les fichiers à conserver. Consultez le [guide complet](../GUIDE.md) pour les sources officielles et le dépannage.
