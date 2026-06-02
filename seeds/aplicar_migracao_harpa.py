"""
Aplica database/migracao-harpa.sql via Supabase Management API.

Lê SUPABASE_PROJECT_ID e SUPABASE_ACCESS_TOKEN do .env e envia o SQL
para o endpoint POST /v1/projects/{ref}/database/query.

Uso:
    py seeds/aplicar_migracao_harpa.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

PROJECT_ID = os.getenv("SUPABASE_PROJECT_ID")
ACCESS_TOKEN = os.getenv("SUPABASE_ACCESS_TOKEN")
ARQUIVO_SQL = RAIZ / "database" / (sys.argv[1] if len(sys.argv) > 1 else "migracao-harpa.sql")


def executar_sql(sql: str) -> list:
    url = f"https://api.supabase.com/v1/projects/{PROJECT_ID}/database/query"
    payload = json.dumps({"query": sql}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "congregafiel-migration/1.0",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            corpo = resp.read().decode("utf-8")
            return json.loads(corpo) if corpo else []
    except urllib.error.HTTPError as exc:
        detalhes = exc.read().decode("utf-8")
        raise RuntimeError(f"HTTP {exc.code}: {detalhes}") from exc


def main():
    if not PROJECT_ID or not ACCESS_TOKEN:
        print("✘ SUPABASE_PROJECT_ID ou SUPABASE_ACCESS_TOKEN ausentes no .env")
        sys.exit(1)
    if not ARQUIVO_SQL.exists():
        print(f"✘ Arquivo não encontrado: {ARQUIVO_SQL}")
        sys.exit(1)

    print(f"→ Lendo {ARQUIVO_SQL.name}...")
    sql = ARQUIVO_SQL.read_text(encoding="utf-8")

    print("→ Executando migration via Management API...")
    try:
        executar_sql(sql)
        print("  ✔ migration aplicada")
    except Exception as exc:
        print(f"✘ falha: {exc}")
        sys.exit(1)

    print("→ Verificando tabelas criadas pela migration...")
    # Tenta detectar quais tabelas foram criadas extraindo nomes do SQL
    import re as _re
    tabelas = _re.findall(r"CREATE TABLE IF NOT EXISTS\s+(\w+)", sql, _re.IGNORECASE)
    for tabela in tabelas:
        cols = executar_sql(
            f"SELECT column_name, data_type FROM information_schema.columns "
            f"WHERE table_name = '{tabela}' ORDER BY ordinal_position"
        )
        if not cols:
            print(f"✘ tabela '{tabela}' não foi criada")
            sys.exit(1)
        print(f"  ✔ {tabela} ({len(cols)} colunas)")


if __name__ == "__main__":
    main()
