# Herramientas de IA en Termux

[Guía completa en inglés](../GUIDE.md) · [Idiomas](README.md)

Usa una versión actualizada de Termux con Bash, Git, acceso a Internet y espacio libre. Claude Code, Antigravity y OpenCode están preparados para ARM64. DeepSeek Harness admite ARM64 y x86-64. La disponibilidad de Codex depende del repositorio de paquetes de Termux. Cursor CLI también requiere ARM64.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Revisa el script antes de ejecutarlo y mantén juntos los archivos del repositorio. Después de instalar, abre el directorio de tu proyecto y ejecuta el comando correspondiente.

| Herramienta | Instalar | Abrir | Actualizar |
| --- | --- | --- | --- |
| Codex | `bash codex/codex-termux-setup` | `codex` / `cdx` | `bash codex/codex-termux-setup --update` |
| Claude Code | `bash claude-code/claude-termux-setup` | `claude` / `cld` | `bash claude-code/claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity/antigravity-termux-setup` | `antigravity` / `agy` | `bash antigravity/antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek/deepseek-termux-setup` | `deepseek` o `dsh web` | `bash deepseek/deepseek-termux-setup --update` |
| OpenCode | `bash opencode/opencode-termux-setup` | `opencode` | `bash opencode/opencode-termux-setup --update` |
| Cursor CLI | `bash cursor/cursor-termux-setup --install` | `cursor` | `bash cursor/cursor-termux-setup --update` |
| Gemini API CLI | `bash gemini/gemini-termux-setup --install` | `gemini` / `gemini-api` | `bash gemini/gemini-termux-setup --update` |

Gemini API CLI usa una clave de la API de Google AI Studio. Ejecuta `gemini-api auth login` para configurarla y `gemini-api explore` para abrir el explorador.

Los comandos oficiales se ejecutan directamente en el binario Go para Android. Usa `gemini-api --help` para verlos y `gemini-api explore --dry-run` para preparar una operación sin enviarla. La extensión opcional `gemini-api chat` añade conversaciones, edición de archivos y comandos con aprobación. [Comandos nativos y ejemplos de imágenes](../GUIDE.md#native-commands-and-explore).

Ejecuta `gemini-api chat` y usa `/sessions` para volver a una conversación. Consulta la [guía de comandos y MCP](../GUIDE.md#interactive-gemini-chat). Usa Ctrl+T para ver los comandos y sus resultados. Si hay una autorización pendiente, se abre la vista previa.

Si la terminal no encuentra un comando instalado en `~/.local/bin`, ejecuta `export PATH="$HOME/.local/bin:$PATH"` y añade esa línea a la configuración de inicio de tu shell. Usa `git pull` en el directorio del repositorio para actualizar los scripts.

DeepSeek usa un contenedor Debian. Su directorio `/root` es independiente del directorio personal de Termux. Las opciones `--source` y `--package` permiten elegir cómo instalar DeepSeek y OpenCode. En las interfaces compatibles, **KEYBOARD** abre el teclado de Android y **JMP** inserta un salto de línea.

Ejecuta `gemini-api chat resume` para elegir una conversación del directorio actual. Usa `/sessions` para ver todos los directorios.

Usa `/actions` para consultar los resultados guardados y `/compact` para resumir el contexto. Para Codex, ejecuta `cdx actions` en otra terminal.

## Desinstalar

Ejecuta `bash NOMBRE-DEL-INSTALADOR --uninstall` con uno de los nombres de la tabla. Elige **1** para quitar el programa y conservar los datos locales, **2** para borrar también los datos indicados tras escribir `DELETE`, o **0** para cancelar. En DeepSeek, la opción **2** borra el contenedor Debian y los archivos guardados en él. Para reanudar un chat de Cursor, usa `cursor --resume=ID_DEL_CHAT`.
