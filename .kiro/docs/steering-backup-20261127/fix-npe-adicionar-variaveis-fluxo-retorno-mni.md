# Fix: NullPointerException em `adicionarVariaveis` na Intercomunicação MNI (1G ↔ 2G)

## Mantis

- **0180297** — [ERRO] REMESSA INST SUPERIOR - PJE 1G - "Ocorreu um erro no sistema,
  contacte o administrador!"

> Esta correção também cobre o cenário de **retorno** 2G→1G originalmente investigado
> (mesma causa raiz: `ProcessInstance.instance()` retornando `null` dentro do `forEach`
> de `adicionarVariaveis`). O caso do mantis 0180297 é a **remessa** 1G→2G, em que a
> causa concreta é uma instância de **subprocesso jBPM** ativa durante a remessa.

---

## Sintoma

Ao remeter um processo do **1G** para o **2G** (ou retornar do 2G para o 1G) via
intercomunicação MNI, o usuário recebe a mensagem genérica:

```
Ocorreu um erro no sistema, contacte o administrador!
```

A mensagem não indica a causa real, dificultando o diagnóstico pelo administrador.

### Caso concreto do mantis 0180297

| Item | Valor |
|---|---|
| Processo | `0076306-36.2024.8.17.2001` (`id_processo = 6407876`) |
| Operação | Remessa para instância superior (1G → 2G) |
| Usuário | `04599566470` |
| Perfil | 2ª Vara da Infância e Juventude da Capital / Direção da Secretaria / Diretor de Secretaria Cível - Segredo de Justiça |

> O erro **não** tem relação com o usuário, o perfil ou o segredo de justiça. É o
> estado do fluxo jBPM do processo (subprocesso de remessa ativo) que dispara o NPE.

---

## Diagnóstico (correlação dos logs 1G + 2G)

A falha real acontece no **1G**, em `ProcessoJbpmManager.adicionarVariaveis` (linha 91).
O que a outra ponta vê ("A entrega do processo falhou" / "Ocorreu um erro no sistema")
é apenas o **reflexo** via SOAP.

### Pilha no lado que recebe a manifestação (1G) — causa raiz

```
br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoAbstract: A entrega do processo 0076306-36.2024.8.17.2001 falhou
br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoAbstract: null: java.lang.NullPointerException
    at br.com.infox.pje.manager.ProcessoJbpmManager.lambda$adicionarVariaveis$0(ProcessoJbpmManager.java:91)
    at java.util.ArrayList.forEach(ArrayList.java:1257)
    at br.com.infox.pje.manager.ProcessoJbpmManager.adicionarVariaveis(ProcessoJbpmManager.java:87)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoPJEAdapter.adicionarParametrosNoFluxo(IntercomunicacaoPJEAdapter.java:446)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoPJEAdapter.onAfterEntregarManifestacaoProcessual(IntercomunicacaoPJEAdapter.java:147)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoService.atualizarProcesso(IntercomunicacaoService.java:601)
    at br.jus.cnj.pje.intercomunicacao.v222.servico.IntercomunicacaoService.entregarManifestacaoProcessual(IntercomunicacaoService.java:355)
```

### Pilha na outra ponta (reflexo via SOAP)

```
java.lang.Exception: Ocorreu um erro no sistema, contacte o administrador!
    at br.com.infox.cliente.home.AbstractIntercomunicacaoHome.enviarProcesso(AbstractIntercomunicacaoHome.java:176)
    at br.com.infox.cliente.home.IntercomunicacaoRemessaHome.enviarProcesso(IntercomunicacaoRemessaHome.java:665)
```

- `IntercomunicacaoRemessaHome.enviarProcesso()` (remessa) / `IntercomunicacaoRetornoHome.retornar()`
  (retorno) delegam para `AbstractIntercomunicacaoHome.enviarProcesso(...)`, que faz a
  chamada SOAP. Quando `resposta.getSucesso()` é `false`, lança
  `throw new Exception(mensagem)` com a `resposta.getMensagem()` recebida — o texto
  genérico.

---

## Causa Raiz

### Código original (sem guarda)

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

`getBusinessProcessIds(processo)` executa, no `ProcessoJudicialDAO`:

```sql
SELECT pi.idProcessoInstance FROM ProcessoInstance AS pi
WHERE pi.idProcesso = :idProcesso AND pi.ativo = true
```

Ou seja, retorna **todas** as instâncias de fluxo com `ativo = true`. Para cada id, o
código faz `bp.resumeProcess(idPi)` e obtém `org.jboss.seam.bpm.ProcessInstance.instance()`.

Quando uma dessas instâncias é um **subprocesso jBPM** (ou está em estado que o Seam não
consegue posicionar como instância corrente), `ProcessInstance.instance()` retorna
`null`. O acesso seguinte a `pi.getContextInstance()` estoura o `NullPointerException`,
que **propaga e aborta o `forEach` inteiro** — derrubando toda a remessa.

### Por que o processo 0076306-36.2024.8.17.2001 tem duas instâncias ativas

O processo estava **em processo de remessa**. No jBPM, quando um fluxo entra num nó de
subprocesso (`ProcessState`), o token do pai fica parado aguardando e uma nova
`ProcessInstance` (o subprocesso) é criada e fica ativa **em paralelo**. Isso é um estado
**legítimo e esperado** do motor — não é "limbo" nem dado corrompido.

| id_proc_inst | fluxo (proc. def.) | nó atual | `node.class_` | papel |
|---|---|---|---|---|
| 4509607724 | Fluxo básico em vara cível (v56) | "Subprocesso Remeter para instância superior [B]" | `C` (ProcessState) | **pai** |
| 7756899509 | Remeter para instância superior (v26) | "Remeter para instância superior" | `K` (TaskNode) | **subprocesso** (filho de 4509607724) |

A instância **7756899509** tem `superprocesstoken_ = 4509607725` (o root token da
4509607724), confirmando a relação pai → subprocesso. O `forEach` itera sobre as duas; ao
tentar resolver a instância de subprocesso via `ProcessInstance.instance()`, recebe `null`
e estoura o NPE.

> O problema **não é** ter duas instâncias ativas (isso é normal em subprocessos). O
> problema é o `adicionarVariaveis` não tolerar uma instância que `ProcessInstance.instance()`
> não resolve.

---

## Queries de Diagnóstico (as que confirmaram o caso)

Executadas no banco do **1G**. A coluna da tabela `core.tb_processo_instance` é
`id_proc_inst` (não `id_process_instance`).

### 1. Panorama das instâncias do processo (quantas ativas, órfãs, encerradas)

```sql
SELECT
  count(*)                                                           AS total_instancias,
  count(*) FILTER (WHERE pi.id_ IS NULL)                             AS orfas_sem_jbpm,
  count(*) FILTER (WHERE pi.id_ IS NOT NULL AND pi.end_ IS NULL)     AS jbpm_ativas,
  count(*) FILTER (WHERE pi.id_ IS NOT NULL AND pi.end_ IS NOT NULL) AS jbpm_encerradas,
  count(*) FILTER (WHERE sp.in_ativo = true)                         AS marcadas_ativa_pje,
  count(*) FILTER (WHERE sp.in_ativo = true AND pi.id_ IS NULL)      AS ativa_pje_mas_orfa,
  count(*) FILTER (WHERE sp.in_ativo = true AND pi.end_ IS NOT NULL) AS ativa_pje_mas_encerrada_jbpm
FROM core.tb_processo_instance sp
LEFT JOIN public.jbpm_processinstance pi ON pi.id_ = sp.id_proc_inst
WHERE sp.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p
    WHERE p.nr_processo = '0076306-36.2024.8.17.2001'
);
-- Resultado: 420 instâncias no histórico, 2 ativas, 0 órfãs, 0 ativa-no-pje-mas-encerrada.
```

### 2. Detalhar as instâncias ativas (nó e fluxo de cada uma)

```sql
SELECT sp.id_proc_inst, sp.in_ativo,
       pi.start_, pi.end_, pi.roottoken_,
       rt.id_ AS root_token_id, rt.node_ AS root_token_node, rt.end_ AS root_token_end,
       n.name_ AS node_name, n.class_ AS node_class,
       pd.name_ AS proc_def_name, pd.version_ AS proc_def_version
FROM core.tb_processo_instance sp
LEFT JOIN public.jbpm_processinstance pi ON pi.id_ = sp.id_proc_inst
LEFT JOIN public.jbpm_token rt ON rt.id_ = pi.roottoken_
LEFT JOIN public.jbpm_node n ON n.id_ = rt.node_
LEFT JOIN public.jbpm_processdefinition pd ON pd.id_ = pi.processdefinition_
WHERE sp.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p
    WHERE p.nr_processo = '0076306-36.2024.8.17.2001'
)
AND sp.in_ativo = true
ORDER BY sp.id_proc_inst;
```

### 3. Provar a relação pai → subprocesso (query decisiva)

```sql
SELECT pi.id_ AS proc_inst_id,
       pi.superprocesstoken_,
       st.processinstance_ AS token_pai_proc_inst,
       pi_pai.id_ AS proc_inst_pai
FROM public.jbpm_processinstance pi
LEFT JOIN public.jbpm_token st ON st.id_ = pi.superprocesstoken_
LEFT JOIN public.jbpm_processinstance pi_pai ON pi_pai.id_ = st.processinstance_
WHERE pi.id_ IN (4509607724, 7756899509)
ORDER BY pi.id_;
-- 7756899509.superprocesstoken_ = 4509607725 (root token de 4509607724) => é subprocesso.
-- 4509607724.superprocesstoken_ = null                                    => é o pai.
```

> `jbpm_processinstance.superprocesstoken_`: numa instância de subprocesso, aponta para o
> token do processo pai que a iniciou. É a forma canônica de distinguir pai de subprocesso.

---

## Fluxo Completo

```
[origem] IntercomunicacaoRemessaHome.enviarProcesso() / IntercomunicacaoRetornoHome.retornar()
            └── AbstractIntercomunicacaoHome.enviarProcesso(...)
                  └── mediator.entregarManifestacaoProcessual(...)  ── SOAP ──▶ [1G]
                                                                                   │
[1G] IntercomunicacaoSoapImpl.entregarManifestacaoProcessual                       │
        └── IntercomunicacaoAbstract.entregarManifestacaoProcessual (193)          ▼
              └── (evento) IntercomunicacaoObserver.handleAfterEvent (65)
                    └── IntercomunicacaoPJEAdapter.onAfterEntregarManifestacaoProcessual (147)
                          └── adicionarParametrosNoFluxo (446)
                                └── ProcessoJbpmManager.adicionarVariaveis (87)
                                      └── forEach(idPi) → ProcessInstance.instance() == null (subprocesso)
                                            └── pi.getContextInstance()  ✖ NullPointerException (91)
              catch (Exception ex):
                 log "A entrega do processo <NPU> falhou"
                 resposta.sucesso = false; resposta.mensagem = "Ocorreu um erro no sistema..."
                                                                                   │
[origem] resposta.getSucesso() == false  ◀────────── SOAP (mensagem genérica) ─────┘
            └── throw new Exception(mensagem)  → exibe ao usuário
```

---

## Correção Aplicada

### `ProcessoJbpmManager.java` (1G) — guarda contra `pi` nulo

| Arquivo | `pje-web/src/main/java/br/com/infox/pje/manager/ProcessoJbpmManager.java` |
|---|---|

Adicionada verificação de `null` **antes** de `pi.getContextInstance()`, dentro do lambda
do `forEach`:

```java
bp.resumeProcess(idPi);
ProcessInstance pi = org.jboss.seam.bpm.ProcessInstance.instance();
if (pi == null) {
    // Instancia nao resolvida (ex.: subprocesso jBPM ativo durante remessa):
    // pula esta instancia sem abortar o forEach nem a entrega da manifestacao.
    return;
}
ContextInstance contextInstance = pi.getContextInstance();
```

**Efeito:** a instância que não resolve (subprocesso) é apenas **pulada** (`return` dentro
do lambda), e o loop segue aplicando as variáveis `pje:fluxo:*` nas instâncias que
resolvem normalmente. A remessa deixa de ser abortada pelo NPE.

**Decisões de escopo:**
- Correção **mínima**: apenas a guarda de `null`. **Não** foram adicionados logger
  (`@Logger`/`Log`), imports nem campos novos — o diff fica restrito a 5 linhas.
- **Não** foi alterada a classe `IntercomunicacaoAbstract` nesta correção (nenhum
  enriquecimento de mensagem de erro foi aplicado). A causa raiz é resolvida apenas pela
  guarda acima; o processo passa a remeter normalmente, sem a mensagem genérica.

---

## Encoding e Build

- O arquivo `.java` é **ISO-8859-1** com quebras de linha **CRLF**. A edição foi feita via
  programa Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando **0** ocorrências
  de bytes `EF BF BD` (sem corrupção de acentos) e **1** substituição aplicada — conforme
  `editar-arquivos-iso8859.md` e `git-regras.md`.
- `mvn -o -q -DskipTests compile -pl pje-web -am` concluiu com **BUILD SUCCESS**.
- Deploy: necessário rebuild do `pje-web` e redeploy na instância **1G** (onde o NPE
  ocorre). Vale para qualquer processo em estado de subprocesso de remessa, não só o
  `0076306-36.2024.8.17.2001`.

---

## Como Diagnosticar / Confirmar

1. Rodar as 3 queries da seção "Queries de Diagnóstico" com o NPU do processo que falha.
   Se houver **duas (ou mais) instâncias ativas** em relação pai → subprocesso
   (`superprocesstoken_` preenchido numa delas), é o caso deste fix.
2. Após rebuild + redeploy do 1G, repetir a remessa do processo que falhava
   (ex.: `0076306-36.2024.8.17.2001`): deve concluir sem o erro genérico.

---

## Por que NÃO resolver "por dado" (sem alterar código)

Avaliou-se destravar apenas movimentando/encerrando instâncias jBPM, mas foi **descartado**:

- Encerrar/desativar o **subprocesso (7756899509)** destrói justamente o fluxo que faz a
  remessa e deixa o **pai** travado no `ProcessState` esperando um filho que nunca
  sinaliza o retorno → processo em limbo.
- Desativar o **pai (4509607724)** quebra a cadeia pai→filho; o subprocesso não acha o
  token superior ao tentar retornar.
- O par pai/subprocesso é estado **legítimo** durante a remessa. O NPE ocorre **durante**
  a entrega (`onAfterEntregarManifestacaoProcessual`), com as duas instâncias ainda ativas
  — então nenhum contorno por dado destrava sem efeito colateral grave.

A guarda no código é a única saída de baixo risco e definitiva.

---

## Observações de Processo

- Nenhum commit/push foi realizado — a alteração fica no working tree para revisão e commit
  manual pelo desenvolvedor (regra `git-regras.md`).
- Relaciona-se com `problemas-recorrentes.md` (seção "Processos em Limbo (jBPM)"), mas o
  caso do mantis 0180297 **não é** limbo: é subprocesso ativo legítimo. A guarda cobre
  ambos os cenários (subprocesso ativo e id de fluxo que não resolve).
