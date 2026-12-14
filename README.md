# IA no Termux

Coleção de scripts Bash para instalar e configurar ferramentas de IA no Termux (Android), com documentação em português. Os instaladores utilizam métodos e fontes upstream descritos nos próprios scripts.

**Compatibilidade depende do projeto upstream, versão do Termux, arquitetura e serviços externos.** Leia o script antes de executá-lo. Os scripts podem instalar pacotes, baixar código/binários, modificar arquivos em `$HOME` e abrir fluxos de autenticação.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `antigravity-termux-setup` | Prepara o Termux ARM64 e executa o instalador oficial do Antigravity CLI (`agy`), configura PATH e integração do navegador. |
| `claude-termux-setup` | Instala Claude Code com Node.js e `glibc-runner`/`termux-chroot`, e cria o comando `cld`. |
| `codex-termux-setup` | Instala/atualiza e administra Codex via pacote do Termux; cria o lançador `cdx` e oferece opções de configuração. |
| `deepseek-termux-setup` | Instala DeepSeek Harness em ambiente isolado `proot-distro`; cria `dsh` e o atalho `deepseek`. |
| `opencode-termux-setup` | Instala OpenCode no Termux ARM64 a partir do código oficial ou pacote, com runtime compatível; cria `opencode`. |
| `termux-agent-keys.sh` | Funções auxiliares usadas pelos lançadores para mostrar teclas extras durante uso interativo e restaurar o layout ao sair. |

`ytmp3` e `ytmp4` não fazem parte deste repositório.

## Requisitos

- Android com Termux atualizado, preferencialmente instalado de uma fonte oficial. Não misture APKs de origens/assinaturas diferentes.
- Internet e espaço livre. Algumas instalações compilam dependências e podem levar tempo/consumir memória.
- Arquitetura suportada pelo instalador escolhido: Antigravity e OpenCode exigem ARM64; Claude foi preparado para ARM64; DeepSeek Harness aceita ARM64 ou x86-64; consulte `codex-termux-setup --help` e o estado dos repositórios do Termux para Codex.
- Autenticação/assinatura/chaves válidas para cada serviço, quando exigidas. Este repositório não fornece acesso pago nem credenciais.

## Baixar

Via SSH (requer chave SSH cadastrada no GitHub):

```sh
git clone git@github.com:taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Ou via HTTPS:

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

## Instalação e uso

Inspecione o script antes de executar. Exemplo:

```sh
less codex-termux-setup
bash codex-termux-setup
```

Para os demais, substitua o nome pelo instalador escolhido:

```sh
bash antigravity-termux-setup
bash claude-termux-setup
bash deepseek-termux-setup
bash opencode-termux-setup
```

Execute um instalador por vez e leia as mensagens. Eles podem atualizar pacotes, instalar dependências e alterar configurações locais. Para ver opções específicas:

```sh
bash codex-termux-setup --help
bash deepseek-termux-setup --help
bash opencode-termux-setup --help
```

Comandos criados pelos instaladores (conforme o script): `agy`, `cld`, `cdx`, `dsh`/`deepseek` e `opencode`. A primeira execução pode exigir login ou configuração de API. Faça isso apenas seguindo o fluxo oficial do serviço.

## Atualizar os scripts

```sh
cd termux-ia-tools
git pull
```

As ferramentas instaladas podem ter mecanismo de atualização próprio. Consulte `--help`/`--status` no instalador correspondente antes de atualizar ou remover. No Codex, por exemplo, o instalador documenta `--update`, `--status` e outras opções.

## Segurança

- Revise os scripts e URLs de download antes da execução; eles executam ações no seu ambiente Termux.
- Nunca compartilhe tokens, chaves de API, `auth.json`, logs privados ou variáveis de ambiente com segredos.
- Não execute scripts obtidos de cópias não confiáveis do repositório.
- Dependências e serviços externos têm termos, requisitos e licenças próprios. Este projeto não é afiliado à Anthropic, Google, OpenAI, DeepSeek, OpenCode ou Termux.
- Os instaladores dependem de repositórios e publicações de terceiros, que podem mudar ou ficar indisponíveis. Nenhuma compatibilidade futura é garantida.

## Solução de problemas

1. Atualize o Termux e confirme a arquitetura com `uname -m`.
2. Rode novamente o comando com Bash e leia a primeira mensagem de erro.
3. Verifique espaço, conexão, dependências e autenticação do serviço.
4. Consulte a documentação oficial do projeto que falhou.
5. Ao abrir uma issue, remova antes qualquer dado pessoal, caminho privado, token ou chave.

## Licença

Ainda não há licença definida. Até que uma licença seja publicada, não se deve presumir permissão para redistribuir ou modificar os arquivos. Consulte os avisos/licenças dos projetos upstream referenciados.
