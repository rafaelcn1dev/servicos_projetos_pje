---
inclusion: auto
name: pje-modulo-usuarios
description: Usuarios, pessoas, papeis, localizacoes, senha e cadastro no PJe
---
# Módulo de Usuários - PJe (v2.11.1.0)

## Documentação Funcional

### Visão Geral

O módulo de usuários do PJe gerencia o ciclo de vida completo de todos os atores do sistema judicial: magistrados, servidores, advogados, procuradores, peritos, oficiais de justiça, partes (jus postulandi) e pessoas jurídicas. O modelo é baseado em uma hierarquia de herança onde toda pessoa é um usuário, e todo usuário possui localizações (vínculos papel + lotação).

### Tipos de Usuário

| Tipo | Papel | Cadastro | Acesso |
|---|---|---|---|
| **Magistrado** | MAGISTRADO | Administrativo (OJ) | Certificado + Senha |
| **Servidor** | SERVIDOR | Administrativo | Certificado + Senha |
| **Advogado** | ADVOGADO | Auto-cadastro (certificado + OAB) | Certificado + Senha |
| **Procurador** | PROCURADOR | Administrativo | Certificado + Senha |
| **Assistente Advogado** | ASSISTENTE_ADVOGADO | Pelo advogado responsável | Senha |
| **Assistente Procuradoria** | ASSISTENTE_PROCURADORIA | Administrativo | Senha |
| **Perito** | PERITO | Administrativo | Certificado + Senha |
| **Oficial de Justiça** | OFICIAL_JUSTICA | Administrativo | Certificado + Senha |
| **Jus Postulandi** | JUS_POSTULANDI | Auto-cadastro (certificado) | Certificado |
| **Pessoa Jurídica** | SERVIDOR (remessa) | Administrativo | Certificado |

---

## Entidades Principais

### Hierarquia de Herança (JOINED)

```
acl.tb_usuario_login
│   ├── id_usuario (PK, sequence sq_tb_usuario_login)
│   ├── ds_login (unique, CPF/CNPJ)
│   ├── ds_senha (BCrypt hash)
│   ├── ds_nome
│   ├── ds_email
│   ├── in_ativo (Boolean)
│   ├── in_status_senha (A=Ativa, I=Inativa, B=Bloqueada)
│   ├── dt_validade_senha
│   ├── hash_ativacao_senha
│   ├── qtd_falhas_sucessivas
│   ├── ds_cert_chain_usuario (LOB)
│   ├── ds_assinatura_usuario (LOB)
│   ├── in_atualiza_sso
│   ├── in_tem_certificado
│   ├── email_invalido
│   └── id_usuario_localizacao_inicial (FK)
│
└── client.tb_usuario (extends tb_usuario_login)
    │   ├── in_bloqueio
    │   └── in_provisorio
    │
    └── client.tb_pessoa (extends tb_usuario)
        │   ├── id_tipo_pessoa (FK)
        │   ├── in_tipo_pessoa (F=Física, J=Jurídica)
        │   ├── in_unificada
        │   ├── in_atrai_competencia
        │   └── id_orgao_julgador_inclusao (FK)
        │
        ├── client.tb_pessoa_fisica (extends tb_pessoa)
        │   ├── dt_nascimento
        │   ├── in_sexo
        │   ├── nm_mae
        │   ├── nm_pai
        │   ├── id_nacionalidade (FK)
        │   ├── id_naturalidade (FK)
        │   └── nr_especializacoes (bitmask: ADV=1, ASA=2, ASP=4, MAG=8, OFJ=16, PER=32, SER=64, PROC=128)
        │
        └── client.tb_pessoa_juridica (extends tb_pessoa)
            ├── nr_cnpj
            ├── dt_abertura
            └── nm_fantasia
```

### UsuarioLocalizacao (Vínculo Papel + Lotação)

```
core.tb_usuario_localizacao
├── id_usuario_localizacao (PK)
├── id_usuario (FK → tb_usuario) ─── NOT NULL
├── id_papel (FK → tb_papel) ─────── Papel do usuário nesta localização
├── id_localizacao_fisica (FK) ────── Lotação física (Vara, Turma, etc.)
├── id_localizacao_modelo (FK) ────── Template de permissões (opcional)
├── in_responsavel_localizacao ────── Se é o responsável pela localização
└── UNIQUE(id_usuario, id_papel, id_localizacao_fisica, id_localizacao_modelo)
```

### Papel (Role)

```
acl.tb_papel
├── id_papel (PK)
├── ds_nome (display name)
├── ds_identificador (unique, usado em @Restrict)
├── in_condicional
├── ids_papeis_inferiores (denormalizado, para herança)
└── tb_papel_grupo (M:N self-join para herança de papéis)
```

---

## Fluxo Principal

### 1. Auto-Cadastro (Advogado / Jus Postulandi)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [1] Usuário acessa tela de login com certificado digital                 │
│     └── Certificado validado (CA, CRL, validade)                        │
│         └── CPF extraído do certificado                                  │
│                                                                          │
│ [2] Sistema verifica se CPF já existe no banco                           │
│     ├── Se existe e está ativo → Login normal                           │
│     └── Se não existe → Redireciona para cadastro                       │
│                                                                          │
│ [3] CadastroUsuarioAction.init()                                         │
│     ├── Consulta Receita Federal (CPF/CNPJ → dados pessoais)            │
│     ├── Valida data de nascimento (certificado vs Receita)              │
│     ├── Consulta CNA/OAB (verifica se é advogado)                       │
│     │     ├── Inscrição ativa → cadastroAdvogado = true                 │
│     │     └── Sem inscrição → cadastro como Jus Postulandi             │
│     └── Exibe dados para confirmação                                    │
│                                                                          │
│ [4] Usuário confirma dados                                               │
│     └── UsuarioService.preparaTermo() → Gera termo de compromisso      │
│                                                                          │
│ [5] Usuário assina termo digitalmente                                    │
│     └── CadastroUsuarioAction.finalizarCadastro()                       │
│           ├── Verifica assinatura do termo                              │
│           ├── PessoaService.persist(pessoa)                             │
│           ├── Se advogado: especializa como PessoaAdvogado              │
│           │     └── Adiciona inscrições OAB                             │
│           ├── Se jus postulandi: tornaJusPostulandi(pessoa)             │
│           ├── Gera senha aleatória                                      │
│           ├── Cria UsuarioLocalizacao com papel adequado                │
│           └── Redireciona para "Cadastro Concluído"                     │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2. Ativação de Senha

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [1] Usuário solicita nova senha (tela de login)                          │
│     └── UsuarioService.enviarEmailSenha(usuario)                        │
│           ├── Gera hashAtivacaoSenha                                    │
│           ├── Define statusSenha = I (Inativa)                          │
│           └── Envia email com link de ativação                          │
│                                                                          │
│ [2] Usuário clica no link do email                                       │
│     └── /Senha/ativacaoSenha.seam?hashCodigoAtivacao=X&login=Y         │
│                                                                          │
│ [3] Usuário define nova senha                                            │
│     └── UsuarioManager.ativarSenha(login, hash, senha)                  │
│           ├── Valida hash de ativação                                   │
│           ├── Valida regras de senha (8-64 chars, letras + números)     │
│           ├── Hash BCrypt(senha, cost=12)                               │
│           ├── statusSenha = A (Ativa)                                   │
│           ├── dataValidadeSenha = hoje + 180 dias                       │
│           ├── hashAtivacaoSenha = null                                  │
│           ├── falhasSucessivas = 0                                      │
│           └── Ativa conta no Keycloak (se SSO habilitado)               │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3. Login

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [1] Authenticator.login()                                                │
│     ├── Valida campos (CPF 11 dígitos ou CNPJ 14 dígitos)              │
│     ├── ReCaptcha (se configurado)                                      │
│     └── Identity.instance().login()                                     │
│                                                                          │
│ [2] PJeIdentityStore.authenticate(login, password)                       │
│     └── BCrypt.checkpw(password, usuario.getSenha())                    │
│                                                                          │
│ [3] Authenticator.postAuthenticate(login)                                │
│     ├── UsuarioManager.validarCadastroUsuario()                         │
│     │     ├── Verifica se usuário está ativo                            │
│     │     ├── Verifica se tem localização                               │
│     │     └── Verifica status da senha (não bloqueada, não expirada)    │
│     ├── setUsuarioLogadoSessao(usuario)                                 │
│     ├── selecionarLocalizacaoAtual(usuario)                             │
│     │     └── Carrega UsuarioLocalizacao + Papel + Localizações filhas  │
│     ├── Registra log de acesso                                          │
│     └── Define cookies (SSO, StickySession)                             │
│                                                                          │
│ [4] Em caso de falha:                                                    │
│     ├── UsuarioService.registraFalhaLogon(usuario)                      │
│     │     ├── Incrementa falhasSucessivas                               │
│     │     └── Se falhas >= 5 → bloqueia senha (statusSenha = B)        │
│     └── Registra log de tentativa falha                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4. Gestão de Localizações (Admin)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [1] Admin acessa /useradmin/usuarioListView.seam                         │
│     └── Requer: #{security.checkPage()} + #{s:hasPermission('seam.user','update')} │
│                                                                          │
│ [2] Seleciona usuário → aba Formulário                                  │
│                                                                          │
│ [3] UsuarioLocalizacaoHome.persist()                                     │
│     ├── Define: Localização Física + Papel + Localização Modelo         │
│     ├── Valida duplicidade (unique constraint)                          │
│     ├── Persiste UsuarioLocalizacao                                     │
│     └── Limpa caches de árvore (localizacao, papel)                     │
│                                                                          │
│ [4] Troca de localização (pelo próprio usuário)                          │
│     └── Authenticator.setLocalizacaoAtual(UsuarioLocalizacao)           │
│           ├── Remove roles da localização anterior                      │
│           ├── Carrega roles da nova localização (recursivo via herança) │
│           ├── Atualiza localizações filhas na sessão                    │
│           └── Inicializa filtros de consulta por perfil                 │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Regras de Negócio

### Regras de Senha

| Regra | Implementação |
|---|---|
| Tamanho | 8 a 64 caracteres |
| Complexidade | Deve conter letras E números |
| Hash | BCrypt com cost factor 12 |
| Validade | 180 dias |
| Bloqueio | Após 5 falhas consecutivas |
| Status | A (Ativa), I (Inativa/nova), B (Bloqueada) |
| Não repetição | Senha nova ≠ senha anterior |
| Ativação | Via link por email (hash único) |

### Regras de Cadastro

| Regra | Implementação |
|---|---|
| Login único | CPF (11 dígitos) ou CNPJ (14 dígitos), unique constraint |
| Nome obrigatório | Validação no AbstractUsuarioManager.persist() |
| Validação Receita Federal | Data de nascimento do certificado = Receita |
| Consulta OAB | Verifica inscrição ativa no CNA para advogados |
| Termo de compromisso | Obrigatório, assinado digitalmente |
| Localização obrigatória | Usuário sem localização não pode logar |
| Usuário ativo | Flag `in_ativo` deve ser true para login |

### Regras de Localização

| Regra | Implementação |
|---|---|
| Unicidade | UNIQUE(usuario, papel, localizacao_fisica, localizacao_modelo) |
| Responsável | Apenas 1 responsável por localização |
| Herança de papéis | Papel herda permissões dos papéis superiores (tb_papel_grupo) |
| Visibilidade | UsuarioLocalizacaoMagistradoServidor define visibilidade de processos |
| Localização inicial | Definida no primeiro login, pode ser alterada |

---

## Validações

### No Cadastro (AbstractUsuarioManager.persist)

```java
// 1. Login obrigatório
if (entity.getLogin() == null) throw PJeBusinessException;

// 2. Nome obrigatório
if (entity.getNome() == null || entity.getNome().trim().isEmpty()) throw PJeBusinessException;

// 3. Login disponível
Boolean loginDisponivel = checkLogin(entity.getLogin(), entity.getIdUsuario());
if (!loginDisponivel) throw PJeBusinessException("loginExistente");

// 4. Inicialização de senha (novo usuário)
if (entity.getIdUsuario() == null || entity.getSenha() == null) {
    entity.setHashAtivacaoSenha(gerarHashAtivacao());
    entity.setStatusSenha(StatusSenhaEnum.I);
}
```

### No Login (UsuarioManager.validarCadastroUsuario)

```java
// 1. Usuário existe
if (usuario == null) throw StatusUsuarioException;

// 2. Usuário ativo
if (!usuario.getAtivo()) throw StatusUsuarioException;

// 3. Tem localização
if (!temLocalizacao(usuario.getIdUsuario(), true)) throw StatusUsuarioException;

// 4. Status da senha (apenas login por senha, não certificado)
if (statusSenha == StatusSenhaEnum.I) throw StatusSenhaUsuarioExcetion("Senha inativa");
if (statusSenha == StatusSenhaEnum.B) throw StatusSenhaUsuarioExcetion("Senha bloqueada");
if (dataValidadeSenha.before(hoje)) throw StatusSenhaUsuarioExcetion("Senha expirada");
```

### Na Ativação de Senha (UsuarioManager.ativarSenha)

```java
// 1. Hash de ativação válido
if (usuario == null) throw PJeBusinessException("codigo de ativacao nao encontrado");

// 2. Regras de senha
if (!validarSenha(senha)) throw PJeBusinessException("letras e numeros, 8 a 64 caracteres");
```

---

## Permissões

### Telas Administrativas

| Tela | Restrição | Permissão |
|---|---|---|
| `/useradmin/usuarioListView.seam` | `#{security.checkPage()}` | `seam.user:update` |
| `/useradmin/usuarioEdit.seam` | `#{security.checkPage()}` | `seam.user:update` |
| Botão Remover | `#{s:hasPermission('seam.user', 'delete')}` | `seam.user:delete` |
| `/PessoaServidor/*` | `#{security.checkPage()}` | Papel ADMINISTRADOR |
| `/PessoaMagistrado/*` | `#{security.checkPage()}` | Papel ADMINISTRADOR |

### Telas Públicas

| Tela | Acesso |
|---|---|
| `/publico/usuario/cadastro.xhtml` | Público (auto-cadastro) |
| `/Senha/ativacaoSenha.seam` | Público (link por email) |
| `/login.seam` | Público |

---

## Integrações

| Sistema | Classe | Função |
|---|---|---|
| **Receita Federal** | `ConsultaClienteReceitaPF/PJ` | Valida CPF/CNPJ, recupera dados pessoais |
| **CNA/OAB** | `ConsultaClienteOAB` | Verifica inscrição de advogado |
| **Keycloak (SSO)** | `KeycloakServiceClient` | Sincroniza usuários/grupos, ativa contas |
| **Email (SMTP)** | `EmailService` | Envia link de ativação de senha |
| **ICP-Brasil** | `CertificadoICP`, `VerificaCertificado` | Valida certificados digitais |

---

## Telas

| Tela | Caminho | Função |
|---|---|---|
| Login | `/login.seam` | Autenticação (CPF+senha ou certificado) |
| Login Legado | `/loginOld.seam` | Login sem SSO |
| Cadastro Usuário | `/publico/usuario/cadastro.xhtml` | Auto-cadastro com certificado |
| Cadastro Concluído | `/publico/usuario/cadastroConcluido.xhtml` | Confirmação de cadastro |
| Ativação Senha | `/Senha/ativacaoSenha.seam` | Definir nova senha |
| Trocar Senha | `/trocarSenha.seam` | Alterar senha existente |
| Admin Usuários | `/useradmin/usuarioListView.seam` | CRUD de usuários (admin) |
| Editar Usuário | `/useradmin/usuarioEdit.seam` | Formulário de edição |
| Pessoa Servidor | `/PessoaServidor/listView.seam` | Cadastro de servidores |
| Pessoa Magistrado | `/PessoaMagistrado/listView.seam` | Cadastro de magistrados |
| Pessoa Advogado | `/PessoaAdvogado/listView.seam` | Cadastro de advogados |
| Pessoa Procurador | `/PessoaProcurador/listView.seam` | Cadastro de procuradores |

---

## Documentação Técnica

### Services Principais

| Service | Classe | Responsabilidade |
|---|---|---|
| `UsuarioService` | `br.jus.cnj.pje.nucleo.service.UsuarioService` | Orquestração: cadastro, localização, termo, email, login |
| `PessoaService` | `br.jus.cnj.pje.nucleo.service.PessoaService` | CRUD de Pessoa, especialização, consulta Receita |
| `UsuarioManager` | `br.jus.cnj.pje.nucleo.manager.UsuarioManager` | Gerenciamento de Usuario: senha, ativação, validação |
| `UsuarioLocalizacaoManager` | `br.jus.cnj.pje.nucleo.manager.UsuarioLocalizacaoManager` | CRUD de UsuarioLocalizacao, consultas por papel/localização |
| `AbstractUsuarioManager` | `br.jus.cnj.pje.nucleo.manager.AbstractUsuarioManager` | Base: autenticação BCrypt, persist com validações |
| `PapelService` | `br.jus.cnj.pje.nucleo.service.PapelService` | Gerenciamento de papéis |
| `Authenticator` | `br.com.infox.ibpm.home.Authenticator` | Orquestração de login (SSO, certificado, senha) |

### DAOs Envolvidos

| DAO | Classe | Métodos Principais |
|---|---|---|
| `UsuarioDAO` | `br.jus.cnj.pje.business.dao.UsuarioDAO` | findUsuarioHashAtivacao, findUsuarioComLocalizacoes, isUsuarioAtivoPje, marcarFlagAtualizaSSO |
| `UsuarioLoginDAO` | `br.jus.cnj.pje.business.dao.UsuarioLoginDAO` | findByLogin, findByName, findAllSpecializedByName |
| `UsuarioLocalizacaoDAO` | `br.jus.cnj.pje.business.dao.UsuarioLocalizacaoDAO` | getLocalizacoesAtuais, mantemPapel, consultarLocalizacoesDeMagistradoAtuante |
| `AbstractUsuarioDAO` | `br.jus.cnj.pje.business.dao.AbstractUsuarioDAO` | findByLogin, checkLogin, findByNome |

### Homes (Controladores de Tela)

| Home | Classe | Tela |
|---|---|---|
| `UsuarioLocalizacaoHome` | `br.com.infox.ibpm.home.UsuarioLocalizacaoHome` | Gestão de localizações do usuário |
| `UsuarioLoginHome` | (Seam EntityHome) | CRUD admin de usuários |
| `CadastroUsuarioAction` | `br.jus.cnj.pje.view.CadastroUsuarioAction` | Auto-cadastro público |
| `AtivacaoSenhaAction` | (não localizado diretamente) | Ativação de senha |

### Mapa de Classes

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              TELAS (XHTML)                               │
│  login.xhtml │ cadastro.xhtml │ ativacaoSenha.xhtml │ usuarioListView  │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ EL #{...}
┌──────────────────────────────────▼──────────────────────────────────────┐
│                         HOMES / ACTIONS                                   │
│  Authenticator │ CadastroUsuarioAction │ UsuarioLocalizacaoHome          │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ @In
┌──────────────────────────────────▼──────────────────────────────────────┐
│                         SERVICES                                          │
│  UsuarioService │ PessoaService │ EmailService │ KeycloakServiceClient   │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ @In
┌──────────────────────────────────▼──────────────────────────────────────┐
│                         MANAGERS                                          │
│  UsuarioManager │ UsuarioLocalizacaoManager │ PapelManager               │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ @In
┌──────────────────────────────────▼──────────────────────────────────────┐
│                         DAOs                                              │
│  UsuarioDAO │ UsuarioLoginDAO │ UsuarioLocalizacaoDAO                    │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ EntityManager
┌──────────────────────────────────▼──────────────────────────────────────┐
│                         ENTIDADES                                         │
│  UsuarioLogin → Usuario → Pessoa → PessoaFisica/Juridica                │
│  UsuarioLocalizacao │ Papel │ Localizacao                                │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Mapa do Fluxo Completo

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           CICLO DE VIDA DO USUÁRIO                                │
│                                                                                   │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │ CADASTRO │───>│   INATIVO    │───>│    ATIVO     │───>│  BLOQUEADO   │       │
│  │           │    │ (senha I)    │    │ (senha A)    │    │  (senha B)   │       │
│  └──────────┘    └──────────────┘    └──────────────┘    └──────────────┘       │
│       │                 │                    │                    │               │
│       │                 │                    │                    │               │
│       ▼                 ▼                    ▼                    ▼               │
│  Auto-cadastro    Ativação via       Login normal         Solicitar nova         │
│  ou Admin         email (hash)       (CPF+senha ou        senha (email)          │
│                                      certificado)                                 │
│                                           │                                       │
│                                           ▼                                       │
│                                    ┌──────────────┐                              │
│                                    │   EXPIRADO   │                              │
│                                    │ (180 dias)   │                              │
│                                    └──────────────┘                              │
│                                           │                                       │
│                                           ▼                                       │
│                                    Solicitar nova senha                           │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                        FLUXO DE AUTORIZAÇÃO (PÓS-LOGIN)                          │
│                                                                                   │
│  [Login OK] → Carrega UsuarioLocalizacao(s) do usuário                           │
│       │                                                                           │
│       ▼                                                                           │
│  Seleciona localização (automática ou manual)                                    │
│       │                                                                           │
│       ├── Papel = MAGISTRADO → Filtros: cargo, órgão julgador, segredo           │
│       ├── Papel = SERVIDOR → Filtros: localização, colegiado, segredo            │
│       ├── Papel = ADVOGADO → Filtros: processos com vínculo de parte             │
│       ├── Papel = PROCURADOR → Filtros: processos da procuradoria                │
│       └── Papel = PERITO → Filtros: processos com perícia designada              │
│                                                                                   │
│  Resultado: Usuário vê APENAS os processos permitidos pelo seu perfil            │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Restrições e Regras Críticas

### Regras que NÃO podem ser violadas

1. **Login = CPF/CNPJ** — Sempre numérico, 11 ou 14 dígitos, unique no banco
2. **Sem localização = sem acesso** — Usuário sem UsuarioLocalizacao não consegue logar
3. **Senha bloqueada após 5 falhas** — Requer solicitação de nova senha
4. **Certificado digital obrigatório para advogados** — Auto-cadastro exige assinatura
5. **Termo de compromisso obrigatório** — Sem termo assinado, sem acesso ao sistema
6. **Validação com Receita Federal** — Data de nascimento deve coincidir
7. **Herança de papéis é transitiva** — Se Papel A herda de B, e B herda de C, A tem permissões de C
8. **Localização define visibilidade** — Processos visíveis dependem da localização ativa
9. **Unique constraint em UsuarioLocalizacao** — Não pode duplicar (usuario, papel, localização_fisica, localização_modelo)
10. **Sincronização SSO** — Alterações de papel devem ser refletidas no Keycloak (flag `in_atualiza_sso`)

### Especializações de PessoaFisica (Bitmask)

```java
// PessoaFisica.nr_especializacoes (campo inteiro com flags)
ADV = 1;   // Advogado
ASA = 2;   // Assistente de Advogado
ASP = 4;   // Assistente de Procuradoria
MAG = 8;   // Magistrado
OFJ = 16;  // Oficial de Justiça
PER = 32;  // Perito
SER = 64;  // Servidor
PROC = 128; // Procurador
```

Uma pessoa pode ter múltiplas especializações (ex: servidor que também é magistrado).
