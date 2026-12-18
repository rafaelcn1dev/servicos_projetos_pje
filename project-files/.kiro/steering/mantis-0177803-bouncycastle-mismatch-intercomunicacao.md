---
inclusion: manual
---
# Mantis 0177803 - NoSuchMethodError (ASN1Integer.hasValue) na Juntada via MNI por Mismatch de BouncyCastle

## Mantis / Versão

- **Mantis 0177803**: "Atualizar .jar da cadeia de certificado hierarquia v12".
- **Versão que introduziu o problema**: 228, entrada em produção em 29/09/2026.

---

## Reclamação

Ao juntar documentos usando o "Moisés" (juntador automatizado via Power Automate, que
usa a intercomunicação MNI por SOAP) em **produção**
(`https://integracao.pje.cloud.tjpe.jus.br/1g/intercomunicacao?wsdl`), a operação falha.

O **mesmo arquivo, do mesmo processo, com o mesmo código do juntador** apontando para o
ambiente de **teste** (`https://teste-pje.app.tjpe.gov.br/t02-1g/intercomunicacao?wsdl`)
funciona normalmente (retorna `<sucesso>true</sucesso>` com protocolo de recebimento).

O erro começou com a entrada da versão 228, que contém o mantis 0177803 (atualização do
jar da cadeia de certificado hierarquia v12).

### Retorno de erro em produção (1G integração)

```xml
<soap:Envelope ...>
  <soap:Body>
    <ns4:entregarManifestacaoProcessualResposta ...>
      <sucesso>false</sucesso>
      <mensagem>org.bouncycastle.asn1.ASN1Integer.hasValue(Ljava/math/BigInteger;)Z</mensagem>
    </ns4:entregarManifestacaoProcessualResposta>
  </soap:Body>
</soap:Envelope>
```

### Retorno de sucesso em teste (t02-1g)

```xml
<sucesso>true</sucesso>
<mensagem>Manifestação processual recebida com sucesso</mensagem>
<protocoloRecebimento>00980177920078170001</protocoloRecebimento>
```

---

## Diagnóstico

### O que a mensagem de erro significa

A mensagem `org.bouncycastle.asn1.ASN1Integer.hasValue(Ljava/math/BigInteger;)Z` **não é
uma mensagem de negócio** — é a assinatura de um método Java no formato interno da JVM:

| Trecho | Significado |
|---|---|
| `org.bouncycastle.asn1.ASN1Integer.hasValue` | classe e método |
| `(Ljava/math/BigInteger;)Z` | recebe um `BigInteger` e retorna `boolean` |

Quando a mensagem é exatamente a assinatura de um método, trata-se de um
**`NoSuchMethodError`**: o código em execução chama `ASN1Integer.hasValue(BigInteger)`,
mas a versão da biblioteca **BouncyCastle** carregada em runtime **não possui esse
método**. A camada de intercomunicação captura o erro e o devolve como `<mensagem>`.

### Causa raiz: mismatch de versão entre `bcprov` e `bcpkix`

O BouncyCastle é composto por dois JARs que **precisam ter a mesma versão**:

| Artefato | Papel |
|---|---|
| `bcprov-jdk15on` | provider — classes de baixo nível (inclui `ASN1Integer`) |
| `bcpkix-jdk15on` | camada de certificado/assinatura — valida a cadeia ICP-Brasil e **chama** métodos do provider |

O método `ASN1Integer.hasValue(BigInteger)` **só existe a partir do `bcprov` 1.63**.

**Evidência material** encontrada no deployment do JBoss (`standalone2`): havia um
`pje.war` com o par **desalinhado**:

| JAR | Versão | Tem `ASN1Integer.hasValue(BigInteger)`? |
|---|---|---|
| `bcpkix-jdk15on` | 1.68 | chama o método |
| `bcprov-jdk15on` | 1.60 | **NÃO tem** o método |

O `bcpkix 1.68` (usado na validação de certificado durante a juntada) chama um método que
o `bcprov 1.60` não possui → `NoSuchMethodError`.

Já o build que funciona (`pje-web/target/pje/WEB-INF/lib`, de 09/09/2026) tinha o par
**casado 1.64 + 1.64**. **Por isso teste passa e produção/228 falha**: a diferença está
em qual par de BouncyCastle ficou no classpath de cada ambiente, não nos dados do
documento/processo.

Confirmação via `javap` (JDK 8):

| Versão `bcprov-jdk15on` | Possui `hasValue(BigInteger)` |
|---|---|
| 1.56 | não (classe `ASN1Integer` nem existe nesse pacote) |
| 1.60 | **não** |
| 1.63 | sim |
| 1.64 | sim |
| 1.68 | sim |
| `bcprov-jdk16` 1.46 | não |
| `bcprov-jdk14` 1.38 | não |

### Por que a versão variava (raiz no POM)

Nenhum dos POMs (`pom.xml` raiz, `pje-comum`, `pje-web`) declarava o BouncyCastle com
versão fixa — havia apenas **exclusões** (em `tika-parsers`, `keycloak`, `itext`). O
`dependencyManagement` do POM raiz **não gerenciava** o BouncyCastle. Resultado: a versão
ficava à mercê da mediação transitiva do Maven, que puxa versões diferentes por caminhos
distintos:

| Caminho (dependência transitiva) | Versão de BC que puxa | Estava excluído? |
|---|---|---|
| `tika-parsers` | 1.60 | sim |
| `keycloak-*` | 1.60 | sim |
| `itext` | antigo (jdk14) | sim |
| `spring-security-crypto` / `spring-security-rsa` | **1.60** | não |
| `jackcess-encrypt` | **1.60** | não |
| `icpbr-util:1.1.0` | 1.64 | não |

As exclusões cobriam **alguns** caminhos (tika, keycloak, itext), mas **não todos** —
springs e jackcess continuavam puxando 1.60 sem exclusão. Dependendo da ordem de
resolução e dos profiles ativos, o Maven ora casava (1.64+1.64), ora misturava
(1.60+1.68). A atualização do jar da cadeia v12 (mantis 0177803, versão 228) empurrou o
`bcpkix` para versão nova, expondo o `bcprov` velho que já estava escondido no classpath.

> Observação: o `icpbr-util:1.1.0.tjpe` (versão usada no projeto, propriedade
> `icpbr-util.version` no POM raiz) tem POM **vazio** — não declara nenhuma dependência
> transitiva, inclusive não arrasta BouncyCastle. Por isso o BC empacotado vinha de
> outras dependências (springs/jackcess/icpbr-util 1.1.0 original etc.).

### Por que o erro ocorre justamente na juntada via MNI

O endpoint MNI, ao receber a manifestação, valida a assinatura/cadeia de certificado dos
PDFs usando o `bcpkix`. Classes como `X509CertificateHolderSelector` e `X509CRLHolder`
(do `bcpkix 1.68`) chamam `ASN1Integer.hasValue(BigInteger)`. Com o `bcprov 1.60` no
classpath, estoura o `NoSuchMethodError`, que a camada de intercomunicação devolve como
mensagem genérica.

---

## Solução

Padronizar o BouncyCastle no par casado **1.64** (a mesma versão já validada no ambiente
de teste e no último build local que funcionava — não é upgrade arriscado, é alinhar tudo
no que já é comprovadamente estável). A correção tem **duas camadas complementares**:

### 1. `pom.xml` (raiz) — `dependencyManagement` (padroniza a versão)

Adicionado dentro do `<dependencyManagement><dependencies>`, após o `commons-io`:

```xml
<!-- Padroniza a versao do BouncyCastle para evitar mismatch entre
     bcprov e bcpkix no classpath. bcpkix chama ASN1Integer.hasValue(BigInteger),
     metodo que so existe em bcprov >= 1.63. Fixar o par casado em 1.64
     evita NoSuchMethodError na validacao de certificado/cadeia ICP-Brasil
     (intercomunicacao MNI / juntada de documentos). -->
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcprov-jdk15on</artifactId>
    <version>1.64</version>
</dependency>
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcpkix-jdk15on</artifactId>
    <version>1.64</version>
</dependency>
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcmail-jdk15on</artifactId>
    <version>1.64</version>
</dependency>
```

Garante que **qualquer caminho** que puxe o BouncyCastle use a versão 1.64 — nunca mais um
`bcprov 1.60` desalinhado com um `bcpkix 1.68`.

### 2. `pje-web/pom.xml` — dependências diretas (garante presença no WAR)

Adicionado logo após a dependência `icpbr-util`, **sem `<version>`** (herda 1.64 do
`dependencyManagement` do POM pai):

```xml
<!-- BouncyCastle declarado explicitamente para garantir o par casado
     (bcprov + bcpkix na mesma versao) no WAR, independente de transitividade.
     A versao (1.64) e herdada do dependencyManagement do POM pai. Isso evita
     o NoSuchMethodError ASN1Integer.hasValue(BigInteger) na validacao de
     certificado/cadeia ICP-Brasil (intercomunicacao MNI / juntada de documentos). -->
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcprov-jdk15on</artifactId>
</dependency>
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcpkix-jdk15on</artifactId>
</dependency>
```

Torna a presença do par casado 1.64+1.64 no `WEB-INF/lib` **explícita e independente de
transitividade**.

### Diferença entre `<exclusion>` e `<dependencyManagement>` (contexto)

As exclusões existentes **não** foram removidas e **não** conflitam com a correção —
fazem coisas opostas e complementares:

| Mecanismo | O que faz |
|---|---|
| `<exclusion>` (local, negativo) | "Não traga o BC por este caminho específico" (tika, keycloak, itext). Não define versão. |
| `<dependencyManagement>` (global, positivo) | "Quando o BC for usado, por qualquer caminho, use a versão 1.64". Não adiciona a dependência sozinho. |

As exclusões cobriam só alguns caminhos; o `dependencyManagement` fecha a lacuna dos
caminhos não excluídos (springs, jackcess) e garante versão única e casada.

---

## Arquivos Modificados

| Arquivo | Mudança |
|---|---|
| `pom.xml` (raiz) | +`dependencyManagement` de `bcprov-jdk15on`, `bcpkix-jdk15on`, `bcmail-jdk15on` em 1.64 (20 linhas) |
| `pje-web/pom.xml` | + dependências diretas de `bcprov-jdk15on` e `bcpkix-jdk15on` (sem versão, herdam do pai) (13 linhas) |

Mudança mínima e aditiva — nenhuma linha removida ou reordenada; exclusões existentes
intactas; encoding ISO-8859-1 preservado (0 corrupção).

---

## Build e Verificação

### Comando de rebuild (online, da raiz do projeto)

```bash
mvn clean package -DskipTests
```

Se o Nexus exigir autenticação ou for necessário o settings do ambiente:

```bash
mvn clean package -DskipTests -s "C:/devTJPE/servicos/maven/settings.xml"
```

Na primeira vez, para baixar o BC 1.64 / plugins novos, forçar atualização:

```bash
mvn clean package -DskipTests -U
```

- **Precisa estar online** (acesso ao Nexus). Build offline não funciona no ambiente de
  desenvolvimento local porque o repositório local está incompleto (faltam plugins como
  `maven-war-plugin`, `maven-antrun-plugin`, `flyway`, `dependency-plugin`).
- Rodar sempre a partir da **raiz** (`pje-web` sozinho não resolve o parent `${revision}`).
- Se o build de produção usa profiles (ex.: `producao`, `CNJ`, `TJPE`), reproduzi-los com
  `-P` (ex.: `-P producao,CNJ`). Confirmar com a equipe o conjunto correto.

### Verificação pós-build

Confirmar que **somente** o par casado 1.64 foi empacotado:

```bash
ls pje-web/target/pje/WEB-INF/lib/ | grep -i "^bc"
```

Esperado:

```
bcpkix-jdk15on-1.64.jar
bcprov-jdk15on-1.64.jar
```

Se aparecer qualquer `bcprov-1.60` ou `bcpkix-1.68`, a correção não pegou e precisa ser
revisada.

### Redeploy

- **Limpar o deployment antigo** no JBoss antes do redeploy: remover o `pje.war`
  explodido e o cache em `standalone*/tmp/vfs` — senão pode sobrar um `bcprov-1.60.jar`
  em cache.
- Após o redeploy, repetir a juntada pelo Moisés em produção. O retorno deve voltar a
  `<sucesso>true</sucesso>`.

---

## O que foi validado neste ambiente

| Verificação | Resultado |
|---|---|
| XML válido / parseável (reactor completo via `mvn validate`) | OK (`BUILD SUCCESS`) |
| Encoding (sem corromper acentos) | OK (0 bytes de corrupção) |
| Sem duplicação (não havia bcprov/bcpkix direto antes) | OK |
| Versão 1.64 possui `ASN1Integer.hasValue(BigInteger)` | OK (confirmado via `javap`) |
| Build/empacotamento completo do WAR | **Não executável no ambiente local** (repo offline incompleto; Nexus inacessível). O empacotamento final deve ser feito na pipeline/máquina com acesso ao Nexus. |

---

## Melhoria Opcional (prevenção de regressão)

Para blindar contra reaparecimento do problema no futuro, pode-se adicionar o
`maven-enforcer-plugin` com a regra `dependencyConvergence`, que faz o build **falhar** se
versões divergentes de BouncyCastle (ou de qualquer dependência) aparecerem no classpath.
Não foi aplicado nesta demanda — fica como sugestão.

---

## Observações de Processo

- Nenhum commit ou push foi realizado — as duas alterações ficam no working tree para
  revisão e commit manual pelo desenvolvedor (conforme regra de processo do projeto).
- Durante a análise, foi identificado (e corrigido pelo próprio desenvolvedor) um
  comentário XML não fechado no profile `TJPE2G` do `pje-web/pom.xml`, que havia quebrado
  o parse do POM — não relacionado ao problema do BouncyCastle.
