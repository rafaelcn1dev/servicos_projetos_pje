# Fix: NullPointerException em `adicionarVariaveis` no Retorno de Processo via MNI (1G ↔ 2G)

## Sintoma

Ao retornar um processo do **2G** para o **1G** (intercomunicação MNI), o usuário no 2G
recebe a mensagem genérica:

```
Ocorreu um erro no sistema, contacte o administrador!
```

A mensagem não indica a causa real, dificultando o diagnóstico pelo administrador.

---

## Diagnóstico (correlação dos logs 1G + 2G)

O erro visível no 2G é apenas o **reflexo** de uma falha que ocorre de fato no **1G**.
O 2G chama o 1G via MNI para entregar a manifestação processual (retorno); a falha
acontece dentro do processamento no 1G e volta ao 2G como mensagem genérica.

### Pilha no 2G (`pje-2g-isolado`) — reflexo

```
java.lang.Exception: Ocorreu um erro no sistema, contacte o administrador!
    at br.com.infox.cliente.home.AbstractIntercomunicacaoHome.enviarProcesso(AbstractIntercomunicacaoHome.java:167)
    at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.enviarProcesso(IntercomunicacaoRetornoHome.java:87)
    at br.com.infox.cliente.home.IntercomunicacaoRetornoHome.retornar(IntercomunicacaoRetornoHome.java:74)
```

- `IntercomunicacaoRetornoHome.retornar()` chama `enviarProcesso()`, que delega para
  `AbstractIntercomunicacaoHome.enviarProcesso(...)`.
- Esse método faz `mediator.entregarManifestacaoProcessual(...)` (chamada SOAP ao 1G).
  Quando `resposta.getSucesso()` é `false`, ele faz `throw new Exception(mensagem)` com
  a `resposta.getMensagem()` recebida do 1G — que vinha como o texto genérico.

### Pilha no 1G (`pje-1g-isolado`) — causa raiz

```
br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoAbstract: A entrega do processo 0002297-04.2022.8.17.2380 falhou
br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoAbstract: null: java.lang.NullPointerException
    at br.com.infox.pje.manager.ProcessoJbpmManager.lambda$adicionarVariaveis$0(ProcessoJbpmManager.java:91)
    at java.util.ArrayList.forEach(ArrayList.java:1259)
    at br.com.infox.pje.manager.ProcessoJbpmManager.adicionarVariaveis(ProcessoJbpmManager.java:87)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoPJEAdapter.adicionarParametrosNoFluxo(IntercomunicacaoPJEAdapter.java:446)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoPJEAdapter.onAfterEntregarManifestacaoProcessual(IntercomunicacaoPJEAdapter.java:147)
```

---

## Causa Raiz

### 1. NPE em `ProcessoJbpmManager.adicionarVariaveis` (linha 91)

Código original:

```java
public void adicionarVariaveis(ProcessoTrf processo, Map<String, Object> parametros) {
    if (processo != null && MapUtils.isNotEmpty(parametros)) {
        ProcessoJudicialManager.instance().getBusinessProcessIds(processo).forEach(idPi -> {
            BusinessProcess bp = BusinessProcess.instance();
            bp.resumeProcess(idPi);
            ProcessInstance pi = org.jboss.seam.bpm.ProcessInstance.instance();
            ContextInstance contextInstance = pi.getContextInstance();  // <-- NPE: pi == null
            ...
        });
    }
}
```

`getBusinessProcessIds(processo)` retorna uma lista de ids de fluxo (`ProcessInstance`)
associados ao processo. Para cada `idPi`, o código faz `bp.resumeProcess(idPi)` e em
seguida obtém `org.jboss.seam.bpm.ProcessInstance.instance()`.

Quando o `idPi` **não resolve** para uma `ProcessInstance` ativa/válida no jBPM —
processo em "limbo" (fluxo aberto sem tarefa/token válido), instância já encerrada, ou
id órfão — o `resumeProcess` não posiciona o contexto e `ProcessInstance.instance()`
retorna `null`. O acesso a `pi.getContextInstance()` então estoura o
`NullPointerException`, derrubando **todo** o `forEach` por causa de uma única instância
problemática.

> Relaciona-se com o problema documentado em `problemas-recorrentes.md` (seção
> "Processos em Limbo (jBPM)") — ids de fluxo que não correspondem a uma instância
> navegável.

### 2. Mensagem genérica em `gerarMensagemDeErro` (1G)

O `NullPointerException` puro tem `getMessage() == null` e `getLocalizedMessage() == null`
e, nesse caso, não tem causa (`getCause() == null`). O método
`IntercomunicacaoAbstract.gerarMensagemDeErro(Throwable ex)` percorria a cadeia de
causas buscando uma mensagem; não encontrando nenhuma, caía no fallback:

```java
if (mensagem.length() == 0) {
    mensagem.append("Ocorreu um erro no sistema, contacte o administrador!");
}
```

Por isso o 2G nunca recebia informação sobre **qual método** falhou.

---

## Fluxo Completo

```
[2G] IntercomunicacaoRetornoHome.retornar()
        └── enviarProcesso()
              └── AbstractIntercomunicacaoHome.enviarProcesso(...)  (linha 167)
                    └── mediator.entregarManifestacaoProcessual(...)  ── SOAP ──▶ [1G]
                                                                                     │
[1G] IntercomunicacaoSoapImpl.entregarManifestacaoProcessual                         │
        └── IntercomunicacaoAbstract.entregarManifestacaoProcessual                  ▼
              └── (evento) IntercomunicacaoObserver.handleAfterEvent
                    └── IntercomunicacaoPJEAdapter.onAfterEntregarManifestacaoProcessual (147)
                          └── adicionarParametrosNoFluxo (446)
                                └── ProcessoJbpmManager.adicionarVariaveis (87)
                                      └── forEach(idPi) → ProcessInstance.instance() == null
                                            └── pi.getContextInstance()  ✖ NullPointerException (91)
              catch (Exception ex):
                 log "A entrega do processo <NPU> falhou"
                 resposta = montarRespostaManifestacaoProcessual(ex, ...)
                       └── gerarMensagemDeErro(ex) → "Ocorreu um erro no sistema..."
                                                                                     │
[2G] resposta.getSucesso() == false  ◀──────────────── SOAP (mensagem genérica) ────┘
        └── throw new Exception(mensagem)  → exibe ao usuário
```

---

## Correções Aplicadas

### 1. Guarda contra `pi` nulo — `ProcessoJbpmManager.java` (1G)

| Arquivo | `pje-web/src/main/java/br/com/infox/pje/manager/ProcessoJbpmManager.java` |
|---|---|

- Adicionado logger Seam na classe (padrão do próprio pacote):

```java
@Logger
private Log log;
```

  (imports `org.jboss.seam.annotations.Logger` e `org.jboss.seam.log.Log`.)

- Adicionada verificação antes de acessar `pi.getContextInstance()`:

```java
bp.resumeProcess(idPi);
ProcessInstance pi = org.jboss.seam.bpm.ProcessInstance.instance();
if (pi == null) {
    log.warn("Não foi possível adicionar variáveis no fluxo: a instância de processo "
           + "(ProcessInstance) [#0] não foi encontrada no jBPM para o processo [#1]. "
           + "Fluxo ignorado.", idPi, processo.getNumeroProcesso());
    return;  // pula apenas este fluxo (return dentro do lambda), sem derrubar o forEach
}
ContextInstance contextInstance = pi.getContextInstance();
```

**Efeito:** uma instância órfã/limbo deixa de interromper todo o retorno. O retorno do
processo passa a concluir normalmente, e o caso problemático fica registrado em log para
investigação (sem mascarar o problema).

### 2. Enriquecimento da mensagem genérica — `IntercomunicacaoAbstract.java` (v222 e v223)

| Arquivos | `pje-web/.../intercomunicacao/v222/servico/IntercomunicacaoAbstract.java`<br>`pje-web/.../intercomunicacao/v223/servico/IntercomunicacaoAbstract.java` |
|---|---|

Quando a cadeia de exceções não fornece mensagem, o fallback agora inclui o **tipo da
exceção** e o **ponto de origem** (classe.método:linha) extraídos do `StackTraceElement`
da exceção raiz:

```java
protected String gerarMensagemDeErro(Throwable ex) {
    Throwable original = ex;
    StringBuilder mensagem = new StringBuilder();
    // ... (lógica original: NegocioException, LoginException, PJeBusinessException, cadeia de causas) ...
    if (mensagem.length() == 0) {
        mensagem.append("Ocorreu um erro no sistema");
        String origem = identificarOrigemErro(original);
        if (origem != null) {
            mensagem.append(" (").append(origem).append(")");
        }
        mensagem.append(". Contacte o administrador!");
    }
    return mensagem.toString();
}

private String identificarOrigemErro(Throwable ex) {
    Throwable raiz = ex;
    while (raiz != null && raiz.getCause() != null && raiz.getCause() != raiz) {
        raiz = raiz.getCause();
    }
    if (raiz == null) {
        return null;
    }
    StringBuilder origem = new StringBuilder(raiz.getClass().getSimpleName());
    StackTraceElement[] stack = raiz.getStackTrace();
    if (stack != null && stack.length > 0) {
        StackTraceElement e = stack[0];
        origem.append(" em ").append(e.getClassName()).append(".").append(e.getMethodName())
            .append(":").append(e.getLineNumber());
    }
    return origem.toString();
}
```

**Antes:** `Ocorreu um erro no sistema, contacte o administrador!`

**Depois (exemplo):**
`Ocorreu um erro no sistema (NullPointerException em br.com.infox.pje.manager.ProcessoJbpmManager.lambda$adicionarVariaveis$0:91). Contacte o administrador!`

Mensagens de negócio (`NegocioException`, `PJeBusinessException`, `LoginException` e
qualquer exceção com `getMessage()` não nulo) continuam intactas — o enriquecimento só
atua no fallback genérico.

---

## Arquivos Modificados (resumo)

| Arquivo | Grau | Mudança |
|---|---|---|
| `ProcessoJbpmManager.java` | 1G | Guarda `if (pi == null)` + logger Seam (causa raiz) |
| `v222/IntercomunicacaoAbstract.java` | 1G | `gerarMensagemDeErro` enriquecido + `identificarOrigemErro` |
| `v223/IntercomunicacaoAbstract.java` | 1G | Mesma melhoria do v222 (consistência) |

> `ProcessoJbpmManager` roda no 1G. `gerarMensagemDeErro` roda em quem **recebe** a
> manifestação — neste cenário de retorno, também o 1G. Portanto, as três alterações
> são efetivas no 1G; o 2G passa a exibir a mensagem mais detalhada por recebê-la na
> resposta SOAP.

---

## Encoding e Build

- Arquivos `.java` em **ISO-8859-1** com quebras de linha **CRLF**. As edições foram
  feitas via programa Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando
  **0** ocorrências de bytes `EF BF BD` (sem corrupção de acentos) — conforme
  `editar-arquivos-iso8859.md` e `git-regras.md`.
- `mvn -o -q -DskipTests compile -pl pje-web -am` concluiu com **BUILD SUCCESS**.
- Deploy: necessário rebuild do `pje-web` e redeploy nas instâncias **1G e 2G**.

---

## Como Diagnosticar / Confirmar

### Identificar o processo e a situação do fluxo (1G)

```sql
-- Situação do processo e id da instância de fluxo
SELECT sp.id_processo, sp.id_process_instance, sp.in_ativo
FROM core.tb_processo_instance sp
WHERE sp.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p
    WHERE p.nr_processo = :npu
);
```

```sql
-- Verificar se a ProcessInstance existe/está encerrada no jBPM
SELECT pi.id_, pi.start_, pi.end_, pi.processdefinition_
FROM public.jbpm_processinstance pi
WHERE pi.id_ = :idProcessInstance;
```

- Se o `id_process_instance` apontar para uma instância com `end_` preenchido
  (encerrada) ou inexistente em `jbpm_processinstance`, é o caso do NPE corrigido.

### Após o deploy

- Repetir o retorno do processo que falhava (ex: `0002297-04.2022.8.17.2380`): deve
  concluir sem o erro genérico.
- Caso ocorra outra falha sem mensagem, a resposta ao 2G agora traz
  `TipoExcecao em Classe.metodo:linha`, apontando o método diretamente.

---

## Observações

- A correção nº 1 (guarda contra `pi` nulo) resolve a causa raiz do cenário relatado.
- A correção nº 2 (mensagem enriquecida) é uma rede de segurança: qualquer exceção futura
  sem mensagem na cadeia passa a ser diagnosticável diretamente na resposta da
  intercomunicação, sem depender de acesso ao log do nó de destino.
- Nenhum commit/push foi realizado — as alterações ficam no working tree para revisão e
  commit manual pelo desenvolvedor (regra `git-regras.md`).
