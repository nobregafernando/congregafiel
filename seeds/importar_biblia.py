"""
Importa a Bíblia ACF (Almeida Corrigida e Fiel) para o Supabase.

Fonte: https://github.com/thiagobodruk/biblia
Arquivo de entrada: seeds/biblia_acf.json
Total: 66 livros, ~31.106 versículos.

Pré-requisitos:
    1. Executar antes: database/migracao-biblia.sql
    2. .env com SUPABASE_URL e SUPABASE_SECRET_KEY

Uso:
    py seeds/importar_biblia.py            # importa (upsert por livro_id+cap+vers)
    py seeds/importar_biblia.py --reset    # apaga tudo e re-importa
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "api-fastapi"))

from supabase_client import supabase  # noqa: E402

ARQUIVO_JSON = RAIZ / "seeds" / "biblia_acf.json"
LOTE_VERSICULOS = 500  # versículos por requisição

# Os 39 primeiros livros do JSON são do Antigo Testamento, os 27 últimos do Novo.
TOTAL_AT = 39


def carregar_livros() -> list[dict]:
    with open(ARQUIVO_JSON, "r", encoding="utf-8-sig") as fp:
        dados = json.load(fp)

    livros: list[dict] = []
    for ordem, livro in enumerate(dados, start=1):
        livros.append(
            {
                "abreviacao": livro["abbrev"],
                "nome": livro["name"],
                "testamento": "antigo" if ordem <= TOTAL_AT else "novo",
                "ordem": ordem,
                "total_capitulos": len(livro["chapters"]),
            }
        )
    return livros


def resetar_tabelas() -> None:
    print("→ Apagando versiculos e livros existentes...")
    supabase.table("biblia_versiculos").delete().gt("capitulo", 0).execute()
    supabase.table("biblia_livros").delete().gt("ordem", 0).execute()
    print("  ✔ tabelas limpas")


def importar_livros(livros: list[dict]) -> dict[str, int]:
    """Insere os 66 livros e retorna mapa {abreviacao: id}."""
    print(f"→ Importando {len(livros)} livros...")
    resposta = (
        supabase.table("biblia_livros")
        .upsert(livros, on_conflict="abreviacao")
        .execute()
    )
    print(f"  ✔ {len(resposta.data)} livros gravados")

    # Recarrega para pegar os IDs gerados
    todos = supabase.table("biblia_livros").select("id, abreviacao").execute()
    return {item["abreviacao"]: item["id"] for item in todos.data}


def importar_versiculos(mapa_livros: dict[str, int]) -> None:
    """Insere todos os versiculos em lotes."""
    with open(ARQUIVO_JSON, "r", encoding="utf-8-sig") as fp:
        dados = json.load(fp)

    registros: list[dict] = []
    for livro in dados:
        livro_id = mapa_livros[livro["abbrev"]]
        for indice_cap, capitulo in enumerate(livro["chapters"], start=1):
            for indice_vers, texto in enumerate(capitulo, start=1):
                registros.append(
                    {
                        "livro_id": livro_id,
                        "capitulo": indice_cap,
                        "versiculo": indice_vers,
                        "texto": texto,
                    }
                )

    total = len(registros)
    print(f"→ Importando {total} versiculos em lotes de {LOTE_VERSICULOS}...")

    enviados = 0
    for inicio in range(0, total, LOTE_VERSICULOS):
        lote = registros[inicio : inicio + LOTE_VERSICULOS]
        resp = (
            supabase.table("biblia_versiculos")
            .upsert(lote, on_conflict="livro_id,capitulo,versiculo")
            .execute()
        )
        if not resp.data:
            print(f"  ✘ falha no lote começando em {inicio}")
            continue
        enviados += len(resp.data)
        if enviados % 5000 == 0 or enviados == total:
            print(f"  ✔ {enviados}/{total}")

    print(f"→ Concluído: {enviados} versiculos gravados")


def main() -> None:
    if not ARQUIVO_JSON.exists():
        print(f"✘ Arquivo não encontrado: {ARQUIVO_JSON}")
        print("  Baixe primeiro:")
        print(
            "  curl -L -o seeds/biblia_acf.json "
            "https://raw.githubusercontent.com/thiagobodruk/biblia/master/json/acf.json"
        )
        sys.exit(1)

    if "--reset" in sys.argv:
        resetar_tabelas()

    livros = carregar_livros()
    print(f"→ {len(livros)} livros carregados do JSON")

    mapa_livros = importar_livros(livros)
    importar_versiculos(mapa_livros)

    resp = (
        supabase.table("biblia_versiculos")
        .select("id", count="exact")
        .limit(1)
        .execute()
    )
    print(f"→ Total no banco: {resp.count} versiculos")


if __name__ == "__main__":
    main()
