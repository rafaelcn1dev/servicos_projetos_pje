---
inclusion: manual
---
# Mantis 0180542 - Remessa 1G -> 2G: "Instância de Origem do documento '...' está nula"

## Problema

Na tarefa "Remeter para instância superior" do processo `0012027-56.2015.8.17.2001`, a remessa
falhava com:

```
java.lang.Exception: Instância de Origem do documento 'Outros Documentos (Procuração)' está nula.
```

Ocorria em teste e em produção (problema de dado, não de ambiente).

## Causa

- A mensagem vem de `IntercomunicacaoUtil.validarAtributosProcessoDocumento` (v222 e v223), que
  exigia `ProcessoDocumento.getInstancia()` (`tb_processo_documento.ds_instancia`) preenchido.
- O processo tem 61 documentos: 60 com `ds_instancia = '1'` e 1 com `null`
  (`id_processo_documento = 7521123`, Procuração juntada em 30/07/2015).
- É um documento legado, gravado antes de a instância passar a ser preenchida.

## Correção de dado (processo do chamado)

```sql
update core.tb_processo_documento set ds_instancia = '1' where id_processo_documento = 7521123;
```

Após o UPDATE a remessa para o 2G foi concluída.

## Correção de código

Em `validarAtributosProcessoDocumento`, documento com instância nula passa a receber a instância
local (`ParametroUtil.instance().getInstancia()`, parâmetro `aplicacaoSistema`). O erro só é
lançado se esse parâmetro também estiver vazio.

Premissa: documento legado sem instância foi criado no ambiente que está remetendo.

## Diagnóstico de outros casos

Filtrar sempre por processo ou lista de ids (a contagem na tabela inteira dá timeout):

```sql
select id_processo_documento, ds_processo_documento, ds_instancia
from core.tb_processo_documento
where id_processo = (select id_processo from core.tb_processo where nr_processo = :npu)
  and ds_instancia is null;
```

## Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/.../intercomunicacao/v222/util/IntercomunicacaoUtil.java` | Fallback da instância em `validarAtributosProcessoDocumento` |
| `pje-web/.../intercomunicacao/v223/util/IntercomunicacaoUtil.java` | Idem |

## Teste

1. Rebuild do `pje-web` e redeploy.
2. Remeter um processo que tenha documento com `ds_instancia` nula: a remessa deve concluir sem o erro.
3. Conferir se o documento passou a ter `ds_instancia` preenchido.
