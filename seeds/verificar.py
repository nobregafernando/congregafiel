"""Verifica contagens dos dados criados pelo seed_pastor_gabs."""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "api-fastapi"))

from supabase_client import supabase  # noqa: E402

igreja = supabase.table("igrejas").select("*").eq("nome", "Igreja Renascer em Cristo").execute()
if not igreja.data:
    print("❌ Igreja não encontrada")
    sys.exit(1)
ig = igreja.data[0]
ig_id = ig["id"]

print(f"Igreja: {ig['nome']} (código: {ig['codigo']})")
print(f"  endereço: {ig['endereco']}")
print(f"  pastor:   {ig['nome_pastor']}\n")

membros = supabase.table("membros").select("nome_completo,tipo").eq("igreja_id", ig_id).execute()
pastores = [m for m in membros.data if m["tipo"] == "pastor"]
fieis = [m for m in membros.data if m["tipo"] == "membro"]
print(f"membros:        {len(membros.data)} ({len(pastores)} pastor, {len(fieis)} membros)")

eventos = supabase.table("eventos").select("titulo,data,tipo").eq("igreja_id", ig_id).execute()
hoje = "2026-04-28"
passados = [e for e in eventos.data if e["data"] < hoje]
futuros = [e for e in eventos.data if e["data"] >= hoje]
print(f"eventos:        {len(eventos.data)} ({len(passados)} passados, {len(futuros)} futuros)")
tipos = {}
for e in eventos.data:
    tipos[e["tipo"]] = tipos.get(e["tipo"], 0) + 1
print(f"                tipos: {tipos}")

contribs = supabase.table("contribuicoes").select("tipo,valor").eq("igreja_id", ig_id).execute()
total = sum(float(c["valor"]) for c in contribs.data)
por_tipo = {}
for c in contribs.data:
    por_tipo.setdefault(c["tipo"], {"qtd": 0, "total": 0.0})
    por_tipo[c["tipo"]]["qtd"] += 1
    por_tipo[c["tipo"]]["total"] += float(c["valor"])
print(f"contribuicoes:  {len(contribs.data)} (total: R$ {total:.2f})")
for tp, d in por_tipo.items():
    print(f"                {tp}: {d['qtd']} contribuições, R$ {d['total']:.2f}")

comunicados = supabase.table("comunicados").select("prioridade").eq("igreja_id", ig_id).execute()
urgentes = sum(1 for c in comunicados.data if c["prioridade"] == "urgente")
normais = sum(1 for c in comunicados.data if c["prioridade"] == "normal")
print(f"comunicados:    {len(comunicados.data)} ({urgentes} urgentes, {normais} normais)")

pedidos = supabase.table("pedidos_oracao").select("status,resposta").eq("igreja_id", ig_id).execute()
por_status = {}
com_resposta = 0
for p in pedidos.data:
    por_status[p["status"]] = por_status.get(p["status"], 0) + 1
    if p.get("resposta"):
        com_resposta += 1
print(f"pedidos_oracao: {len(pedidos.data)} {por_status} ({com_resposta} com resposta preenchida)")
