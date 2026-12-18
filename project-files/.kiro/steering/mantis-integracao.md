---
inclusion: auto
name: mantis-integracao
description: Como ler um mantis via MCP mantis (tools mantis_get e mantis_anexo)
---
# Integração com o Mantis (TJPE)

## Regra

Quando o usuário pedir para **ler, acessar, abrir, consultar, analisar ou ver** um mantis
(ex.: "leia o mantis 179927", "analise o chamado 0179927"), usar as tools do MCP `mantis`:

- `mantis_get(issue_id)`: resumo, campos customizados, descrição, anexos (com id) e notas.
- `mantis_anexo(issue_id, anexo_id)`: baixa e extrai texto de PDF, DOCX e arquivos de texto.
  `anexo_id` vazio baixa todos.

- `issue_id` é o número sem zeros à esquerda (`0179927` -> `179927`; zeros também são aceitos).
- Não pedir ao usuário para colar o conteúdo do chamado.
- Se o chamado tiver anexos, chamar `mantis_anexo` sem pedir confirmação.
- Imagens e PDFs escaneados passam por OCR local (Tesseract `por`); o texto vem na resposta e fica salvo em
  `.kiro/tmp/mantis/<id>/<anexo>.ocr.md` ou `.ocr.txt`. Ler a imagem/PNG com `read_file` só quando o aspecto
  visual importar ou quando a tool avisar que não houve OCR.
- Anexo longo: a resposta vem truncada em 20.000 caracteres; buscar no arquivo salvo com `grep` em vez de reler
  tudo (ver `leitura-pdf-economia-tokens`).

## Se o MCP `mantis` não estiver disponível

Fallback (somente quem tem os scripts locais): `scripts/mantis-get.sh <id>` e
`scripts/mantis-anexo.sh <id> [id_anexo]`, com `cwd` na raiz do workspace.
Se nem o MCP nem os scripts existirem, orientar o usuário a executar
`.kiro/mcp-servers/mantis/setup-mantis.bat` (ver README da pasta).

## Credenciais

- Ficam em `~/.mantis.env` (criado pelo `setup-mantis.bat`) ou nas variáveis `MANTIS_USER`/`MANTIS_PASS`.
- **Nunca** ler, exibir ou ecoar o conteúdo de `~/.mantis.env`, nem pedir usuário/senha no chat.
- Se a tool retornar "Credenciais ausentes" ou "Erro do Mantis", orientar o usuário a rodar
  `setup-mantis.bat` novamente. Não tentar contornar.

## Git

- `scripts/mantis-*.sh` e `.kiro/` estão no `.git/info/exclude` (exclusão local): nunca commitar,
  não usar `git add -f`, não alterar o `.gitignore` do projeto por causa deles.

## Mantis são somente leitura

O MCP só chama `mc_issue_get` e `mc_issue_attachment_get`. Não criar, alterar nem comentar chamados.
