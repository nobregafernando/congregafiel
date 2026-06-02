-- =============================================================
-- CongregaFiel — Migração: Bíblia Sagrada (ACF)
-- Cria as tabelas `biblia_livros` e `biblia_versiculos`
-- Tradução: Almeida Corrigida e Fiel (ACF) — texto base em domínio público
-- Total: 66 livros, ~31.106 versículos
-- Execute no SQL Editor do Supabase
-- Seguro para re-executar (usa IF NOT EXISTS)
-- =============================================================

-- 1. Tabela de livros (66 livros: 39 AT + 27 NT)
CREATE TABLE IF NOT EXISTS biblia_livros (
    id              SERIAL PRIMARY KEY,
    abreviacao      VARCHAR(8) UNIQUE NOT NULL,
    nome            VARCHAR(60) NOT NULL,
    testamento      VARCHAR(10) NOT NULL CHECK (testamento IN ('antigo', 'novo')),
    ordem           INTEGER UNIQUE NOT NULL CHECK (ordem BETWEEN 1 AND 66),
    total_capitulos INTEGER NOT NULL CHECK (total_capitulos > 0),
    criado_em       TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_biblia_livros_abreviacao ON biblia_livros(abreviacao);
CREATE INDEX IF NOT EXISTS idx_biblia_livros_ordem ON biblia_livros(ordem);

-- 2. Tabela de versículos (~31k linhas)
CREATE TABLE IF NOT EXISTS biblia_versiculos (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    livro_id    INTEGER NOT NULL REFERENCES biblia_livros(id) ON DELETE CASCADE,
    capitulo    INTEGER NOT NULL CHECK (capitulo > 0),
    versiculo   INTEGER NOT NULL CHECK (versiculo > 0),
    texto       TEXT NOT NULL,
    UNIQUE (livro_id, capitulo, versiculo)
);

-- 3. Índices
CREATE INDEX IF NOT EXISTS idx_biblia_versiculos_localizacao
    ON biblia_versiculos(livro_id, capitulo, versiculo);

-- Índice de busca full-text em português (acentos, plurais, conjugações)
CREATE INDEX IF NOT EXISTS idx_biblia_versiculos_texto_fts
    ON biblia_versiculos USING gin (to_tsvector('portuguese', texto));

-- 4. Row Level Security (leitura pública para todos, escrita só service_role)
ALTER TABLE biblia_livros ENABLE ROW LEVEL SECURITY;
ALTER TABLE biblia_versiculos ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "biblia_livros_leitura_publica" ON biblia_livros;
CREATE POLICY "biblia_livros_leitura_publica"
    ON biblia_livros FOR SELECT
    TO anon, authenticated
    USING (true);

DROP POLICY IF EXISTS "biblia_versiculos_leitura_publica" ON biblia_versiculos;
CREATE POLICY "biblia_versiculos_leitura_publica"
    ON biblia_versiculos FOR SELECT
    TO anon, authenticated
    USING (true);
