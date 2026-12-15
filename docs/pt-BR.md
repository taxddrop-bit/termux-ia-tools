# Ferramentas de IA no Termux

[Guia completo em inglês](../GUIDE.md) · [Idiomas](README.md)

Use o Termux atualizado com Bash, Git, acesso à internet e espaço livre. Claude Code, Antigravity e OpenCode são voltados para ARM64. O DeepSeek Harness aceita ARM64 ou x86-64. A disponibilidade do Codex depende do repositório de pacotes do Termux. Cursor CLI também requer ARM64.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Revise o script antes de executá-lo e mantenha os arquivos do repositório juntos. Depois da instalação, abra a pasta do seu projeto e execute o comando correspondente.

| Ferramenta | Instalar | Abrir | Atualizar |
| --- | --- | --- | --- |
| Codex | `bash codex-termux-setup` | `cdx` | `bash codex-termux-setup --update` |
| Claude Code | `bash claude-termux-setup` | `cld` | `bash claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity-termux-setup` | `agy` | `bash antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek-termux-setup` | `deepseek` ou `dsh web` | `bash deepseek-termux-setup --update` |
| OpenCode | `bash opencode-termux-setup` | `opencode` | `bash opencode-termux-setup --update` |
| Cursor CLI | `bash cursor-termux-setup --install` | `cursor` | `bash cursor-termux-setup --update` |

Se o terminal não encontrar um comando instalado em `~/.local/bin`, execute `export PATH="$HOME/.local/bin:$PATH"` e adicione a linha ao arquivo de inicialização do seu shell. Use `git pull` na pasta do repositório para atualizar os scripts.

O DeepSeek usa um contêiner Debian. A pasta `/root` do contêiner é separada da pasta inicial do Termux. As opções `--source` e `--package` escolhem o método de instalação do DeepSeek e do OpenCode. Nas interfaces compatíveis, **Teclado** abre o teclado do Android e **Linha** insere uma quebra de linha.

## Desinstalar

Execute `bash NOME-DO-INSTALADOR --uninstall` usando um dos nomes da tabela. Escolha **1** para remover o programa e manter os dados locais, **2** para apagar também os dados listados após digitar `DELETE`, ou **0** para cancelar. No DeepSeek, a opção **2** apaga o contêiner Debian e os arquivos guardados nele. Para retomar um chat do Cursor, use `cursor --resume=ID_DO_CHAT`.
