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
| Codex | `bash codex/codex-termux-setup` | `codex` / `cdx` | `bash codex/codex-termux-setup --update` |
| Claude Code | `bash claude-code/claude-termux-setup` | `claude` / `cld` | `bash claude-code/claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity/antigravity-termux-setup` | `antigravity` / `agy` | `bash antigravity/antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek/deepseek-termux-setup` | `deepseek` ou `dsh web` | `bash deepseek/deepseek-termux-setup --update` |
| OpenCode | `bash opencode/opencode-termux-setup` | `opencode` | `bash opencode/opencode-termux-setup --update` |
| Cursor CLI | `bash cursor/cursor-termux-setup --install` | `cursor` | `bash cursor/cursor-termux-setup --update` |
| Gemini API CLI | `bash gemini/gemini-termux-setup --install` | `gemini` / `gemini-api` | `bash gemini/gemini-termux-setup --update` |

A Gemini API CLI usa uma chave da API do Google AI Studio. Use `gemini-api auth login` para configurar e `gemini-api explore` para abrir a interface de exploração.

Os comandos oficiais rodam diretamente no binário Go compilado para Android. Use `gemini-api --help` para listar as operações e `gemini-api explore --dry-run` para testar o preenchimento sem enviar a solicitação. Pressione `/` para buscar e Enter para selecionar. O explorador volta ao terminal após uma operação. O `gemini-api chat` é uma extensão opcional para conversas, edição de arquivos e execução de comandos com aprovação.

Para testar o formato de um pedido de imagem, use `gemini-api image sky --dry-run`. A opção `--previous-interaction-id` precisa do ID da interação anterior da API. Se o erro 429 indicar zero solicitações diárias gratuitas, o modelo não tem cota gratuita nesse projeto. [Exemplos de imagem e comandos nativos](../GUIDE.md#native-commands-and-explore).

Use `gemini-api chat` para conversar, `/sessions` para retomar conversas e `/fallback` para reenviar uma mensagem que falhou no Flash-Lite. Consulte o [guia de comandos e MCP](../GUIDE.md#interactive-gemini-chat). Use Ctrl+T para expandir os comandos e as saídas da conversa aberta. Durante uma aprovação, Ctrl+T reabre a prévia.

Se o terminal não encontrar um comando instalado em `~/.local/bin`, execute `export PATH="$HOME/.local/bin:$PATH"` e adicione a linha ao arquivo de inicialização do seu shell. Use `git pull` na pasta do repositório para atualizar os scripts.

O DeepSeek usa um contêiner Debian. A pasta `/root` do contêiner é separada da pasta inicial do Termux. As opções `--source` e `--package` escolhem o método de instalação do DeepSeek e do OpenCode. Nas interfaces compatíveis, **KEYBOARD** abre o teclado do Android e **JMP** insere uma quebra de linha.

Execute `gemini-api chat resume` para escolher uma conversa da pasta atual. Use `/sessions` para ver todas as pastas.

Use `/actions` para ver saídas salvas e `/compact` para resumir o contexto. No Codex, execute `cdx actions` em outro terminal.

## Desinstalar

Execute `bash NOME-DO-INSTALADOR --uninstall` usando um dos nomes da tabela. Escolha **1** para remover o programa e manter os dados locais, **2** para apagar também os dados listados após digitar `DELETE`, ou **0** para cancelar. No DeepSeek, a opção **2** apaga o contêiner Debian e os arquivos guardados nele. Para retomar um chat do Cursor, use `cursor --resume=ID_DO_CHAT`.
