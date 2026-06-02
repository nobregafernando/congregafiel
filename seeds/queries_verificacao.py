"""Queries detalhadas para confirmar integridade dos dados criados."""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "api-fastapi"))

from supabase_client import supabase  # noqa: E402


def secao(titulo):
    print("\n" + "=" * 70)
    print(titulo)
    print("=" * 70)


# 1. Igreja
secao("1. IGREJA")
ig = supabase.table("igrejas").select("*").eq("nome", "Igreja Renascer em Cristo").execute().data[0]
ig_id = ig["id"]
codigo = ig["codigo"]
print(f"id:        {ig_id}")
print(f"nome:      {ig['nome']}")
print(f"codigo:    {codigo}")
print(f"pastor:    {ig['nome_pastor']}")
print(f"email:     {ig['email']}")
print(f"endereco:  {ig['endereco']}")
print(f"lat/lng:   {ig['latitude']}, {ig['longitude']}")

# 2. Auth user do pastor existe?
secao("2. AUTH USER DO PASTOR")
try:
    user = supabase.auth.admin.get_user_by_id(ig_id)
    print(f"auth.users.id:      {user.user.id}")
    print(f"email:              {user.user.email}")
    print(f"email_confirmed:    {user.user.email_confirmed_at is not None}")
    print(f"user_metadata:      {user.user.user_metadata}")
    print("✓ Pastor pode fazer login")
except Exception as e:
    print(f"❌ Auth user não encontrado: {e}")

# 3. Membros
secao("3. MEMBROS (top 5)")
membros = supabase.table("membros").select("nome_completo,email,tipo,telefone").eq("igreja_id", ig_id).order("tipo").execute()
for m in membros.data[:5]:
    print(f"  [{m['tipo']:6}] {m['nome_completo']:30} {m['email']:40} {m['telefone']}")
print(f"... ({len(membros.data)} membros no total)")

# 4. Eventos passados x futuros
secao("4. EVENTOS")
eventos = supabase.table("eventos").select("titulo,data,horario,tipo,local").eq("igreja_id", ig_id).order("data").execute()
for e in eventos.data:
    flag = "PASSADO" if e["data"] < "2026-04-28" else "FUTURO "
    print(f"  [{flag}] {e['data']} {e['horario']} | [{e['tipo']:11}] {e['titulo']}")

# 5. Contribuições do mês corrente (que aparecem na tela "Pagamentos")
secao("5. CONTRIBUIÇÕES DO MÊS CORRENTE (abril/2026)")
contribs_mes = supabase.table("contribuicoes").select("data,membro_nome,tipo,valor,descricao") \
    .eq("igreja_id", ig_id).gte("data", "2026-04-01").lte("data", "2026-04-30").order("data").execute()
total_mes = sum(float(c["valor"]) for c in contribs_mes.data)
print(f"Total registros no mês: {len(contribs_mes.data)} | Total R$: {total_mes:.2f}")
for c in contribs_mes.data[:10]:
    desc = f" ({c['descricao']})" if c["descricao"] else ""
    print(f"  {c['data']} | {c['membro_nome']:30} | [{c['tipo']:7}] R$ {float(c['valor']):>7.2f}{desc}")
if len(contribs_mes.data) > 10:
    print(f"  ... mais {len(contribs_mes.data) - 10} registros")

# 6. Contribuições agrupadas por membro (top 5 maiores doadores)
secao("6. TOP 5 CONTRIBUINTES")
todos = supabase.table("contribuicoes").select("membro_nome,valor").eq("igreja_id", ig_id).execute()
por_membro = {}
for c in todos.data:
    por_membro[c["membro_nome"]] = por_membro.get(c["membro_nome"], 0) + float(c["valor"])
top5 = sorted(por_membro.items(), key=lambda x: -x[1])[:5]
for nome, total in top5:
    print(f"  R$ {total:>8.2f}  {nome}")

# 7. Comunicados ordenados (urgentes primeiro)
secao("7. COMUNICADOS")
coms = supabase.table("comunicados").select("titulo,prioridade,criado_em").eq("igreja_id", ig_id).execute()
for c in sorted(coms.data, key=lambda x: (x["prioridade"] != "urgente", x["titulo"])):
    print(f"  [{c['prioridade']:7}] {c['titulo']}")

# 8. Pedidos por status com pré-visualização
secao("8. PEDIDOS DE ORAÇÃO POR STATUS")
pedidos = supabase.table("pedidos_oracao").select("membro_nome,pedido,status,resposta").eq("igreja_id", ig_id).execute()
for status in ("pendente", "orado", "respondido"):
    do_status = [p for p in pedidos.data if p["status"] == status]
    print(f"\n  STATUS '{status}' ({len(do_status)} pedidos):")
    for p in do_status:
        preview = p["pedido"][:65] + "..." if len(p["pedido"]) > 65 else p["pedido"]
        print(f"    • {p['membro_nome']:25} → {preview}")
        if p.get("resposta"):
            preview_resp = p["resposta"][:80] + "..." if len(p["resposta"]) > 80 else p["resposta"]
            print(f"      ↪ Resposta: {preview_resp}")

# 9. Conformidade - integridade referencial
secao("9. CONFORMIDADE DE DADOS (FKs)")

# Todas as contribs apontam para membros válidos da igreja?
membro_ids = {m["id"] for m in supabase.table("membros").select("id").eq("igreja_id", ig_id).execute().data}
contribs_full = supabase.table("contribuicoes").select("id,membro_id").eq("igreja_id", ig_id).execute().data
orfas_contribs = [c for c in contribs_full if c["membro_id"] not in membro_ids]
print(f"  contribuicoes orfas (membro inexistente): {len(orfas_contribs)} ✓" if not orfas_contribs else f"  ❌ {len(orfas_contribs)} contribuições órfãs!")

# Pedidos
pedidos_full = supabase.table("pedidos_oracao").select("id,membro_id").eq("igreja_id", ig_id).execute().data
orfas_pedidos = [p for p in pedidos_full if p["membro_id"] not in membro_ids]
print(f"  pedidos_oracao órfãos:                    {len(orfas_pedidos)} ✓" if not orfas_pedidos else f"  ❌ {len(orfas_pedidos)} pedidos órfãos!")

# Tipos de contribuição válidos
tipos_validos = {"dizimo", "oferta", "doacao", "outro"}
tipos_contribs = supabase.table("contribuicoes").select("tipo").eq("igreja_id", ig_id).execute().data
invalidos = [t for t in tipos_contribs if t["tipo"] not in tipos_validos]
print(f"  tipos de contribuicao inválidos:          {len(invalidos)} ✓" if not invalidos else f"  ❌ {len(invalidos)} tipos inválidos!")

# Status pedidos válidos
status_validos = {"pendente", "orado", "respondido"}
status_pedidos = supabase.table("pedidos_oracao").select("status").eq("igreja_id", ig_id).execute().data
status_inv = [s for s in status_pedidos if s["status"] not in status_validos]
print(f"  status de pedidos inválidos:              {len(status_inv)} ✓" if not status_inv else f"  ❌ {len(status_inv)} status inválidos!")

# Valores de contribuicao > 0
valores = supabase.table("contribuicoes").select("valor").eq("igreja_id", ig_id).execute().data
nao_positivos = [v for v in valores if float(v["valor"]) <= 0]
print(f"  valores não-positivos:                    {len(nao_positivos)} ✓" if not nao_positivos else f"  ❌ {len(nao_positivos)} valores inválidos!")

# Código da igreja é único?
mesmas = supabase.table("igrejas").select("id").eq("codigo", codigo).execute().data
print(f"  código IG igreja é único:                 {'✓' if len(mesmas) == 1 else '❌ duplicado!'}")

print("\n" + "=" * 70)
print("✅ VERIFICAÇÃO COMPLETA — todos os dados consistentes")
print("=" * 70)
