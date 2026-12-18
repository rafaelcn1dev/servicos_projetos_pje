---
inclusion: manual
---

# Mantis 0180560 - Remessa 1G -> 2G: "Erro na comunicacao com o servico dos Correios"

## Sintoma

Na tarefa "Remeter para instancia superior" o usuario recebe
`Erro na comunicação com o serviço de consulta ao serviço dos Correios.`
Ocorre so em PROD e nos ambientes isolados. Exemplo: processo
0005345-75.2023.8.17.3110 (Pesqueira).

## Causa

Nao e CEP faltando no cadastro das partes. O erro nasce no **2G** (lado que recebe):

1. `IntercomunicacaoService.carregarParteProcessual` converte as partes do MNI.
2. Para parte cujo CPF **nao existe no 2G**, `PessoaMNIParaPessoaPJEConverter.recuperaPessoa`
   chama `PessoaFisicaService.findByCPF`, que consulta a Receita (proxy CNJ).
3. `carregaDadosReceita` usa o CEP da Receita em `CepService.findByCodigoOrThrow`.
4. CEP fora da `core.tb_cep` -> `buscarCepNosServicos`: primeiro `urlBuscaCepCNJ`
   (`BuscaCepCnjRestClient`), depois o WSDL dos Correios (`ConsultaClienteCorreios`).
5. Pod sem saida para os servicos -> `WebServiceException` -> `PJeBusinessException`
   com a mensagem generica dos Correios, que sobe ate `AbstractIntercomunicacaoHome.enviarProcesso`
   (linha ~176) e aparece na tela do 1G.

Em dev/homologacao a rede libera os servicos, por isso nao reproduz.

## Como diagnosticar

| Passo | Onde |
|---|---|
| Achar o CEP | log do **2G**: `ERROR CepDAO ... Não há o CEP [NNNNN-NNN] cadastrado no banco de dados.` |
| Confirmar | `select * from core.tb_cep where nr_cep = 'NNNNN-NNN'` no 2G e no 1G |
| Ver a origem | log do 2G: `Creating Service {nsProxyRFBCNJ}ConsultarCPF` logo antes do erro (CEP veio da Receita) |
| Parametros ativos | `core.tb_parametro`: `urlWsdlCorreios`, `urlBuscaCepCNJ` |
| Rede do pod | `curl -vI "https://apps.correios.com.br/SigepMasterJPA/AtendeClienteService/AtendeCliente?wsdl"` e `https://buscacep.pdpj.jus.br/api/v1/` de dentro do pod |

Atencao: o log do 1G so mostra a mensagem generica; o CEP so aparece no log do 2G.
O log nao imprime o CPF que disparou a Receita; para achar, comparar os CPFs das partes
do processo no 1G com `tb_pess_doc_identificacao` do 2G (os ausentes sao os candidatos).

## Contorno

Cadastrar o CEP na `core.tb_cep` do 2G (e do 1G, por consistencia) e refazer a remessa.
Colunas: `nr_cep` (formato `00000-000`), `nm_logradouro`, `nm_bairro`, `ds_complemento`,
`in_ativo` (true), `id_municipio` (obrigatorio, buscar em `core.tb_municipio`),
`nr_endereco_cep`. `id_cep` vem de `sq_tb_cep` (default). Validado no caso real: remessa concluiu.

## Correcao no codigo

`PessoaFisicaService.carregaDadosReceita`: ao falhar `cepService.findByCodigoOrThrow`,
lanca `PJeBusinessException` informando o CEP (com mascara) e o CPF e pedindo o cadastro
do CEP. Helper `formatarCepParaMensagem`. A causa original continua so no log do 2G.

Fora do escopo (nao alterado):
- `findByCodigoOrThrow` retornando `null` sem excecao: o endereco e omitido em silencio.
- `CepService.findByCodigo` engole `PJeBusinessException` com `printStackTrace()`.

## Pendencia de infra

Liberar saida 443 dos pods isolados 1G/2G para `apps.correios.com.br` e
`buscacep.pdpj.jus.br`.

## Relacionados

- `mantis-0177170-remessa-cadastro-parte-inconsistente.md` (mensagens da remessa)
- `.kiro/steering/editar-arquivos-iso8859.md` (encoding ao editar o .java)
