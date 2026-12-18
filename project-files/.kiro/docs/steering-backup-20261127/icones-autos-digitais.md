---
inclusion: manual
---

# Ícones da Barra Superior dos Autos Digitais (PJe)

Documentação de como o PJe decide quais ícones exibir na barra azul do topo da tela
de autos digitais (`Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam`), com foco
nas regras de negócio e nas consultas SQL para reproduzir cada ícone a partir de um
processo.

Exemplo da tela: barra azul com ícones DP (Defensoria), MP (Ministério Público), `$`
(gratuidade), juntada, e "Réu Preso".

---

## Visão Geral: de onde vêm os ícones

A barra é renderizada em `pje-web/src/main/webapp/WEB-INF/xhtml/templates/templateAutosDigitais.xhtml`,
pelo laço:

```xml
<a:repeat value="#{action.icones}" var="iconeProcesso" id="repeatIcones">
    <li>
        <div title="#{iconeProcesso.descricao}" ...>
            <i class="#{iconeProcesso.icone}"></i>
        </div>
    </li>
</a:repeat>
```

> Os fragmentos antigos de DFP/MP/Menor que existiam soltos nesse arquivo estão
> **comentados**. Hoje tudo passa por `#{action.icones}`.

`#{action.icones}` resolve para `IconeProcessoManager.listIcones(ProcessoTrf)`, que
**concatena duas fontes distintas**:

```
IconeProcessoManager.listIcones(processo)
├── [1] MATCHERS  → IconeProcessor.processIconsForProcess(processo)
│        (classes anotadas com @IconeProcessual em
│         br.jus.cnj.pje.servicos.icones.types)
└── [2] PRIORIDADES → ProcessoPrioridadeProcessoManager.listPrioridadesDoProcesso(idProcesso)
         (vínculos em client.tb_proc_prioridde_processo)
```

| Fonte | Como é decidido | Exemplos de ícones |
|---|---|---|
| **Matchers** (`types/Icone*.java`) | Cada matcher implementa `isMatched(ProcessoTrf)`. A maioria consulta o resumo de partes (`ResumoIconeParteProcesso`). | Defensoria, Ministério Público, Gratuidade, Menor, Indígena, Situação de Rua, Alertas, Habilitação pendente, Documentos não lidos, Processos associados |
| **Prioridades** (`tb_prioridade_processo`) | Vínculo do processo com a prioridade em `tb_proc_prioridde_processo`. O ícone exibido vem de colunas da própria prioridade. | **Réu Preso**, Idoso +60/+80, Doença grave, PNE, etc. |

Classe-chave: `br.jus.cnj.pje.servicos.icones.IconeProcessoManager`.

---

## IMPORTANTE: 1º grau x 2º grau

- O `id_processo_trf` da entidade `ProcessoTrf` é **igual** ao `id_processo` de
  `core.tb_processo` (herança JOINED). Por isso as subconsultas podem usar `p.id_processo`.
- Processos de **1º grau** vivem no banco `pje_jud1g_t2`; os de **2º grau** no `pje_jud2g_t2`.
  Rode a consulta no banco do grau correto (a URL do PJe indica: `/1g/` ou `/2g/`).

---

## Ícone "Defensoria Pública presente nos autos" (matcher)

- Matcher: `br.jus.cnj.pje.servicos.icones.types.IconeDefensoria`
- Regra: `obterResumoIcones(processo).existeDefensoria()`
- Origem real da regra: `ProcessoTrfDAO.getResumoIconePartes(...)` (query nativa que
  monta a entidade `ResumoIconeParteProcesso` via `@SqlResultSetMapping "ResumoIconesMapping"`).

**Regra de negócio:** aparece quando existe **ao menos uma parte ativa
(`tb_processo_parte.in_situacao = 'A'`) cuja procuradoria é do tipo Defensoria
(`tb_procuradoria.in_tipo_procuradoria = 'D'`)**.

```sql
SELECT EXISTS (
    SELECT 1
    FROM client.tb_processo_parte pp
    JOIN client.tb_procuradoria proc ON proc.id_procuradoria = pp.id_procuradoria
    WHERE pp.id_processo_trf = :idProcessoTrf
      AND pp.in_situacao = 'A'
      AND proc.in_tipo_procuradoria = 'D'
) AS tem_defensoria;
```

---

## Ícone "Réu Preso" (prioridade)

- **Não é matcher** — vem das prioridades do processo.
- Fluxo: `IconeProcessoManager.carregarPrioridades(...)` →
  `ProcessoPrioridadeProcessoManager.listPrioridadesDoProcesso(idProcesso)` →
  `ProcessoPrioridadeProcessoDAO` (HQL sobre `ProcessoPrioridadeProcesso`).
- No banco (TJPE), "Réu Preso" é a prioridade:

| id_prioridade_processo | ds_prioridade | icone_label | icone_nome_classe_css | in_ativo |
|---|---|---|---|---|
| 9 | Ré(éu) presa(o) | **Réu Preso** | icon-reu-preso | true |

**Regra de negócio:** aparece quando existe vínculo em
`tb_proc_prioridde_processo` apontando para essa prioridade.

```sql
SELECT EXISTS (
    SELECT 1
    FROM client.tb_proc_prioridde_processo ppp
    JOIN client.tb_prioridade_processo pr
      ON pr.id_prioridade_processo = ppp.id_prioridade_processo
    WHERE ppp.id_processo_trf = :idProcessoTrf
      AND pr.icone_label = 'Réu Preso'      -- ou: pr.id_prioridade_processo = 9
) AS tem_reu_preso;
```

> **Atenção ao filtro:** `icone_label` e `id_prioridade_processo` são **dados cadastrados**
> em `tb_prioridade_processo` e podem variar por tribunal/ambiente. Antes de fixar
> `= 9` ou `= 'Réu Preso'`, confira na tabela do ambiente alvo (query na seção
> "Catálogo de prioridades" abaixo).

---

## Consulta combinada (os dois ícones, por NÚMERO do processo)

```sql
SELECT
  p.nr_processo,
  EXISTS (
    SELECT 1
    FROM client.tb_proc_prioridde_processo ppp
    JOIN client.tb_prioridade_processo pr
      ON pr.id_prioridade_processo = ppp.id_prioridade_processo
    WHERE ppp.id_processo_trf = p.id_processo
      AND pr.icone_label = 'Réu Preso'
  ) AS tem_reu_preso,
  EXISTS (
    SELECT 1
    FROM client.tb_processo_parte pp
    JOIN client.tb_procuradoria proc
      ON proc.id_procuradoria = pp.id_procuradoria
    WHERE pp.id_processo_trf = p.id_processo
      AND pp.in_situacao = 'A'
      AND proc.in_tipo_procuradoria = 'D'
  ) AS tem_defensoria
FROM core.tb_processo p
WHERE p.nr_processo = :numeroProcesso;   -- ex.: '0002617-76.2025.8.17.4990'
```

Para consultar por `id_processo_trf` em vez do número, troque o `WHERE` por
`WHERE p.id_processo = :idProcessoTrf` (ou remova o join com `core.tb_processo` e
use `:idProcessoTrf` direto nas subconsultas).

### Validação real (confirmada no banco de 1º grau)

Processo do print `0002617-76.2025.8.17.4990` (`id_processo_trf = 7338248`):

| nr_processo | tem_reu_preso | tem_defensoria |
|---|---|---|
| 0002617-76.2025.8.17.4990 | **true** | **true** |

Confere com os dois ícones exibidos na tela.

---

## Outros ícones da barra (referência dos matchers)

Todos em `pje-web/src/main/java/br/jus/cnj/pje/servicos/icones/types/`. Os que dependem
de partes usam a mesma query `ProcessoTrfDAO.getResumoIconePartes(...)`:

| Matcher | Ícone (CSS) | Regra (resumo) |
|---|---|---|
| `IconeDefensoria` | `icon-defensoria` | Parte ativa com procuradoria `in_tipo_procuradoria = 'D'` |
| `IconeMP` | `icon-ministerio-publico` | Parte ativa com `id_procuradoria = :idMP` (parâmetro `ID_MINISTERIO_PUBLICO`) |
| `IconeGratuidade` | — | `tb_processo_trf.in_justica_gratuita = true` |
| `IconeMenorAutos` | `icon-menor-autos` | Parte ativa pessoa física com idade < 18 (`dt_nascimento`) |
| `IconeIndigena` | — | Parte ativa com `tb_pessoa_fisica.id_etnia = :idIndigena` (parâmetro etnia indígena) |
| `IconeParteSituacaoRua` | — | Parte ativa com `tb_processo_parte.in_morador_rua = true` |
| `IconeAlertasAtivos` | — | Alertas ativos no processo |
| `IconeHabilitacaoPendente` | `icon-habilitacao-autos` | Solicitação de habilitação pendente |
| `IconeDocumentosNaoLidos` / `...JuntadoAosAutos` | `icon-juntada` | Documentos não lidos juntados |
| `IconeProcessosAssociados` | — | Processos associados |

Campos do resumo em `ProcessoTrfDAO.getResumoIconePartes(...)`:
`existe_menor`, `existe_defensoria`, `existe_mp`, `existe_gratuidade`, `existe_indigena`,
`existe_quilombola`, `existe_morador_de_rua` — todos contando apenas partes com
`pp.in_situacao = 'A'`.

---

## Catálogo de prioridades que viram ícone

Uma prioridade só é exibida como ícone quando tem `icone_nome_classe_css` preenchido.
Prioridades com `icone_nome_classe_css = NULL` (ex.: "Alimentos", "Juízo 100% Digital",
"Precatório alimentar") **não** renderizam ícone, mesmo vinculadas ao processo.

Listar as prioridades que geram ícone no ambiente:

```sql
SELECT id_prioridade_processo, ds_prioridade, icone_label, icone_nome_classe_css, in_ativo
FROM client.tb_prioridade_processo
WHERE icone_nome_classe_css IS NOT NULL
ORDER BY id_prioridade_processo;
```

Listar as prioridades efetivamente vinculadas a um processo:

```sql
SELECT pr.id_prioridade_processo, pr.ds_prioridade, pr.icone_label, pr.icone_nome_classe_css
FROM client.tb_proc_prioridde_processo ppp
JOIN client.tb_prioridade_processo pr ON pr.id_prioridade_processo = ppp.id_prioridade_processo
WHERE ppp.id_processo_trf = (
    SELECT id_processo FROM core.tb_processo WHERE nr_processo = :numeroProcesso
);
```

---

## Tabelas e arquivos de referência

| Item | Local |
|---|---|
| Template da barra | `pje-web/.../WEB-INF/xhtml/templates/templateAutosDigitais.xhtml` |
| Orquestrador dos ícones | `pje-web/.../servicos/icones/IconeProcessoManager.java` |
| Matchers de ícone | `pje-web/.../servicos/icones/types/Icone*.java` |
| Matcher Defensoria | `pje-web/.../servicos/icones/types/IconeDefensoria.java` |
| Query do resumo de partes | `pje-web/.../br/com/infox/pje/dao/ProcessoTrfDAO.java` (`getResumoIconePartes`) |
| Entidade do resumo | `pje-comum/.../entidades/ResumoIconeParteProcesso.java` + `@SqlResultSetMapping "ResumoIconesMapping"` em `ProcessoTrf.java` |
| Prioridades do processo (manager/DAO) | `pje-web/.../nucleo/manager/ProcessoPrioridadeProcessoManager.java`, `pje-web/.../business/dao/ProcessoPrioridadeProcessoDAO.java` |
| Entidade vínculo prioridade | `pje-comum/.../entidades/ProcessoPrioridadeProcesso.java` → tabela `client.tb_proc_prioridde_processo` |
| Entidade prioridade | `pje-comum/.../entidades/PrioridadeProcesso.java` → tabela `client.tb_prioridade_processo` |

### Tabelas do banco

| Tabela | Papel |
|---|---|
| `core.tb_processo` | Número do processo (`nr_processo`) e PK compartilhada (`id_processo`) |
| `client.tb_processo_trf` | Dados do processo (`in_justica_gratuita`, etc.); `id_processo_trf = id_processo` |
| `client.tb_processo_parte` | Partes (`in_situacao`, `id_procuradoria`, `in_morador_rua`, `id_pessoa`) |
| `client.tb_procuradoria` | Procuradoria da parte (`in_tipo_procuradoria`: `'D'` = Defensoria) |
| `client.tb_proc_prioridde_processo` | Vínculo processo ↔ prioridade |
| `client.tb_prioridade_processo` | Catálogo de prioridades (`icone_label`, `icone_nome_classe_css`, `in_ativo`) |
