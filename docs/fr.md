# Outils d’IA dans Termux

[Guide complet en anglais](../GUIDE.md) · [Langues](README.md)

Utilisez une version à jour de Termux avec Bash, Git, un accès à Internet et de l’espace libre. Claude Code, Antigravity et OpenCode ciblent ARM64. DeepSeek Harness prend en charge ARM64 et x86-64. La disponibilité de Codex dépend du dépôt de paquets Termux. Cursor CLI requiert aussi ARM64.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Consultez le script avant de l’exécuter et regroupez les fichiers du dépôt. Après l’installation, ouvrez le dossier du projet et lancez la commande correspondante.

| Outil | Installer | Lancer | Mettre à jour |
| --- | --- | --- | --- |
| Codex | `bash codex/codex-termux-setup` | `cdx` | `bash codex/codex-termux-setup --update` |
| Claude Code | `bash claude-code/claude-termux-setup` | `cld` | `bash claude-code/claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity/antigravity-termux-setup` | `agy` | `bash antigravity/antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek/deepseek-termux-setup` | `deepseek` ou `dsh web` | `bash deepseek/deepseek-termux-setup --update` |
| OpenCode | `bash opencode/opencode-termux-setup` | `opencode` | `bash opencode/opencode-termux-setup --update` |
| Cursor CLI | `bash cursor/cursor-termux-setup --install` | `cursor` | `bash cursor/cursor-termux-setup --update` |
| Gemini API CLI | `bash gemini/gemini-termux-setup --install` | `gemini-api` | `bash gemini/gemini-termux-setup --update` |

Gemini API CLI utilise une clé API Google AI Studio. Lancez `gemini-api auth login` pour la configurer et `gemini-api explore` pour ouvrir l’explorateur.

Lancez `gemini-api chat` et utilisez `/sessions` pour reprendre une discussion. Consultez le [guide des commandes et de MCP](../GUIDE.md#interactive-gemini-chat). Utilisez Ctrl+T pour afficher les commandes et leurs résultats ou pour revoir une demande en attente.

Si le terminal ne trouve pas une commande installée dans `~/.local/bin`, exécutez `export PATH="$HOME/.local/bin:$PATH"` et ajoutez cette ligne au fichier de démarrage de votre shell. Pour mettre à jour les scripts, lancez `git pull` dans le dossier du dépôt.

DeepSeek utilise un conteneur Debian. Son dossier `/root` est distinct du dossier personnel de Termux. Les options `--source` et `--package` permettent de choisir le mode d’installation de DeepSeek et d’OpenCode. Dans les interfaces compatibles, **Teclado** ouvre le clavier Android et **Linha** insère un saut de ligne.

Lancez `gemini-api chat resume` pour sélectionner une discussion du dossier actuel. Utilisez `/sessions` pour parcourir tous les dossiers.

Utilisez `/actions` pour consulter les résultats enregistrés et `/compact` pour résumer le contexte. Pour Codex, lancez `cdx actions` dans un autre terminal.

## Désinstaller

Exécutez `bash NOM-DE-L-INSTALLATEUR --uninstall` avec un des noms du tableau. Choisissez **1** pour désinstaller le programme et conserver les données locales, **2** pour supprimer également les données indiquées après avoir saisi `DELETE`, ou **0** pour annuler. Avec DeepSeek, l’option **2** supprime le conteneur Debian et les fichiers qu’il contient. Pour reprendre une conversation Cursor, utilisez `cursor --resume=ID_DE_LA_CONVERSATION`.
