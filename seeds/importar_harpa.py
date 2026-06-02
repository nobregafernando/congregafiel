"""
Importa os 640 hinos da Harpa Cristã para a tabela `hinos` do Supabase.

Fonte: https://github.com/DanielLiberato/Harpa-Crista-JSON-640-Hinos-Completa
Arquivo de entrada: seeds/harpa_crista_640_hinos.json

Pré-requisitos:
    1. Executar antes: database/migracao-harpa.sql
    2. .env com SUPABASE_URL e SUPABASE_SECRET_KEY

Uso:
    py seeds/importar_harpa.py           # importa (upsert por número)
    py seeds/importar_harpa.py --reset   # apaga todos os hinos e re-importa
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "api-fastapi"))

from supabase_client import supabase  # noqa: E402

ARQUIVO_JSON = RAIZ / "seeds" / "harpa_crista_640_hinos.json"
LOTE = 50  # quantos hinos enviar por requisição


def extrair_titulo(campo_hino: str) -> tuple[int, str]:
    """Separa '1 - Chuvas de Graça' em (1, 'Chuvas de Graça')."""
    match = re.match(r"^\s*(\d+)\s*-\s*(.+)$", campo_hino)
    if match:
        return int(match.group(1)), match.group(2).strip()
    return 0, campo_hino.strip()


def normalizar_letra(coro: str, versos: dict) -> str:
    """Concatena versos + coro em texto plano (sem <br>) para busca full-text."""
    partes: list[str] = []
    chaves_ordenadas = sorted(versos.keys(), key=lambda k: int(k) if k.isdigit() else 999)
    for chave in chaves_ordenadas:
        verso = versos[chave].replace("<br>", "\n").strip()
        partes.append(verso)
        if coro:
            partes.append(coro.replace("<br>", "\n").strip())
    if not versos and coro:
        partes.append(coro.replace("<br>", "\n").strip())
    return "\n\n".join(partes)


def carregar_hinos() -> list[dict]:
    """Lê o JSON e converte para o formato da tabela `hinos`."""
    with open(ARQUIVO_JSON, "r", encoding="utf-8") as fp:
        dados = json.load(fp)

    registros: list[dict] = []
    for chave, valor in dados.items():
        if chave == "-1":  # metadados do autor
            continue
        if not isinstance(valor, dict) or "hino" not in valor:
            continue

        numero, titulo = extrair_titulo(valor["hino"])
        if numero == 0:
            continue

        coro = valor.get("coro", "") or ""
        versos = valor.get("verses", {}) or {}

        registros.append({
            "numero": numero,
            "titulo": titulo,
            "coro": coro,
            "versos": versos,
            "letra_completa": normalizar_letra(coro, versos),
        })

    registros.sort(key=lambda r: r["numero"])
    return registros


def resetar_tabela() -> None:
    """Remove todos os hinos."""
    print("→ Apagando hinos existentes...")
    supabase.table("hinos").delete().gt("numero", 0).execute()
    print("  ✔ tabela limpa")


def importar(registros: list[dict]) -> None:
    """Faz upsert por `numero` em lotes."""
    total = len(registros)
    print(f"→ Importando {total} hinos em lotes de {LOTE}...")

    enviados = 0
    for inicio in range(0, total, LOTE):
        lote = registros[inicio : inicio + LOTE]
        resp = supabase.table("hinos").upsert(lote, on_conflict="numero").execute()
        if not resp.data:
            print(f"  ✘ falha no lote começando em {inicio}")
            continue
        enviados += len(resp.data)
        print(f"  ✔ {enviados}/{total}")
    print(f"→ Concluído: {enviados} hinos no Supabase")


def main() -> None:
    if not ARQUIVO_JSON.exists():
        print(f"✘ Arquivo não encontrado: {ARQUIVO_JSON}")
        print("  Baixe primeiro com:")
        print("  curl -o seeds/harpa_crista_640_hinos.json \\")
        print("    https://raw.githubusercontent.com/DanielLiberato/Harpa-Crista-JSON-640-Hinos-Completa/master/harpa_crista_640_hinos.json")
        sys.exit(1)

    if "--reset" in sys.argv:
        resetar_tabela()

    registros = carregar_hinos()
    print(f"→ {len(registros)} hinos carregados do JSON")
    importar(registros)

    resp = supabase.table("hinos").select("numero", count="exact").limit(1).execute()
    print(f"→ Total no banco: {resp.count}")


if __name__ == "__main__":
    main()
