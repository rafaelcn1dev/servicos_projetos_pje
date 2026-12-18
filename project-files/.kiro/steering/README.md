---
inclusion: manual
---
# Politica da pasta .kiro/steering

Sem front-matter = sempre carregado. Evite: cada byte aqui consome contexto em toda conversa.

| Modo | Uso | Arquivos |
|---|---|---|
| always | Regras curtas e universais | pje-context, escopo-workspace, git-regras, editar-arquivos-iso8859 |
| fileMatch | Regras por tecnologia | hibernate-jpa, frontend-jsf, banco-dados, seam2-framework, jbpm-workflow, seguranca-row-level, plantao-judiciario-tjpe |
| auto | Referencia extensa do PJe | stack, arquitetura, seguranca, modulo-usuarios, etc. |
| auto (processo) | Como criar/editar documentacao e steering | padrao-documentacao |
| auto (integracao) | MCP de banco e Mantis | mcp-banco-dados, mantis-integracao |
| manual | Historico de mantis/fix, guias, logs, troubleshooting | mantis-*, fix-*, investigacao-*, GUIA-*, logs `pje-*-isolado*` |

Novo mantis/fix: crie com `inclusion: manual`. Backup do estado anterior em `.kiro/docs/steering-backup-20261127/`.
