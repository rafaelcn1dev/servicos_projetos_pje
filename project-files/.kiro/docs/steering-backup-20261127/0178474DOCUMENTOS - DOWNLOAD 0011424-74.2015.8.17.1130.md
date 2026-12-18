2026-10-07 10:08:35,615 INFO  [stdout] (default task-32) Hibernate: /* load one-to-many br.jus.pje.nucleo.entidades.ProcessoDocumento.documentosVinculados */ select documentos0_.id_documento_principal as id_docu33_432_1_, documentos0_.id_processo_documento as id_proce1_432_1_, documentos0_.id_processo_documento as id_proce1_432_0_, documentos0_.in_ativo as in_ativo2_432_0_, documentos0_.in_bloquear_visualizacao as in_bloqu3_432_0_, documentos0_.dt_alteracao as dt_alter4_432_0_, documentos0_.dt_exclusao as dt_exclu5_432_0_, documentos0_.dt_inclusao as dt_inclu6_432_0_, documentos0_.dt_juntada as dt_junta7_432_0_, documentos0_.in_destacar_processo as in_desta8_432_0_, documentos0_.id_documento_principal as id_docu33_432_0_, documentos0_.in_documento_sigiloso as in_docum9_432_0_, documentos0_.in_atividade_especifica as in_ativ10_432_0_, documentos0_.id_instancia_origem as id_inst11_432_0_, documentos0_.id_jbpm_process_instance as id_jbpm12_432_0_, documentos0_.id_jbpm_task as id_jbpm13_432_0_, documentos0_.in_tipo_origem_juntada as in_tipo14_432_0_, documentos0_.ds_instancia as ds_inst15_432_0_, documentos0_.in_inteiro_teor as in_inte16_432_0_, documentos0_.ds_json as ds_json17_432_0_, documentos0_.in_lido as in_lido18_432_0_, documentos0_.id_localizacao as id_loca34_432_0_, documentos0_.id_localizacao_bloqueio as id_loca35_432_0_, documentos0_.ds_localizacao_usuario_juntada as ds_loca19_432_0_, documentos0_.id_motivo_isencao as id_moti36_432_0_, documentos0_.ds_nome_localizacao as ds_nome21_432_0_, documentos0_.ds_nome_papel as ds_nome22_432_0_, documentos0_.ds_nome_usuario_alteracao as ds_nome23_432_0_, documentos0_.ds_nome_usuario_exclusao as ds_nome24_432_0_, documentos0_.ds_nome_usuario_inclusao as ds_nome25_432_0_, documentos0_.ds_nome_usuario_juntada as ds_nome26_432_0_, documentos0_.nr_documento as nr_docu27_432_0_, documentos0_.ds_numero_guia as ds_nume28_432_0_, documentos0_.nr_ordem as nr_orde29_432_0_, documentos0_.id_papel as id_pape37_432_0_, documentos0_.id_processo as id_proc38_432_0_, documentos0_.ds_processo_documento as ds_proc31_432_0_, documentos0_.id_processo_documento_bin as id_proc39_432_0_, documentos0_.in_sincroniza_sessao_ms as in_sinc32_432_0_, documentos0_.id_tipo_processo_documento as id_tipo40_432_0_, documentos0_.id_usuario_alteracao as id_usua41_432_0_, documentos0_.id_usuario_exclusao as id_usua42_432_0_, documentos0_.id_usuario_inclusao as id_usua43_432_0_, documentos0_.id_usuario_juntada as id_usua44_432_0_, documentos0_1_.id_voto as id_voto2_150_0_, case when documentos0_1_.id_documento_voto is not null then 1 when documentos0_.id_processo_documento is not null then 0 end as clazz_0_ from tb_processo_documento documentos0_ left outer join tb_documento_voto documentos0_1_ on documentos0_.id_processo_documento=documentos0_1_.id_documento_voto where documentos0_.id_documento_principal=? order by documentos0_.nr_ordem
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) Hibernate: /* dynamic native SQL query */ SELECT 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.id_processo_trf idProcesso, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 titulo.vl_variavel titulo, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 subtitulo.vl_variavel subtitulo,
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.nr_processo numeroProcesso, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.ds_classe_judicial classeJudicial, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.ds_orgao_julgador_colegiado orgaoJulgadorColegiado, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.ds_orgao_julgador orgaoJulgador, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.ds_assunto_principal assuntoPrincipal, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.ds_objeto objeto, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.in_segredo_justica isSegredoJustica, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.in_justica_gratuita isJusticaGratuita, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.in_tutela_liminar isTutelaLiminar, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.in_prioridade isPrioridade, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.dt_distribuicao dataDistribuicao, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.dt_autuacao dataAutuacao, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pr.vl_causa valorCausa, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parte.id_processo_parte processoParteId, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parte.in_participacao processoParteInParticipacao, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parte.in_situacao processoParteSituacaoParte, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parte.in_parte_principal processoParteInPartePrincipal, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 tipoParte.ds_tipo_parte processoParteTipoParte, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 usuario.ds_nome processoParteNomeParte, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pdiParte.nr_documento_identificacao processoParteDocumentoIdentificacao, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pdiParte.cd_tp_documento_identificacao processoParteCodigoTipoDocumentoIdentificacao, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parte_pf.dt_nascimento, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parteRepresentante.id_proc_parte_representante representanteId, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 representante.id_processo_parte representanteProcessoParteId, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 parteRepresentante.in_situacao representanteInSituacaoRepresentante, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 tipoRepresentante.ds_tipo_parte representanteTipoParte, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pdiRepresentanteCPF.ds_nome_pessoa representanteNome, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pdiRepresentanteCPF.nr_documento_identificacao representanteDocumentoIdentificacaoCPF, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 pdiRepresentanteOAB.nr_documento_identificacao representanteDocumentoIdentificacaoOAB,
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 assunto.id_assunto_trf assuntoId, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 assunto.ds_assunto_trf assuntoTrf, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 assunto.ds_assunto_completo assuntoCompleto, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32) 	 prtrf.ds_proc_referencia desProcReferencia, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    parte.in_segredo processoParteSegredo, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    prtrf.cd_nivel_acesso nivelAcesso, 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    CASE COALESCE(eoj.nm_logradouro, '') WHEN '' THEN '' ELSE eoj.nm_logradouro || ', ' END || 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    CASE COALESCE(eoj.nr_endereco, '') WHEN '' THEN '' ELSE eoj.nr_endereco || ', ' END || 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    CASE COALESCE(eoj.ds_complemento, '') WHEN '' THEN '' ELSE eoj.ds_complemento || ', ' END || 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    CASE COALESCE(eoj.nm_bairro, '') WHEN '' THEN '' ELSE eoj.nm_bairro || ', ' END || 
2026-10-07 10:08:35,628 INFO  [stdout] (default task-32)    CASE COALESCE(moj.ds_municipio, '') WHEN '' THEN '' ELSE moj.ds_municipio || ' - ' || esoj.cd_estado || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(coj.nr_cep, '') WHEN '' THEN '' ELSE 'CEP: ' || coj.nr_cep END AS enderecoOrgaoJulgador, 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE WHEN prtrf.id_orgao_julgador_colegiado IS NULL THEN '' 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    ELSE 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(eojc.nm_logradouro, '') WHEN '' THEN '' ELSE eojc.nm_logradouro || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(eojc.nr_endereco, '') WHEN '' THEN '' ELSE eojc.nr_endereco || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(eojc.ds_complemento, '') WHEN '' THEN '' ELSE eojc.ds_complemento || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(eojc.nm_bairro, '') WHEN '' THEN '' ELSE eojc.nm_bairro || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(mojc.ds_municipio, '') WHEN '' THEN '' ELSE mojc.ds_municipio || ' - ' || esojc.cd_estado || ', ' END || 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32)    CASE COALESCE(cojc.nr_cep, '') WHEN '' THEN '' ELSE 'CEP: ' || cojc.nr_cep END END AS enderecoOrgaoJulgadorColegiado, 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 parte_pf.ds_nome_social processoParteNomeSocial, 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 representante_pf.ds_nome_social representanteNomeSocial 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 FROM 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 -- cabecalho documento PDF
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 core.tb_parametro titulo, 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 core.tb_parametro subTitulo, 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 -- dados gerais do processo
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 client.tb_cabecalho_processo pr
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 -- partes do processo
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_processo_parte parte ON (parte.id_processo_trf = pr.id_processo_trf AND parte.in_situacao IN ('A', 'B') ) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_tipo_parte tipoParte ON (tipoParte.id_tipo_parte = parte.id_tipo_parte) 	
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pess_doc_identificacao pdiParte ON (pdiParte.id_pessoa = parte.id_pessoa AND pdiParte.cd_tp_documento_identificacao in ('CPF', 'CPJ') ) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN tb_usuario_login usuario on usuario.id_usuario = parte.id_pessoa 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pessoa_fisica parte_pf on parte_pf.id_pessoa_fisica = parte.id_pessoa 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 -- representantes das partes
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_proc_parte_represntante parteRepresentante ON (parteRepresentante.id_processo_parte = parte.id_processo_parte) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_processo_parte representante ON (
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 			 representante.id_processo_trf = pr.id_processo_trf 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 			 AND parteRepresentante.id_parte_representante = representante.id_processo_parte
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 			 AND representante.in_parte_principal = false)
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_tipo_parte tipoRepresentante ON (tipoRepresentante.id_tipo_parte = representante.id_tipo_parte)
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pess_doc_identificacao pdiRepresentanteCPF ON (pdiRepresentanteCPF.id_pessoa = representante.id_pessoa AND pdiRepresentanteCPF.cd_tp_documento_identificacao in ('CPF'))
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pess_doc_identificacao pdiRepresentanteOAB ON (pdiRepresentanteOAB.id_pessoa = representante.id_pessoa AND pdiRepresentanteOAB.cd_tp_documento_identificacao in ('OAB'))
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pessoa_fisica representante_pf ON (representante_pf.id_pessoa_fisica = representante.id_pessoa) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_processo_assunto pass ON (pass.id_processo_trf = pr.id_processo_trf) 	
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_assunto_trf assunto ON (assunto.id_assunto_trf = pass.id_assunto_trf) 	
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 INNER JOIN client.tb_processo_trf prtrf ON (prtrf.id_processo_trf = pr.id_processo_trf) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 INNER JOIN client.tb_orgao_julgador oj ON (oj.id_orgao_julgador = prtrf.id_orgao_julgador) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 INNER JOIN core.tb_localizacao loj ON (loj.id_localizacao = oj.id_localizacao) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_endereco eoj ON (eoj.id_endereco = loj.id_endereco) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_cep coj ON (coj.id_cep = eoj.id_cep) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_municipio moj ON (moj.id_municipio = coj.id_municipio) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_estado esoj ON (esoj.id_estado = moj.id_estado) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_orgao_julgador_colgiado ojc ON (ojc.id_orgao_julgador_colegiado = prtrf.id_orgao_julgador_colegiado) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_localizacao lojc ON (lojc.id_localizacao = ojc.id_localizacao) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_endereco eojc ON (eojc.id_endereco = lojc.id_endereco) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_cep cojc ON (cojc.id_cep = eojc.id_cep) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_municipio mojc ON (mojc.id_municipio = cojc.id_municipio) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_estado esojc ON (esojc.id_estado = mojc.id_estado) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 WHERE 	
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 		 1=1
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 		 AND titulo.nm_variavel = 'nomeSistema'
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 AND subTitulo.nm_variavel = 'subNomeSistema'
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 	 AND pr.id_processo_trf IN (?) 
2026-10-07 10:08:35,629 INFO  [stdout] (default task-32) 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) Hibernate: /* dynamic native SQL query */ SELECT 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.id_processo idProcesso, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.id_processo_documento processoDocumentoId, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.dt_inclusao processoDocumentoDataInclusao, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.ds_nome_usuario_juntada processoDocumentoNomeUsuarioJuntada, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.ds_localizacao_usuario_juntada processoDocumentoLocalizacaoUsuarioJuntada, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.dt_juntada processoDocumentoDataJuntada, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.ds_processo_documento processoDocumentoDescricao, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdtipo.ds_tipo_processo_documento processoDocumentoTipo, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.in_binario processoDocumentoBinInBinario, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.nr_documento_storage processoDocumentoBinNumeroDocumentoStorage, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.ds_extensao processoDocumentoBinExtensaoDocumento, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.nr_tamanho processoDocumentoBinTamanhoDocumento, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.dt_inclusao processoDocumentoBinDataInclusao, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.id_processo_documento_bin processoDocumentoBinId, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbin.ds_modelo_documento processoDocumentoBinModeloDocumento, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbinassin.id_processo_doc_bin_pessoa processoDocumentoBinAssinaturaId, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbinassin.dt_assinatura processoDocumentoBinAssinaturaData, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pdbinassin.ds_nome_pessoa processoDocumentoBinAssinaturaNome, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.in_documento_sigiloso processoDocumentoSigiloso, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pd.id_documento_principal processoDocumentoPrincipalId, 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 pf_juntada.ds_nome_social processoDocumentoNomeSocialUsuarioJuntada 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 FROM core.tb_processo_documento pd 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 LEFT JOIN core.tb_processo_documento pdprinc ON (pdprinc.id_processo_documento = pd.id_documento_principal) 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 JOIN core.tb_tipo_processo_documento pdtipo ON (pdtipo.id_tipo_processo_documento = pd.id_tipo_processo_documento) 
2026-10-07 10:08:35,744 INFO  [stdout] (default task-32) 	 JOIN core.tb_processo_documento_bin pdbin ON (pdbin.id_processo_documento_bin = pd.id_processo_documento_bin) 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_proc_doc_bin_pess_assin pdbinassin ON (pdbinassin.id_processo_documento_bin=pdbin.id_processo_documento_bin) 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 LEFT JOIN client.tb_pessoa_fisica pf_juntada ON (pf_juntada.id_pessoa_fisica = pd.id_usuario_juntada) 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 WHERE 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 1=1 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 AND pd.id_processo IN (?) 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 AND pd.id_processo_documento IN (?) 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 AND pd.dt_juntada IS NOT NULL 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 ORDER BY (CASE WHEN pd.id_documento_principal IS NULL THEN pd.dt_juntada ELSE pdprinc.dt_juntada END) DESC,
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 (CASE WHEN pd.id_documento_principal IS NULL THEN pd.dt_inclusao ELSE pdprinc.dt_inclusao END), 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 (CASE WHEN pd.id_documento_principal IS NULL THEN pd.id_processo_documento ELSE pd.id_documento_principal END), 
2026-10-07 10:08:35,745 INFO  [stdout] (default task-32) 	 pd.id_documento_principal DESC, pd.nr_ordem ASC
2026-10-07 10:08:35,752 INFO  [stdout] (default task-32) Hibernate: /* SELECT pessoa.idPessoa FROM ProcessoDocumentoBinPessoaAssinatura o LEFT OUTER JOIN o.pessoa pessoa WHERE o.idProcessoDocumentoBinPessoaAssinatura = :idProcessoDocumentoBinPessoaAssinatura */ select pessoa1_.id_pessoa as col_0_0_ from tb_proc_doc_bin_pess_assin processodo0_ left outer join tb_pessoa pessoa1_ on processodo0_.id_pessoa=pessoa1_.id_pessoa left outer join tb_usuario pessoa1_1_ on pessoa1_.id_pessoa=pessoa1_1_.id_usuario left outer join tb_usuario_login pessoa1_2_ on pessoa1_.id_pessoa=pessoa1_2_.id_usuario where processodo0_.id_processo_doc_bin_pessoa=? limit ?
2026-10-07 10:08:35,757 INFO  [stdout] (default task-32) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:08:37,739 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:08:47,745 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:08:57,750 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:05,846 ERROR [br.jus.cnj.pje.view.ListProcessoCompletoBetaAction] (default task-32) RESTEASY003145: Unable to find a MessageBodyReader of content-type text/html and type class br.jus.cnj.pje.pjedocs.dto.GeracaoArquivoDTO: javax.ws.rs.ProcessingException: RESTEASY003145: Unable to find a MessageBodyReader of content-type text/html and type class br.jus.cnj.pje.pjedocs.dto.GeracaoArquivoDTO
	at org.jboss.resteasy.core.interception.ClientReaderInterceptorContext.throwReaderNotFound(ClientReaderInterceptorContext.java:42)
	at org.jboss.resteasy.core.interception.AbstractReaderInterceptorContext.getReader(AbstractReaderInterceptorContext.java:80)
	at org.jboss.resteasy.core.interception.AbstractReaderInterceptorContext.proceed(AbstractReaderInterceptorContext.java:53)
	at org.jboss.resteasy.client.jaxrs.internal.ClientResponse.readFrom(ClientResponse.java:324)
	at org.jboss.resteasy.client.jaxrs.internal.ClientResponse.readEntity(ClientResponse.java:251)
	at org.jboss.resteasy.specimpl.BuiltResponse.readEntity(BuiltResponse.java:237)
	at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction.gerarPdfNoPjeDocs(ListProcessoCompletoBetaAction.java:2745)
	at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction.gerarPdf(ListProcessoCompletoBetaAction.java:2195)
	at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction.download(ListProcessoCompletoBetaAction.java:2162)
	at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction.downloadDocumento(ListProcessoCompletoBetaAction.java:2125)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.jboss.seam.util.Reflections.invoke(Reflections.java:22)
	at org.jboss.seam.intercept.RootInvocationContext.proceed(RootInvocationContext.java:32)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:56)
	at org.jboss.seam.transaction.RollbackInterceptor.aroundInvoke(RollbackInterceptor.java:28)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
	at org.jboss.seam.core.BijectionInterceptor.aroundInvoke(BijectionInterceptor.java:77)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
	at org.jboss.seam.bpm.BusinessProcessInterceptor.aroundInvoke(BusinessProcessInterceptor.java:51)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
	at org.jboss.seam.core.MethodContextInterceptor.aroundInvoke(MethodContextInterceptor.java:44)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
	at org.jboss.seam.core.SynchronizationInterceptor.aroundInvoke(SynchronizationInterceptor.java:32)
	at org.jboss.seam.intercept.SeamInvocationContext.proceed(SeamInvocationContext.java:68)
	at org.jboss.seam.intercept.RootInterceptor.invoke(RootInterceptor.java:107)
	at org.jboss.seam.intercept.JavaBeanInterceptor.interceptInvocation(JavaBeanInterceptor.java:185)
	at org.jboss.seam.intercept.JavaBeanInterceptor.invoke(JavaBeanInterceptor.java:103)
	at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction_$$_javassist_seam_231.downloadDocumento(ListProcessoCompletoBetaAction_$$_javassist_seam_231.java)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:335)
	at org.jboss.el.util.ReflectionUtil.invokeMethod(ReflectionUtil.java:280)
	at org.jboss.el.parser.AstMethodSuffix.getValue(AstMethodSuffix.java:59)
	at org.jboss.el.parser.AstMethodSuffix.invoke(AstMethodSuffix.java:65)
	at org.jboss.el.parser.AstValue.invoke(AstValue.java:96)
	at org.jboss.el.MethodExpressionImpl.invoke(MethodExpressionImpl.java:276)
	at com.sun.facelets.el.TagMethodExpression.invoke(TagMethodExpression.java:68)
	at javax.faces.component.MethodBindingMethodExpressionAdapter.invoke(MethodBindingMethodExpressionAdapter.java:88)
	at com.sun.faces.application.ActionListenerImpl.processAction(ActionListenerImpl.java:102)
	at javax.faces.component.UICommand.broadcast(UICommand.java:387)
	at org.ajax4jsf.component.AjaxViewRoot.processEvents(AjaxViewRoot.java:329)
	at org.ajax4jsf.component.AjaxViewRoot.broadcastEventsForPhase(AjaxViewRoot.java:304)
	at org.ajax4jsf.component.AjaxViewRoot.processPhase(AjaxViewRoot.java:261)
	at org.ajax4jsf.component.AjaxViewRoot.processApplication(AjaxViewRoot.java:474)
	at com.sun.faces.lifecycle.InvokeApplicationPhase.execute(InvokeApplicationPhase.java:82)
	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
	at com.sun.faces.lifecycle.LifecycleImpl.execute(LifecycleImpl.java:118)
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:265)
	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:51)
	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.MetricsHandler.handleRequest(MetricsHandler.java:62)
	at io.undertow.servlet.core.MetricsChainHandler.handleRequest(MetricsChainHandler.java:59)
	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:285)
	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:264)
	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:175)
	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:324)
	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:803)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
	at java.lang.Thread.run(Thread.java:748)

2026-10-07 10:09:05,847 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-32) O parametro pje:autosDigitais:filtro:tiposArquivosAudioVideo no est configurado
2026-10-07 10:09:05,847 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-32) O parametro pje:autosDigitais:filtro:tiposArquivosAudioVideo no est configurado
2026-10-07 10:09:05,866 INFO  [stdout] (default task-32) Hibernate: /* dynamic native SQL query */ select o.* from (select pro.id_processo,pro.nr_processo,prd.id_processo_documento,prd.id_documento_principal,prd.ds_processo_documento,pri.ds_processo_documento as ds_documento_principal,prd.dt_juntada,pri.dt_juntada as dt_juntada_principal,prd.dt_inclusao,pri.dt_inclusao as dt_inclusao_principal,prd.nr_ordem,pri.nr_ordem as nr_ordem_principal,prd.in_ativo as in_doc_ativo,pri.in_ativo as in_doc_principal_ativo,pre.id_processo_evento,pre.dt_atualizacao,pre.ds_texto_final_externo,pre.ds_texto_final_interno,pre.in_ativo as in_mov_ativo,bin.id_processo_documento_bin,bin.nm_arquivo,bin.ds_extensao,bin.in_binario,bin.nr_documento_storage,tpd.id_tipo_processo_documento,tpd.ds_tipo_processo_documento,bip.id_processo_documento_bin as id_documento_bin_principal,bip.nm_arquivo as nm_arquivo_principal,bip.ds_extensao as ds_extensao_principal,bip.in_binario as in_binario_principal,bip.nr_documento_storage as nr_storage_principal,tpp.id_tipo_processo_documento as id_tipo_documento_principal,tpp.ds_tipo_processo_documento as ds_tipo_documento_principal,row_number() over( order by (CASE WHEN prd.id_documento_principal IS NULL THEN prd.dt_juntada ELSE pri.dt_juntada END) ASC,(CASE WHEN prd.id_documento_principal IS NULL THEN prd.dt_inclusao ELSE pri.dt_inclusao END) ASC,(CASE WHEN prd.id_documento_principal IS NULL THEN prd.id_processo_documento ELSE prd.id_documento_principal END) ASC, prd.id_documento_principal DESC, prd.nr_ordem ASC) as indice,fav.id_proc_documento_favorito,uin.id_usuario as id_usuario_inclusao,ual.id_usuario as id_usuario_alteracao,uex.id_usuario as id_usuario_exclusao,uin.ds_nome as ds_usuario_inclusao,ual.ds_nome as ds_usuario_alteracao,uex.ds_nome as ds_usuario_exclusao,prd.ds_nome_usuario_inclusao,prd.ds_nome_usuario_alteracao,prd.ds_nome_usuario_exclusao,prd.nr_documento,prd.in_documento_sigiloso,pri.nr_documento as nr_documento_principal,pri.in_documento_sigiloso as in_documento_principal_sigiloso,pap.id_papel,pap.ds_identificador as ds_identificador_papel,pap.ds_nome as ds_nome_papel,prei.id_processo_evento as id_evento_principal,prei.dt_atualizacao as dt_atualizacao_principal,prei.ds_texto_final_externo as ds_texto_externo_principal,prei.ds_texto_final_interno as ds_texto_interno_principal,prei.in_ativo as in_mov_principal_ativo,prd.ds_nome_usuario_juntada,prd.ds_localizacao_usuario_juntada,prd.id_usuario_juntada,uju.ds_nome as ds_usuario_juntada,prd.in_tipo_origem_juntada,prd.id_localizacao,loc.ds_localizacao,prd.in_lido,prd.id_instancia_origem,bin.ds_md5_documento from tb_processo_documento prd inner join tb_tipo_processo_documento tpd on tpd.id_tipo_processo_documento = prd.id_tipo_processo_documento inner join tb_processo_documento_bin bin on bin.id_processo_documento_bin = prd.id_processo_documento_bin inner join tb_processo_trf ptf on prd.id_processo = ptf.id_processo_trf inner join tb_orgao_julgador oj on (oj.id_orgao_julgador = ptf.id_orgao_julgador) inner join tb_processo pro on pro.id_processo = ptf.id_processo_trf left join tb_processo_documento pri on pri.id_processo_documento = prd.id_documento_principal left join tb_processo_evento pre on pre.id_processo_evento is null left join tb_processo_evento prei on prei.id_processo_evento is null left join tb_tipo_processo_documento tpp on tpp.id_tipo_processo_documento = pri.id_tipo_processo_documento left join tb_processo_documento_bin bip on bip.id_processo_documento_bin = pri.id_processo_documento_bin left join tb_proc_documento_favorito fav on fav.id_processo_documento = prd.id_processo_documento and fav.id_usuario = ? left join tb_usuario_login uin on uin.id_usuario = prd.id_usuario_inclusao left join tb_usuario_login ual on ual.id_usuario = prd.id_usuario_alteracao left join tb_usuario_login uex on uex.id_usuario = prd.id_usuario_exclusao left join tb_usuario_login uju on uju.id_usuario = prd.id_usuario_juntada left join tb_papel pap on pap.id_papel = prd.id_papel left join tb_localizacao loc on loc.id_localizacao = prd.id_localizacao where pro.id_processo = ? and (prd.id_tipo_processo_documento != ?) and (    (       prd.dt_juntada is not null       and (prd.id_documento_principal is null or pri.dt_juntada is not null)       and not exists       (           select 1 from tb_processo_expediente pe           where pe.id_processo_documento in (prd.id_processo_documento, coalesce(prd.id_documento_principal))           and pe.in_documento_existente = true           and (pe.id_proc_documento_vinculado IS NOT NULL AND pe.id_proc_documento_vinculado != pe.id_processo_documento)           and pe.id_processo_trf = ?       )       and       (          (prd.in_documento_sigiloso = false and (pri is null or pri.in_documento_sigiloso = false))          or          (             (prd.in_documento_sigiloso = true or pri.in_documento_sigiloso = true)             and             (                exists                (                   select 1 from tb_proc_doc_visibi_segredo pdvs                   where pdvs.id_processo_documento = case 												when prd.in_documento_sigiloso = false and pri.in_documento_sigiloso = true then			                                    	pri.id_processo_documento			                                    else 			                                    	prd.id_processo_documento			                                    end                   and                   (                      pdvs.id_pessoa = ?                   )                )  OR (  1=1  AND (? = ptf.id_orgao_julgador_colegiado) 	)  OR ( 	EXISTS (		select 1 from tb_processo_instance pi 		WHERE pi.id_processo = ptf.id_processo_trf  	AND (? = pi.id_orgao_julgador_colegiado) 		) 	)                or                (                   prd.id_localizacao = ?                )             )          )       )    ) )  and prd.dt_exclusao is null ) as o where 1=1 and o.id_processo_documento = ?  limit ?
2026-10-07 10:09:06,066 INFO  [stdout] (default task-32) Hibernate: /* dynamic native SQL query */ select id_processo_doc_bin_pessoa, ds_nome_pessoa, dt_assinatura, ds_assinatura, ds_cert_chain from tb_proc_doc_bin_pess_assin where id_processo_documento_bin = ? 
2026-10-07 10:09:06,073 INFO  [stdout] (default task-32) Hibernate: /* ProcessoDocumentoLidoDAOÂ§Search: ProcessoDocumentoLido */ select processodo0_.id_processo_documento_lido as id_proce1_434_, processodo0_.dt_apreciacao as dt_aprec2_434_, processodo0_.id_pessoa_leu as id_pesso3_434_, processodo0_.id_processo_documento as id_proce4_434_ from tb_processo_documento_lido processodo0_ where processodo0_.id_processo_documento=?
2026-10-07 10:09:06,076 INFO  [stdout] (default task-32) Hibernate: /* select p from Parametro p where nomeVariavel = :nome and ativo = true */ select parametro0_.id_parametro as id_param1_331_, parametro0_.in_ativo as in_ativo2_331_, parametro0_.in_dados_sensiveis as in_dados3_331_, parametro0_.dt_atualizacao as dt_atual4_331_, parametro0_.ds_variavel as ds_varia5_331_, parametro0_.ds_esquema_tabela_id as ds_esque6_331_, parametro0_.nm_variavel as nm_varia7_331_, parametro0_.in_sistema as in_siste8_331_, parametro0_.id_usuario_modificacao as id_usua10_331_, parametro0_.vl_variavel as vl_varia9_331_ from tb_parametro parametro0_ where parametro0_.nm_variavel=? and parametro0_.in_ativo=true
2026-10-07 10:09:06,083 WARN  [br.com.infox.cliente.util.ParametroUtil] (default task-32) O parametro pje:ativar:log:acesso:autos no est configurado
2026-10-07 10:09:06,092 INFO  [stdout] (default task-32) Hibernate: /* select fav from ProcessoDocumentoFavorito fav INNER JOIN fav.processoDocumento pd where pd.processo.idProcesso = :idProcesso and fav.usuario.idUsuario = :idUsuario order by fav.indice */ select processodo0_.id_proc_documento_favorito as id_proc_1_401_, processodo0_.vl_indice as vl_indic2_401_, processodo0_.id_processo_documento as id_proce3_401_, processodo0_.id_usuario as id_usuar4_401_ from tb_proc_documento_favorito processodo0_ inner join tb_processo_documento processodo1_ on processodo0_.id_processo_documento=processodo1_.id_processo_documento where processodo1_.id_processo=? and processodo0_.id_usuario=? order by processodo0_.vl_indice
2026-10-07 10:09:06,101 SEVERE [facelets.viewhandler] (default task-32) Error Rendering View[/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.xhtml]: java.lang.IllegalStateException: Servlet response already use stream, Writer not possible
	at org.ajax4jsf.webapp.FilterServletResponseWrapper.getWriter(FilterServletResponseWrapper.java:209)
	at javax.servlet.ServletResponseWrapper.getWriter(ServletResponseWrapper.java:152)
	at com.sun.facelets.FaceletViewHandler.createResponseWriter(FaceletViewHandler.java:416)
	at com.sun.facelets.FaceletViewHandler.renderView(FaceletViewHandler.java:573)
	at org.ajax4jsf.application.ViewHandlerWrapper.renderView(ViewHandlerWrapper.java:100)
	at org.ajax4jsf.application.AjaxViewHandler.renderView(AjaxViewHandler.java:176)
	at com.sun.faces.lifecycle.RenderResponsePhase.execute(RenderResponsePhase.java:110)
	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
	at com.sun.faces.lifecycle.LifecycleImpl.render(LifecycleImpl.java:139)
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:266)
	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:51)
	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.MetricsHandler.handleRequest(MetricsHandler.java:62)
	at io.undertow.servlet.core.MetricsChainHandler.handleRequest(MetricsChainHandler.java:59)
	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:285)
	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:264)
	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:175)
	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:324)
	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:803)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
	at java.lang.Thread.run(Thread.java:748)

2026-10-07 10:09:06,102 SEVERE [javax.enterprise.resource.webcontainer.jsf.lifecycle] (default task-32) JSF1054: (Phase ID: RENDER_RESPONSE 6, View ID: /Processo/ConsultaProcesso/Detalhe/listAutosDigitais.xhtml) Exception thrown during phase execution: javax.faces.event.PhaseEvent[source=com.sun.faces.lifecycle.LifecycleImpl@740aa9e1]
2026-10-07 10:09:06,108 INFO  [stdout] (default task-32) Servlet response already use stream, Writer not possible
2026-10-07 10:09:06,108 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) ---------------------------------------------
2026-10-07 10:09:06,108 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) 
Data/Hora: 07-10-2026 10:09:06
 | Host: h06-2g-385-6mh88
 | URL: https://homologacao-pje.app.tjpe.jus.br/h06-2g/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam
 | Login: 45500240463
 | Nome do usurio: SILVIO ROGERIO DE ARAUJO
 | Perfil: 1Âª Vice-PresidÃªncia (CARTRIS) / Secretaria 2Grau / Chefe de CÃ¢mara /Turma /Cartris
 |  
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) e.getMessage(): Servlet response already use stream, Writer not possible
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) ParÃ¢metros: detalheDocumento:msgsOpenedState=javax.faces.ViewState=j_id4detalheDocumento:download=detalheDocumento:downloaddetalheDocumento=detalheDocumentoautoScroll=
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) Url RequisiÃ§Ã£o: https://homologacao-pje.app.tjpe.jus.br/h06-2g/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) ---------------------------------------------
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) Usuario logado: SILVIO ROGERIO DE ARAUJO
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) Localizacao Fisica: 1Âª Vice PresidÃªncia CARTRIS
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) Localizacao Modelo: Secretaria 2Grau
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) Papel: Chefe de CÃ¢mara /Turma /Cartris
2026-10-07 10:09:06,109 ERROR [br.com.itx.exception.ExceptionHandler] (default task-32) ---------------------------------------------
2026-10-07 10:09:06,110 ERROR [org.jboss.seam.exception.Exceptions] (default task-32) handled and logged exception: javax.servlet.ServletException: Servlet response already use stream, Writer not possible
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:277)
	at io.undertow.servlet.handlers.ServletHandler.handleRequest(ServletHandler.java:85)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:129)
	at io.undertow.websockets.jsr.JsrWebSocketFilter.doFilter(JsrWebSocketFilter.java:130)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.cnj.pje.integracao.pje2.LogFilter.doFilter(LogFilter.java:57)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:83)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.IdentityFilter.doFilter(IdentityFilter.java:40)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.web.LoggingFilter.doFilter(LoggingFilter.java:60)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.MultipartFilter.doFilter(MultipartFilter.java:90)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.ExceptionFilter.doFilter(ExceptionFilter.java:64)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.web.RedirectFilter.doFilter(RedirectFilter.java:45)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.ajax4jsf.webapp.BaseXMLFilter.doXmlFilter(BaseXMLFilter.java:203)
	at org.ajax4jsf.webapp.BaseFilter.handleRequest(BaseFilter.java:290)
	at org.ajax4jsf.webapp.BaseFilter.processUploadsAndHandleRequest(BaseFilter.java:388)
	at org.ajax4jsf.webapp.BaseFilter.doFilter(BaseFilter.java:515)
	at org.jboss.seam.web.Ajax4jsfFilter.doFilter(Ajax4jsfFilter.java:56)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:69)
	at org.jboss.seam.servlet.SeamFilter$FilterChainImpl.doFilter(SeamFilter.java:73)
	at org.jboss.seam.servlet.SeamFilter.doFilter(SeamFilter.java:158)
	at br.jus.cnj.pje.nucleo.PjeFilter.doFilter(PjeFilter.java:38)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at br.jus.tjpe.pje.profiler.ProfilerFilter.doFilter(ProfilerFilter.java:19)
	at io.undertow.servlet.core.ManagedFilter.doFilter(ManagedFilter.java:61)
	at io.undertow.servlet.handlers.FilterHandler$FilterChainImpl.doFilter(FilterHandler.java:131)
	at io.undertow.servlet.handlers.FilterHandler.handleRequest(FilterHandler.java:84)
	at io.undertow.servlet.handlers.security.ServletSecurityRoleHandler.handleRequest(ServletSecurityRoleHandler.java:62)
	at io.undertow.servlet.handlers.ServletDispatchingHandler.handleRequest(ServletDispatchingHandler.java:36)
	at org.wildfly.extension.undertow.security.SecurityContextAssociationHandler.handleRequest(SecurityContextAssociationHandler.java:78)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.servlet.handlers.security.SSLInformationAssociationHandler.handleRequest(SSLInformationAssociationHandler.java:131)
	at io.undertow.servlet.handlers.security.ServletAuthenticationCallHandler.handleRequest(ServletAuthenticationCallHandler.java:57)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.security.handlers.AuthenticationConstraintHandler.handleRequest(AuthenticationConstraintHandler.java:51)
	at io.undertow.security.handlers.AbstractConfidentialityHandler.handleRequest(AbstractConfidentialityHandler.java:46)
	at io.undertow.servlet.handlers.security.ServletConfidentialityConstraintHandler.handleRequest(ServletConfidentialityConstraintHandler.java:64)
	at io.undertow.servlet.handlers.security.ServletSecurityConstraintHandler.handleRequest(ServletSecurityConstraintHandler.java:59)
	at io.undertow.security.handlers.AuthenticationMechanismsHandler.handleRequest(AuthenticationMechanismsHandler.java:60)
	at io.undertow.servlet.handlers.security.CachedAuthenticatedSessionHandler.handleRequest(CachedAuthenticatedSessionHandler.java:77)
	at io.undertow.security.handlers.NotificationReceiverHandler.handleRequest(NotificationReceiverHandler.java:50)
	at io.undertow.security.handlers.AbstractSecurityContextAssociationHandler.handleRequest(AbstractSecurityContextAssociationHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at org.wildfly.extension.undertow.security.jacc.JACCContextIdHandler.handleRequest(JACCContextIdHandler.java:61)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.PredicateHandler.handleRequest(PredicateHandler.java:43)
	at io.undertow.server.handlers.MetricsHandler.handleRequest(MetricsHandler.java:62)
	at io.undertow.servlet.core.MetricsChainHandler.handleRequest(MetricsChainHandler.java:59)
	at io.undertow.servlet.handlers.ServletInitialHandler.handleFirstRequest(ServletInitialHandler.java:285)
	at io.undertow.servlet.handlers.ServletInitialHandler.dispatchRequest(ServletInitialHandler.java:264)
	at io.undertow.servlet.handlers.ServletInitialHandler.access$000(ServletInitialHandler.java:81)
	at io.undertow.servlet.handlers.ServletInitialHandler$1.handleRequest(ServletInitialHandler.java:175)
	at io.undertow.server.Connectors.executeRootHandler(Connectors.java:324)
	at io.undertow.server.HttpServerExchange$1.run(HttpServerExchange.java:803)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
	at java.lang.Thread.run(Thread.java:748)
Caused by: java.lang.IllegalStateException: Servlet response already use stream, Writer not possible
	at org.ajax4jsf.webapp.FilterServletResponseWrapper.getWriter(FilterServletResponseWrapper.java:209)
	at javax.servlet.ServletResponseWrapper.getWriter(ServletResponseWrapper.java:152)
	at com.sun.facelets.FaceletViewHandler.createResponseWriter(FaceletViewHandler.java:416)
	at com.sun.facelets.FaceletViewHandler.renderView(FaceletViewHandler.java:573)
	at org.ajax4jsf.application.ViewHandlerWrapper.renderView(ViewHandlerWrapper.java:100)
	at org.ajax4jsf.application.AjaxViewHandler.renderView(AjaxViewHandler.java:176)
	at com.sun.faces.lifecycle.RenderResponsePhase.execute(RenderResponsePhase.java:110)
	at com.sun.faces.lifecycle.Phase.doPhase(Phase.java:100)
	at com.sun.faces.lifecycle.LifecycleImpl.render(LifecycleImpl.java:139)
	at javax.faces.webapp.FacesServlet.service(FacesServlet.java:266)
	... 72 more

2026-10-07 10:09:06,187 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,193 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,195 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,198 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,201 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,210 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,215 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,220 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:06,223 INFO  [stdout] (default task-4) Hibernate: /* SELECT p FROM PessoaFisica AS p  WHERE p.idUsuario = :idPessoa  */ select pessoafisi0_.id_pessoa_fisica as id_usuar1_629_, pessoafisi0_3_.in_ativo as in_ativo3_629_, pessoafisi0_3_.dt_validade_senha as dt_valid5_629_, pessoafisi0_3_.ds_email as ds_email6_629_, pessoafisi0_3_.email_invalido as email_in7_629_, pessoafisi0_3_.qtd_falhas_sucessivas as qtd_falh8_629_, pessoafisi0_3_.hash_ativacao_senha as hash_ati9_629_, pessoafisi0_3_.ds_login as ds_logi10_629_, pessoafisi0_3_.ds_nome as ds_nome11_629_, pessoafisi0_3_.ds_senha as ds_senh12_629_, pessoafisi0_3_.in_status_senha as in_stat13_629_, pessoafisi0_3_.in_tem_certificado as in_tem_14_629_, pessoafisi0_3_.id_usuario_localizacao_inicial as id_usua15_629_, pessoafisi0_2_.in_bloqueio as in_bloqu1_627_, pessoafisi0_2_.in_provisorio as in_provi2_627_, pessoafisi0_1_.in_atrai_competencia as in_atrai1_359_, pessoafisi0_1_.in_classificado as in_class2_359_, pessoafisi0_1_.in_estrangeiro as in_estra3_359_, pessoafisi0_1_.id_pessoa as id_pesso4_359_, pessoafisi0_1_.in_tipo_pessoa as in_tipo_5_359_, pessoafisi0_1_.id_oj_inclusao as id_oj_in8_359_, pessoafisi0_1_.in_pessoa_individualizada as in_pesso6_359_, pessoafisi0_1_.id_tipo_pessoa as id_tipo_9_359_, pessoafisi0_1_.in_unificado as in_unifi7_359_, pessoafisi0_.ano_obito as ano_obi19_369_, pessoafisi0_.in_brasileiro as in_brasi1_369_, pessoafisi0_.dt_consulta_receita as dt_cons20_369_, pessoafisi0_.dt_nascimento as dt_nasci2_369_, pessoafisi0_.dt_obito as dt_obito3_369_, pessoafisi0_.dt_validacao as dt_valid4_369_, pessoafisi0_.nr_ddd_celular as nr_ddd_c5_369_, pessoafisi0_.nr_ddd_tel_comercial as nr_ddd_t6_369_, pessoafisi0_.nr_ddd_tel_residencial as nr_ddd_t7_369_, pessoafisi0_.id_escolaridade as id_esco22_369_, pessoafisi0_.in_especializacoes as in_espec8_369_, pessoafisi0_.id_estado_civil as id_esta23_369_, pessoafisi0_.id_etnia as id_etni24_369_, pessoafisi0_.id_etnia_indigena as id_etni28_369_, pessoafisi0_.id_etnia_quilombola as id_etni29_369_, pessoafisi0_.in_incapaz as in_incap9_369_, pessoafisi0_.id_municipio_nascimento as id_muni25_369_, pessoafisi0_.nm_genitor as nm_geni10_369_, pessoafisi0_.nm_genitora as nm_geni11_369_, pessoafisi0_.ds_nome_social as ds_nome12_369_, pessoafisi0_.nr_celular as nr_celu13_369_, pessoafisi0_.nr_tel_comercial as nr_tel_14_369_, pessoafisi0_.nr_tel_residencial as nr_tel_15_369_, pessoafisi0_.ds_outras_caracteristicas as ds_outr16_369_, pessoafisi0_.id_pais as id_pais26_369_, pessoafisi0_.id_profissao as id_prof27_369_, pessoafisi0_.in_sexo as in_sexo17_369_, pessoafisi0_.in_validado as in_vali18_369_ from tb_pessoa_fisica pessoafisi0_ inner join tb_pessoa pessoafisi0_1_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_1_.id_pessoa inner join tb_usuario pessoafisi0_2_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_2_.id_usuario inner join tb_usuario_login pessoafisi0_3_ on pessoafisi0_.id_pessoa_fisica=pessoafisi0_3_.id_usuario where pessoafisi0_.id_pessoa_fisica=?
2026-10-07 10:09:07,777 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:17,782 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:27,789 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:37,796 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:47,810 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:09:49,317 INFO  [com.netflix.discovery.shared.resolver.aws.ConfigClusterResolver] (AsyncResolver-bootstrap-executor-0) Resolving eureka endpoints via configuration
2026-10-07 10:09:57,818 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:07,826 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:17,831 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:27,846 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:37,855 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:47,861 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:10:57,868 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
2026-10-07 10:11:07,877 INFO  [stdout] (ThreadLogChecker) Hibernate: SELECT id_log, ds_entidade, ds_id_entidade, tp_operacao, ds_package FROM tb_log WHERE id_log>? ORDER BY id_log
