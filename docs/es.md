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
| Codex | `bash codex-termux-setup` | `cdx` | `bash codex-termux-setup --update` |
| Claude Code | `bash claude-termux-setup` | `cld` | `bash claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity-termux-setup` | `agy` | `bash antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek-termux-setup` | `deepseek` o `dsh web` | `bash deepseek-termux-setup --update` |
| OpenCode | `bash opencode-termux-setup` | `opencode` | `bash opencode-termux-setup --update` |
| Cursor CLI | `bash cursor-termux-setup --install` | `cursor` | `bash cursor-termux-setup --update` |

Si la terminal no encuentra un comando instalado en `~/.local/bin`, ejecuta `export PATH="$HOME/.local/bin:$PATH"` y añade esa línea a la configuración de inicio de tu shell. Usa `git pull` en el directorio del repositorio para actualizar los scripts.

DeepSeek usa un contenedor Debian. Su directorio `/root` es independiente del directorio personal de Termux. Las opciones `--source` y `--package` permiten elegir cómo instalar DeepSeek y OpenCode. En las interfaces compatibles, **Teclado** abre el teclado de Android y **Linha** inserta un salto de línea.

## Desinstalar

Ejecuta `bash NOMBRE-DEL-INSTALADOR --uninstall` con uno de los nombres de la tabla. Elige **1** para quitar el programa y conservar los datos locales, **2** para borrar también los datos indicados tras escribir `DELETE`, o **0** para cancelar. En DeepSeek, la opción **2** borra el contenedor Debian y los archivos guardados en él. Para reanudar un chat de Cursor, usa `cursor --resume=ID_DEL_CHAT`.
