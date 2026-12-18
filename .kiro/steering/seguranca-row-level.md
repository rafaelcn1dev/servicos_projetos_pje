---
inclusion: fileMatch
fileMatchPattern: ['**/ControleFiltros*.java', '**/entidades/filters/**', '**/ProcessoTrf.java', '**/ProcessoJudicialManager.java']
---
# Seguranca Row-Level (Controle de Acesso a Dados) - PJe

## Visao Geral

O PJe implementa controle de acesso a dados em nivel de linha (row-level security) usando **Hibernate Filters**. Cada perfil de usuario ativa filtros diferentes que limitam quais processos sao visiveis nas queries. Isso garante que um advogado so veja seus processos, um servidor so veja processos do seu orgao, e processos sigilosos so sejam visiveis para quem tem autorizacao.

---

## Filtros Hibernate em ProcessoTrf

### Filtros Definidos (10 filtros)

| Filtro | Perfil | Funcao |
|---|---|---|
| `advogadoProcessoTrf` | Advogado | Ve processos onde e parte ou representante |
| `jusPostulandiProcessoTrf` | Jus Postulandi | Ve processos onde e parte sem representante |
| `procuradorProcessoTrf` | Procurador | Ve processos da procuradoria |
| `assistenteProcuradoriaProcessoTrf` | Assistente Procuradoria | Ve processos da procuradoria (limitado) |
| `peritoProcessoTrf` | Perito | Ve processos com pericia designada |
| `servidorLocalizacaoProcessoTrf` | Servidor | Ve processos do orgao julgador da lotacao |
| `orgaoColegiadoProcessoTrf` | Servidor Colegiado | Ve processos do colegiado |
| `segredoJusticaProcessoTrf` | Todos | Filtra processos sigilosos |
| `orgaoJulgadorCargoProcessoTrf` | Magistrado | Ve processos do cargo |
| `cargoProcessoTrf` | Magistrado | Ve processos por visibilidade de cargo |

### Parametros dos Filtros

| Parametro | Tipo | Origem |
|---|---|---|
| `idUsuario` | int | Authenticator.getIdUsuarioLogado() |
| `idLocalizacaoFisica` | int | Authenticator.getIdLocalizacaoAtual() |
| `idsLocalizacoesFisicas` | int[] | Authenticator.getIdsLocalizacoesFilhasAtuais() |
| `idOrgaoJulgadorColegiado` | int | Authenticator.getIdOrgaoJulgadorColegiadoAtual() |
| `isServidorExclusivoColegiado` | boolean | Authenticator.isServidorExclusivoColegiado() |
| `nivelSigiloUsuario` | int | Authenticator.recuperarNivelAcessoUsuarioLogado() |
| `idUsuarioLocalizacao` | int | UsuarioLocalizacaoMagistradoServidor.id |
| `dataAtual` | date | new Date() |
| `idTipoProcessoDocumentoExpediente` | int | Parametro do sistema |

---

## Condicoes SQL Detalhadas

### ADVOGADO (CONDITION_ADVOGADO)

```sql
-- Advogado ve processos onde:
-- 1. E parte do processo (tb_processo_parte.id_pessoa = idUsuario)
-- 2. Ou foi cadastrado por ele ou por alguem da mesma localizacao
-- 3. Ou e representante de pessoa juridica vinculada a sua localizacao

(id_processo_trf IN (
    SELECT pp.id_processo FROM tb_processo pp
    INNER JOIN tb_processo_parte pa ON pp.id_processo = pa.id_processo_trf
        AND pa.id_pessoa = :idUsuario AND pa.in_situacao = 'A'
    WHERE pp.id_processo = id_processo_trf
        AND (pp.id_usuario_cadastro_processo = :idUsuario
             OR pp.id_usuario_cadastro_processo IN (
                SELECT ula.id_usuario FROM tb_usuario_localizacao ula
                WHERE ula.id_localizacao_fisica = :idLocalizacaoFisica))
))
OR (EXISTS (
    SELECT 1 FROM tb_processo_parte pp
    WHERE pp.id_processo_trf = id_processo_trf
        AND (pp.id_pessoa = :idUsuario
             OR pp.id_pessoa IN (
                SELECT ula.id_usuario FROM tb_usuario_localizacao ula
                WHERE ula.id_localizacao_fisica = :idLocalizacaoFisica))
        AND pp.in_situacao = 'A'
))
OR (EXISTS (
    SELECT 1 FROM tb_localizacao l
    INNER JOIN tb_pessoa_localizacao pl ON l.id_localizacao = pl.id_localizacao
    INNER JOIN tb_pessoa_juridica pj ON pj.id_pessoa_juridica = pl.id_pessoa
    INNER JOIN tb_usuario_localizacao ul ON ul.id_localizacao_fisica = l.id_localizacao
    INNER JOIN tb_processo_parte pp ON pp.id_pessoa = pj.id_pessoa_juridica
    WHERE ul.id_usuario = :idUsuario
        AND pp.id_processo_trf = id_processo_trf
        AND pp.in_situacao = 'A'
))
```

### SERVIDOR (CONDITION_LOCALIZACOES_SERVIDOR)

```sql
-- Servidor ve processos onde:
-- 1. O orgao julgador esta em uma localizacao igual/inferior a sua
-- 2. OU o processo esta no colegiado do usuario (se exclusivo)
-- 3. OU existe tarefa ativa na localizacao do usuario

(
    -- Processos do orgao julgador na arvore de localizacoes
    (:isServidorExclusivoColegiado = 'true'
     OR id_orgao_julgador IN (
        SELECT oj.id_orgao_julgador FROM tb_orgao_julgador oj
        WHERE oj.id_localizacao IN (:idsLocalizacoesFisicas)
    ))
    AND (:idOrgaoJulgadorColegiado = 0
         OR id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado)
)
OR
(
    -- Processos com tarefa na localizacao do usuario
    id_processo_trf IN (
        SELECT pt.id_processo_trf FROM tb_processo_tarefa pt
        WHERE (:isServidorExclusivoColegiado = 'true'
               OR pt.id_localizacao IN (:idsLocalizacoesFisicas))
            AND (:idOrgaoJulgadorColegiado = 0
                 OR pt.id_orgao_julgador_colegiado = :idOrgaoJulgadorColegiado)
    )
)
```

### SEGREDO DE JUSTICA (CONDITION_SEGREDO_JUSTICA)

```sql
-- Processo visivel se:
-- 1. NAO e sigiloso
-- 2. OU nivel de acesso do usuario >= nivel do processo E esta na localizacao
-- 3. OU usuario tem visibilidade explicita (tb_proc_visibilida_segredo)
-- 4. OU e procurador de entidade que e parte do processo

(in_segredo_justica = 'false' OR in_segredo_justica IS NULL)
OR (
    cd_nivel_acesso <= :nivelSigiloUsuario
    AND (CONDITION_LOCALIZACOES_SERVIDOR)
)
OR id_processo_trf IN (
    -- Visibilidade explicita
    (SELECT pvs.id_processo_trf FROM tb_proc_visibilida_segredo pvs
     WHERE pvs.id_pessoa = :idUsuario)
    UNION
    -- Procurador de entidade que e parte
    (SELECT DISTINCT ppa.id_processo_trf FROM tb_pess_procrdor_prcrdoria ppp
     INNER JOIN tb_pess_prcrdoria_entidade ppe ON ...
     INNER JOIN tb_processo_parte ppa ON ppa.id_pessoa = ppe.id_pessoa
     WHERE ppp.id_pessoa_fisica = :idUsuario AND ppa.in_situacao = 'A')
    UNION
    -- Procurador com expediente em processo sigiloso
    (SELECT DISTINCT ppex.id_processo_trf FROM tb_pess_procrdor_prcrdoria ppp
     INNER JOIN tb_proc_parte_expediente ppex ON ...
     INNER JOIN tb_processo_trf p ON p.in_segredo_justica = 'true'
     WHERE ppp.id_pessoa_fisica = :idUsuario)
)
```

### PROCURADOR (CONDITION_PROCURADOR)

```sql
-- Procurador ve processos onde:
-- 1. Cadastrou o processo
-- 2. OU entidade da procuradoria e parte
-- 3. OU autoridade vinculada a entidade e parte
-- 4. OU cadastrou processo via procuradoria
-- 5. OU e parte diretamente
-- 6. OU tem expediente para entidade da procuradoria

id_processo_trf IN (
    -- Processos cadastrados pelo procurador
    (SELECT pt.id_processo_trf FROM tb_processo_trf pt
     INNER JOIN tb_processo p ON p.id_processo = pt.id_processo_trf
     WHERE p.id_usuario_cadastro_processo = :idUsuario)
    UNION
    -- Processos onde entidade da procuradoria e parte
    (SELECT DISTINCT ppa.id_processo_trf FROM tb_pessoa_procurador pp
     INNER JOIN tb_procuradoria pr ON pp.id_procuradoria = pr.id_procuradoria
     INNER JOIN tb_pess_prcrdoria_entidade ppe ON ppe.id_procuradoria = pr.id_procuradoria
     INNER JOIN tb_processo_parte ppa ON ppa.id_pessoa = ppe.id_pessoa
     WHERE pp.id = :idUsuario AND ppa.in_situacao = 'A'
     -- + verificacao de vinculacao especifica)
    UNION
    -- ... mais 4 UNIONs para outros cenarios
)
```

### MAGISTRADO - VISIBILIDADE POR CARGO (CONDITION_ORGAO_JULGADOR_CARGO)

```sql
-- Magistrado ve processos do seu cargo com visibilidade ativa

EXISTS (
    SELECT 1 FROM tb_usu_local_visibilidade ulv
    WHERE ulv.id_usu_local_mgstrado_servidor = :idUsuarioLocalizacao
        AND ulv.dt_inicio <= :dataAtual
        AND (ulv.dt_final IS NULL OR ulv.dt_final >= :dataAtual)
        AND (ulv.id_org_julg_cargo_visibilidade IS NULL
             OR ulv.id_org_julg_cargo_visibilidade = id_orgao_julgador_cargo)
)
```

---

## Ativacao dos Filtros

### Quem Ativa Qual Filtro

```java
// ControleFiltros.java - ativado apos login

// Advogado
if (isAdvogado) {
    session.enableFilter(FILTER_ADVOGADO)
        .setParameter("idUsuario", idUsuario)
        .setParameter("idLocalizacaoFisica", idLocalizacao);
}

// Servidor
if (isServidor) {
    session.enableFilter(FILTER_LOCALIZACAO_SERVIDOR)
        .setParameter("idsLocalizacoesFisicas", idsLocalizacoes)
        .setParameter("idOrgaoJulgadorColegiado", idColegiado)
        .setParameter("isServidorExclusivoColegiado", exclusivo);
}

// Segredo de Justica (SEMPRE ativo para todos)
session.enableFilter(FILTER_SEGREDO_JUSTICA)
    .setParameter("idUsuario", idUsuario)
    .setParameter("nivelSigiloUsuario", nivel)
    .setParameter("idsLocalizacoesFisicas", idsLocalizacoes)
    .setParameter("idOrgaoJulgadorColegiado", idColegiado)
    .setParameter("isServidorExclusivoColegiado", exclusivo);

// Magistrado
if (isMagistrado) {
    session.enableFilter(FILTER_ORGAO_JULGADOR_CARGO)
        .setParameter("idUsuarioLocalizacao", idUL)
        .setParameter("dataAtual", new Date());
}
```

### Quando Sao Ativados

```
[Login] -> postAuthenticate()
    -> selecionarLocalizacaoAtual()
        -> Events.raiseEvent(INICIALIZAR_FILTROS)
            -> ControleFiltros.inicializarFiltros()
                -> Ativa filtros no EntityManager (Session Hibernate)

[Troca de Localizacao] -> setLocalizacaoAtual()
    -> Events.raiseEvent(INICIALIZAR_FILTROS)
        -> Desativa filtros anteriores
        -> Ativa novos filtros com novos parametros
```

---

## Controle por Orgao e Diretoria

### Hierarquia de Localizacoes

```
Tribunal (Localizacao raiz)
├── 1a Instancia
│   ├── 1a Vara Civel (OrgaoJulgador)
│   │   ├── Gabinete (Localizacao)
│   │   └── Secretaria (Localizacao)
│   ├── 2a Vara Civel
│   └── Vara Criminal
├── 2a Instancia
│   ├── 1a Turma (OrgaoJulgadorColegiado)
│   │   ├── Gabinete Desembargador 1
│   │   └── Secretaria da Turma
│   └── 2a Turma
└── Administracao
    ├── Diretoria X
    └── Diretoria Y
```

### Como Funciona o Controle por Orgao

```
Servidor lotado na "Secretaria da 1a Vara Civel":
1. Sua localizacao fisica = "Secretaria da 1a Vara Civel"
2. Localizacoes filhas = [Secretaria, Gabinete] (arvore descendente)
3. Orgao Julgador = "1a Vara Civel" (vinculado a localizacao)
4. Filtro LOCALIZACAO_SERVIDOR ativado com idsLocalizacoes = [id_secretaria, id_gabinete]
5. Resultado: ve APENAS processos da 1a Vara Civel
```

### Gestao de Diretorias (GestaoDiretoriasServidor)

```java
// Tabela: tjpe_tb_grupo_orgao_julgador_usuario
// Vincula usuario a grupo de orgaos julgadores
// Permite que servidor veja processos de multiplos orgaos

@Entity
@Table(name = "tjpe_tb_grupo_orgao_julgador_usuario")
public class GestaoDiretoriasServidor {
    private UsuarioLogin usuarioLogin;      // Quem
    private GrupoOrgaoJulgador grupoOrgaoJulgador;  // Grupo de OJs
}
```

---

## Niveis de Sigilo

| Nivel | Descricao | Quem Ve |
|---|---|---|
| 0 | Publico | Todos |
| 1 | Segredo de Justica | Partes + Servidor da vara + Magistrado |
| 2 | Sigilo Medio | Magistrado + Servidor autorizado |
| 3 | Sigilo Maximo | Apenas magistrado titular |
| 4 | Ultra-secreto | Apenas com autorizacao explicita |
| 5 | Segredo absoluto | Apenas com visibilidade em tb_proc_visibilida_segredo |

### Tabela de Visibilidade Explicita

```sql
-- Permite acesso individual a processo sigiloso
CREATE TABLE tb_proc_visibilida_segredo (
    id_processo_trf INTEGER,
    id_pessoa INTEGER  -- Pessoa autorizada a ver
);
```

---

## Riscos de Bypass

### 1. Queries Nativas Sem Filtro

```java
// RISCO: createNativeQuery() NAO aplica Hibernate Filters!
Query q = getEntityManager().createNativeQuery("SELECT * FROM tb_processo_trf WHERE ...");
// Resultado: retorna TODOS os processos, ignorando segredo de justica!

// Mitigacao necessaria: adicionar WHERE manualmente
// Muitos DAOs usam native queries sem filtro de seguranca
```

### 2. Filtros Desativados em Contextos Especificos

```java
// Alguns services desativam filtros para operacoes administrativas
// Se esquecido de reativar, proximas queries ficam sem filtro

// Exemplo: ControleFiltros.desabilitarFiltros()
// Usado em: intercomunicacao, jobs, operacoes de sistema
```

### 3. REST APIs sem Filtro de Sessao

```java
// REST endpoints criam novo contexto (sem sessao JSF)
// Filtros dependem de Authenticator.getUsuarioLogado() na sessao
// Se REST nao inicializa filtros corretamente: bypass total
```

### 4. Subqueries Complexas com Performance Ruim

```
O filtro PROCURADOR tem 6 UNIONs com multiplos JOINs.
Em tabelas grandes (milhoes de processos):
- Cada query adiciona 6 subqueries
- Plano de execucao pode ser ruim
- Timeout possivel em listagens

Consequencia: desenvolvedores podem ser tentados a desabilitar filtros
para "resolver" problemas de performance.
```

### 5. Parametro idsLocalizacoesFisicas como Lista

```java
// O parametro idsLocalizacoesFisicas e uma lista de IDs
// Se a lista for muito grande (centenas de localizacoes):
// - Query IN (:lista) pode exceder limite do PostgreSQL
// - Performance degradada

// Mitigacao: usar subquery em vez de IN com lista
```

---

## Resumo de Seguranca por Perfil

| Perfil | Filtros Ativos | O que Ve |
|---|---|---|
| **Advogado** | advogado + segredo | Processos onde e parte/representante |
| **Jus Postulandi** | jusPostulandi + segredo | Processos onde e parte sem advogado |
| **Procurador** | procurador + segredo | Processos da procuradoria |
| **Assistente Proc.** | assistenteProcuradoria + segredo | Processos da procuradoria (limitado) |
| **Perito** | perito + segredo | Processos com pericia designada |
| **Servidor** | localizacao + segredo | Processos do orgao/localizacao |
| **Magistrado** | cargo + segredo | Processos do cargo com visibilidade |
| **Administrador** | segredo (apenas) | Todos os processos nao sigilosos |
