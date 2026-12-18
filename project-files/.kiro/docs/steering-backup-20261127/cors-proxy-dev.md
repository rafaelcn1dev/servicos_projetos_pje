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
