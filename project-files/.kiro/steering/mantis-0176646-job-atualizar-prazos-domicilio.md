---
inclusion: manual
---
# Mantis 0176646 - Job `atualizarPrazosExpedientesAbertos` para Domicílio Eletrônico

## Mantis

**0176646** - Ajuste no job `atualizarPrazosExpedientesAbertos`: correção para
funcionar também COM expedientes do **Domicílio Eletrônico** (`in_meio_envio = 'E'` /
`in_enviado_domicilio = true`).

---

## Reclamação / Objetivo

O job `atualizarPrazosExpedientesAbertos` recalcula a data de prazo legal dos expedientes
abertos quando há um evento de calendário lançado e ainda sem prazos recalculados (ex.:
feriado/suspensão incluído a posteriori). Porém ele **não contemplava** os expedientes
enviados ao **Domicílio Eletrônico** — esses expedientes ficavam com o prazo
desatualizado.

Foi aceito, no próprio chamado, que a solução fosse um **segundo job** dedicado apenas aos
expedientes do Domicílio Eletrônico. Já existia no código a subclasse
`AtualizarPrazosExpedientesAbertosDomicilioEletronico`, mas ela **não estava agendada** e
**herdava bugs** da classe base que impediam a execução.

---

## Causa Raiz (4 problemas somados)

| # | Problema | Efeito |
|---|---|---|
| 1 | A subclasse `AtualizarPrazosExpedientesAbertosDomicilioEletronico` **não era agendada** no `AgendaServicosPeriodicos` | O job do Domicílio nunca aparecia/rodava |
| 2 | `catch` da classe base montava a mensagem com `String.format("...[%d]...", objeto)` passando o **objeto** `ProcessoParteExpediente` (não um int) | `IllegalFormatConversionException` ao tentar logar qualquer falha, mascarando o erro real |
| 3 | O `catch` só pegava `RuntimeException` e o commit periódico (`verificarNecessidadeDeCommit`) **desanexava** (detach) as entidades da sessão Hibernate | `LazyInitializationException: could not initialize proxy - no Session` em `Competencia.getCategoriaPrazoProcessual()` ao acessar lazy de um expediente já detached |
| 4 | Ao recalcular a ciência, o fluxo consulta o serviço do **Domicílio Eletrônico** (`DomicilioEletronicoService.getPessoa`), que pode estar **fora do ar** | `PjeDomicilioOfflineException` abortava/poluía o processamento de todos os demais expedientes |

---

## Solução

### Classe base: `AtualizarPrazosExpedientesAbertos.java`

1. **Correção do `catch` genérico** (`%d` → `%s`): passou a usar
   `getIdProcessoParteExpediente()` (o id, não o objeto) e `log.error(texto, e)`
   (com stacktrace). O catch foi ampliado de `RuntimeException` para `Exception`.

2. **Correção do `LazyInitializationException`**: dentro do loop, o expediente é
   **recarregado por id** antes de ser usado
   (`ppe = processoParteExpedienteManager.findById(ppe.getIdProcessoParteExpediente())`),
   garantindo que esteja managed na sessão atual mesmo após o commit periódico — padrão
   `recarregaParaEvitarLazyInitializationException` já usado no projeto.

3. **Tratamento de Domicílio Eletrônico offline**: novo `catch` específico
   **antes** do `catch (Exception)`:

   ```java
   }catch (PjeRestClientException | PessoaInvalidaException e){
       // Falha ao consultar o serviço do Domicílio Eletrônico (fora do ar, pessoa não
       // encontrada no cache ou documento inválido). Não é erro de dados do job:
       // registra aviso, pula o expediente e segue, SEM marcar haErros, para não impedir
       // o recálculo dos demais.
       Util.rollbackAndOpenJoinTransaction();
       log.warn("Não foi possível recalcular o prazo do processoParteExpediente [{0}] "
              + "por indisponibilidade do Domicílio Eletrônico: {1}",
              expedientes.get(indice).getIdProcessoParteExpediente(), e.getMessage());
   }catch (Exception e){
       Util.rollbackAndOpenJoinTransaction();
       String texto = String.format("Não foi possível atualizar o prazo legal do "
              + "processoParteExpediente [%s].",
              expedientes.get(indice).getIdProcessoParteExpediente());
       log.error(texto, e);
       haErros = Boolean.TRUE;
   }
   ```

   `PjeDomicilioOfflineException` é subclasse de `PjeRestClientException`, logo é capturada
   pelo multi-catch. **Não** marca `haErros = true` de propósito: assim o gate
   `prazosRecalculados()` não fica bloqueado por uma indisponibilidade pontual do serviço
   externo. Esse é o mesmo padrão adotado em `CitacaoAutomaticaService.isParteCitadaSistema`
   e `DomicilioEletronicoService.isPessoaHabilitada` (pular o item e seguir, sem abortar o
   job inteiro — não existe no código o padrão de checar `isOnline()` para abortar tudo).

### Subclasse: `AtualizarPrazosExpedientesAbertosDomicilioEletronico.java`

- **Override de `execute(@IntervalCron String cron)`** delegando a `super.execute(cron)`,
  anotado com `@Asynchronous` e retornando `QuartzTriggerHandle`.
  Motivo: a tela de Jobs (`QuartzJobsInfo.isMethodValid`) valida o método via
  `getDeclaredMethod` (que **não** enxerga método herdado). Sem o override, o job apareceria
  como "inválido" na tela de Configuração > Ambiente > Jobs, embora funcionasse no
  agendamento (que usa `getMethod`).
- Reaproveita os ganchos já sobrescritos: `consultarExpedientesAbertos()` (usa
  `getAtosComunicacaoPendentesDomicilioEletronico()`, filtrando só o Domicílio) e
  `doAtualizacaoDePrazosFinalizado()` (chama `prazosRecalculados()` só se não houve erro
  e houve expedientes processados).

### Agendamento: `AgendaServicosPeriodicos.java`

- Novo `@In private transient AtualizarPrazosExpedientesAbertosDomicilioEletronico ...`.
- Chamada `executeAtualizarPrazosExpedientesAbertosDomicilioEletronico()` dentro de
  `agendarServicos()` (logo após o job base).
- Dois métodos novos (sem-arg + `(String cron)`), chamando
  `agendarServico(cron, "atualizarPrazosExpedientesAbertosDomicilioEletronico", AtualizarPrazosExpedientesAbertos.ATTR.EXECUTE)`.
- Cron "manual" `59 59 23 31 12 ? 2099` — nunca dispara sozinho; só é executado
  manualmente pela tela de Jobs (mesmo padrão do job base).

---

## Arquivos Alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/.../controleprazos/AtualizarPrazosExpedientesAbertos.java` | catch `%d`→`%s` + id + stacktrace (`Exception`); recarga lazy por id no loop; novo catch `PjeRestClientException \| PessoaInvalidaException` (Domicílio offline) |
| `pje-web/.../controleprazos/AtualizarPrazosExpedientesAbertosDomicilioEletronico.java` | override `execute(@IntervalCron String)` → `super.execute(cron)` (`@Asynchronous`, `QuartzTriggerHandle`) |
| `pje-web/.../controleprazos/AgendaServicosPeriodicos.java` | `@In` da subclasse + agendamento (cron manual) + 2 métodos novos |

---

## Como Validar (ANTES e DEPOIS)

### 1. Identificar expedientes de Domicílio abertos (snapshot ANTES)

A contagem **sem filtro** na `tb_proc_parte_expediente` dá timeout — sempre use uma
**lista de ids**. Candidatos de Domicílio abertos (ambiente local):
`42044097, 42044095, 42044093, 42043806, 42043805, 42043636`.

```sql
SELECT id_processo_parte_expediente,
       dt_prazo_legal_parte,
       in_enviado_domicilio,
       in_tipo_prazo,
       qt_prazo_legal_parte,
       dt_ciencia_parte
FROM client.tb_proc_parte_expediente
WHERE id_processo_parte_expediente IN
      (42044097, 42044095, 42044093, 42043806, 42043805, 42043636)
ORDER BY id_processo_parte_expediente;
```

Anote os valores de `dt_prazo_legal_parte`.

### 2. Conferir o gate de recálculo

O job só processa se há evento de calendário sem prazos recalculados:

```sql
SELECT count(*) AS pendentes
FROM client.tb_calendario_eventos
WHERE in_prazos_recalculados = false;
```

Se for `0`, o job não recalcula nada (comportamento esperado). Para testar, é preciso
haver evento com `in_prazos_recalculados = false`.

### 3. Executar o job

Tela **Configuração > Ambiente > Jobs** → localizar
`atualizarPrazosExpedientesAbertosDomicilioEletronico` → **Executar**. Acompanhar o log do
JBoss.

### 4. Snapshot DEPOIS

Rodar novamente a query do passo 1 e comparar `dt_prazo_legal_parte` — os prazos dos
expedientes de Domicílio afetados pelo evento devem ter sido recalculados. O gate
`in_prazos_recalculados` passa a `true` quando o job conclui sem erros e com expedientes
processados.

### Comportamento quando o Domicílio Eletrônico está offline

Se o serviço do Domicílio estiver fora do ar, cada expediente que precisar consultá-lo
gera um `log.warn` (indisponibilidade), é **pulado** e o job **segue** para os demais —
sem abortar e sem bloquear o gate `prazosRecalculados()`.

---

## Build / Deploy (local)

- Build Maven **offline não funciona** neste ambiente (repo `.m2` incompleto — falta
  `maven-resources-plugin`). Build online:
  `mvn -s .m2/settings.xml -DskipTests package -pl pje-web -am`
- Deploy local: VS Code task **"Start JBoss 1G"** (`.vscode/start-dev.bat`) — deploya
  `pje-web/target/pje`, porta 8080, debug 8787. O Quartz timer já vem `true` no artefato.

---

## Observações de Processo

- Arquivos `.java` do PJe são **ISO-8859-1** com quebras **CRLF**. As edições foram feitas
  via programa Java auxiliar com `Charset.forName("ISO-8859-1")` (compilado com o
  `jdk8u232-b09`), verificando **0** ocorrências de bytes `EF BF BD` (sem corrupção de
  acentos). `get_diagnostics` limpo nos 3 arquivos.
- Nenhum commit/push foi realizado — alterações no working tree para revisão e commit
  manual pelo desenvolvedor.
