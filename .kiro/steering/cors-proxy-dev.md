---
inclusion: auto
name: pje2-cors-proxy-dev
description: Proxy ng serve para evitar CORS no pje2-web em desenvolvimento
---
# Solucao CORS para Desenvolvimento Local

## O Problema

Ao rodar o `pje2-web` localmente com `ng serve`, as chamadas REST para o backend PJe legado (porta 8080) falham com:

```json
{
  "status": 0,
  "statusText": "Unknown Error",
  "url": "http://tjpe295846.tjpe.gov.br:8080/pje/seam/resource/rest/pje-legacy/usuario/visibilidade",
  "message": "Http failure response for ...: 0 Unknown Error"
}
```

**Status 0** significa que o navegador bloqueou a resposta antes mesmo de ela chegar ao Angular.

## Causa Raiz

O Angular app roda embutido em um iframe dentro do PJe legado:

```
PJe legado (porta 8080)
  └── iframe → Angular (porta 4200)
        └── HTTP GET → porta 8080  ← cross-origin!
```

Mesmo host (`tjpe295846.tjpe.gov.br`), portas diferentes (4200 vs 8080) = **origens diferentes**.

O interceptor `PjeHttpClientInterceptor` adiciona `withCredentials: true` e headers customizados (`Authorization`, `X-pje-legacy-app`, etc.) em toda requisicao. Isso forca o navegador a enviar um **preflight OPTIONS** antes do GET real.

Como o backend JBoss/Seam nao responde esse preflight com os headers CORS necessarios (`Access-Control-Allow-Origin`, `Access-Control-Allow-Credentials`, etc.), o navegador bloqueia tudo — resultado: status 0.

**Importante:** o endpoint funciona normalmente quando acessado direto no navegador. O problema e exclusivamente CORS no contexto de chamadas via XMLHttpRequest/fetch de outra origin.

## A Solucao: Proxy Reverso do Angular CLI

Em vez de alterar o backend, configuramos o `ng serve` como proxy reverso. O Angular faz chamadas para si mesmo (mesma origin, porta 4200), e o dev-server repassa para a porta 8080 nos bastidores.

```
Browser (porta 4200)
  → GET /pje/seam/resource/rest/...          (mesma origin, sem CORS)
  → ng serve proxy intercepta /pje/*
  → repassa para http://tjpe295846.tjpe.gov.br:8080/pje/...
  → backend responde ao proxy
  → proxy devolve ao browser
```

## Arquivos Alterados

### 1. `proxy.conf.json` (novo, raiz do projeto)

```json
{
  "/pje": {
    "target": "http://tjpe295846.tjpe.gov.br:8080",
    "secure": false,
    "changeOrigin": true,
    "logLevel": "debug"
  }
}
```

Toda requisicao que comeca com `/pje` e redirecionada para o backend na porta 8080.

### 2. `angular.json`

Adicionado `proxyConfig` nas opcoes do `serve`:

```json
"serve": {
  "builder": "@angular-devkit/build-angular:dev-server",
  "options": {
    "browserTarget": "pje:build",
    "proxyConfig": "proxy.conf.json"
  }
}
```

Isso ativa o proxy automaticamente ao rodar `ng serve`, sem precisar de flag extra.

### 3. `src/environments/environment.ts`

Adicionado flag `useProxy: true` (apenas no environment de dev):

```typescript
export const environment = {
  production: false,
  urlGateway: "http://localhost:8180",
  contextPathPjeLegacy: "pje",
  keycloak: keycloakConfig,
  useProxy: true   // <-- novo
};
```

Os environments de producao (`environment.prod.ts`, `environment.prod2g.ts`) **nao** tem essa propriedade, entao o valor sera `undefined` (falsy) em builds de producao.

### 4. `src/app/core/services/generic.service.ts`

O metodo `getLegacyUrl()` foi alterado para gerar URLs relativas quando `useProxy` esta ativo:

```typescript
getLegacyUrl(nomeServico: string): string {
    let url: string = "";

    if (!nomeServico) {
        nomeServico = "";
    } else {
        if (this._config.corsEnabled) {
            if (environment.useProxy) {
                // Em dev com proxy, usa caminho relativo para o ng serve repassar ao backend
                let contextPath = this._config.getContextPathPjeLegacy()
                    || '/' + environment.contextPathPjeLegacy;
                url = contextPath + nomeServico;
            } else {
                url = this._config.getUrlPjelegacy() + nomeServico;
            }
        } else {
            url = this._config.getUrlApiGateway() + "/"
                + this._config.pjeLegacyCloudAppName
                + this._config.getContextPathPjeLegacy() + nomeServico;
        }
    }
    return url;
}
```

**Antes (com CORS):** `http://tjpe295846.tjpe.gov.br:8080/pje/seam/resource/rest/pje-legacy/usuario/visibilidade`
**Depois (com proxy):** `/pje/seam/resource/rest/pje-legacy/usuario/visibilidade`

A URL relativa e enviada para `localhost:4200` (mesma origin), o proxy captura `/pje` e repassa para a porta 8080.

## Como Usar

Iniciar normalmente:

```bash
ng serve --host=0.0.0.0 --disable-host-check
```

No terminal, confirmar que o proxy esta ativo:

```
[HPM] Proxy created: /pje  ->  http://tjpe295846.tjpe.gov.br:8080
```

Durante o uso, as chamadas proxied aparecem como:

```
[HPM] GET /pje/seam/resource/rest/pje-legacy/usuario/visibilidade -> http://tjpe295846.tjpe.gov.br:8080
```

## Para Desativar o Proxy

Se precisar voltar ao comportamento original (ex: testar com CORS habilitado no backend), basta alterar em `environment.ts`:

```typescript
useProxy: false
```

## Impacto em Producao

Nenhum. Os environments de producao nao possuem `useProxy`, entao `environment.useProxy` e `undefined` (falsy) e o codigo segue o fluxo original com URL absoluta.

## Troubleshooting

| Sintoma | Causa provavel | Solucao |
|---------|----------------|---------|
| Ainda aparece status 0 | URL ainda absoluta (cache do build) | Parar `ng serve`, limpar cache, reiniciar |
| `[HPM]` nao aparece no terminal | `proxyConfig` nao esta no `angular.json` | Verificar se a propriedade esta dentro de `serve > options` |
| 504 Gateway Timeout | Backend na porta 8080 esta fora | Verificar se `http://tjpe295846.tjpe.gov.br:8080` esta acessivel |
| 401/403 no proxy | Cookies/credenciais nao estao sendo enviados | Verificar se o interceptor esta adicionando `withCredentials: true` |

## Atualizacao: PJe pede login ao abrir sessao (iframe em outro host)

Cenario: PJe e `ng serve` na mesma maquina (`tjpe295846.tjpe.gov.br`), `ng serve --host=0.0.0.0 --disable-host-check`. Em Painel do usuario > Sessoes, ao selecionar uma sessao aparece "Voce precisa estar logado para realizar esta operacao".

### Causa

| Item | Detalhe |
|------|---------|
| Valor padrao | `pom.xml` define `pje2.cliente.urlCliente=http://localhost:4200` |
| Parametro | `ENV_PJE2_CLIENTE_URL` nao configurado no banco (WARN `ParametroUtil` no log), entao vale o padrao do build |
| Origem | `dev.xhtml` monta o iframe com `#{pjeUtil.pje2UrlCliente}` |
| Cadeia | `tjpe295846...:8081/pje/ng2/dev.seam` > iframe `localhost:4200` > iframe `tjpe295846...:8081/pje/Painel/painel_usuario/sessao.seam` |
| Efeito | `localhost` e `tjpe295846.tjpe.gov.br` sao sites diferentes. O `JSESSIONID` (sem SameSite, tratado como Lax) nao vai no iframe do `sessao.seam`, e o servidor mostra o login |

As chamadas REST funcionam porque o interceptor envia `Authorization`, `X-pje-cookies` e `X-pje-usuario-localizacao` nos headers. O iframe JSF nao tem esse recurso.

Sintoma anterior (REST com `NotLoggedInException` em `currentUser`/`visibilidade`): chamada cross-origin sem cookie. Resolvido pelo proxy acima.

### Ajuste local (nao versionado)

1. `pom.xml` (raiz do `pje`):
   ```xml
   <pje2.cliente.urlCliente>http://tjpe295846.tjpe.gov.br:4200</pje2.cliente.urlCliente>
   ```
2. Ocultar do Git (so na maquina local):
   ```bash
   git update-index --skip-worktree pom.xml
   ```
3. Gerar build e fazer deploy do `pje-web` de novo. O valor entra no `integracao.properties` na compilacao (`target/classes`).
4. Subir `ng serve`, abrir o PJe por `http://tjpe295846.tjpe.gov.br:8081/pje` (nao por `localhost`) e logar por ele.

A regra de "mesmo site" ignora a porta, entao PJe em `:8081` e Angular em `:4200` no mesmo host compartilham o cookie.

Alternativas sem editar o `pom.xml`: `mvn clean install -Dpje2.cliente.urlCliente=http://tjpe295846.tjpe.gov.br:4200`, ou cadastrar `ENV_PJE2_CLIENTE_URL` em `tb_parametro` (afeta o banco usado, evitar em bancos compartilhados).

### Alteracoes no `pje2-web` (`c:\dev\pje2-web`)

| Arquivo | Mudanca |
|---------|---------|
| `proxy.conf.json` (novo) | `/pje` para `http://tjpe295846.tjpe.gov.br:8081` (porta do PJe local) |
| `angular.json` | `proxyConfig` em `serve > options` |
| `src/environments/environment.ts` | `useProxy: true` |
| `src/app/core/services/generic.service.ts` | `getLegacyUrl()` usa caminho relativo quando `useProxy` esta ativo |

Limite: `competencia-classe-assunto.service.ts` tem `getLegacyUrl()` proprio com URL absoluta e nao passa pelo proxy.

### Desfazer

- `git update-index --no-skip-worktree pom.xml` e `git checkout -- pom.xml`, antes de `pull`/`checkout` que altere o `pom.xml`. Se houver conflito, usar `git stash`.
- No `pje2-web`, `useProxy: false` desliga o proxy.

### Troubleshooting adicional

| Sintoma | Causa provavel | Solucao |
|---------|----------------|---------|
| Login volta ao abrir sessao | iframe do Angular ainda em `localhost` | Conferir `target/classes/integracao.properties` e refazer o build/deploy |
| Login volta mesmo com URL certa | PJe aberto por `localhost` ou IP | Acessar pelo host `tjpe295846.tjpe.gov.br` |
| `git pull` falha no `pom.xml` | `skip-worktree` ativo | Ver "Desfazer" |
