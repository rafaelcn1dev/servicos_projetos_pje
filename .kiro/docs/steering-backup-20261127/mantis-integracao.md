# Integração com o Mantis (TJPE)

## Regra

Quando o usuário pedir para **ler, acessar, abrir, consultar, analisar ou ver** um mantis
(ex.: "leia o mantis 179927", "acesse o mantis 0179927", "analise o chamado 179927"),
**executar o script** e ler a saída:

```bash
scripts/mantis-get.sh <id>
```

- `<id>` é o número do mantis **sem zeros à esquerda** (`0179927` -> `179927`).
- Executar com a ferramenta de terminal (`execute_bash`), com `cwd` em `c:\dev\pje`.
- Usar a saída (resumo, descrição, campos customizados, anexos e notas) como contexto
  para a análise. Não pedir ao usuário para colar o conteúdo do chamado.
- Para ver o XML cru: `scripts/mantis-get.sh <id> --raw`.

## Credenciais

- Ficam em `~/.mantis.env` (`C:\Users\rafacTJ\.mantis.env`) ou nas variáveis
  `MANTIS_USER` e `MANTIS_PASS`. O script as carrega sozinho.
- **Nunca** ler, exibir ou ecoar o conteúdo de `~/.mantis.env`, nem pedir usuário/senha no chat.
- Se o script retornar "Credenciais ausentes" ou "Access denied", informar o usuário
  para conferir o `~/.mantis.env`. Não tentar contornar.

## Git

- `scripts/mantis-get.sh` está no `.git/info/exclude` (exclusão local) e **nunca deve ser
  commitado**. Não removê-lo do exclude, não usar `git add -f` nele.
- Não incluí-lo em commits, nem alterar o `.gitignore` do projeto por causa dele.

## Mantis são somente leitura

O script só consulta (`mc_issue_get`). Não criar, alterar nem comentar chamados.
