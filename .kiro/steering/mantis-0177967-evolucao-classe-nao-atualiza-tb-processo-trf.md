---
inclusion: manual
---
# Mantis 0177967 - Evolução de Classe não atualiza `tb_processo_trf.id_classe_judicial` (Saneamento SETIC - 1º Grau)

## Mantis

**0177967** - Correção - Saneamento SETIC - falha no PJe 1º Grau | Evolução de classe
não atualiza na `tb_processo_trf`.

**Escopo confirmado pelo solicitante:** o problema **só ocorre no fluxo de "Saneamento de
dados"** (intervenção administrativa da equipe SETIC via tela de retificação/alteração de
classe do processo), **não** no fluxo normal de "Evolução de Classe" executado pelo
magistrado na tarefa jBPM.

---

## Reclamação (ORIGEM: TEAMS)

Foi identificada uma inconsistência na evolução de classe de alguns processos. O histórico
da classe e o evento de evolução são registrados, porém, nos casos identificados, o campo
`client.tb_processo_trf.id_classe_judicial` permaneceu com a **classe anterior**.

### Exemplos identificados

| Processo | id_processo_trf | Classe em `tb_processo_trf` | Histórico (anterior → atual) | id_proc_historico_classe | dt_fim histórico | id_processo_evento | dt evento |
|---|---|---|---|---|---|---|---|
| 0041022-93.2026.8.17.2001 | 7699319 | **50** (Procedimento Comum Cível) | 50 → **116** (Cumprimento de Sentença) | 976186 | 08/09/2026 10:12:06.361 | 342079784 | 08/09/2026 10:12:06.768 |
| 0060915-41.2024.8.17.2001 | 6318836 | **50** | 50 → **116** | 978819 | 10/09/2026 17:50:20.022 | 342638012 | 10/09/2026 17:50:20.577 |

Descrição do evento: *"Evoluída a classe de PROCEDIMENTO COMUM CÍVEL para CUMPRIMENTO DE
SENTENÇA"*.

### Observação temporal (confirma a sequência do código)

No processo `0041022-93`, o `dt_fim` do histórico (`10:12:06.361`) é **anterior** ao
`dt_atualizacao` do evento (`10:12:06.768`) — ~400 ms de diferença. Isso bate exatamente
com a ordem do código: **histórico persistido primeiro**, **evento depois**, e a
atualização da classe corrente do `ProcessoTrf` fica *entre* os dois — justamente a
operação que se perde.

### Por que não reproduziu em homologação (h06-1g)

O teste em homologação foi feito **com perfil de Magistrado, executando a evolução de
classe pela aplicação** (tarefa jBPM / tela "Evolução de Classe"). Esse é o **Caminho 1**
(ver abaixo), que **não** é o caminho do saneamento. Por isso a inconsistência não foi
reproduzida: o saneamento SETIC usa o **Caminho 2** (retificação/alteração de classe), que
tem um `em.clear()` logo após a alteração — o gatilho real do bug.

---

## Dois caminhos de alteração de classe (contexto)

Existem dois fluxos distintos que gravam em `client.tb_proc_historico_classe` e geram o
evento de movimentação, com ordens de operação e tratamento transacional diferentes:

| | Caminho 1 — Evolução via tarefa jBPM (magistrado) | Caminho 2 — Retificação / **Saneamento de dados** (SETIC) |
|---|---|---|
| Entrada | Tela "Evolução de Classe" (`abaEvolucaoClasse.xhtml`) → `processoHistoricoClasseHome.persist()` | Tela de retificação/alteração de classe → `ProcessoTrfHome.updateRetificacaoProcesso()` → `atualizaRetificacao()` → `modificaClasseJudicial()` |
| Classe | `ProcessoHistoricoClasseHome.afterPersistOrUpdate` | `ProcessoTrfHome.modificaClasseJudicial` |
| Ordem | histórico (super.persist) → atualiza ProcessoTrf → `end()` da tarefa (evento) | seta classe em memória → histórico (`persistAndFlush`) → `flush` condicional → evento |
| Testado em homologação | **Sim** (funcionou) | **Não** (é onde ocorre o bug) |

---

## Causa Raiz (Caminho 2 — Saneamento de dados)

Arquivo: `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfHome.java`

### Passo 1 — `modificaClasseJudicial(...)` (a partir da linha ~2103)

```java
private void modificaClasseJudicial(ClasseJudicial classeNova, ClasseJudicial classeAntiga,
        MotivoAlteracaoClasseEnum motivoAlteracaoClasse) throws PJeBusinessException {
    this.getInstance().setClasseJudicial(classeNova);              // (1) classe nova SÓ em memória
    // ... verificação de fiscal da lei ...

    // (2) histórico é gravado com persistAndFlush -> COMMIT IMEDIATO e independente
    ProcessoHistoricoClasse processoHistoricoClasse = new ProcessoHistoricoClasse();
    processoHistoricoClasse.setClasseJudicialAnterior(classeAntiga);
    processoHistoricoClasse.setClasseJudicialAtual(classeNova);
    processoHistoricoClasse.setProcessoTrf(getInstance());
    try {
        processoHistoricoClasseManager.persistAndFlush(processoHistoricoClasse);
    } catch (Exception e) {
        log.warn("Erro ao tentar gerar histórico de alteração de classes. ...");  // ENGOLE
    }

    setClasseJudicialAlterada(classeNova);
    this.instance.setExigeRevisor(...);

    try {
        if ("JE".equals(ParametroUtil.instance().getTipoJustica())) {
            retificarVinculacaoDependenciaEleitoral();                 // (3a) ramo eleitoral: SEM flush aqui
        } else {
            DistribuicaoService.instance().atualizarAcumuladoresProcessoRetificado(this.instance);
            getEntityManager().flush();                                // (3b) flush da classe SÓ no ramo não-eleitoral
        }
        this.getClasseJudicialManager().lancarMovimentoAlteracaoClasse(...);  // (4) evento
        AMQPEventManager.instance().enviarMensagem(...);
    } catch (Exception e) {
        log.error("Erro na retificação de processo. ...");           // ENGOLE
        FacesMessages.instance().add(Severity.ERROR, message);
    }
    atualizaConfiguracaoComposicaoJulgamento(classeNova);
}
```

### Passo 2 — `updateRetificacaoProcesso(...)` logo após `atualizaRetificacao` (linha ~2041)

```java
if (ehRetificacao) {
    atualizaRetificacao(classeJudicialSelecionada, classeAntiga, modificouClasseJudicial, this.motivoAlteracaoClasse);
}

//Limpando o cache do Hibernate, para forçar a realização da consulta novamente
getEntityManager().clear();   // <-- DESCARTA alterações managed ainda NÃO flushadas
```

### O que acontece (o gatilho exato)

1. A nova classe é setada **apenas em memória** no `ProcessoTrf` (entidade managed).
2. O **histórico** é gravado com `persistAndFlush` → **commit imediato e independente**
   (por isso ele "sobrevive").
3. O `flush()` que confirmaria a **classe nova** no `ProcessoTrf` é **condicional**: só
   roda no ramo **não-eleitoral**. Além disso, está dentro de um `try/catch` que **engole
   exceção** — se `atualizarAcumuladoresProcessoRetificado(...)` falhar **antes** do
   `flush()`, a classe não é confirmada e o erro é silenciado.
4. De volta em `updateRetificacaoProcesso`, é chamado **`getEntityManager().clear()`**.
   Esse clear **descarta** a alteração de `id_classe_judicial` que ainda estava apenas em
   memória (não flushada), enquanto o **histórico** (já commitado) e o **evento**
   permanecem.

Resultado: `tb_processo_trf.id_classe_judicial` fica com a classe **anterior** (50),
porém `tb_proc_historico_classe` registra 50 → 116 e o evento "Evoluída a classe..." é
gerado. Exatamente o sintoma relatado — e **apenas** neste caminho (saneamento), porque é
o único que executa `em.clear()` logo após a alteração.

> **Por que o magistrado em homologação não viu o erro:** o Caminho 1 (tarefa jBPM) não
> executa `em.clear()` após a alteração; o flush final da conversação Seam acaba
> persistindo a classe num teste limpo. Já o saneamento (Caminho 2) tem o `em.clear()`
> explícito, que é o que descarta a escrita não-flushada.

---

## Correção

### Princípio

Garantir que a atualização de `ProcessoTrf.classeJudicial` seja **confirmada no banco
(flush) de forma incondicional**, **antes** de qualquer `em.clear()` / troca de unidade de
trabalho, e **não engolir** falhas que deixem o estado meio-gravado (histórico sem classe).

### Caminho 2 — `ProcessoTrfHome.modificaClasseJudicial` (fix que resolve o Saneamento)

Tornar o `flush()` da nova classe **incondicional** (nos dois ramos, eleitoral e
não-eleitoral) e garantir que ele ocorra **antes** do `getEntityManager().clear()` de
`updateRetificacaoProcesso`. Opções equivalentes:

- Mover um `getEntityManager().flush()` para **depois** da chamada
  `atualizaRetificacao(...)` e **antes** do `getEntityManager().clear()` em
  `updateRetificacaoProcesso` (garante o commit da classe independentemente do ramo/erro); **ou**
- Dentro de `modificaClasseJudicial`, adicionar `getEntityManager().flush()` também no
  ramo `"JE"` (eleitoral), e não deixar o `catch` engolir falha de forma que a classe
  fique sem persistir (relançar ou, no mínimo, flushar a classe antes de qualquer
  tratamento).

A recomendação principal é **flushar a classe antes do `clear()`** em
`updateRetificacaoProcesso`, pois o `clear()` é o gatilho direto do descarte.

### Caminho 1 — `ProcessoHistoricoClasseHome.afterPersistOrUpdate` (correção já aplicada)

Como blindagem do fluxo de evolução via tarefa jBPM (mesma classe de fragilidade), foi
aplicada a seguinte correção neste caminho:

- `em.persist(ProcessoTrfHome.instance().getInstance())` (chamado em entidade **já
  gerenciada** e **sem flush**) foi substituído por `em.merge(processoTrf)` +
  **`em.flush()`**, executado **antes** de `TaskInstanceHome.instance().end(transicaoSaida)`
  (o `end()` abre trabalho transacional próprio do jBPM e pode limpar/recriar o contexto).
- O `return null` do `catch` da inversão de polos (que silenciava a falha e abortava o
  fluxo depois do histórico já gravado) foi trocado por `throw new RuntimeException(...)`,
  forçando rollback total (ou tudo é gravado, ou nada).
- Removida a reatribuição redundante de `setClasseJudicial`.

```java
// ProcessoHistoricoClasseHome.afterPersistOrUpdate (depois do fix)
if (getInstance().getInversaoPolos()){
    try {
        processoParteManager.inverterPolo(processoTrf);
    } catch (PJeBusinessException e) {
        FacesMessages.instance().clear();
        FacesMessages.instance().add(StatusMessage.Severity.ERROR, "Não foi possível inverter os polos: " + e.getCode());
        // força rollback total: evita histórico gravado sem atualização da classe corrente
        throw new RuntimeException("Nao foi possivel inverter os polos: " + e.getCode(), e);
    }
}

// confirma a classe no banco ANTES de encerrar a tarefa jBPM
processoTrf.setClasseJudicial(getInstance().getClasseJudicialAtual());
em.merge(processoTrf);
em.flush();

ProcessoTrfHome.instance().setClasseJudicialFiltro(null);

String transicaoSaida = (String) TaskInstanceUtil.instance().getVariable(Variaveis.NOME_VARIAVEL_DEFAULT_TRANSITION);
if (StringUtils.isNotBlank(transicaoSaida)) {
    TaskInstanceHome.instance().end(transicaoSaida);
}
```

> **Importante:** a correção já aplicada (Caminho 1) **blinda a evolução via tarefa jBPM**,
> mas **o caminho do Saneamento SETIC é o Caminho 2** (`modificaClasseJudicial` +
> `em.clear()`). Para fechar o mantis 0177967 é necessário aplicar também o fix do
> Caminho 2 (flush incondicional da classe antes do `clear()`).

---

## Arquivos Envolvidos

| Arquivo | Papel |
|---|---|
| `pje-web/.../home/ProcessoTrfHome.java` | **Caminho 2 (Saneamento)**: `updateRetificacaoProcesso` (chama `atualizaRetificacao` e depois `em.clear()`), `atualizaRetificacao`, `modificaClasseJudicial` (flush condicional + try/catch que engole exceção) |
| `pje-web/.../home/ProcessoHistoricoClasseHome.java` | **Caminho 1 (jBPM)**: `afterPersistOrUpdate` — correção já aplicada (merge+flush antes do `end()`, throw na inversão de polos) |
| `pje-comum/.../entidades/ProcessoTrf.java` | Campo `classeJudicial` (`id_classe_judicial`, `@ManyToOne` LAZY, `@NotNull`) — coluna que ficava na classe anterior |
| `pje-comum/.../entidades/ProcessoHistoricoClasse.java` | Entidade do histórico (`tb_proc_historico_classe`): `id_classe_anterior`, `id_classe_atual`, `id_processo_trf`, `dt_inicio`, `dt_fim`, `in_inversao_polos` |
| `pje-web/.../nucleo/manager/ClasseJudicialManager.java` | `lancarMovimentoAlteracaoClasse` — gera o evento (EVOL → `CODIGO_MOVIMENTO_EVOLUCAO_CLASSE`, RET → `CODIGO_MOVIMENTO_RETIFICACAO_CLASSE`) |
| `pje-comum/.../enums/MotivoAlteracaoClasseEnum.java` | `EVOL` ("Evolução de classe"), `RET` ("Retificação de classe") |

---

## Como Diagnosticar / Reconciliar os Processos Afetados

### Localizar processos inconsistentes (classe corrente ≠ último histórico)

```sql
-- Processos cujo histórico mais recente aponta uma classe atual diferente
-- da classe corrente do ProcessoTrf (inconsistência do mantis 0177967)
SELECT p.nr_processo,
       t.id_processo_trf,
       h.id_processo_historico_classe,
       h.id_classe_anterior,
       h.id_classe_atual,
       t.id_classe_judicial AS classe_corrente,
       h.dt_fim
FROM client.tb_proc_historico_classe h
JOIN client.tb_processo_trf t ON t.id_processo_trf = h.id_processo_trf
JOIN core.tb_processo p        ON p.id_processo    = t.id_processo_trf
WHERE h.dt_fim = (SELECT MAX(h2.dt_fim)
                  FROM client.tb_proc_historico_classe h2
                  WHERE h2.id_processo_trf = h.id_processo_trf)
  AND t.id_classe_judicial = h.id_classe_anterior
  AND t.id_classe_judicial <> h.id_classe_atual
ORDER BY h.dt_fim DESC;
```

### Conferência pontual (processos do mantis)

```sql
SELECT nr_processo FROM core.tb_processo WHERE nr_processo = '0041022-93.2026.8.17.2001';
SELECT id_processo_trf, id_classe_judicial FROM client.tb_processo_trf WHERE id_processo_trf = 7699319;
SELECT * FROM client.tb_proc_historico_classe WHERE id_processo_historico_classe = 976186;
SELECT id_processo, id_processo_evento, id_evento, dt_atualizacao, ds_texto_final_externo
FROM core.tb_processo_evento WHERE id_processo_evento = 342079784;
SELECT id_classe_judicial, cd_classe_judicial, ds_classe_judicial
FROM client.tb_classe_judicial WHERE id_classe_judicial IN (50, 116);
```

### Correção de dados dos processos já afetados (saneamento retroativo)

```sql
-- Alinha a classe corrente com a classe de destino do último histórico.
-- Substituir/validar antes de executar em produção (rodar em transação e conferir).
UPDATE client.tb_processo_trf t
SET id_classe_judicial = h.id_classe_atual
FROM client.tb_proc_historico_classe h
WHERE h.id_processo_trf = t.id_processo_trf
  AND h.dt_fim = (SELECT MAX(h2.dt_fim)
                  FROM client.tb_proc_historico_classe h2
                  WHERE h2.id_processo_trf = h.id_processo_trf)
  AND t.id_classe_judicial = h.id_classe_anterior
  AND t.id_classe_judicial <> h.id_classe_atual
  AND t.id_processo_trf IN (7699319, 6318836);  -- restringir aos casos validados
```

> Para os processos específicos citados: `id_processo_trf` 7699319 e 6318836 devem ficar
> com `id_classe_judicial = 116` (Cumprimento de Sentença).

---

## Teste

1. **Reproduzir pelo caminho correto:** executar a alteração/evolução de classe (50 →
   116) pela tela de **retificação/saneamento** (Caminho 2), **não** pela tarefa de
   evolução do magistrado. Observar `tb_processo_trf.id_classe_judicial` após a operação.
2. Antes do fix do Caminho 2: a classe corrente permanece 50 (histórico e evento gravados).
3. Depois do fix (flush incondicional da classe antes do `em.clear()`): a classe corrente
   passa a 116, consistente com histórico e evento.
4. Regressão: validar também o Caminho 1 (tarefa jBPM do magistrado) com e sem inversão de
   polos, confirmando que a classe é atualizada e que a falha de inversão não deixa mais
   histórico sem atualização da classe.

---

## Observações de Processo

- Encoding dos `.java` é **ISO-8859-1** (CRLF). Edições feitas via programa Java auxiliar
  com `Charset.forName("ISO-8859-1")` (0 bytes de corrupção), conforme
  `editar-arquivos-iso8859.md` e `git-regras.md`.
- Nenhum commit/push foi realizado — alterações no working tree para revisão e commit
  manual pelo desenvolvedor.
- O build local do `pje-web` está bloqueado por um problema **não relacionado** no
  `pje-web/pom.xml` (dependência `spring-boot-starter-actuator` sem `<version>`), que
  impede o Maven de ler o POM. Resolver essa pendência antes de validar a compilação.
