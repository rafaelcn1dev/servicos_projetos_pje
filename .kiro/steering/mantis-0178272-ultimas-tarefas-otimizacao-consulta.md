---
inclusion: manual
---
# Mantis 0178272 - Otimização da consulta "Últimas Tarefas" (painel do usuário interno)

## Mantis

**0178272** - Verificar consulta "Últimas tarefas": relato de que antes retornava poucas
linhas e passou a demorar para abrir, retornando milhares de registros.

- **Commit da correção:** `1fb8cde466749e6bce8526bf3f9c3f03d072c85d`
- **Autor:** rafael.cunha — **Data:** 12/11/2026
- **Branch:** `2.11.1.0_TJPE_v11.1.0.77.15859_M178272`
- **Mensagem:** `[M178272] - Otimiza consulta da aba Últimas Tarefas com limite de registros e janela de dias configuráveis por parâmetro`

---

## Reclamação / Objetivo

Servidora relatou que a aba **"Últimas tarefas"** (ícone de histórico/relógio no painel do
usuário do PJe 2º grau):
- **antigamente** retornava poucas linhas;
- **hoje** demora muito para abrir e retorna milhares de registros (ex.: rodapé exibindo
  "1-10 de 268585 resultados encontrados").

Pedido do chamado: identificar qual consulta é executada, se foi modificada nos últimos 6
meses, e corrigir a lentidão.

### Cenário de teste (do chamado)
1. Acessar PJe 2G.
2. Selecionar perfil "6ª Câmara Cível - Recife / Secretaria 2Grau / Chefe de Câmara /Turma /Cartris".
3. Painel do usuário → ícone "Últimas tarefas".
4. Antes da correção: demora e exibe "1-10 de 268585 resultados encontrados".

---

## Diagnóstico

### Origem da regressão (resposta a "foi modificada nos últimos 6 meses?")

Sim. A funcionalidade foi **reescrita** pelo commit `28b87a6b1b6` (29/10/2026) —
**"[M170340] - Otimiza consulta e paginação da aba Últimas Tarefas por lotação"** (cherry-pick
de `840e47e1`). Esse commit criou a stack nova
(`UltimasTarefasUsuarioDAO` / `UltimasTarefasUsuarioManager` / `UltimasTarefasUsuarioAction`
/ `UltimasTarefasUsuarioFiltro` / `UltimaTarefaUsuarioDTO`) e passou a filtrar as tarefas
**por lotação** (localização-modelo + papel), substituindo a implementação antiga
(`TaskInstanceUtil.retornaUltimasTarefas`, que carregava a lista em memória e paginava no
cliente com `rich:datascroller`).

### Causa da lentidão

A stack nova pagina a **listagem** (LIMIT/OFFSET só na página exibida), mas a **contagem**
(`contar()`) executava `count(1)` sobre **todo o histórico** de task instances encerradas do
usuário/lotação/papel, sem nenhum recorte de recência nem teto:

```sql
select count(1)
from jbpm_taskinstance ti
inner join tb_processo_instance pi on pi.id_proc_inst = ti.procinst_
inner join tb_processo proc on proc.id_processo = pi.id_processo
where ti.end_ is not null
  and ti.actorid_ = :actorId
  and exists ( select 1 from tb_proc_localizacao_ibpm tl
               where tl.id_task_jbpm = ti.task_
                 and tl.id_localizacao = :idLocalizacaoModelo
                 and tl.id_papel = :idPapel )
```

Esse `count` sobre a `jbpm_taskinstance` (tabela gigante) + join + `EXISTS`, sem limite, é o
que travava a abertura e produzia o total de centenas de milhares (ex.: 268585). O rodapé
`#{...rowCount}` reflete justamente esse count.

> Observação: a implementação antiga nunca exibia um total gigante porque mostrava
> `#{ultimasTarefas.size()}` (tamanho da lista carregada em memória), não um count do banco.

---

## Correção implementada (commit `1fb8cde`)

Dois recortes, **com valores padrão (90 dias e 500 registros) configuráveis por parâmetro de
sistema** — seguindo o padrão do Mantis 0179468 (constante em `Parametros.java` + método em
`ParametroUtil.java` + migration DML em `core.tb_parametro`):

1. **Janela de recência (dias):** filtro `and ti.end_ >= :dataLimite`, com
   `dataLimite = hoje - N dias` (N do parâmetro, padrão 90).
2. **Teto de registros:** a contagem passa a ser feita dentro de um subselect com `limit`, e a
   paginação nunca ultrapassa o teto (N do parâmetro, padrão 500). Isso elimina o `count`
   integral do histórico.

### Arquivos do commit

| Arquivo | Tipo | Mudança |
|---|---|---|
| `pje-web/.../nucleo/Parametros.java` | M | 2 constantes de nome de parâmetro |
| `pje-web/.../cliente/util/ParametroUtil.java` | M | métodos de leitura dos parâmetros (int) |
| `pje-web/.../business/dao/UltimasTarefasUsuarioDAO.java` | M | filtro de data + teto na lista e no count |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_092__DML_CRIA_PARAMETRO_ULTIMAS_TAREFAS_DIAS.sql` | A | cria parâmetro de dias (90) |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_093__DML_CRIA_PARAMETRO_ULTIMAS_TAREFAS_LIMITE.sql` | A | cria parâmetro de limite (500) |

### `Parametros.java`

```java
public static final String PJE_PAINEL_ULTIMAS_TAREFAS_DIAS = "pje:painel:ultimasTarefas:dias";
public static final String PJE_PAINEL_ULTIMAS_TAREFAS_LIMITE_REGISTROS = "pje:painel:ultimasTarefas:limiteRegistros";
```

### `ParametroUtil.java`

```java
public static int getDiasLimiteUltimasTarefas() {
    return getParametroInteiro(Parametros.PJE_PAINEL_ULTIMAS_TAREFAS_DIAS, 90);
}

public static int getLimiteRegistrosUltimasTarefas() {
    return getParametroInteiro(Parametros.PJE_PAINEL_ULTIMAS_TAREFAS_LIMITE_REGISTROS, 500);
}

private static int getParametroInteiro(String nomeParametro, int valorPadrao) {
    String valor = getParametro(nomeParametro);
    if (valor == null || valor.trim().isEmpty()) {
        return valorPadrao;
    }
    try {
        int convertido = Integer.parseInt(valor.trim());
        return convertido >= 0 ? convertido : valorPadrao;
    } catch (NumberFormatException e) {
        return valorPadrao;
    }
}
```

Semântica: em branco/ausente/não-numérico/negativo → usa o padrão; **valor `0` é respeitado**
(desativa o filtro correspondente).

### `UltimasTarefasUsuarioDAO.java`

- As duas quantidades são lidas em **constantes `static final`** inicializadas a partir do
  `ParametroUtil`:

```java
private static final int PJE_PAINEL_ULTIMAS_TAREFAS_DIAS = ParametroUtil.getDiasLimiteUltimasTarefas();
private static final int PJE_PAINEL_ULTIMAS_TAREFAS_LIMITE_REGISTROS = ParametroUtil.getLimiteRegistrosUltimasTarefas();
```

- `FROM_WHERE` ganhou o filtro de data: `"and ti.end_ >= :dataLimite "`.
- `listar(...)`: calcula `inicio`/`quantidade` respeitando o teto; retorna vazio se
  `inicio >= LIMITE`; limita `quantidade` para não passar do teto.
- `contar(...)`: passou a contar dentro de um subselect com `limit`:

```java
Query query = entityManager.createNativeQuery(
    SELECT_COUNT + "from ( select ti.id_ " + FROM_WHERE + ORDER_BY
    + "limit " + PJE_PAINEL_ULTIMAS_TAREFAS_LIMITE_REGISTROS + " ) sub");
```

- `definirParametros(...)`: seta `dataLimite = calcularDataLimite()`:

```java
private Date calcularDataLimite() {
    Calendar calendar = Calendar.getInstance();
    calendar.add(Calendar.DAY_OF_MONTH, -PJE_PAINEL_ULTIMAS_TAREFAS_DIAS);
    return calendar.getTime();
}
```

### Query resultante (lista)

```sql
select ti.id_, proc.nr_processo,
  (select string_agg(tar.nm_tarefa,', <BR/>') from tb_processo_tarefa tar where tar.id_processo_trf = proc.id_processo),
  ti.name_, ti.create_, ti.end_
from jbpm_taskinstance ti
inner join tb_processo_instance pi on pi.id_proc_inst = ti.procinst_
inner join tb_processo proc on proc.id_processo = pi.id_processo
where ti.end_ is not null
  and ti.end_ >= :dataLimite          -- NOVO (janela de dias)
  and ti.actorid_ = :actorId
  and exists ( select 1 from tb_proc_localizacao_ibpm tl
               where tl.id_task_jbpm = ti.task_
                 and tl.id_localizacao = :idLocalizacaoModelo
                 and tl.id_papel = :idPapel )
order by ti.end_ desc
-- LIMIT/OFFSET da pagina, respeitando o teto
```

### Query resultante (count)

```sql
select count(1)
from ( select ti.id_
       from jbpm_taskinstance ti
       inner join tb_processo_instance pi on pi.id_proc_inst = ti.procinst_
       inner join tb_processo proc on proc.id_processo = pi.id_processo
       where ti.end_ is not null
         and ti.end_ >= :dataLimite
         and ti.actorid_ = :actorId
         and exists ( ... )
       order by ti.end_ desc
       limit 500 ) sub          -- teto configuravel
```

---

## Parâmetros de sistema

| Parâmetro | Padrão | Significado | Valor 0 |
|---|---|---|---|
| `pje:painel:ultimasTarefas:dias` | 90 | Janela de recência (dias) no filtro `ti.end_ >= hoje - N dias` | desativa o filtro de data (traz todo o histórico) |
| `pje:painel:ultimasTarefas:limiteRegistros` | 500 | Teto de tarefas consideradas (contagem e paginação) | desativa o teto (conta/pagina todo o histórico) |

Ambos são criados pelas migrations (ativos por padrão). Para alterar: `Parametro/listView.seam`.

> **Para reproduzir o comportamento legado ("trazer tudo"):** configurar `dias = 0` e
> `limiteRegistros = 0`.

---

## OBSERVAÇÃO IMPORTANTE — leitura do parâmetro no carregamento da classe

No commit `1fb8cde`, as quantidades são atribuídas a **constantes `static final`** no DAO:

```java
private static final int PJE_PAINEL_ULTIMAS_TAREFAS_DIAS = ParametroUtil.getDiasLimiteUltimasTarefas();
private static final int PJE_PAINEL_ULTIMAS_TAREFAS_LIMITE_REGISTROS = ParametroUtil.getLimiteRegistrosUltimasTarefas();
```

Consequência: o valor do banco é lido **uma única vez**, quando a classe é carregada na JVM.
Portanto, **alterar o parâmetro em `Parametro/listView.seam` só passa a valer após reiniciar
a aplicação** (não é dinâmico por requisição). Se for necessário que a alteração tenha efeito
imediato sem restart, os valores devem ser lidos dentro dos métodos (`listar`/`contar`/
`calcularDataLimite`) em variáveis locais, em vez de constantes de classe.

---

## Como diagnosticar / validar no banco

### Confirmar os parâmetros criados

```sql
SELECT nm_variavel, vl_variavel, in_ativo
FROM core.tb_parametro
WHERE nm_variavel IN ('pje:painel:ultimasTarefas:dias', 'pje:painel:ultimasTarefas:limiteRegistros');
```

### Armadilha observada no ambiente de teste

No ambiente de homologação, o parâmetro `pje:painel:ultimasTarefas:dias` já existia com
`vl_variavel = 10`. Como a migration usa `IF NOT EXISTS`, ela **não sobrescreve** o valor
existente. Com 10 dias e tarefas do usuário de ~71 dias atrás, a lista ficava **vazia**. Para
testar com o padrão: `UPDATE core.tb_parametro SET vl_variavel = '90' WHERE nm_variavel =
'pje:painel:ultimasTarefas:dias';` (e reiniciar a aplicação, pela observação acima).

---

## Teste

1. Rebuild do `pje-web` e redeploy no 2G; rodar as migrations 092/093.
2. Garantir `dias = 90` e `limiteRegistros = 500` no banco (ou ajustar conforme o tribunal).
3. Reabrir a aba "Últimas tarefas" com o usuário do chamado.
   - Esperado: abre rápido; rodapé mostra, no máximo, "de 500" (em vez de centenas de milhares).
   - As tarefas recentes (dentro de 90 dias) aparecem normalmente.
4. Regressão / comportamento legado: `dias = 0` e `limiteRegistros = 0` → volta a trazer todo
   o histórico (sem recorte), confirmando que os padrões são apenas configuração.

---

## Arquivos de referência

| Arquivo | Papel |
|---|---|
| `pje-web/.../business/dao/UltimasTarefasUsuarioDAO.java` | Query da lista/count, filtro de data e teto |
| `pje-web/.../nucleo/manager/UltimasTarefasUsuarioManager.java` | Monta o filtro (actorId/localizaçãoModelo/papel), delega list/count |
| `pje-web/.../view/UltimasTarefasUsuarioAction.java` | Paginação manual e rowCount exibido no rodapé |
| `pje-web/.../webapp/Processo/ConsultaProcesso/Detalhe/listTasksUsuario.xhtml` | Tela da aba e texto "N-M de X resultados encontrados" |
| `pje-web/.../nucleo/Parametros.java` | Constantes dos nomes dos parâmetros |
| `pje-web/.../cliente/util/ParametroUtil.java` | Leitura dos parâmetros (int, com padrão) |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_092__...DIAS.sql` | Cria `...:dias` = 90 |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_093__...LIMITE.sql` | Cria `...:limiteRegistros` = 500 |

### Origem da regressão (histórico)

| Commit | Data | Descrição |
|---|---|---|
| `28b87a6b1b6` | 29/10/2026 | [M170340] reescreve a aba por lotação (introduziu o count integral) |
| `1fb8cde466` | 12/11/2026 | [M178272] otimização desta documentação (filtro de dias + teto configuráveis) |
