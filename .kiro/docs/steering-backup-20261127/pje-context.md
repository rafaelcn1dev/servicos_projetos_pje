---
inclusion: auto
---

# Contexto do Projeto PJe

Este projeto é o PJe (Processo Judicial Eletrônico) do TJPE. A documentação técnica completa está em `docs/ai/`.

## Documentação Disponível

Ao trabalhar neste projeto, consulte os seguintes arquivos para contexto:

#[[file:docs/ai/stack.md]]
#[[file:docs/ai/modules.md]]
#[[file:docs/ai/arquitetura.md]]
#[[file:docs/ai/hibernate-jpa.md]]
#[[file:docs/ai/frontend-jsf.md]]
#[[file:docs/ai/banco-dados.md]]
#[[file:docs/ai/seguranca.md]]
#[[file:docs/ai/seguranca-row-level.md]]
#[[file:docs/ai/modulo-usuarios.md]]
#[[file:docs/ai/modulos-indice.md]]
#[[file:docs/ai/mapa-funcional.md]]
#[[file:docs/ai/fluxo-aplicacao.md]]
#[[file:docs/ai/seam2-framework.md]]
#[[file:docs/ai/jbpm-workflow.md]]
#[[file:docs/ai/infraestrutura-operacional.md]]
#[[file:docs/ai/problemas-recorrentes.md]]

## Regras ao Desenvolver

- Stack: Java 8, JBoss Seam 2.2.2, JSF 1.2, RichFaces 3.3, Hibernate 4.3, PostgreSQL, WildFly 18
- Encoding: ISO-8859-1 (código fonte), UTF-8 (migrações SQL)
- Padrão CRUD: Home (CONVERSATION) → DAO (EVENT) → EntityManager (CONVERSATION)
- Flush: MANUAL (sempre chamar flush() explicitamente para gravar)
- Transações: JTA container-managed (1 request = 1 transação)
- Segurança: Hibernate Filters para row-level security em ProcessoTrf
- Workflow: jBPM 3.2.6 com definições em XML armazenadas em tb_fluxo
