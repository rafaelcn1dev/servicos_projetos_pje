---
inclusion: manual
---

# Mantis 0179468 - Restrição de criação de "Ente ou Autoridade" no cadastro de partes

## Mantis

**0179468** - Criar parâmetro de sistema que permita habilitar ou não a possibilidade de
criação de "Ente/Autoridade" no cadastro de partes do processo.

---

## Objetivo

No modal **"Associar parte ao processo"** (tela de cadastro de partes), existe o botão
**"Criar novo Ente ou Autoridade"**, que permite cadastrar um novo ente/autoridade na
hora. A demanda foi criar um controle para **restringir quem pode criar** esse novo
ente/autoridade, valendo **tanto para o polo ativo quanto para o passivo**.

A restrição é feita por um **parâmetro de sistema** (liga/desliga a trava) combinado com
um **papel novo** (quem pode criar quando a trava está ligada).

---

## Regra de Negócio (definida em reunião)

1. **Se o parâmetro estiver ativo (`true`)**, só cria Ente/Autoridade quem tiver o papel
   `pje:papel:criarEnteAutoridade`. Quem não tem o papel **nem vê o botão** "Criar novo
   Ente ou Autoridade".
2. **Se o parâmetro estiver inativo (`false`) ou não existir**, **todos** podem criar
   (comportamento original, sem restrição).
3. O papel vale para os **dois polos** (ativo e passivo) — é um único papel.
4. **Não houve mudança** na tela `PessoaAutoridade/listView` (que já tem restrição
   própria). A alteração é **somente** no fluxo do modal de cadastro de parte.
5. **Não há bypass de administrador.** Mesmo administrador precisa do papel quando a trava
   está ligada. A regra é apenas: `!restrita || hasRole(papel)`.

> **Atenção à semântica do parâmetro (ponto que gera confusão):** o parâmetro **não**
> significa "pode criar?". Ele significa **"a criação está restrita/controlada por
> papel?"**. Por isso o nome interno do método é `isCriacaoEnteAutoridadeRestrita`.
>
> | Valor do parâmetro | Significado | Quem cria |
> |---|---|---|
> | `false` (ou ausente) | restrição **desligada** | **todos** |
> | `true` | restrição **ligada** | **só quem tem o papel** |

---

## Parâmetro e Papel

| Item | Identificador | Nome de exibição |
|---|---|---|
| **Parâmetro** | `pje:parte:criarEnteAutoridade` | (texto descritivo na migration) |
| **Papel** | `pje:papel:criarEnteAutoridade` | "Criar Ente ou Autoridade" |

O parâmetro é criado com valor **`false`** no deploy (migration), para **não mudar o
comportamento atual** automaticamente. O tribunal ativa (`true`) quando quiser passar a
exigir o papel.

---

## Arquivos Alterados

### Código (pje-web)

| Arquivo | Mudança |
|---|---|
| `br/jus/cnj/pje/nucleo/Parametros.java` | Constante `PJE_CRIAR_ENTE_AUTORIDADE = "pje:parte:criarEnteAutoridade"` |
| `br/jus/cnj/pje/nucleo/Papeis.java` | Constante `CRIAR_ENTE_AUTORIDADE = "pje:papel:criarEnteAutoridade"` |
| `br/com/infox/cliente/util/ParametroUtil.java` | Método `isCriacaoEnteAutoridadeRestrita()` → `getParametroBoolean(Parametros.PJE_CRIAR_ENTE_AUTORIDADE, false)` |
| `br/com/infox/ibpm/home/Authenticator.java` | Método `isPermiteCriarEnteAutoridade()` → `!isCriacaoEnteAutoridadeRestrita() \|\| hasRole(Papeis.CRIAR_ENTE_AUTORIDADE)` |
| `br/com/infox/cliente/bean/PreCadastroPessoaBean.java` | Guard em `criarNovoEnteAutoridade()` + getter `isPermiteCriarEnteAutoridade()` (delega ao Authenticator) + guard em `validaExibicaoBotaoCriarAutoridade` |
| `br/com/infox/cliente/home/PessoaAutoridadeHome.java` | Guard no `persist()` (bloqueia criação de novo ente quando restrito e sem papel) |
| `WEB-INF/xhtml/components/preCadastroPessoa.xhtml` | Botão `btnCriarAut` com `rendered="... and bean.permiteCriarEnteAutoridade"` |

### Migrations (pje-comum)

| Arquivo | Conteúdo |
|---|---|
| `migrations/2.11.1.0/PJE_2.11.1.0_092__DML_CRIA_PARAMETRO_CRIAR_ENTE_AUTORIDADE.sql` | INSERT idempotente em `core.tb_parametro` (valor `'false'`) |
| `migrations/2.11.1.0/PJE_2.11.1.0_093__DML_CRIA_PAPEL_CRIAR_ENTE_AUTORIDADE.sql` | INSERT idempotente em `acl.tb_papel` (via `nextval('acl.sq_tb_papel')`) |

> **Importante:** as duas migrations criam o parâmetro e o papel **automaticamente** na
> geração da build. Não é necessário cadastrar nada à mão em cada ambiente.

---

## Como funciona (camadas)

```
preCadastroPessoa.xhtml
   botão "Criar novo Ente ou Autoridade"
      rendered="... and bean.permiteCriarEnteAutoridade"   <- esconde o botão
         │
         ▼
PreCadastroPessoaBean.isPermiteCriarEnteAutoridade()
   └── Authenticator.isPermiteCriarEnteAutoridade()
         return !ParametroUtil.isCriacaoEnteAutoridadeRestrita()
                || Identity.hasRole(Papeis.CRIAR_ENTE_AUTORIDADE)

Guards de segurança (não dependem só da UI):
- PreCadastroPessoaBean.criarNovoEnteAutoridade()  -> bloqueia + mensagem de erro
- PessoaAutoridadeHome.persist()                   -> bloqueia + mensagem de erro
```

A checagem é feita **em três lugares**: esconde o botão (XHTML), bloqueia a ação do botão
(bean) e bloqueia o persist (home). Assim, mesmo que a UI seja contornada, o cadastro não
é concluído.

---

## Como conceder a permissão (após a build)

O parâmetro ativo (`true`) só libera a criação para quem tem o papel
`pje:papel:criarEnteAutoridade`. Há **dois caminhos** para o usuário ter esse papel, com
abrangência diferente:

### Opção A — Para TODOS de um papel (ex.: todos os Magistrados) — via tela

No cadastro do papel que o usuário já usa na lotação (ex.: **Magistrado**), aba
**"Papéis dos quais recebe permissões"**, adicionar o papel **"Criar Ente ou Autoridade"**.

> ⚠️ **Sentido da herança (erro comum):** a herança é **unidirecional**. É preciso editar
> o papel **Magistrado** e nele adicionar o **Criar Ente ou Autoridade** (Magistrado
> **recebe** de criarEnteAutoridade). Fazer o contrário — editar o papel
> **criarEnteAutoridade** e nele adicionar o **Magistrado** — **NÃO funciona**: isso faz o
> criarEnteAutoridade herdar o Magistrado, e quem é Magistrado continua **sem** o novo
> papel.
>
> No banco, o registro correto em `acl.tb_papel_grupo` é:
> `id_papel = <id do Magistrado>`, `membro_do_grupo = <id do criarEnteAutoridade>`.
> (A linha invertida `id_papel = criarEnteAutoridade, membro_do_grupo = magistrado` é o
> erro — deve ser removida.)
>
> **Efeito:** com a Opção A, **todos** os usuários daquele papel passam a poder criar
> Ente/Autoridade.

### Opção B — Para UM usuário específico — concessão direta na lotação

Conceder o papel diretamente na localização do usuário, inserindo uma linha em
`core.tb_usuario_localizacao` (mesma localização física/modelo que o usuário já usa,
trocando apenas o papel). Assim **só aquele usuário** recebe a permissão.

Exemplo (homologação, usuário de teste em uma vara específica):

```sql
INSERT INTO core.tb_usuario_localizacao
    (id_usuario_localizacao, id_usuario, id_papel,
     id_localizacao_fisica, id_localizacao_modelo, in_responsavel_localizacao)
SELECT nextval('core.sq_tb_usuario_localizacao'), :idUsuario, :idPapelCriarEnte,
       :idLocalizacaoFisica, :idLocalizacaoModelo, false
WHERE NOT EXISTS (
    SELECT 1 FROM core.tb_usuario_localizacao
    WHERE id_usuario = :idUsuario AND id_papel = :idPapelCriarEnte
      AND id_localizacao_fisica = :idLocalizacaoFisica
      AND id_localizacao_modelo = :idLocalizacaoModelo
);
```

> O papel `pje:papel:criarEnteAutoridade` **não aparece no combo "Papel"** da tela
> Servidor/Magistrado → Localização, porque esse combo
> (`PapelDAO.recuperaPapeisCadastro()`) só lista papéis que são "grupo" em
> `tb_papel_grupo`. Por isso, a concessão por usuário em homologação costuma ser feita por
> INSERT direto, ou então via Opção A (herança no papel funcional).

### Após conceder (qualquer opção)

O usuário precisa **sair e entrar novamente** no sistema (re-logar) e entrar na
localização correspondente, para a sessão recarregar os papéis. Só então o botão "Criar
novo Ente ou Autoridade" reaparece.

---

## Texto pronto para o Mantis

> Foi criado um parâmetro do sistema para controlar quem pode criar um novo "Ente ou
> Autoridade" no cadastro de partes (tela "Associar parte ao processo"), valendo tanto
> para o polo ativo quanto para o passivo.
>
> Parâmetro: `pje:parte:criarEnteAutoridade`
> - `false` (ou não cadastrado): todos podem criar, como era antes.
> - `true`: a criação fica restrita — só cria quem tiver o papel abaixo; para os demais, o
>   botão nem aparece.
>
> Papel novo: `pje:papel:criarEnteAutoridade` (exibição "Criar Ente ou Autoridade").
>
> O parâmetro e o papel são criados automaticamente nas migrations, junto com a build.
>
> Para liberar a permissão (após a build): adicionar o papel "Criar Ente ou Autoridade" ao
> papel que o usuário já usa. Ex.: se o usuário atua como Magistrado, no cadastro do papel
> **Magistrado**, aba "Papéis dos quais recebe permissões", adicionar o papel **Criar Ente
> ou Autoridade**. Assim o Magistrado passa a ter essa permissão. (Observação: feito assim,
> vale para todos os magistrados. Para liberar só a um usuário, concede-se o papel direto
> na lotação dele.) Depois de ajustar, o usuário deve sair e entrar novamente no sistema.

---

## Observações Técnicas / Armadilhas

- **Cache estático de parâmetro não configurado:** `ParametroUtil` mantém um
  `Set<String> parametrosNaoConfigurados` (blacklist estática na JVM). Se o parâmetro for
  **lido antes de existir** no banco, o nome entra nesse Set e o `getParametro` passa a
  pular a leitura (`if(!isParametroNaoConfigurado(nome))`). Logout/login ou salvar pela
  tela **não** limpam esse cache — só **reiniciar a JVM** (restart do servidor). Em deploy
  normal (migration cria o parâmetro antes do primeiro uso) isso não ocorre; o sintoma
  aparece quando se cria o parâmetro via SQL manual com o servidor já no ar.
- **Encoding ISO-8859-1:** os `.java` e `.xhtml` do PJe são ISO-8859-1 (CRLF). As edições
  foram feitas via programa Java auxiliar com `Charset.forName("ISO-8859-1")`, nunca por
  edição direta (que corromperia os acentos). As mensagens em código usam escapes
  `\uXXXX` para os acentos.
- **Migrations em outros ambientes:** garantir que as migrations 092 e 093 estejam
  presentes no módulo `pje-comum` do ambiente onde a build será gerada; sem elas, o Flyway
  não cria o parâmetro nem o papel.
- **Nenhum commit/push** foi feito automaticamente — as alterações ficam no working tree
  para commit manual pelo desenvolvedor.

---

## Nota sobre a nomenclatura (melhoria opcional, não aplicada)

O nome `pje:parte:criarEnteAutoridade` com valor `true` lido isoladamente sugere "pode
criar", quando na verdade `true` = "criação restrita por papel". Caso se queira um nome
autoexplicativo no futuro, alternativas: `pje:parte:restringirCriacaoEnteAutoridade` ou
`pje:parte:exigirPapelCriarEnteAutoridade` (ambas: `true` = restringe/exige papel). Isso
exigiria renomear a constante, o método, a migration e o nome no banco — é cosmético e
**não** altera a funcionalidade.
