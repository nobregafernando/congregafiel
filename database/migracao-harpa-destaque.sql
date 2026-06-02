-- =============================================================
-- CongregaFiel — Migração: Hino em destaque (Realtime)
-- Permite ao pastor "refletir" um hino para os fiéis em tempo real
-- Execute no SQL Editor do Supabase
-- =============================================================

-- 1. Tabela: uma linha por igreja com o hino atualmente em destaque
CREATE TABLE IF NOT EXISTS hino_em_destaque (
    igreja_id UUID PRIMARY KEY REFERENCES igrejas(id) ON DELETE CASCADE,
    numero_hino INTEGER NOT NULL CHECK (numero_hino > 0 AND numero_hino <= 640),
    titulo_hino VARCHAR(300) NOT NULL DEFAULT '',
    atualizado_em TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_hino_destaque_igreja ON hino_em_destaque(igreja_id);

-- 2. Trigger para `atualizado_em`
DROP TRIGGER IF EXISTS trigger_hino_destaque_atualizado_em ON hino_em_destaque;
CREATE TRIGGER trigger_hino_destaque_atualizado_em
    BEFORE UPDATE ON hino_em_destaque
    FOR EACH ROW EXECUTE FUNCTION atualizar_atualizado_em();

-- 3. Row Level Security
-- Leitura pública para autenticados (membro vê o destaque da sua igreja)
ALTER TABLE hino_em_destaque ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "destaque_leitura" ON hino_em_destaque;
CREATE POLICY "destaque_leitura"
    ON hino_em_destaque FOR SELECT
    TO anon, authenticated
    USING (true);

-- Escrita só via service_role (backend), que bypassa RLS automaticamente.

-- 4. Habilitar Realtime — adiciona a tabela à publication usada pelo Supabase
-- (Necessário para receber eventos via websocket no frontend.)
DO $$
BEGIN
    -- Cria publication se não existir
    IF NOT EXISTS (SELECT 1 FROM pg_publication WHERE pubname = 'supabase_realtime') THEN
        CREATE PUBLICATION supabase_realtime;
    END IF;
    -- Adiciona a tabela à publication, ignorando se já estiver lá
    BEGIN
        ALTER PUBLICATION supabase_realtime ADD TABLE hino_em_destaque;
    EXCEPTION WHEN duplicate_object THEN
        -- já está na publication, ok
        NULL;
    END;
END $$;

-- 5. REPLICA IDENTITY FULL para que UPDATEs entreguem o registro completo
ALTER TABLE hino_em_destaque REPLICA IDENTITY FULL;
