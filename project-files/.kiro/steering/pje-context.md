---
inclusion: always
---
# Contexto do Projeto PJe (TJPE)

Stack: Java 8, JBoss Seam 2.2.2, JSF 1.2 + RichFaces 3.3, Hibernate 4.3, PostgreSQL, WildFly 18, jBPM 3.2.6.
Modulos: `pje-comum` (entidades, migrations) e `pje-web` (WAR).

## Regras fundamentais
- Encoding: .java/.xhtml/.xml/.properties em ISO-8859-1 (CRLF); migrations SQL em UTF-8. Ver `editar-arquivos-iso8859`.
- Padrao CRUD: Home (CONVERSATION) -> Manager/Service -> DAO (EVENT) -> EntityManager (CONVERSATION).
- Flush MANUAL: chamar `flush()` explicitamente. Cuidado com `em.clear()` antes de flush.
- Transacao JTA por request. Evite `ComponentUtil.getComponent` quando `@In` resolver.
- Seguranca row-level via Hibernate Filters em ProcessoTrf; `createNativeQuery` NAO aplica filtros.
- JSF 1.2: `f:selectItems` so aceita `SelectItem`; `reRender` deve apontar para container sempre renderizado.
- Escopo minimo nas alteracoes; sem commit/push automatico (ver `git-regras`).

## Documentacao sob demanda (nao carregada por padrao)
- fileMatch (carrega ao tocar nos arquivos): hibernate-jpa, frontend-jsf, banco-dados, seam2-framework, jbpm-workflow, seguranca-row-level, plantao-judiciario-tjpe.
- auto (carrega quando o assunto bate): stack, arquitetura, fluxo-aplicacao, seguranca, modulo-usuarios, modulos-indice, mapa-funcional, modules, problemas-recorrentes, assinatura-documentos, documento-html-storage, certificado, processo-status-d, cors-proxy-dev, mantis-integracao, leitura-pdf-economia-tokens.
- manual (usar `#nome`): historico de mantis/fix, guias de ambiente, infraestrutura, logs de referencia.
