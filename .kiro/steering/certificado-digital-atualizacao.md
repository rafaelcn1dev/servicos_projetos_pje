---
inclusion: auto
name: pje-certificado-chain
description: Quando ds_cert_chain_usuario e atualizado no login com certificado
---
# Atualização da Cadeia de Certificado Digital no Login

## Pergunta Frequente

> Quando o sistema atualiza a informação da cadeia de certificado (`ds_cert_chain_usuario`) na tabela `acl.tb_usuario_login`?

## Resposta

A cadeia de certificado é atualizada **apenas quando o certificado muda**. Se o usuário loga repetidamente com o mesmo certificado, a informação não é regravada.

---

## Comportamento Detalhado

| Cenário | Ação do Sistema |
|---|---|
| Primeiro login com certificado (campo `null` no banco) | **Grava** a cadeia de certificado |
| Logins subsequentes com o mesmo certificado | **Não atualiza** (compara e vê que é igual) |
| Login com certificado novo (ex: emitiu outro) | **Atualiza** a cadeia de certificado |

---

## Código Responsável

### Arquivo: `Authenticator.java` (linha ~2472)

```java
// Compara o certChain recebido com o que está no banco
if (certChain != null && (p.getCertChain() == null || !p.getCertChain().equals(certChain))) {
    Events.instance().raiseAsynchronousEvent(Eventos.EVENTO_USUARIO_DADOS_LOGIN, p.getIdPessoa(), certChain);
}
```

### Observer: `Authenticator.salvarDadosUsuario()` (linha ~2487)

```java
@Observer(Eventos.EVENTO_USUARIO_DADOS_LOGIN)
@Transactional
public void salvarDadosUsuario(Integer idPessoa, String certChain) {
    Pessoa pessoa = PessoaManager.instance().findById(idPessoa);
    pessoa.setCertChain(certChain);
    getPessoaService().persist(pessoa);
    EntityUtil.getEntityManager().flush();
}
```

---

## Fluxo Completo

```
[1] Usuário loga com certificado digital (PJe Office ou tela de login)
     |
[2] Sistema extrai a cadeia de certificado (certChain) do request
     |
[3] Compara com o valor gravado no banco (p.getCertChain())
     |
     ├── certChain == null no request → Não faz nada
     ├── p.getCertChain() == null no banco → GRAVA (primeiro login com cert)
     ├── p.getCertChain().equals(certChain) → Não faz nada (mesmo certificado)
     └── !p.getCertChain().equals(certChain) → ATUALIZA (certificado novo)
```

---

## Campo Auxiliar: `in_tem_certificado`

Além da cadeia de certificado, existe o campo booleano `in_tem_certificado` na tabela `acl.tb_usuario_login`:

- Setado para `true` na **primeira vez** que o usuário loga com certificado
- Gravado via `UsuarioLoginManager.registrarLogOnCertificado(usuario)`
- Condição: `parametroVO.isLogouComCertificado() && !parametroVO.isTemCertificado()`
- Ou seja: só grava se logou com certificado E o campo ainda era `false`

---

## Tabela e Coluna

| Tabela | Coluna | Tipo | Descrição |
|---|---|---|---|
| `acl.tb_usuario_login` | `ds_cert_chain_usuario` | TEXT (LOB) | Cadeia de certificado X.509 (Base64) |
| `acl.tb_usuario_login` | `in_tem_certificado` | BOOLEAN | Flag: já logou com certificado alguma vez |

---

## Resumo para Usuários Finais

- O PJe **não regrava** a cadeia de certificado a cada login — só quando detecta que mudou.
- Se o usuário emitir um certificado novo e logar, o sistema automaticamente atualiza a informação.
- Não é necessária nenhuma ação manual para "atualizar" o certificado no sistema.
