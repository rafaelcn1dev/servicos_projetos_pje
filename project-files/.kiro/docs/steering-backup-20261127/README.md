---
inclusion: manual
---

# Como usar esta pasta (.kiro/steering)

Todo arquivo `.md` colocado diretamente em `.kiro/steering/` é lido automaticamente
como contexto em todas as conversas com o Kiro (a não ser que tenha front-matter
dizendo o contrário — veja abaixo). É aqui que devem entrar as documentações de
regras de negócio, fluxos e requisitos do projeto PJe que você já tem de outros
ambientes.

## Convenção de nomes sugerida

Um arquivo por assunto, nome descritivo em kebab-case:

- `regras-negocio-processo.md`
- `fluxo-audiencia.md`
- `fluxo-intimacao.md`
- `integracao-pje2.md`
- `regras-prazos.md`
- `perfis-papeis.md`

Evite um único arquivo gigante com tudo — fica mais fácil de manter e de mim
localizar o trecho relevante quando os documentos são separados por tema.

## Front-matter (opcional, no topo de cada arquivo)

Por padrão (sem front-matter), o arquivo é **sempre** incluído no contexto.
Para mudar esse comportamento:

```markdown
---
inclusion: fileMatch
fileMatchPattern: '**/audiencia/**'
---
```
Só é incluído quando algum arquivo do caminho/padrão informado estiver envolvido
na conversa (ex: você está editando algo em `.../audiencia/...`).

```markdown
---
inclusion: manual
---
```
Só é incluído quando você me referenciar explicitamente no chat com `#nome-do-arquivo`.
Útil para documentos de referência grandes que raramente são necessários.

Sem front-matter = incluído sempre. Use para regras que se aplicam ao projeto
como um todo (ex: convenções de código, arquitetura geral).

## Referenciar outros arquivos dentro de um steering file

Dá para incluir specs externas (ex: OpenAPI, contratos de integração) dentro de
um `.md` de steering assim:

```markdown
#[[file:caminho/relativo/para/o/arquivo.yaml]]
```

## Próximo passo

Copie ou mova seus `.md` existentes (regras de negócio, fluxos, requisitos) para
dentro desta pasta. Depois disso, o conteúdo já passa a ser considerado
automaticamente nas conversas — não precisa fazer mais nada.
