## pick

Uma CLI minúscula que guarda seus comandos de shell mais usados e insere o que você escolher direto no cursor do readline. Sem copiar, sem colar, sem redigitar.

O `pick` abre um menu do [fzf](https://github.com/junegunn/fzf) com comandos organizados num arquivo JSON, ordenados pela frequência de uso. Ao escolher uma entrada, ela é inserida direto no seu prompt atual, então você pode editá-la e apertar enter.

## Recursos

- **Seleção fuzzy** dos comandos guardados, via `fzf`
- **Ordenação por uso**: os comandos que você escolhe mais vezes vão subindo para o topo
- **Inserção inline** no cursor do readline para `bash` e `zsh`
- **Armazenamento mínimo e editável**: um `commands.json` simples que é seu
- **Gravação atômica das estatísticas**, para que uma queda nunca corrompa seus dados de uso
- **Zero dependências de runtime** além do próprio `fzf`

## Requisitos

- [`fzf`](https://github.com/junegunn/fzf) no seu `PATH`
- `bash` ou `zsh` (para a integração com o shell)

> O `pyproject.toml` exige Python 3.14 (`requires-python = ">=3.14"`). Se o `pip` do seu sistema estiver ligado a um interpretador mais antigo, use `python3.14 -m pip ...` explicitamente (veja abaixo).

## Instalação

Dá para instalar este projeto com [uv](https://docs.astral.sh/uv/), `pip` ou `pipx`. Escolha o que combina com seu fluxo de trabalho.

### Com uv (recomendado pelo projeto)

Instale o `uv` primeiro, caso ainda não tenha. Depois, a partir de um checkout do repositório:

```sh
uv sync
uv pip install -e .
```

Isso instala o entry point `pck` no ambiente gerenciado pelo uv. Para deixá-lo disponível globalmente, adicione o diretório `bin` desse ambiente ao seu `PATH` ou instale como ferramenta:

```sh
uv tool install .
```

O `uv tool install` coloca o executável `pck` em `~/.local/bin` (por padrão). Confira se esse diretório está no seu `PATH`:

```sh
# adicione ao ~/.bashrc ou ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
```

### Com pip

A partir de um checkout do repositório:

```sh
# instalação de usuário (sem root, sem venv): vai para ~/.local/bin
python -m pip install --user .

# ou dentro do virtualenv ativo
python -m pip install .
```

O `pip install --user` coloca o `pck` em `~/.local/bin`. Se o `pck` não for encontrado depois, adicione esse diretório ao seu `PATH`:

```sh
# adicione ao ~/.bashrc ou ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
```

### Com pipx

O [pipx](https://pipx.pypa.io/) instala ferramentas de CLI em ambientes isolados e as expõe no seu `PATH` (também via `~/.local/bin`):

```sh
pipx install .
```

## Configuração

Crie seu arquivo de comandos e configure a integração com o shell.

### 1. Crie o arquivo de comandos

```sh
pck --create
```

Isso grava um documento vazio em `~/.config/pick/commands.json`.

### 2. Adicione alguns comandos

Edite o arquivo e inclua entradas assim:

```json
{
  "commands": [
    { "command": "git rebase -i HEAD~3", "tags": ["git"] },
    { "command": "docker compose up -d --build", "tags": ["docker"] },
    { "command": "rg --hidden --glob '!.git' ''" }
  ]
}
```

Só o campo `command` é obrigatório; `tags` é opcional.

### 3. Instale a integração com o shell

Imprima o trecho correspondente ao seu shell e anexe manualmente:

```sh
pck --setup
```

Ou deixe o `pick` anexar ao seu rc file automaticamente:

```sh
pck --setup --install
```

A instalação automática funciona para `bash`, `zsh`, `fish` e `powershell`. Para outros shells, o `pck --setup` imprime o trecho de bash para você adaptar.

A integração associa o seletor a **`Alt+P`** (`\ep` no bash, `^[p` no zsh), que abre o `fzf` e insere a seleção no cursor.

## Uso

Com a integração ativa, aperte `Alt+P` em qualquer prompt:

```
$ » 
```

Escolha um comando e ele aparece inline:

```
$ git rebase -i HEAD~3
```

Você também pode abrir o seletor diretamente. Rodar `pck` sem flags abre o seletor e imprime o comando escolhido no stdout (é isso que a integração com o shell usa por baixo dos panos):

```sh
# Abre o seletor e imprime a seleção no stdout
pck
```

### Comandos

| Flag        | Descrição                                                     |
| ----------- | ------------------------------------------------------------- |
| *(nenhuma)* | Abre o seletor e imprime o comando escolhido no stdout        |
| `--create`  | Cria um `commands.json` vazio (dá erro se já existir)         |
| `--setup`   | Imprime o trecho de integração com o shell                    |
| `--install` | Junto com `--setup`, anexa o trecho ao seu rc file            |

## Como funciona

O `pick` é pequeno de propósito:

- **`data.py`** carrega e valida o `commands.json` (a fonte da verdade do que você pode escolher)
- **`stats.py`** registra um `run_count` por comando em `stats.json`, gravado de forma atômica via arquivo temporário
- **`fzf.py`** formata as entradas e chama o `fzf`, devolvendo o comando escolhido
- **`output.py`** escreve o comando selecionado no stdout, que a integração com o shell insere no buffer do readline
- **`setup.py`** gera e, se pedido, instala os trechos para bash/zsh/fish/powershell
- **`cli.py`** amarra tudo atrás do entry point `pck`

Os comandos são ordenados por contagem de uso antes de irem para o `fzf`, então seus favoritos de muscle memory ficam perto do topo.

### Arquivos

| Caminho                        | Propósito                        |
| ------------------------------ | -------------------------------- |
| `~/.config/pick/commands.json` | Seus comandos organizados        |
| `~/.config/pick/stats.json`    | Contagens de uso por comando     |

## Desenvolvimento

```sh
# Instala o projeto e o ambiente de dev
uv sync

# Roda a CLI a partir do código-fonte
uv run pck --help

# Roda como módulo
uv run python -m pick --help
```

Para adicionar um recurso, edite o módulo relevante em `src/pick/`. As peças são deliberadamente desacopladas para que cada uma possa ser testada isoladamente.
