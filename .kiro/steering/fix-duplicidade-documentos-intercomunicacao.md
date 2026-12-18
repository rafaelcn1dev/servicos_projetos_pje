---
inclusion: manual
---
# Fix: Duplicação de Documentos na Intercomunicação (MNI)

## Problema

Ao remeter um processo do 1G para o 2G (e vice-versa) via intercomunicação MNI, os documentos estavam sendo duplicados na tabela `core.tb_processo_documento`. O mesmo `id_instancia_origem` aparecia em múltiplos registros com `id_processo_documento` diferentes, mas criados no mesmo timestamp.

### Exemplo de duplicação no banco

```sql
-- Mesmo id_instancia_origem, documentos diferentes criados no mesmo instante
id_instancia_origem | id_processo_documento | id_processo_documento_bin | dt_inclusao
105138436           | 59922571              | 58514604                  | 2022-05-11 11:37:29.103
105138436           | 59922572              | 58514605                  | 2022-05-11 11:37:29.103
```

### Query para identificar duplicados

```sql
SELECT id_instancia_origem, *
FROM core.tb_processo_documento
WHERE id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND id_instancia_origem IN (
    SELECT id_instancia_origem
    FROM core.tb_processo_documento
    WHERE id_processo = (
        SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
    )
    AND id_instancia_origem IS NOT NULL
    GROUP BY id_instancia_origem
    HAVING COUNT(*) > 1
)
ORDER BY id_instancia_origem, id_processo_documento;
```

## Causa Raiz

O método `salvarProcessoDocumento` no `IntercomunicacaoService` (v222) usava `HibernateUtil.getSession().save(pd)` **sem flush**. Quando a lista de documentos da manifestação processual continha múltiplos itens (documento principal + vinculados), o fluxo era:

```
1. Documento A: existeDocumentoPorIdentificadorInstanciaOrigem("500") → false (não existe)
2. Documento A: save() → inserido no cache do Hibernate (NÃO no banco)
3. Documento B: existeDocumentoPorIdentificadorInstanciaOrigem("500") → false (query JPQL não vê o cache!)
4. Documento B: save() → DUPLICADO!
```

A query JPQL executada pelo `EntityManager` consulta o banco de dados, mas o `save()` do Hibernate Session apenas coloca o objeto no cache de primeiro nível sem fazer flush. O documento inserido no passo 2 não era visível para a query do passo 3.

## Correção Aplicada

### Arquivo: `IntercomunicacaoService.java` (v222)

**Método `salvarProcessoDocumento`** — adicionado `EntityUtil.flush()` após o `save()`:

```java
protected ProcessoDocumento salvarProcessoDocumento(ProcessoDocumento pd) throws PJeBusinessException {
    Long idProcessoDocumento = (Long)HibernateUtil.getSession().save(pd);
    EntityUtil.flush(); // Garante visibilidade do documento para queries subsequentes
    return ComponentUtil.getComponent(ProcessoDocumentoManager.class).findById(idProcessoDocumento);
}
```

### Arquivo: `ProcessoDocumentoManager.java`

**Método `existeDocumentoPorIdentificadorInstanciaOrigem`** — retorna `Boolean.FALSE` em vez de `null` quando identificador é null:

```java
public Boolean existeDocumentoPorIdentificadorInstanciaOrigem(Integer idProcesso, String identificador) {
    if (identificador == null) {
        return Boolean.FALSE; // Antes retornava null, causando NullPointerException no unboxing
    }
    ProcessoDocumento pd = buscaDocumentoPorIdentificadorInstanciaOrigem(idProcesso, identificador);
    return (pd != null);
}
```

## Fluxo da Verificação de Duplicidade

```
IntercomunicacaoService.carregarDocumentoProcessual()
    │
    ├── Se NÃO é requisição PJe: limpa idDocumento (setIdDocumento(null))
    │
    ├── ProcessoDocumentoManager.existeDocumentoPorIdentificadorInstanciaOrigem(idProcesso, idDocumento)
    │       │
    │       └── ProcessoDocumentoDAO.recuperarDocumentoPorIdentificadorInstanciaOrigem()
    │               Query: WHERE d.idInstanciaOrigem = :identificador AND d.processo.idProcesso = :idProcesso
    │
    ├── Se NÃO existe: cria o documento
    │       │
    │       ├── DocumentoProcessualParaProcessoDocumentoConverter.converter()
    │       │       └── resultado.setIdInstanciaOrigem(documento.getIdDocumento())
    │       │
    │       └── salvarProcessoDocumento(pd)
    │               ├── HibernateUtil.getSession().save(pd)
    │               └── EntityUtil.flush()  ← FIX: garante visibilidade
    │
    └── Se EXISTE: retorna null (não cria duplicado)
```

## Cenários Cobertos

| Cenário | isRequisicaoDePJE | idDocumento enviado | Comportamento |
|---|---|---|---|
| Remessa 1G→2G | true | idProcessoDocumento do 1G | Criado com idInstanciaOrigem = id do 1G |
| Retorno 2G→1G | true | idProcessoDocumento do 2G | Verificação encontra pelo idInstanciaOrigem |
| Petição externa | false | qualquer (limpo para null) | identificador null → retorna FALSE → cria normalmente |

## Observações

- O flush adicional tem impacto mínimo de performance pois já existia um flush no `salvarProcessoDocumentoBin` logo acima no fluxo
- O problema só se manifestava quando a manifestação processual continha múltiplos documentos com o mesmo `idDocumento` (ex: vinculados do mesmo principal)
- O comentário existente no DAO já indicava conhecimento prévio do problema: `//corrige o problema que ocorre quando um processo já foi remetido mais de uma vez, e seus documentos foram duplicados`
