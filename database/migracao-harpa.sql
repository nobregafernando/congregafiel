-- =============================================================
-- CongregaFiel — Migração: Harpa Cristã
-- Cria a tabela `hinos` para armazenar os 640 hinos da Harpa Cristã
-- Execute no SQL Editor do Supabase
-- Seguro para re-executar (usa IF NOT EXISTS)
-- =============================================================

-- 1. Tabela de hinos
CREATE TABLE IF NOT EXISTS hinos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    numero INTEGER UNIQUE NOT NULL CHECK (numero > 0),
    titulo VARCHAR(300) NOT NULL,
    coro TEXT DEFAULT '',
    versos JSONB NOT NULL DEFAULT '{}'::jsonb,
    letra_completa TEXT NOT NULL DEFAULT '',
    criado_em TIMESTAMPTZ DEFAULT NOW(),
    atualizado_em TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Índices para busca
CREATE INDEX IF NOT EXISTS idx_hinos_numero ON hinos(numero);
CREATE INDEX IF NOT EXISTS idx_hinos_titulo ON hinos USING gin (to_tsvector('portuguese', titulo));
CREATE INDEX IF NOT EXISTS idx_hinos_letra ON hinos USING gin (to_tsvector('portuguese', letra_completa));

-- 3. Trigger para atualizar `atualizado_em` automaticamente
DROP TRIGGER IF EXISTS trigger_hinos_atualizado_em ON hinos;
CREATE TRIGGER trigger_hinos_atualizado_em
    BEFORE UPDATE ON hinos
    FOR EACH ROW EXECUTE FUNCTION atualizar_atualizado_em();

-- 4. Row Level Security (leitura pública, escrita somente service_role)
ALTER TABLE hinos ENABLE ROW LEVEL SECURITY;

-- Permite leitura pública (todo mundo pode listar/ler hinos)
DROP POLICY IF EXISTS "hinos_leitura_publica" ON hinos;
CREATE POLICY "hinos_leitura_publica"
    ON hinos FOR SELECT
    TO anon, authenticated
    USING (true);

-- Escrita só via service_role (bypassa RLS automaticamente).
-- Não precisamos de policy explícita de INSERT/UPDATE/DELETE.
