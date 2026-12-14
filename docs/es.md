# Herramientas de IA en Termux

[Guía completa en inglés](../GUIDE.md) · [Idiomas](README.md)

Usa una versión actualizada de Termux con Bash, Git, acceso a Internet y espacio libre. Claude Code, Antigravity y OpenCode están preparados para ARM64. DeepSeek Harness admite ARM64 y x86-64. La disponibilidad de Codex depende del repositorio de paquetes de Termux.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Revisa el script antes de ejecutarlo y mantén juntos los archivos del repositorio. Después de instalar, abre el directorio de tu proyecto y ejecuta el comando correspondiente.

| Herramienta | Instalar | Abrir | Actualizar |
| --- | --- | --- | --- |
| Codex | `bash codex-termux-setup` | `cdx` | `bash codex-termux-setup --update` |
| Claude Code | `bash claude-termux-setup` | `cld` | `bash claude-termux-setup` |
| Antigravity CLI | `bash antigravity-termux-setup` | `agy` | `bash antigravity-termux-setup` |
| DeepSeek Harness | `bash deepseek-termux-setup` | `deepseek` o `dsh web` | `bash deepseek-termux-setup --update` |
| OpenCode | `bash opencode-termux-setup` | `opencode` | `bash opencode-termux-setup --update` |

Si la terminal no encuentra un comando instalado en `~/.local/bin`, ejecuta `export PATH="$HOME/.local/bin:$PATH"` y añade esa línea a la configuración de inicio de tu shell. Usa `git pull` en el directorio del repositorio para actualizar los scripts.

DeepSeek usa un contenedor Debian. Su directorio `/root` es independiente del directorio personal de Termux. Las opciones `--source` y `--package` permiten elegir cómo instalar DeepSeek y OpenCode. En las interfaces compatibles, **Teclado** abre el teclado de Android y **Linha** inserta un salto de línea.

## Desinstalar Codex

Cierra las sesiones abiertas y ejecuta `bash codex-termux-setup --uninstall`. Escribir `APAGAR` confirma la eliminación de la instalación y del directorio predeterminado `~/.codex`, que incluye conversaciones, ajustes, skills y datos de inicio de sesión. Haz una copia de lo que quieras conservar. Consulta la [guía completa](../GUIDE.md) para ver las fuentes oficiales y resolver problemas.
