# Guia detalhado

## Claude Code (`claude-termux-setup`)

O script atualiza os pacotes e instala Node.js, `proot`, ferramentas auxiliares e `glibc-runner`. Em seguida instala Claude Code para Linux ARM64, localiza o executável/CLI, prepara `~/.claude`, instala `termux-agent-keys.sh` e cria o comando `cld` em `$PREFIX/bin`. O lançador configura certificados, locale e ambiente e usa `termux-chroot` para iniciar o Claude. Use `cld` na pasta do projeto. A autenticação inicial é feita pelo próprio Claude Code.

## Codex (`codex-termux-setup`)

O instalador usa o gerenciador de pacotes do Termux para instalar/atualizar o pacote Codex e cria o comando `cdx`. Consulte `bash codex-termux-setup --help` para opções como `--install`, `--update`, `--status`, `--uninstall`, `--mcp-tools`, `--keyboard-key`, `--question-menu`, `--dex-profile`, `--confirm-here` e `--confirm-all`. A ajuda do script descreve efeitos e requisitos de cada opção. Para iniciar: `cdx` dentro do projeto. Revise cuidadosamente confirmações e confiança de diretório.

## DeepSeek Harness (`deepseek-termux-setup`)

Instala o Harness oficial do repositório `deepseek-ai/deepseek-harness` em um container `proot-distro` isolado, guarda instalação e dados separadamente e cria `dsh`/`deepseek`. No primeiro uso, rode `bash deepseek-termux-setup --help`; opções incluem instalação/atualização/estado e método `--source` ou `--package`. `dsh --help` mostra os modos. `deepseek` abre o modo web por padrão; confira a URL local exibida e autentique conforme o Harness.

## OpenCode (`opencode-termux-setup`)

Instalador para Termux ARM64. Pode compilar a CLI oficial a partir do código-fonte (`--source`, padrão) ou adaptar o pacote publicado (`--package`). Cria comando `opencode`, mantém dados do usuário e possui operações `--install`, `--update`, `--status`. Consulte `bash opencode-termux-setup --help`. Verifique os requisitos de memória/armazenamento antes de compilar.

## Antigravity CLI (`antigravity-termux-setup`)

Requer Termux nativo ARM64. Atualiza pacotes, baixa e executa `https://antigravity.google/cli/install.sh`, adiciona `~/.local/bin` ao PATH e configura `xdg-open` como ponte para `termux-open` quando aplicável. Confere `agy --version`. Depois, reabra o Termux ou rode `source ~/.bashrc`; use `agy` dentro de um projeto. O primeiro login usa conta Google ou a opção de API indicada pela documentação do fornecedor.

## Teclas extras (`termux-agent-keys.sh`)

Biblioteca Bash carregada pelos lançadores Claude/OpenCode e pelo instalador Codex. Durante uma sessão interativa, coordena com `flock`, configura temporariamente as teclas extras do Termux com a ação Linha (Ctrl+J), e tenta restaurar o layout anterior ao sair. Em geral, não é necessário executar este arquivo diretamente. O Termux:API é separado e só é necessário para recursos de clipboard mencionados pelo instalador Antigravity.

## Dados e remoção

Os caminhos variam por ferramenta (`~/.claude`, `~/.codex`, `~/.local/share/...` e `$PREFIX/bin`). Leia o respectivo instalador e use suas opções documentadas; não remova diretórios manualmente sem verificar se contêm conversas, configuração ou credenciais que deseja preservar.
