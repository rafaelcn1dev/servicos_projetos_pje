---
inclusion: auto
name: padrao-documentacao
description: Como criar ou editar documentacao e arquivos steering do PJe (modo de inclusao, tamanho, sem duplicar regras)
---
# Padrao para criar/editar documentacao e steering

Aplicar sempre que o pedido for criar documentacao nova ou editar a existente em `.kiro/steering`.

1. Nunca apagar steering existente. Reduzir = mover detalhe para `.kiro/docs/` ou enxugar, nunca remover regra do PJe.
2. Escolher o modo de inclusao:
   - always (sem front matter ou `inclusion: always`): so regras curtas e universais (< 3 KB cada).
   - fileMatch: regras por tecnologia. `fileMatchPattern` DEVE ter virgulas: `['**/*.sql', '**/migrations/**']`.
   - auto: referencia extensa. Exige `name` e `description` curta e objetiva.
   - manual: mantis, fix, troubleshooting, logs, guias. Todo mantis/fix novo nasce `manual`.
3. Nao repetir regra ja existente em outro steering. Referenciar o arquivo em vez de copiar.
4. Ser conciso: tabelas e listas curtas, sem diagramas ASCII longos nem codigo de exemplo desnecessario.
5. Antes de criar, conferir se ja existe steering do assunto e editar esse.
6. Ao final, atualizar a tabela do `README.md` da pasta se um arquivo foi criado ou mudou de modo.
7. Escopo minimo: alterar so o necessario; sem commit/push (ver `git-regras`).
8. Encoding: steering `.md` aceita edicao normal; arquivos `.java/.xhtml` seguem `editar-arquivos-iso8859`.
9. Responder em portugues do Brasil.
