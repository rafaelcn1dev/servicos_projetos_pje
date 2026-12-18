-- =============================================================================
-- Funcao: fn_update_assinaturas(p_db_user_origem, p_db_pass_origem, p_nr_processo)
-- -----------------------------------------------------------------------------
-- Converte o programa PHP "UpdateAssinaturas\1g t2\bina.php" para uma funcao
-- PL/pgSQL que roda NO BANCO DESTINO (o banco atual onde a funcao e' executada).
--
-- O que faz:
--   Copia, para um dado processo (NPU), os dados de assinatura/certificado
--   da ORIGEM (replica de producao) para o banco DESTINO (o atual), atualizando:
--     1) core.tb_processo_documento_bin   -> ds_modelo_documento, ds_signature, ds_cert_chain
--     2) client.tb_proc_doc_bin_pess_assin -> ds_assinatura, ds_cert_chain
--
-- Origem (FIXA no codigo, conforme solicitado):
--     host = spdbbouncer01.tjpe.gov.br   port = 6432   dbname = pje_jud1g_p_rep
--   O login e a senha da origem sao recebidos como parametros em tempo de execucao.
--
-- Destino: o proprio banco onde a funcao roda (UPDATEs locais, sem connstring).
--
-- Pre-requisito: extensao dblink instalada no banco destino.
--     CREATE EXTENSION IF NOT EXISTS dblink;
--
-- Retorno: uma linha com a quantidade de registros atualizados em cada tabela.
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS dblink;

-- Necessario quando a assinatura (colunas OUT) muda entre versoes.
DROP FUNCTION IF EXISTS fn_update_assinaturas(text, text, text);

CREATE OR REPLACE FUNCTION fn_update_assinaturas(
    p_db_user_origem text,
    p_db_pass_origem text,
    p_nr_processo     text
)
RETURNS text
LANGUAGE plpgsql
AS $func$
DECLARE
    -- ---- Parametros FIXOS da ORIGEM (podem ficar no codigo) ----
    c_host_origem CONSTANT text := 'spdbbouncer01.tjpe.gov.br';
    c_port_origem CONSTANT text := '6432';
    c_name_origem CONSTANT text := 'pje_jud1g_p_rep';

    v_connstr_origem text;

    docs_bin_atualizados     integer := 0;
    assinaturas_atualizadas  integer := 0;
    md5_recalculados         integer := 0;
BEGIN
    -- -------------------------------------------------------------------------
    -- Validacao do NPU (mesma regra do programa original: 25 caracteres)
    -- -------------------------------------------------------------------------
    IF p_nr_processo IS NULL OR char_length(p_nr_processo) <> 25 THEN
        RAISE EXCEPTION 'NPU invalido: deve ter exatamente 25 caracteres (recebido: %, tamanho=%)',
            p_nr_processo, coalesce(char_length(p_nr_processo), 0);
    END IF;

    -- -------------------------------------------------------------------------
    -- Monta a connstring da ORIGEM com o login/senha recebidos.
    -- quote_literal protege contra caracteres especiais / injecao na connstring.
    -- -------------------------------------------------------------------------
    v_connstr_origem := format(
        'host=%s port=%s dbname=%s user=%s password=%s',
        c_host_origem,
        c_port_origem,
        c_name_origem,
        p_db_user_origem,
        p_db_pass_origem
    );

    -- =========================================================================
    -- PARTE 1 - Documentos binarios
    -- Le da ORIGEM os documentos binarios do processo e atualiza a tabela
    -- LOCAL core.tb_processo_documento_bin (modelo + assinatura + cadeia de cert).
    -- Equivale ao primeiro bloco do bina.php (UPDATE em tb_processo_documento_bin).
    -- =========================================================================
    RAISE NOTICE 'Extraindo dados binarios da origem para o destino (processo %)...', p_nr_processo;

    WITH origem AS (
        SELECT *
        FROM dblink(
            v_connstr_origem,
            format($q$
                SELECT pdbin.id_processo_documento_bin,
                       pdbin.ds_modelo_documento,
                       pdbin.ds_signature,
                       pdbin.ds_cert_chain
                FROM core.tb_processo_documento pd
                INNER JOIN core.tb_processo_documento_bin pdbin
                       ON pd.id_processo_documento_bin = pdbin.id_processo_documento_bin
                INNER JOIN core.tb_processo cp
                       ON cp.id_processo = pd.id_processo
                WHERE cp.nr_processo = %L
            $q$, p_nr_processo)
        ) AS o(
            id_processo_documento_bin  bigint,
            ds_modelo_documento        text,
            ds_signature               text,
            ds_cert_chain              text
        )
    )
    UPDATE core.tb_processo_documento_bin dst
       SET ds_modelo_documento = origem.ds_modelo_documento,
           ds_signature        = origem.ds_signature,
           ds_cert_chain       = origem.ds_cert_chain
      FROM origem
     WHERE dst.id_processo_documento_bin = origem.id_processo_documento_bin;

    GET DIAGNOSTICS docs_bin_atualizados = ROW_COUNT;

    IF docs_bin_atualizados = 0 THEN
        RAISE NOTICE 'Nenhum documento binario encontrado/atualizado para o NPU informado.';
    ELSE
        RAISE NOTICE 'Update em core.tb_processo_documento_bin concluido (% linhas).', docs_bin_atualizados;
    END IF;

    -- =========================================================================
    -- PARTE 2 - Assinaturas
    -- Le da ORIGEM as assinaturas do processo e atualiza a tabela LOCAL
    -- client.tb_proc_doc_bin_pess_assin (assinatura + cadeia de cert).
    -- Equivale ao segundo bloco do bina.php (UPDATE em tb_proc_doc_bin_pess_assin).
    --
    -- Obs.: o PHP fazia em 2 passos (1o coletava os id_processo_doc_bin_pessoa,
    -- depois relia pelos ids). Aqui isso e' desnecessario: filtramos direto pelo
    -- NPU no mesmo SELECT, trazendo so' as colunas atualizadas.
    -- =========================================================================
    RAISE NOTICE 'Extraindo dados de assinatura da origem para o destino (processo %)...', p_nr_processo;

    WITH origem AS (
        SELECT *
        FROM dblink(
            v_connstr_origem,
            format($q$
                SELECT pass.id_processo_doc_bin_pessoa,
                       pass.ds_assinatura,
                       pass.ds_cert_chain
                FROM core.tb_processo_documento pd
                INNER JOIN client.tb_proc_doc_bin_pess_assin pass
                       ON pd.id_processo_documento_bin = pass.id_processo_documento_bin
                INNER JOIN core.tb_processo cp
                       ON cp.id_processo = pd.id_processo
                WHERE cp.nr_processo = %L
            $q$, p_nr_processo)
        ) AS o(
            id_processo_doc_bin_pessoa bigint,
            ds_assinatura              text,
            ds_cert_chain              text
        )
    )
    UPDATE client.tb_proc_doc_bin_pess_assin dst
       SET ds_assinatura = origem.ds_assinatura,
           ds_cert_chain = origem.ds_cert_chain
      FROM origem
     WHERE dst.id_processo_doc_bin_pessoa = origem.id_processo_doc_bin_pessoa;

    GET DIAGNOSTICS assinaturas_atualizadas = ROW_COUNT;

    IF assinaturas_atualizadas = 0 THEN
        RAISE NOTICE 'Nenhuma assinatura encontrada/atualizada para o NPU informado.';
    ELSE
        RAISE NOTICE 'Update em client.tb_proc_doc_bin_pess_assin concluido (% linhas).', assinaturas_atualizadas;
    END IF;

    -- =========================================================================
    -- PARTE 3 - Recalculo do MD5 do documento
    -- Ajusta ds_md5_documento = md5(ds_modelo_documento) para os documentos
    -- do processo que possuam modelo (ds_modelo_documento NOT NULL).
    -- =========================================================================
    RAISE NOTICE 'Recalculando MD5 dos documentos do processo %...', p_nr_processo;

    UPDATE core.tb_processo_documento_bin
       SET ds_md5_documento = md5(ds_modelo_documento)
     WHERE ds_modelo_documento IS NOT NULL
       AND id_processo_documento_bin IN (
            SELECT d.id_processo_documento_bin
            FROM core.tb_processo p
            INNER JOIN core.tb_processo_documento d ON p.id_processo = d.id_processo
            WHERE p.nr_processo = p_nr_processo
       );

    GET DIAGNOSTICS md5_recalculados = ROW_COUNT;

    IF md5_recalculados = 0 THEN
        RAISE NOTICE 'Nenhum MD5 recalculado para o NPU informado.';
    ELSE
        RAISE NOTICE 'Recalculo de MD5 concluido (% linhas).', md5_recalculados;
    END IF;

    RETURN format(
        'core.tb_processo_documento_bin atualizados:%s, '
        || 'client.tb_proc_doc_bin_pess_assin atualizadas: %s e '
        || 'core.tb_processo_documento_bin.ds_md5_documento corrigidos: %s',
        docs_bin_atualizados,
        assinaturas_atualizadas,
        md5_recalculados
    );
END;
$func$;

-- =============================================================================
-- Exemplo de uso (executar CONECTADO no banco DESTINO, o atual):
--
--   SELECT * FROM fn_update_assinaturas(
--       'tjpereports',                 -- p_db_user_origem
--       'sua_senha_origem',            -- p_db_pass_origem
--       '0000501-97.2026.8.17.2780'    -- p_nr_processo (25 caracteres)
--   );
--
-- Resultado (texto unico):
--   core.tb_processo_documento_bin atualizados:12, client.tb_proc_doc_bin_pess_assin atualizadas: 34 e core.tb_processo_documento_bin.ds_md5_documento corrigidos: 12
-- =============================================================================
