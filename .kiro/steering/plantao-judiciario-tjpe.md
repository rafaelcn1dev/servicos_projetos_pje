---
inclusion: fileMatch
fileMatchPattern: ['**/plantaojudiciario/**', '**/ProcessoTrfHome.java']
---
# Plantão Judiciário TJPE - Filtragem de Jurisdições e Classes Judiciais

## Visão Geral

O TJPE possui um mecanismo **customizado** de filtragem de jurisdições e classes judiciais durante períodos de plantão judiciário. Esse mecanismo é independente do `PlantaoJudicialService` padrão do CSJT e é controlado por dois parâmetros do sistema: `plantaoTJPE` e `classesPlantaoTJPE`.

---

## Componente Responsável

| Aspecto | Detalhe |
|---|---|
| **Classe** | `br.jus.tjpe.pje.plantaojudiciario.PlantaoJudiciarioManager` |
| **Seam Name** | `plantaoJudiciarioManager` |
| **Escopo** | Stateless (sem anotação de escopo, instanciado via ComponentUtil) |
| **Chamado por** | `ProcessoTrfHome.getClasseItens()` (linha ~7911) e `ProcessoTrfHome.getJurisdicaoItens()` |
| **Tela afetada** | `pje/Processo/cadastrar.seam` (combo de Jurisdição e Classe Judicial) |

---

## Parâmetros do Sistema

### 1. `plantaoTJPE`

Define o horário do plantão e quais jurisdições são consideradas "jurisdições de plantão".

**Formato:**
```
horarioInicio;horarioFim;idJurisdicao1,idJurisdicao2,...
```

**Exemplo:**
```
14:00;11:00;101,102,103
```

| Campo | Significado |
|---|---|
| `horarioInicio` | Hora de início do plantão (ex: 14:00 = a partir das 14h da véspera) |
| `horarioFim` | Hora de fim do plantão (ex: 11:00 = até as 11h do dia seguinte) |
| `idJurisdicao1,idJurisdicao2,...` | IDs das jurisdições que são de plantão |

### 2. `classesPlantaoTJPE`

Define quais classes judiciais têm restrição de horário durante o plantão, podendo ter múltiplas tuplas separadas por `;`.

**Formato:**
```
horarioInicio,horarioFim,codClasse1,codClasse2,...;horarioInicio2,horarioFim2,codClasse3,...
```

**Exemplo:**
```
14:00,11:00,280,12121,1268,1464,1461;08:00,23:00,500,501
```

| Campo | Significado |
|---|---|
| `horarioInicio` | Hora de início da janela em que as classes ficam disponíveis |
| `horarioFim` | Hora de fim da janela em que as classes ficam disponíveis |
| `codClasse1,codClasse2,...` | Códigos das classes judiciais (`codClasseJudicial`) afetadas |

**Observação:** Se o horário da classe for mais restritivo que o horário do plantão, prevalece o mais restritivo. Se for mais amplo, prevalece o do plantão (métodos `getHorarioInicioClassesPlantao` e `getHorarioFimClassesPlantao`).

---

## Onde Consultar/Alterar os Parâmetros

Acessar: `http://localhost:8080/pje/Parametro/listView.seam`

Buscar por:
- `plantaoTJPE`
- `classesPlantaoTJPE`

---

## Lógica de Filtragem de Jurisdições (`omitirJurisdicoesPlantaoTJPE`)

Chamado em `ProcessoTrfHome.getJurisdicaoItens()` para filtrar o combo de jurisdições.

### Regras

| Situação | Resultado |
|---|---|
| Plantão geral ativo (fds/feriado nacional/estadual/judiciário) | **Nenhuma** jurisdição de plantão é omitida (todas aparecem) |
| Plantão municipal ativo (feriado municipal) | Apenas jurisdições de plantão **do município do feriado** aparecem; as demais são omitidas |
| Nenhum plantão ativo (dia útil normal) | **Todas** as jurisdições de plantão são omitidas (não aparecem) |

---

## Lógica de Filtragem de Classes (`getCodigosClassesOmitidasPlantaoTJPE`)

Chamado em `ProcessoTrfHome.getClasseItens()` para filtrar o combo de classes judiciais.

### Pré-condição

O método só filtra classes se **ambos** os parâmetros (`plantaoTJPE` e `classesPlantaoTJPE`) estiverem preenchidos e válidos. Caso contrário, retorna lista vazia (nenhuma classe omitida).

### Cenário 1: Plantão GERAL ativo

Ocorre quando: é final de semana, feriado judiciário (`inJudiciario = true`), ou feriado com abrangência Nacional (N), Estadual (E) ou Comarcal (C).

```
Para cada tupla do parâmetro "classesPlantaoTJPE":
    
    Calcula janela de horário efetiva (intersecção com horário do plantão)
    Verifica se a janela está ativa agora (isClassesPlantaoAtivas)
    Verifica se a jurisdição selecionada é de plantão (isJurisdicaoPlantao)
    
    OMITE classes SE:
      - Janela ativa E jurisdição NÃO é de plantão
      - Janela NÃO ativa E jurisdição É de plantão
```

| isClassesPlantaoAtivas | isJurisdicaoPlantao | Resultado |
|---|---|---|
| `true` | `true` | Classes **aparecem** (plantão ativo, jurisdição de plantão, dentro da janela) |
| `true` | `false` | Classes **OMITIDAS** (jurisdição normal não deve ver classes de plantão) |
| `false` | `true` | Classes **OMITIDAS** (jurisdição de plantão, mas fora da janela de horário) |
| `false` | `false` | Classes **aparecem** (jurisdição normal, fora da janela = comportamento normal) |

### Cenário 2: Plantão MUNICIPAL ativo

Ocorre quando: é feriado municipal (abrangência C) no município-sede da jurisdição selecionada.

Mesma lógica do Cenário 1, mas usando `verificarPlantaoMunicipalTJPE` para determinar se a janela está ativa.

| isJurisdicaoPlantao | isClassesPlantaoAtivas | Resultado |
|---|---|---|
| `true` | `true` | Classes **aparecem** |
| `true` | `false` | Classes **OMITIDAS** |
| `false` | `true` | Classes **OMITIDAS** |
| `false` | `false` | Classes **aparecem** |

### Cenário 3: Nenhum plantão ativo

Retorna lista vazia → **nenhuma classe é omitida** (todas aparecem normalmente).

---

## Verificação de Plantão Geral (`verificarPlantaoGeralTJPE`)

Retorna `true` (plantão geral ativo) se:

```
1. É final de semana OU feriado nacional/estadual/judiciário:
   - E horário atual <= horário de fim do plantão
   - OU o dia seguinte também é fds/feriado nacional/estadual/judiciário

2. OU o dia seguinte é fds/feriado nacional/estadual/judiciário:
   - E horário atual >= horário de início do plantão (véspera)
```

### O que conta como "feriado nacional/estadual/judiciário"

Um `CalendarioEvento` que satisfaça:
- `ativo = true`
- `estaNesteEvento(data) = true` (data está dentro do período do evento)
- E uma das condições:
  - `inJudiciario = true` (feriado judiciário — ex: recesso forense)
  - `inFeriado = true` E `inAbrangencia` ∈ {N (Nacional), E (Estadual), C (Comarcal)}

---

## Verificação de Plantão Municipal (`verificarPlantaoMunicipalTJPE`)

Retorna `true` (plantão municipal ativo) se:

```
1. É feriado municipal (abrangência C) no município-sede da jurisdição:
   - E horário atual <= horário de fim do plantão
   - OU o dia seguinte também é feriado municipal no mesmo município

2. OU o dia seguinte é feriado municipal no município-sede da jurisdição:
   - E horário atual >= horário de início do plantão (véspera)
```

### O que conta como "feriado municipal"

Um `CalendarioEvento` que satisfaça:
- `ativo = true`
- `estaNesteEvento(data) = true`
- `inFeriado = true`
- `inAbrangencia = C` (Comarcal/Municipal)
- `estado` = estado da sede da jurisdição
- `municipio` = município-sede da jurisdição

---

## Fluxo Completo (Diagrama)

```
ProcessoTrfHome.getClasseItens(tipoClassesJudiciais)
    │
    ├── getListClasseJudicial() → carrega classes do banco
    │
    └── PlantaoJudiciarioManager.instance().omitirClassesPlantaoTJPE(classes, jurisdicao)
            │
            ├── getParametroPlantaoTJPE() → lê parâmetro "plantaoTJPE"
            ├── getParametroClassesPlantaoTJPE() → lê parâmetro "classesPlantaoTJPE"
            │
            ├── verificarPlantaoGeralTJPE()?
            │   ├── SIM → aplica lógica Cenário 1 (cruza janela de horário × jurisdição)
            │   └── NÃO ↓
            │
            ├── verificarPlantaoMunicipalTJPE()?
            │   ├── SIM → aplica lógica Cenário 2 (cruza janela de horário × jurisdição)
            │   └── NÃO → retorna lista vazia (nenhuma classe omitida)
            │
            └── Remove classes cujo codClasseJudicial está na lista de omitidas
```

---

## Problema Comum: Classes não aparecem durante Feriado Judiciário

### Sintoma

Classes como 280 (Auto de prisão em flagrante), 12121 (Comunicado de mandado de prisão), 1268, 1464, 1461 não aparecem no combo ao cadastrar processo durante feriado judiciário.

### Causa

Durante plantão geral (feriado judiciário), se a jurisdição selecionada **é** uma jurisdição de plantão e o horário atual está **fora** da janela definida no `classesPlantaoTJPE`, as classes são omitidas:

```java
} else if ( !isClassesPlantaoAtivas && isJurisdicaoPlantao ) {
    codigosClassesOmitidas.addAll( codigosClassesPlantao );  // OMITE
}
```

### Diagnóstico

1. Verificar valor do parâmetro `classesPlantaoTJPE` em `Parametro/listView.seam`
2. Identificar a tupla que contém os códigos 280, 12121, etc.
3. Verificar a janela de horário dessa tupla (ex: `14:00,11:00,280,12121,1268,1464,1461`)
4. Comparar com o horário atual e o horário do `plantaoTJPE`

### Soluções Possíveis

| Solução | Como | Impacto |
|---|---|---|
| Ampliar janela de horário das classes | Alterar `classesPlantaoTJPE` para cobrir todo o período do plantão | Classes disponíveis 24h durante plantão |
| Remover classes do parâmetro | Retirar códigos 280, 12121 do `classesPlantaoTJPE` | Classes sempre disponíveis (sem restrição de horário) |
| Ajustar horário de início/fim | Alterar os valores de horário na tupla | Classes disponíveis em janela mais ampla |

---

## Diferença entre Mecanismo TJPE e CSJT

| Aspecto | TJPE (`PlantaoJudiciarioManager`) | CSJT (`PlantaoJudicialService`) |
|---|---|---|
| **Controle** | Parâmetros do sistema (`plantaoTJPE`, `classesPlantaoTJPE`) | Tabela `tb_competencia_cl_atend_plantao` |
| **Granularidade** | Por janela de horário + jurisdição | Por competência |
| **Filtra jurisdições** | Sim | Não |
| **Filtra classes** | Sim (com janela de horário) | Sim (por competência) |
| **Onde atua** | `ProcessoTrfHome.getClasseItens()` e `getJurisdicaoItens()` | `ProcessoTrfHome.getListClasseJudicial()` (via `getClassesJudiciaisAtendimentoPlantao`) |
| **Tela admin** | `Parametro/listView.seam` | `Competencia/listView.seam` (grid `classeJudicialAtendimentoPlantaoGrid`) |

**Importante:** Ambos os mecanismos podem atuar simultaneamente. O filtro TJPE é aplicado **após** o carregamento das classes (que já pode ter sido filtrado pelo mecanismo CSJT).

---

## Arquivos Relacionados

| Arquivo | Função |
|---|---|
| `pje-web/src/main/java/br/jus/tjpe/pje/plantaojudiciario/PlantaoJudiciarioManager.java` | Lógica de filtragem TJPE |
| `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfHome.java` (linha ~7907) | Chama `omitirClassesPlantaoTJPE` e `omitirJurisdicoesPlantaoTJPE` |
| `pje-web/src/main/webapp/WEB-INF/xhtml/components/form/classeJudicialProcesso.xhtml` | Combo de classe judicial |
| `pje-web/src/main/java/br/jus/csjt/pje/business/service/CalendarioEventoService.java` | Fornece lista de feriados |
| `pje-web/src/main/java/br/com/infox/cliente/util/ParametroUtil.java` | Lê parâmetros do sistema |

---

## Tabela de Referência: Classes Conhecidas no Parâmetro

| Código | Classe Judicial | Observação |
|---|---|---|
| 280 | Auto de prisão em flagrante | Criminal - urgência |
| 12121 | Comunicado de mandado de prisão | Criminal - urgência |
| 1268 | (verificar no banco) | — |
| 1464 | (verificar no banco) | — |
| 1461 | (verificar no banco) | — |

Para consultar o nome das classes:
```sql
SELECT cod_classe_judicial, ds_classe_judicial 
FROM client.tb_classe_judicial 
WHERE cod_classe_judicial IN ('280', '12121', '1268', '1464', '1461');
```
