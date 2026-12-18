---
inclusion: manual
---

# Comparação de Branches (12.221 x 23.238) — erro `incluirNovoFluxoAssincrono` na tarefa "Confirmar Sentença" e o documento novo apontando para bin existente

> Documento de INVESTIGAÇÃO/DIAGNÓSTICO. Nenhuma alteração de código foi feita por
> esta análise. Objetivo: comparar as branches `2.11.1.0_TJPE_v11.1.0.12.221` e
> `2.11.1.0_TJPE_v11.1.0.23.238`, explicar o erro de EL ao assinar na tarefa
> "Confirmar Sentença" e determinar se o bug de "documento novo apontando para
> `processo_documento_bin` existente" é causado pelo método
> `incluirNovoFluxoAssincrono` / pela branch `2.11.1.0_TJPE_v11.1.0.17.229`.

---

## Contexto / sintomas relatados

- Fluxo: tarefa jBPM **"Confirmar Sentença"** (1º grau). Ao assinar, dispara o fluxo
  assíncrono **`AUTO_INT_SENTENCA`** (intimação automática da sentença).
- **Na versão 23.238**: assina e transiciona para a próxima tarefa normalmente; porém
  cria um **novo** `tb_processo_documento` apontando para um `tb_processo_documento_bin`
  **já existente** (documento novo com conteúdo/bin existente).
- **Na versão 12.221**: ao assinar, estoura o erro:
  ```
  org.jbpm.JbpmException: couldn't evaluate expression
  '#{processoJudicialService.incluirNovoFluxoAssincrono(
       tramitacaoProcessualService.recuperaProcesso(),
       'AUTO_INT_SENTENCA',
       processInstanceUtil.getVariables())}'
  ...
  Caused by: ... A tarefa de saída do Fluxo não foi encontrada (JBPM)...
  ```
  Stack passa por `RevisarMinutaAction.concluir` (linha 564) → `TaskInstanceHome.end`
  (636) → `verificarTarefaSaidaFluxo` (708) → `MovimentarFluxoException`. Processo do
  log: id 6869007; usuário 6ª Vara Cível de Olinda.

---

## Parte 1 — Comparação dos arquivos pedidos

Arquivos comparados: `RevisarMinutaAction.java`, `DocumentoJudicialService.java`,
`TaskInstanceHome.java` (o usuário listou `RevisarMinutaAction` duas vezes — são 3 arquivos
distintos).

Comando base:
```bash
git rev-parse "origin/2.11.1.0_TJPE_v11.1.0.12.221:<arquivo>"
git rev-parse "origin/2.11.1.0_TJPE_v11.1.0.23.238:<arquivo>"
```

| Arquivo | 12.221 | 23.238 | Resultado |
|---|---|---|---|
| `pje-web/.../view/fluxo/RevisarMinutaAction.java` | `87ef9eb` | `87ef9eb` | **IDÊNTICO** |
| `pje-web/.../nucleo/manager/DocumentoJudicialService.java` | `cb360e5` | `cb360e5` | **IDÊNTICO** |
| `pje-web/.../ibpm/jbpm/TaskInstanceHome.java` | `0366604` | `0366604` | **IDÊNTICO** |

> Os três arquivos são **byte-a-byte idênticos** entre 12.221 e 23.238 (e também na
> branch local `2.11.1.0_TJPE_v11.1.0.23.238_M0178004`). A diferença de comportamento
> **NÃO está em nenhum deles**.

### Branches no repositório (confirmadas)
```
remotes/origin/2.11.1.0_TJPE_v11.1.0.12.221
remotes/origin/2.11.1.0_TJPE_v11.1.0.23.238
* 2.11.1.0_TJPE_v11.1.0.23.238_M0178004   (HEAD local)
remotes/origin/2.11.1.0_TJPE_v11.1.0.17.229.TJPE_ASSINCRONO_ERRO_DJEN
```
`merge-base(12.221, 23.238)` = `1990665c6581...`. A branch `17.229...ASSINCRONO` **não**
é descendente de 23.238 — é uma linha paralela a partir do mesmo ancestral comum.

---

## Parte 2 — De onde vem `incluirNovoFluxoAssincrono` (rastreamento)

### NÃO vem de JAR
- O bean `processoJudicialService` é a classe **local**
  `br.jus.cnj.pje.nucleo.service.ProcessoJudicialService` (`pje-web`), único
  `@Name("processoJudicialService")` do projeto.
- `ProcessoJudicialService extends BaseService` (também local, `br.jus.cnj.pje.nucleo.service.BaseService`),
  e `BaseService` não estende nada nem declara o método. Logo, não há herança de JAR.
- Busca em toda a árvore de `12.221` e `23.238`: **0 ocorrências** de `incluirNovoFluxoAssincrono`.

### Existe apenas na linha do "assíncrono"
`git log --all -S "incluirNovoFluxoAssincrono"` encontrou o commit de criação:

- **`0aaa1f74371` — `[TJPE-18][TJPE-28] Criacao de metodo assincrono para incluir novo fluxo`**
  (autor Infox; squash de `2a8261d53c0` TJPE-18 + `f6f2360a7d8` TJPE-28 da infox-d08).
- `git branch -a --contains 0aaa1f74371` → **somente**
  `remotes/origin/2.11.1.0_TJPE_v11.1.0.17.229.TJPE_ASSINCRONO_ERRO_DJEN`
  (além da série `[IPJE-53319] Motor de intimacao automatica` / `[Badon]`).

Confirmação de ausência nas branches do chamado:
| Ref | tem `incluirNovoFluxoAssincrono`? |
|---|---|
| `origin/...12.221` | **NÃO** |
| `origin/...23.238` | **NÃO** |
| `HEAD` (`...23.238_M0178004`) | **NÃO** |
| `origin/...17.229...ASSINCRONO` | **SIM** |

### Contrato do método (da origem `0aaa1f74371`, em `ProcessoJudicialService.java`)
```java
public void incluirNovoFluxoAssincrono(ProcessoTrf processo,
                                       String codigoFluxo,
                                       Map<String, Object> variaveis)
```
- Valida `processo` e `codigoFluxo`; copia as variáveis (`copiarVariaveis`).
- `Events.raiseTransactionSuccessEvent(Eventos.INCLUIR_NOVO_FLUXO_APOS_COMMIT, idProcesso, codigoFluxo, vars)`
  → adia a criação do fluxo para **depois do commit**.
- `@Observer(INCLUIR_NOVO_FLUXO_APOS_COMMIT) publicarInclusaoNovoFluxoAssincrono(...)` →
  `Events.raiseAsynchronousEvent(INCLUIR_NOVO_FLUXO_ASSINCRONO, ...)` (evento **assíncrono**).
- `@Observer(INCLUIR_NOVO_FLUXO_ASSINCRONO) @Transactional processarInclusaoNovoFluxoAssincrono(...)`
  → recupera o `ProcessoTrf` por id e chama `incluirNovoFluxo(processo, codigoFluxo, vars)`.
- As constantes `INCLUIR_NOVO_FLUXO_APOS_COMMIT` (`pje:evento:incluirFluxo:aposCommit`) e
  `INCLUIR_NOVO_FLUXO_ASSINCRONO` (`pje:evento:incluirFluxo:assincrono`) foram adicionadas
  em `pje-comum/.../Eventos.java` **só** na branch do assíncrono (ausentes em 23.238).

### Causa do erro na 12.221 (e na 23.238 base)
A **definição do fluxo jBPM** implantada (XML gravado no banco — `tb_fluxo`/jbpm; não há
`.jpdl` no código-fonte) contém a action/EL
`#{processoJudicialService.incluirNovoFluxoAssincrono(...)}`. Esse fluxo foi deployado a
partir de um ambiente que roda a linha `17.229...ASSINCRONO`/IPJE-53319. Nas branches
12.221 e 23.238 o método **não existe** na classe → a EL não resolve →
`couldn't evaluate expression` → `MovimentarFluxoException`. O segundo erro
("tarefa de saída não encontrada", `TaskInstanceHome.verificarTarefaSaidaFluxo` ~708) é
**relatório secundário** (dispara quando há variáveis jBPM deletadas no log após a falha),
não a causa raiz.

> `incluirNovoFluxo` (chamado pelo assíncrono) **não cria `ProcessoDocumento`** — ele só
> cria a instância jBPM e a linha em `tb_processo_instance` (via
> `ProcessoHome.insereProcessoInstance`).

---

## Parte 3 — O bug do "documento novo apontando para bin existente" é causado pelo assíncrono / pela 17.229?

### Resposta: NÃO

A lógica que cria o documento novo reaproveitando um bin existente é **pré-existente e
idêntica** nas três branches. Comparação por hash de blob dos arquivos que de fato criam
o documento:

| Arquivo | 12.221 == 23.238 | 23.238 == 17.229(async) |
|---|---|---|
| `AtoComunicacaoService.java` | **SIM** | **NÃO** (só muda tratamento de erro do DJEN) |
| `IntimacaoPartesService.java` | SIM | **SIM** (idêntico) |
| `ProcessoDocumentoManager.java` | SIM | **SIM** (idêntico) |
| `AtoMagistradoTaskPageAction.java` | SIM | **SIM** (idêntico) |
| `DarCienciaPartesTaskAction.java` | SIM | **SIM** (idêntico) |

A **única** diferença do `AtoComunicacaoService.java` na branch do assíncrono é isolada e
**sem relação com criação de documento** — commit `5a262c6e8af`
`[TJPE-17][IPJE-53267] Recuperando variável de erro do DJEN`:
```java
} catch (PontoExtensaoException e) {
    logger.error("...publicar os documentos no DJE: ... do Expediente {0}, erro: {1}", ...);
    // NOVO: grava variável de fluxo com o erro do DJEN
    TramitacaoProcessualService tps = ComponentUtil.getTramitacaoProcessualService();
    if (tps != null && !tps.isProcessInstanceNula()) {
        tps.gravaVariavel(ComunicacaoProcessualAction.VARIAVEL_ERROS_CONECTOR_DJE,
            "Houve um erro na comunicação com o DJEN... Publicar manualmente. Motivo: " + e.getMessage());
    }
    throw new PJeBusinessException(e);
}
```
`copiaDocumento`, `criarAtosComunicacao`, `inserirProcessoDocumento` e
`criarDocumentoParaIntimacaoAutomatica` **não foram tocados** pela branch do assíncrono.

### Onde o documento-com-bin-existente realmente nasce (idêntico nas 3 branches)

`AtoComunicacaoService.copiaDocumento(ProcessoDocumento pdOriginal)` (~1398–1413):
```java
ProcessoDocumento novoPd = new ProcessoDocumento();                 // NOVO tb_processo_documento
novoPd.setProcessoDocumentoBin(pdOriginal.getProcessoDocumentoBin()); // REUSA o bin existente
novoPd = processoDocumentoManager.inserirProcessoDocumento(
             novoPd, pdOriginal.getProcessoTrf(),
             pdOriginal.getProcessoDocumentoBin());                   // passa o MESMO bin
```
`ProcessoDocumentoManager.inserirProcessoDocumento(...)` (~199–230):
```java
pd.setProcessoDocumentoBin(pdb);
...
if (pdb.getIdProcessoDocumentoBin() == null) {  // bin já tem id -> NÃO cria bin novo
    em.persist(pdb);
}
persist(pd); flush();                            // grava novo documento ligado ao bin existente
```
Disparo em `criarAtosComunicacao(...)` (~3428) quando `isProcDocExistente == true` (~3438):
```java
if (isProcDocExistente) {
    processoDocumentoAto = copiaDocumento(documentoPrincipal);  // ato reaproveita o bin da sentença
    processoDocumentoAto.setDataJuntada(processoDocumentoAto.getDataInclusao());
    processoDocumentoAto.setIdJbpmTask(TaskInstance.instance() != null ? TaskInstance.instance().getId() : null);
    ...
}
```
É **comportamento de projeto**: o ato de comunicação (expediente de intimação) gerado a
partir da sentença já assinada cria um `ProcessoDocumento` do tipo "ato" que aponta para o
mesmo `processo_documento_bin` da sentença.

> Contraste: `AtoComunicacaoService.copiaDocumentoOutroProcesso(...)` (~1352–1396) é a
> versão que cria **bin novo** (via `processoDocumentoBinManager.inserirProcessoDocumentoBin(...)`
> + cópia das assinaturas). A diferença entre as duas é exatamente "doc novo + bin novo"
> vs. "doc novo + bin compartilhado".

### Caminho alternativo (NÃO é o bug do bin compartilhado)
`IntimacaoPartesService.criarDocumentoParaIntimacaoAutomatica(...)` (~244–290) cria um
**bin novo** (`new ProcessoDocumentoBin()` + copia só o `modeloDocumento`) e re-assina.
Esse caminho gera documento novo **e** bin novo — não é a origem do "bin existente".

### Por que só aparece na 23.238/17.229 e não na 12.221
- Na **12.221** a EL `incluirNovoFluxoAssincrono` quebra **antes** → rollback → o fluxo de
  intimação nem chega a rodar → o `copiaDocumento` não executa → **não há documento novo**
  (só o erro).
- Onde `incluirNovoFluxoAssincrono` existe (17.229), o fluxo completa de forma assíncrona
  (pós-commit) → o caminho pré-existente `criarAtosComunicacao` → `copiaDocumento` executa
  → gera o `ProcessoDocumento` do ato apontando para o bin da sentença.

Em resumo: o assíncrono apenas **permite o fluxo de intimação chegar ao fim** (expondo o
documento que reaproveita o bin). Ele **não cria** esse comportamento, e a branch 17.229
**não introduziu** a lógica de reaproveitamento de bin.

---

## Entrada do fluxo (sentença → intimação automática) — referência de código

- `br/com/infox/bpm/taskPage/FGPJE/AtoMagistradoTaskPageAction.java` — `assinarMinuta()`
  (~130–168): assina o bin; se `tipo == getTipoProcessoDocumentoSentenca()` (1º grau,
  ~148–151) → `intimarPartesAutomaticamente(processoDocumento)`. (Mesma guarda em
  `MinutarTaskPageAction.java` ~191–194.)
- `br/com/infox/bpm/taskPage/FGPJE/DarCienciaPartesTaskAction.java` —
  `intimarPartesAutomaticamente(ProcessoDocumento)` (~52–65) → chama
  `IntimacaoPartesService.intimarPartesAutomaticamente(...)` e avança a tarefa jBPM
  (`end(ParametroUtil.instance().getTarefaControlePrazo().getTarefa())`).
- `criarAtosComunicacao` é chamado por: `MiniPacService` (~74), `AtividadesLoteAction`
  (~1379, passa `isProcDocExistente`), `ComunicacaoProcessualAction` (~352, passa `false`).

---

## Conclusões (resumo executivo)

1. **Os 3 arquivos pedidos (`RevisarMinutaAction`, `DocumentoJudicialService`,
   `TaskInstanceHome`) são idênticos entre 12.221 e 23.238** — a diferença de
   comportamento não está neles.
2. **O erro da 12.221** é incompatibilidade entre a **definição do fluxo jBPM** (que chama
   `#{processoJudicialService.incluirNovoFluxoAssincrono(...)}`) e o **código da branch**
   (onde o método não existe). O método só existe na branch
   `2.11.1.0_TJPE_v11.1.0.17.229.TJPE_ASSINCRONO_ERRO_DJEN` (commit `0aaa1f74371`,
   TJPE-18/TJPE-28). Não vem de JAR.
3. **O bug "documento novo apontando para bin existente" NÃO é causado por
   `incluirNovoFluxoAssincrono` nem pela branch 17.229.** A rotina responsável
   (`AtoComunicacaoService.copiaDocumento` → `ProcessoDocumentoManager.inserirProcessoDocumento`,
   acionada por `criarAtosComunicacao` com `isProcDocExistente=true`) é **idêntica** nas
   três branches e é comportamento pré-existente do fluxo de intimação da sentença.
4. O assíncrono apenas faz o fluxo de intimação **completar** (pós-commit, nova transação),
   expondo o documento que reaproveita o bin. Na 12.221 esse documento nem é gerado porque
   a EL quebra antes.

### Caminhos de correção possíveis (a decidir)
- **(a) Compatibilizar código com o fluxo:** portar o commit `0aaa1f74371`
  (`incluirNovoFluxoAssincrono` + eventos em `Eventos.java`) para a branch alvo — restaura
  o contrato que o fluxo espera. Resolve o erro da 12.221.
- **(b) Compatibilizar o fluxo com o código:** ajustar a definição jBPM `AUTO_INT_SENTENCA`
  (no banco) para chamar `incluirNovoFluxo(...)` (síncrono, existente nas duas) em vez do
  `...Assincrono`.
- **(c) Reaproveitamento de bin:** se o "documento do ato apontando para o bin da sentença"
  for considerado indevido, o ponto a mudar é `AtoComunicacaoService.copiaDocumento`
  (passar a criar bin próprio, como `copiaDocumentoOutroProcesso`). Vale para **todas** as
  branches — não é regressão do assíncrono.

---

## Comandos de verificação usados (reprodutível)

```bash
# identidade dos 3 arquivos pedidos entre as branches
for f in \
 pje-web/src/main/java/br/jus/cnj/pje/view/fluxo/RevisarMinutaAction.java \
 pje-web/src/main/java/br/jus/cnj/pje/nucleo/manager/DocumentoJudicialService.java \
 pje-web/src/main/java/br/com/infox/ibpm/jbpm/TaskInstanceHome.java ; do
  git rev-parse "origin/2.11.1.0_TJPE_v11.1.0.12.221:$f"
  git rev-parse "origin/2.11.1.0_TJPE_v11.1.0.23.238:$f"
done

# onde nasce o método assincrono
git log --all -S "incluirNovoFluxoAssincrono" --oneline
git branch -a --contains 0aaa1f74371

# diff do AtoComunicacaoService entre 23.238 e a branch assincrona
git diff origin/2.11.1.0_TJPE_v11.1.0.23.238 \
         origin/2.11.1.0_TJPE_v11.1.0.17.229.TJPE_ASSINCRONO_ERRO_DJEN \
  -- pje-web/src/main/java/br/jus/cnj/pje/nucleo/service/AtoComunicacaoService.java
```

## SQL de diagnóstico (processo 6869007 / ou por NPU)

```sql
-- documentos do processo com indicação de bin e data de juntada
SELECT id_processo_documento, id_processo_documento_bin,
       dt_juntada, dt_inclusao, id_jbpm_process_instance
FROM core.tb_processo_documento
WHERE id_processo = 6869007
ORDER BY id_processo_documento;

-- varrer duplicados: mais de 1 documento ativo apontando para o mesmo bin
SELECT pd.id_processo_documento_bin, count(*) qtd,
       string_agg(pd.id_processo_documento::text, ', ' ORDER BY pd.id_processo_documento) ids
FROM core.tb_processo_documento pd
WHERE pd.id_processo = 6869007 AND pd.in_ativo = true
GROUP BY pd.id_processo_documento_bin HAVING count(*) > 1;
```

---

## Relação com outros documentos de steering

- `duplicacao-sentenca-confirmar-sentenca.md`: investiga **outra** causa de duplicação na
  mesma tarefa ("Confirmar Sentença") — dois caminhos convergentes de finalização em
  `DocumentoJudicialService.finalizaDocumento` gerando 2 `ProcessoDocumento` no mesmo bin
  (NPU `0005650-60.2025.8.17.2990`, processo local de assinatura/juntada, `id_instancia_origem`
  null). **Este documento é distinto**: foca na comparação entre branches, no erro de EL
  `incluirNovoFluxoAssincrono` e em provar que o reaproveitamento de bin no fluxo de
  intimação automática (`AUTO_INT_SENTENCA`) é pré-existente — não causado pelo assíncrono.
- `fix-npe-adicionar-variaveis-fluxo-retorno-mni.md`: trata de falha em fluxo via EL em
  outro cenário (retorno MNI), útil como referência do padrão "EL de fluxo que quebra".

## Observações de processo
- Nenhuma alteração de código foi feita por esta investigação (apenas leitura/compare de git).
- Arquivos `.java` do PJe são **ISO-8859-1** (CRLF); editar via programa Java com
  `Charset.forName("ISO-8859-1")` caso vá implementar alguma das correções.
- Branch local em que a análise rodou: `2.11.1.0_TJPE_v11.1.0.23.238_M0178004`.
