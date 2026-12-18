---
inclusion: manual
---
# Mantis 0169474 - Exibir a Visibilidade (cargo) no Perfil do Painel do Usuário (PJe 1G e 2G)

## Mantis

**0169474** - PJe 1G e PJe 2G - Incluir visibilidade no campo relacionado ao perfil.

---

## Reclamação / Objetivo

No Painel do usuário (canto superior direito: nome do usuário → dropdown de perfis), os
servidores de gabinete com perfil **Assessor** (1G e 2G), **Chefe de Gabinete** e
**Secretário de Gabinete** (2G) não viam o cargo (visibilidade) em que estão atuando. Isso
dificulta saber em qual unidade estão trabalhando, principalmente com processos do 1G.

Pedido: acrescentar, ao texto do perfil, o nome da visibilidade configurada em
**Configuração >> Servidor >> Aba Visibilidade >> Campo Visibilidade**.

### Requisitos confirmados com o usuário (em ligação)

1. **Não remover nada** do texto atual do perfil — apenas **acrescentar** a visibilidade
   ao final.
2. O texto acrescentado é a **descrição do cargo** (`client.tb_orgao_julgador_cargo.ds_cargo`
   → `OrgaoJulgadorCargo.getDescricao()`), a parte após a barra no combo de visibilidade
   (ex.: "Juiz de Direito da Seção A 13ª V Cível da Capital").
3. Quando a visibilidade for **"Todos"** (sem cargo), **não apresentar nada** — o perfil
   permanece igual ao anterior.
4. Ativação/desativação por **parâmetro do sistema**.
5. Vale para **1G e 2G** (mesmo código e mesma migration).

> O perfil **Magistrado** já exibe o cargo no texto (vem do `toString()` de
> `UsuarioLocalizacaoMagistradoServidor`, que usa o `orgaoJulgadorCargo` da própria
> lotação). Essa lógica **não foi alterada**.

---

## Resultado (antes x depois)

| Perfil | Antes | Depois (parâmetro ligado) |
|---|---|---|
| Assessor (2G) | `1ª Câmara Criminal - Recife / 1ª Câmara Criminal - 2º Gabinete / Assessoria Gabinete 2Grau / Assessor` | `... / Assessoria Gabinete 2Grau / Assessor / Des. José Viana Ulisses Filho (1CCRIM) (Processos Vinculados)` |
| Chefe de Gabinete (2G) | `4ª Câmara Criminal - Recife / 4ª Câmara Criminal - 3º Gabinete / Secretaria Gabinete 2Grau / Chefe de Gabinete` | `... / Secretaria Gabinete 2Grau / Chefe de Gabinete / Des. Eduardo Guilliod Maranhão (4CCRIM) (Titular)` |
| Qualquer um com visibilidade "Todos" | (texto original) | (texto original, sem alteração) |
| Magistrado e demais papéis | (texto original) | (texto original, sem alteração) |

Regras de montagem:
- Considera apenas visibilidades **vigentes** (`dt_inicio <= hoje` e `dt_final` nula ou `>= hoje`).
- Visibilidade "Todos" (`id_org_julg_cargo_visibilidade` nulo) é ignorada.
- Mais de um cargo vigente: descrições distintas separadas por `"; "`.
- Formato final: `<texto original do perfil> / <descrição do cargo>`.

Locais onde o texto aparece (todos usam `Authenticator.getTextoPerfilComNomeSocial`):
- `title` do nome no cabeçalho;
- perfil atual no topo do dropdown;
- lista de troca de perfil (e a busca textual da lista, via `compararPerfil`);
- perfil inicial (favorito) e perfil único.

---

## Parâmetro do Sistema

| Aspecto | Detalhe |
|---|---|
| **Nome** | `pje:painelInterno:exibirVisibilidadePerfil` |
| **Constante Java** | `Parametros.PJE_PAINELINTERNO_EXIBIR_VISIBILIDADE_PERFIL` |
| **Leitura** | `ParametroUtil.isExibirVisibilidadePerfilAtivo()` → `getParametroBoolean(..., false)` |
| **Valor criado pela migration** | `true`, situação **Ativa** |
| **Migration** | `pje-comum/src/main/resources/migrations/2.11.1.0/PJE_2.11.1.0_092__DML_PARAMETRO_EXIBIR_VISIBILIDADE_PERFIL.sql` (idempotente, `IF NOT EXISTS`) |
| **Onde alterar** | `Parametro/listView.seam` |

| Situação | Valor | Comportamento |
|---|---|---|
| Ativa | `true` | Exibe a visibilidade |
| Ativa | `false` | Não exibe (texto antigo) |
| Inativa | qualquer | Não exibe — `getParametro` só lê parâmetros com `in_ativo = true` |
| Inexistente | — | Não exibe (padrão `false`) |

> **Importante:** o parâmetro e o texto da visibilidade são calculados **no login**
> (em `setUsuarioLogadoSessao`) e guardados na sessão. Ao ligar/desligar, o efeito vale
> para quem **logar novamente**.

```sql
-- Conferir o parâmetro (1G e 2G)
SELECT nm_variavel, vl_variavel, in_ativo
FROM core.tb_parametro
WHERE nm_variavel = 'pje:painelInterno:exibirVisibilidadePerfil';
```

---

## Implementação

### Papéis abrangidos (identificadores em `acl.tb_papel`)

| Papel | `ds_identificador` | 1G | 2G |
|---|---|---|---|
| Assessor | `Asses` | sim | sim |
| Chefe de Gabinete | `ChGab` | não existe | sim |
| Secretário de Gabinete | `SecGab` | não existe | sim |

Lista fixa em `Authenticator.PAPEIS_EXIBEM_VISIBILIDADE`. Para incluir outros papéis
(ex.: `AssesFam` — "Assessor - Segredo de Justiça" no 1G), basta acrescentar o identificador.

### Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/.../ibpm/home/Authenticator.java` | Constantes `PERFIL_VISIBILIDADE_MAP` e `PAPEIS_EXIBEM_VISIBILIDADE`; imports `HashMap`/`Map`; montagem do mapa no login (`setUsuarioLogadoSessao`); limpeza na sessão (`context.remove`); novos métodos `montarVisibilidadePerfis` e `acrescentarVisibilidade`; `getTextoPerfilComNomeSocial` passa a usar `acrescentarVisibilidade` |
| `pje-web/.../nucleo/Parametros.java` | Constante `PJE_PAINELINTERNO_EXIBIR_VISIBILIDADE_PERFIL` |
| `pje-web/.../cliente/util/ParametroUtil.java` | Método `isExibirVisibilidadePerfilAtivo()` |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_092__DML_PARAMETRO_EXIBIR_VISIBILIDADE_PERFIL.sql` | Cria o parâmetro (ativo, `true`) |

### Fluxo

```
Login -> Authenticator.setUsuarioLogadoSessao(usuario)
   lista de UsuarioLocalizacao ativas (já filtradas por visibilidade vigente)
   -> montarVisibilidadePerfis(lista, dataAtual)
        parâmetro desligado? -> mapa vazio
        para cada perfil com papel Asses/ChGab/SecGab e com UsuarioLocalizacaoMagistradoServidor:
            visibilidades vigentes -> orgaoJulgadorCargo != null -> descricao (distintas, "; ")
            texto não vazio -> mapa[idUsuarioLocalizacao] = texto
   -> sessão: PERFIL_VISIBILIDADE_MAP

Tela (header.xhtml) -> authenticator.getTextoPerfilComNomeSocial(perfil)
   -> acrescentarVisibilidade(perfil, perfil.toString())
        aceita UsuarioLocalizacao ou UsuarioLocalizacaoMagistradoServidor
        mapa tem o id? -> "<texto original> / <visibilidade>" : texto original
   -> substituição por nome social (comportamento anterior preservado)
```

### Decisões técnicas

- **Cálculo no login, com cache na sessão:** a coleção `getUsuarioLocalizacaoVisibilidadeList()`
  e `getOrgaoJulgadorCargo()` são **LAZY**. Calcular na renderização da tela (vários
  `toString` por request, objetos de sessão possivelmente detached) poderia gerar
  `LazyInitializationException` e N consultas por renderização. No login a sessão Hibernate
  está aberta e as visibilidades já são acessadas pelo filtro existente.
- **Não alterar `toString()` das entidades** (`UsuarioLocalizacao` / `UsuarioLocalizacaoMagistradoServidor`):
  são usados em vários outros lugares (logs, combos, relatórios). A mudança fica restrita
  à exibição do painel.
- **Falha isolada por perfil:** exceção ao montar a visibilidade de um perfil gera apenas
  `log.warn` e o perfil mantém o texto original — não bloqueia o login.
- Header (`WEB-INF/xhtml/templates/header.xhtml`) **não foi alterado**.

---

## Usuários para Teste

| Instância | Perfil | CPF (login) | Nome | Localização física | Visibilidade (ds_cargo) |
|---|---|---|---|---|---|
| 1G | Assessor | 00496423088 | Juliane Rios Petrarca | Quarta Vara Cível da Comarca de Paulista | Juiz de Direito 4ª Vara Cível da Comarca de Paulista |
| 2G | Assessor | 00027140431 | Polyana Keila Lima de Sousa | 1ª Câmara de Direito Público 3º Gabinete | Des. José Viana Ulisses Filho (1CDP) (Titular) |
| 2G | Chefe de Gabinete | 00275345700 | Helen Trajano de Moura | 3ª Câmara de Direito Público 1º Gabinete | Des. Eduardo Guilliod Maranhão (3CDP) (Processos Vinculados) |
| 2G | Secretário de Gabinete | 00275345700 | Helen Trajano de Moura | 4ª Câmara Criminal 3º Gabinete | Des. Eduardo Guilliod Maranhão (4CCRIM) (Titular) |
| 2G | Magistrado (referência) | 12407577434 | Carlos Frederico Gonçalves de Moraes | (vários) | — (texto do magistrado não muda) |

### Query para encontrar usuários de teste

```sql
SELECT DISTINCT ON (p.ds_identificador)
       p.ds_identificador AS papel, ul.ds_login, ul.ds_nome,
       lf.ds_localizacao AS localizacao_fisica, lm.ds_localizacao AS localizacao_modelo,
       c.ds_cargo AS visibilidade
FROM core.tb_usuario_localizacao l
JOIN acl.tb_papel p ON p.id_papel = l.id_papel AND p.ds_identificador IN ('Asses','ChGab','SecGab')
JOIN acl.tb_usuario_login ul ON ul.id_usuario = l.id_usuario AND ul.in_ativo = true
JOIN core.tb_localizacao lf ON lf.id_localizacao = l.id_localizacao_fisica
LEFT JOIN core.tb_localizacao lm ON lm.id_localizacao = l.id_localizacao_modelo
JOIN client.tb_usu_local_visibilidade v ON v.id_usu_local_mgstrado_servidor = l.id_usuario_localizacao
     AND v.dt_inicio <= now() AND (v.dt_final IS NULL OR v.dt_final >= now())
JOIN client.tb_orgao_julgador_cargo c ON c.id_orgao_julgador_cargo = v.id_org_julg_cargo_visibilidade
ORDER BY p.ds_identificador, ul.ds_login;
```

---

## Roteiro de Teste

1. Rodar a migration 092 (ou cadastrar o parâmetro manualmente) no 1G e no 2G.
2. Parâmetro **ativo / `true`**: logar com os usuários da tabela acima → o perfil de
   Assessor / Chefe / Secretário de Gabinete mostra `... / <descrição do cargo>` no título,
   no topo do dropdown e na lista de perfis.
3. Perfil com visibilidade **"Todos"** → texto idêntico ao anterior.
4. Perfil **Magistrado** (12407577434) e demais papéis → texto idêntico ao anterior.
5. Buscar pela descrição do cargo no campo de busca da lista de perfis → o perfil é encontrado.
6. Alterar o parâmetro para **`false`** (ou situação **Inativa**), **sair e logar novamente**
   → texto volta ao formato antigo.
7. Trocar de perfil pelo dropdown → o texto acompanha o perfil selecionado.

---

## Observações de Processo

- Arquivos `.java` em **ISO-8859-1** com **CRLF**. As edições foram feitas via programa Java
  auxiliar com `Charset.forName("ISO-8859-1")`, verificando **0** ocorrências de `EF BF BD`.
- Durante o desenvolvimento, o `Authenticator.java` foi salvo em UTF-8 fora do fluxo
  (provavelmente pelo editor), corrompendo os acentos de 149 linhas. Foi restaurado do HEAD
  (após confirmar que as únicas mudanças reais eram as desta demanda) e a alteração foi
  reaplicada em ISO-8859-1. **Não salvar esse arquivo pelo editor em UTF-8.**
- `mvn -o -q -DskipTests compile -pl pje-web -am` concluiu sem erros.
- Nenhum commit/push realizado — alterações no working tree para revisão e commit manual.
- Antes do commit, conferir se não há outra migration `PJE_2.11.1.0_092__*` na branch de destino.
