-- =============================================================
-- CongregaFiel — Migração: Mensagem do Dia
-- Pastor publica mensagens com texto + foto opcional;
-- fiel vê a mensagem ativa em tempo real no painel.
-- Execute no SQL Editor do Supabase
-- =============================================================

-- 1. Tabela
CREATE TABLE IF NOT EXISTS mensagens_dia (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    igreja_id UUID NOT NULL REFERENCES igrejas(id) ON DELETE CASCADE,
    texto TEXT NOT NULL CHECK (length(trim(texto)) > 0),
    foto_url TEXT,
    foto_path TEXT,
    ativa BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ DEFAULT NOW(),
    atualizado_em TIMESTAMPTZ DEFAULT NOW(),
    criado_por UUID
);

CREATE INDEX IF NOT EXISTS idx_mensagens_dia_igreja ON mensagens_dia(igreja_id);
CREATE INDEX IF NOT EXISTS idx_mensagens_dia_ativa ON mensagens_dia(igreja_id, ativa)
    WHERE ativa = TRUE;
CREATE INDEX IF NOT EXISTS idx_mensagens_dia_criado_em ON mensagens_dia(criado_em DESC);

-- 2. Trigger para atualizado_em
DROP TRIGGER IF EXISTS trigger_mensagens_dia_atualizado_em ON mensagens_dia;
CREATE TRIGGER trigger_mensagens_dia_atualizado_em
    BEFORE UPDATE ON mensagens_dia
    FOR EACH ROW EXECUTE FUNCTION atualizar_atualizado_em();

-- 3. Trigger: ao inserir mensagem ativa, desativar as anteriores da mesma igreja
CREATE OR REPLACE FUNCTION desativar_mensagens_anteriores()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.ativa = TRUE THEN
        UPDATE mensagens_dia
            SET ativa = FALSE
            WHERE igreja_id = NEW.igreja_id
              AND id <> NEW.id
              AND ativa = TRUE;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_desativar_mensagens_anteriores ON mensagens_dia;
CREATE TRIGGER trigger_desativar_mensagens_anteriores
    AFTER INSERT OR UPDATE OF ativa ON mensagens_dia
    FOR EACH ROW EXECUTE FUNCTION desativar_mensagens_anteriores();

-- 4. RLS
ALTER TABLE mensagens_dia ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "mensagens_dia_leitura" ON mensagens_dia;
CREATE POLICY "mensagens_dia_leitura"
    ON mensagens_dia FOR SELECT
    TO anon, authenticated
    USING (true);

-- Escrita só via service_role (bypassa RLS automaticamente)

-- 5. Habilitar Realtime
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_publication WHERE pubname = 'supabase_realtime') THEN
        CREATE PUBLICATION supabase_realtime;
    END IF;
    BEGIN
        ALTER PUBLICATION supabase_realtime ADD TABLE mensagens_dia;
    EXCEPTION WHEN duplicate_object THEN
        NULL;
    END;
END $$;

ALTER TABLE mensagens_dia REPLICA IDENTITY FULL;

-- =============================================================
-- 6. Storage Bucket: mensagens-dia
-- =============================================================

INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
    'mensagens-dia',
    'mensagens-dia',
    TRUE,                           -- público para leitura
    5242880,                        -- 5 MB por arquivo
    ARRAY['image/jpeg','image/png','image/webp','image/gif']::text[]
)
ON CONFLICT (id) DO UPDATE SET
    public = EXCLUDED.public,
    file_size_limit = EXCLUDED.file_size_limit,
    allowed_mime_types = EXCLUDED.allowed_mime_types;

-- 7. Policies do Storage
-- Leitura pública (qualquer um pode ver as fotos)
DROP POLICY IF EXISTS "mensagens_dia_storage_leitura" ON storage.objects;
CREATE POLICY "mensagens_dia_storage_leitura"
    ON storage.objects FOR SELECT
    TO anon, authenticated
    USING (bucket_id = 'mensagens-dia');

-- Upload: pastor (auth.uid() = igreja_id) só pode escrever na sua própria pasta
-- Convenção do path: {igreja_id}/{filename}
DROP POLICY IF EXISTS "mensagens_dia_storage_upload" ON storage.objects;
CREATE POLICY "mensagens_dia_storage_upload"
    ON storage.objects FOR INSERT
    TO authenticated
    WITH CHECK (
        bucket_id = 'mensagens-dia'
        AND auth.uid()::text = (string_to_array(name, '/'))[1]
    );

-- Delete: mesma regra do upload
DROP POLICY IF EXISTS "mensagens_dia_storage_delete" ON storage.objects;
CREATE POLICY "mensagens_dia_storage_delete"
    ON storage.objects FOR DELETE
    TO authenticated
    USING (
        bucket_id = 'mensagens-dia'
        AND auth.uid()::text = (string_to_array(name, '/'))[1]
    );

-- Update: também precisa para casos de upsert
DROP POLICY IF EXISTS "mensagens_dia_storage_update" ON storage.objects;
CREATE POLICY "mensagens_dia_storage_update"
    ON storage.objects FOR UPDATE
    TO authenticated
    USING (
        bucket_id = 'mensagens-dia'
        AND auth.uid()::text = (string_to_array(name, '/'))[1]
    )
    WITH CHECK (
        bucket_id = 'mensagens-dia'
        AND auth.uid()::text = (string_to_array(name, '/'))[1]
    );
