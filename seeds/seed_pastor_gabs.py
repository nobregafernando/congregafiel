"""
Seed de demonstração — Pastor Gabs.

Cria igreja "Igreja Renascer em Cristo" com pastor + 12 fiéis,
eventos passados/futuros, contribuições, comunicados e pedidos de oração.

Uso:
    py seeds/seed_pastor_gabs.py           # popular banco
    py seeds/seed_pastor_gabs.py --reset   # apagar e voltar ao estado anterior
"""

from __future__ import annotations

import random
import re
import sys
from datetime import date, timedelta
from pathlib import Path

# Console Windows usa cp1252 por padrão; força UTF-8 para emojis e setas funcionarem.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Reusa cliente Supabase já configurado em api-fastapi
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "api-fastapi"))

from supabase_client import supabase  # noqa: E402

PASTOR_EMAIL = "pastor.gabs@congregafiel.com"
PASTOR_SENHA = "Demo123!"
PASTOR_NOME = 'Gabriel "Gabs" Ferreira'
IGREJA_NOME = "Igreja Renascer em Cristo"
IGREJA_ENDERECO = "Av. Afonso Pena, 1500, Campo Grande - MS"
IGREJA_LAT = -20.4628
IGREJA_LNG = -54.6156
IGREJA_DESCRICAO = (
    "Comunidade evangélica em Campo Grande/MS, dedicada à pregação da Palavra, "
    "ao acolhimento das famílias e às missões locais."
)

SENHA_PADRAO = "Demo123!"

FIEIS = [
    ("Maria Silva Santos", "(67) 99812-3401"),
    ("João Pedro Oliveira", "(67) 99845-7712"),
    ("Ana Paula Costa", "(67) 99923-4150"),
    ("Carlos Eduardo Souza", "(67) 99711-8823"),
    ("Beatriz Almeida Rocha", "(67) 99634-2207"),
    ("Lucas Gabriel Pereira", "(67) 99588-9011"),
    ("Juliana Ferreira Lima", "(67) 99476-3358"),
    ("Rafael Mendes Carvalho", "(67) 99362-7790"),
    ("Patrícia Gomes Ribeiro", "(67) 99250-1144"),
    ("Bruno Henrique Martins", "(67) 99135-6628"),
    ("Camila Rodrigues Dias", "(67) 99019-4475"),
    ("Fernando Augusto Nunes", "(67) 98902-3389"),
]

HOJE = date(2026, 4, 28)

EVENTOS = [
    # Passados
    {
        "titulo": "Culto de Adoração Especial",
        "data": "2026-02-14",
        "horario": "19:00",
        "local": "Templo Principal",
        "tipo": "culto",
        "descricao": "Noite de louvor e adoração, com participação do ministério de música.",
    },
    {
        "titulo": "Conferência da Família",
        "data": "2026-03-08",
        "horario": "09:00",
        "local": "Auditório Central",
        "tipo": "conferencia",
        "descricao": "Três palestras sobre relacionamento, criação de filhos e finanças à luz da Bíblia.",
    },
    {
        "titulo": "Estudo Bíblico: Romanos 8",
        "data": "2026-03-22",
        "horario": "20:00",
        "local": "Sala de Estudos",
        "tipo": "estudo",
        "descricao": "Mergulho profundo no capítulo 8 da carta de Paulo aos Romanos.",
    },
    {
        "titulo": "Páscoa: Celebração da Ressurreição",
        "data": "2026-04-12",
        "horario": "10:00",
        "local": "Templo Principal",
        "tipo": "especial",
        "descricao": "Culto especial de Páscoa com encenação e ceia comunitária.",
    },
    # Futuros
    {
        "titulo": "Culto de Domingo",
        "data": "2026-05-04",
        "horario": "10:00",
        "local": "Templo Principal",
        "tipo": "culto",
        "descricao": "Culto matinal de domingo com pregação do Pastor Gabs.",
    },
    {
        "titulo": "Retiro de Jovens",
        "data": "2026-05-17",
        "horario": "08:00",
        "local": "Chácara Recanto da Paz - Sidrolândia/MS",
        "tipo": "especial",
        "descricao": "Fim de semana de comunhão, esportes e estudos bíblicos para a juventude.",
    },
    {
        "titulo": "Estudo Bíblico: O Sermão do Monte",
        "data": "2026-05-25",
        "horario": "20:00",
        "local": "Sala de Estudos",
        "tipo": "estudo",
        "descricao": "Início da série sobre Mateus 5 a 7 - O Sermão do Monte.",
    },
    {
        "titulo": "Conferência de Missões",
        "data": "2026-06-15",
        "horario": "19:30",
        "local": "Auditório Central",
        "tipo": "conferencia",
        "descricao": "Missionários convidados compartilham experiências de campo na América do Sul.",
    },
]

COMUNICADOS = [
    {
        "titulo": "Cancelamento do culto de quarta-feira",
        "conteudo": (
            "Devido às fortes chuvas previstas para esta semana, o culto de quarta-feira (30/04) "
            "está cancelado. Nos reencontramos no domingo. Que Deus abençoe!"
        ),
        "prioridade": "urgente",
    },
    {
        "titulo": "Reunião extraordinária da liderança",
        "conteudo": (
            "Convocação para todos os líderes de ministério: reunião dia 02/05 às 19h, "
            "no templo. Pauta: planejamento do segundo semestre."
        ),
        "prioridade": "urgente",
    },
    {
        "titulo": "Inscrições abertas para o Retiro de Jovens",
        "conteudo": (
            "Inscrições abertas até dia 10/05 na secretaria. Valor: R$ 180,00 com transporte, "
            "alimentação e hospedagem inclusos. Vagas limitadas!"
        ),
        "prioridade": "normal",
    },
    {
        "titulo": "Mudança no horário do estudo bíblico",
        "conteudo": (
            "A partir de maio, o estudo bíblico de quarta-feira passa a começar às 20h "
            "(em vez de 19h30). Pedimos a compreensão de todos."
        ),
        "prioridade": "normal",
    },
    {
        "titulo": "Campanha de arrecadação de alimentos",
        "conteudo": (
            "Estamos arrecadando alimentos não perecíveis para famílias em vulnerabilidade. "
            "Traga sua doação até dia 31/05 e deixe na recepção. Toda contribuição importa."
        ),
        "prioridade": "normal",
    },
    {
        "titulo": "Aniversário da igreja - 15 anos",
        "conteudo": (
            "Em junho celebramos 15 anos de Igreja Renascer em Cristo! Programação especial "
            "ao longo do mês. Em breve mais detalhes."
        ),
        "prioridade": "normal",
    },
]

PEDIDOS_PENDENTES = [
    "Peço oração pela saúde da minha mãe, que está internada para cirurgia na próxima semana.",
    "Estou desempregado há três meses. Peço oração pela direção de Deus em uma nova oportunidade.",
    "Minha filha adolescente está passando por um momento difícil na escola. Peço oração pela paz dela.",
    "Vou fazer uma viagem missionária no próximo mês. Orem pelos preparativos e pela proteção.",
    "Tenho enfrentado ansiedade nos últimos tempos. Peço oração pela paz de espírito.",
]

PEDIDOS_ORADO = [
    "Meu marido começou um tratamento contra dependência. Peço oração pela perseverança dele.",
    "Minha avó está com câncer em estágio avançado. Peço oração para que Deus a console e à família.",
    "Estamos tentando engravidar há dois anos. Peço oração pela vida que desejamos receber.",
    "Tenho uma entrevista importante de emprego semana que vem. Peço oração por sabedoria.",
    "Meu irmão se afastou da igreja há anos. Peço oração pelo retorno dele à fé.",
]

PEDIDOS_RESPONDIDOS = [
    (
        "Estava em conflito sério com minha esposa. Peço oração pela restauração do nosso casamento.",
        "Querido irmão, estamos orando junto com você. Lembre-se de Eclesiastes 4:9-10: "
        "\"Melhor é serem dois do que um... porque se um cair, o outro levanta o seu companheiro\". "
        "Procure também o ministério de casais aos sábados. Estamos com vocês.",
    ),
    (
        "Minha empresa está passando por dificuldades financeiras. Tenho medo de fechar.",
        "Querida irmã, Filipenses 4:6-7 nos lembra: \"Não andeis ansiosos por coisa alguma; "
        "antes em tudo sejam os vossos pedidos conhecidos diante de Deus pela oração\". "
        "Vamos orar juntos e, se quiser, conversar pessoalmente sobre como a igreja pode te apoiar.",
    ),
    (
        "Estou com depressão profunda e pensamentos ruins. Não sei a quem recorrer.",
        "Irmão, sua dor é real e Deus se importa. Salmos 34:18 diz: \"Perto está o Senhor "
        "dos que têm o coração quebrantado\". Por favor, me procure pessoalmente esta semana - "
        "vamos buscar juntos acompanhamento profissional e espiritual.",
    ),
    (
        "Agradeço a Deus pela cura do meu pai! Estávamos orando há meses por isso.",
        "Glória a Deus! Que essa vitória fortaleça a fé de toda a família. \"Bendize, ó minha "
        "alma, ao Senhor, e não te esqueças de nenhum de seus benefícios\" (Salmos 103:2). "
        "Vamos celebrar juntos no próximo culto!",
    ),
    (
        "Minha filha pequena está com uma doença rara. Os médicos não dão muita esperança.",
        "Irmã, nossas orações estão com vocês. \"O Senhor é o meu pastor; nada me faltará\" "
        "(Salmos 23:1). Convocaremos um momento especial de oração na próxima quarta. "
        "Conte com a família da igreja para tudo o que precisarem.",
    ),
]

# -----------------------------------------------------------------
# Utilitários
# -----------------------------------------------------------------


def gerar_codigo_igreja(nome_igreja: str) -> str:
    """2 letras + 4 dígitos. Mesmo padrão de api-fastapi/servidor.py:45."""
    letras = re.sub(r"[^A-Za-z]", "", nome_igreja).upper()
    prefixo = letras[:2] if len(letras) >= 2 else "CF"
    sufixo = random.randint(1000, 9999)
    return f"{prefixo}{sufixo}"


def email_do_fiel(nome_completo: str) -> str:
    """Gera email a partir do nome completo: 'Maria Silva Santos' -> 'maria.silva@congregafiel.com'."""
    partes = nome_completo.lower().split()
    primeiro = re.sub(r"[^a-z]", "", _sem_acento(partes[0]))
    segundo = re.sub(r"[^a-z]", "", _sem_acento(partes[1])) if len(partes) > 1 else ""
    return f"{primeiro}.{segundo}@congregafiel.com"


def _sem_acento(texto: str) -> str:
    mapa = str.maketrans(
        "áàãâäéèêëíìîïóòõôöúùûüçñÁÀÃÂÄÉÈÊËÍÌÎÏÓÒÕÔÖÚÙÛÜÇÑ",
        "aaaaaeeeeiiiiooooouuuucnAAAAAEEEEIIIIOOOOOUUUUCN",
    )
    return texto.translate(mapa)


def detectar_colunas_pedidos() -> set[str]:
    """
    Tenta inserir um SELECT 'resposta' em pedidos_oracao para detectar se a coluna existe.
    Retorna o conjunto de colunas opcionais detectadas.
    """
    colunas = set()
    for col in ("resposta", "respondido_em"):
        try:
            supabase.table("pedidos_oracao").select(col).limit(1).execute()
            colunas.add(col)
        except Exception:
            pass
    return colunas


def igreja_ja_existe() -> dict | None:
    """Retorna a igreja Pastor Gabs se já existe, senão None."""
    resp = supabase.table("igrejas").select("*").eq("nome", IGREJA_NOME).execute()
    return resp.data[0] if resp.data else None


# -----------------------------------------------------------------
# Reset
# -----------------------------------------------------------------


def comando_reset() -> int:
    igreja = igreja_ja_existe()
    if not igreja:
        print("Nada a apagar — a igreja Pastor Gabs não existe no banco.")
        return 0

    print(f"\nVou apagar a igreja '{igreja['nome']}' (código: {igreja['codigo']})")
    print("Isso vai remover (CASCADE):")
    print("  - todos os membros (incluindo o pastor)")
    print("  - todos os eventos, contribuições, comunicados e pedidos")
    print("  - todos os usuários correspondentes em auth.users\n")
    confirma = input("Tem certeza? Digite 'SIM' para confirmar: ").strip()
    if confirma != "SIM":
        print("Cancelado.")
        return 1

    membros = supabase.table("membros").select("id").eq("igreja_id", igreja["id"]).execute()
    auth_ids = [m["id"] for m in membros.data]

    print(f"\nApagando igreja (CASCADE remove {len(auth_ids)} membros + dados relacionados)...")
    supabase.table("igrejas").delete().eq("id", igreja["id"]).execute()

    print(f"Apagando {len(auth_ids)} usuários do auth.users...")
    apagados = 0
    for uid in auth_ids:
        try:
            supabase.auth.admin.delete_user(uid)
            apagados += 1
        except Exception as exc:
            print(f"  ⚠ falha ao apagar auth user {uid}: {exc}")

    print(f"\n✅ Reset completo. {apagados}/{len(auth_ids)} auth users removidos.")
    return 0


# -----------------------------------------------------------------
# Seed
# -----------------------------------------------------------------


def comando_seed() -> int:
    if igreja_ja_existe():
        print(
            "❌ A igreja 'Igreja Renascer em Cristo' já existe no banco.\n"
            "Use 'py seeds/seed_pastor_gabs.py --reset' para apagar antes de re-popular."
        )
        return 1

    colunas_pedidos = detectar_colunas_pedidos()
    print(f"Colunas opcionais detectadas em pedidos_oracao: {sorted(colunas_pedidos) or 'nenhuma'}")

    # 1. Pastor: auth user
    print("\n→ Criando auth user do pastor...")
    pastor_resp = supabase.auth.admin.create_user(
        {
            "email": PASTOR_EMAIL,
            "password": PASTOR_SENHA,
            "email_confirm": True,
            "user_metadata": {"tipo": "igreja", "nome": PASTOR_NOME},
        }
    )
    pastor_id = pastor_resp.user.id
    print(f"  pastor_id={pastor_id}")

    # 2. Igreja
    codigo = gerar_codigo_igreja(IGREJA_NOME)
    print(f"→ Criando igreja (código: {codigo})...")
    try:
        for tentativa in range(5):
            try:
                igreja_resp = (
                    supabase.table("igrejas")
                    .insert(
                        {
                            "id": pastor_id,
                            "nome": IGREJA_NOME,
                            "nome_pastor": PASTOR_NOME,
                            "email": PASTOR_EMAIL,
                            "endereco": IGREJA_ENDERECO,
                            "descricao": IGREJA_DESCRICAO,
                            "codigo": codigo,
                            "latitude": IGREJA_LAT,
                            "longitude": IGREJA_LNG,
                        }
                    )
                    .execute()
                )
                igreja = igreja_resp.data[0]
                break
            except Exception as exc:
                if "codigo" in str(exc).lower() and "duplicate" in str(exc).lower():
                    codigo = gerar_codigo_igreja(IGREJA_NOME)
                    continue
                raise
        else:
            raise RuntimeError("Não foi possível gerar código único para a igreja após 5 tentativas")
    except Exception as exc:
        print(f"  ❌ falha ao criar igreja: {exc}")
        print("  → revertendo auth user do pastor...")
        supabase.auth.admin.delete_user(pastor_id)
        return 1

    igreja_id = igreja["id"]

    # 3. Pastor como membro
    print("→ Criando registro do pastor em membros...")
    supabase.table("membros").insert(
        {
            "id": pastor_id,
            "nome_completo": PASTOR_NOME,
            "email": PASTOR_EMAIL,
            "telefone": "(67) 99988-7700",
            "tipo": "pastor",
            "igreja_id": igreja_id,
            "codigo_igreja": codigo,
        }
    ).execute()

    # 4. Fiéis
    print(f"→ Criando {len(FIEIS)} fiéis...")
    fieis_criados: list[dict] = []
    for nome, telefone in FIEIS:
        email = email_do_fiel(nome)
        try:
            auth_resp = supabase.auth.admin.create_user(
                {
                    "email": email,
                    "password": SENHA_PADRAO,
                    "email_confirm": True,
                    "user_metadata": {"tipo": "membro", "nome": nome},
                }
            )
            uid = auth_resp.user.id
            supabase.table("membros").insert(
                {
                    "id": uid,
                    "nome_completo": nome,
                    "email": email,
                    "telefone": telefone,
                    "tipo": "membro",
                    "igreja_id": igreja_id,
                    "codigo_igreja": codigo,
                }
            ).execute()
            fieis_criados.append({"id": uid, "nome": nome, "email": email})
            print(f"  ✓ {nome} ({email})")
        except Exception as exc:
            print(f"  ⚠ falha em {nome}: {exc}")

    if not fieis_criados:
        print("❌ Nenhum fiel criado. Abortando.")
        return 1

    # 5. Eventos
    print(f"\n→ Inserindo {len(EVENTOS)} eventos...")
    for ev in EVENTOS:
        supabase.table("eventos").insert({**ev, "igreja_id": igreja_id}).execute()

    # 6. Contribuições
    print("→ Inserindo contribuições...")
    contribs = _gerar_contribuicoes(fieis_criados, igreja_id)
    for c in contribs:
        supabase.table("contribuicoes").insert(c).execute()
    print(f"  {len(contribs)} contribuições inseridas")

    # 7. Comunicados
    print(f"→ Inserindo {len(COMUNICADOS)} comunicados...")
    for c in COMUNICADOS:
        supabase.table("comunicados").insert({**c, "igreja_id": igreja_id}).execute()

    # 8. Pedidos de oração
    print("→ Inserindo pedidos de oração...")
    pedidos = _gerar_pedidos(fieis_criados, igreja_id, colunas_pedidos)
    for p in pedidos:
        supabase.table("pedidos_oracao").insert(p).execute()
    print(f"  {len(pedidos)} pedidos inseridos (5 pendente, 5 orado, 5 respondido)")

    # 9. Resumo
    print("\n" + "=" * 64)
    print("✅ Seed concluído com sucesso")
    print("=" * 64)
    print(f"Igreja:        {IGREJA_NOME}")
    print(f"Código:        {codigo}")
    print(f"\nLogin do Pastor:")
    print(f"  email: {PASTOR_EMAIL}")
    print(f"  senha: {PASTOR_SENHA}")
    print(f"\nLogin dos fiéis (senha: {SENHA_PADRAO}):")
    for f in fieis_criados:
        print(f"  {f['email']}")
    print("\nRegistros criados:")
    print(f"  igrejas:         1")
    print(f"  membros:         {1 + len(fieis_criados)} (1 pastor + {len(fieis_criados)} fiéis)")
    print(f"  eventos:         {len(EVENTOS)} ({sum(1 for e in EVENTOS if e['data'] < HOJE.isoformat())} passados, {sum(1 for e in EVENTOS if e['data'] >= HOJE.isoformat())} futuros)")
    print(f"  contribuicoes:   {len(contribs)}")
    print(f"  comunicados:     {len(COMUNICADOS)}")
    print(f"  pedidos_oracao:  {len(pedidos)}")
    print("\nApp: https://congregafiel.web.app")
    print("Para reverter: py seeds/seed_pastor_gabs.py --reset")
    return 0


def _gerar_contribuicoes(fieis: list[dict], igreja_id: str) -> list[dict]:
    """
    ~30 contribuições distribuídas:
      - ~15 dízimos (R$ 100/150/200/300/500)
      - ~10 ofertas (R$ 30/50/75/100)
      - ~3 doações (R$ 200/500 com descrição)
      - ~2 outros (R$ 80 com descrição)
    Datas concentradas no mês corrente (~50%) + meses anteriores.
    """
    rng = random.Random(42)  # determinístico
    contribs: list[dict] = []

    # Dízimos (15)
    for i in range(15):
        fiel = rng.choice(fieis)
        valor = rng.choice([100.00, 150.00, 200.00, 300.00, 500.00])
        contribs.append(
            {
                "membro_id": fiel["id"],
                "membro_nome": fiel["nome"],
                "igreja_id": igreja_id,
                "tipo": "dizimo",
                "valor": valor,
                "data": _data_aleatoria(rng, peso_mes_atual=0.5).isoformat(),
                "descricao": "",
            }
        )

    # Ofertas (10)
    for i in range(10):
        fiel = rng.choice(fieis)
        valor = rng.choice([30.00, 50.00, 75.00, 100.00])
        contribs.append(
            {
                "membro_id": fiel["id"],
                "membro_nome": fiel["nome"],
                "igreja_id": igreja_id,
                "tipo": "oferta",
                "valor": valor,
                "data": _data_aleatoria(rng, peso_mes_atual=0.5).isoformat(),
                "descricao": "",
            }
        )

    # Doações (3)
    descricoes_doacao = ["Construção do templo", "Ação social", "Construção do templo"]
    for i in range(3):
        fiel = rng.choice(fieis)
        valor = rng.choice([200.00, 500.00])
        contribs.append(
            {
                "membro_id": fiel["id"],
                "membro_nome": fiel["nome"],
                "igreja_id": igreja_id,
                "tipo": "doacao",
                "valor": valor,
                "data": _data_aleatoria(rng, peso_mes_atual=0.4).isoformat(),
                "descricao": descricoes_doacao[i],
            }
        )

    # Outros (2)
    for i in range(2):
        fiel = rng.choice(fieis)
        contribs.append(
            {
                "membro_id": fiel["id"],
                "membro_nome": fiel["nome"],
                "igreja_id": igreja_id,
                "tipo": "outro",
                "valor": 80.00,
                "data": _data_aleatoria(rng, peso_mes_atual=0.3).isoformat(),
                "descricao": "Missões",
            }
        )

    return contribs


def _data_aleatoria(rng: random.Random, peso_mes_atual: float = 0.5) -> date:
    """Retorna data aleatória: alta probabilidade no mês corrente, resto até 90 dias atrás."""
    if rng.random() < peso_mes_atual:
        # Mês atual (abril 2026): dia 1 a 28
        return date(HOJE.year, HOJE.month, rng.randint(1, HOJE.day))
    # Últimos 90 dias (excluindo o mês atual)
    dias_atras = rng.randint(30, 90)
    return HOJE - timedelta(days=dias_atras)


def _gerar_pedidos(fieis: list[dict], igreja_id: str, colunas_extras: set[str]) -> list[dict]:
    """15 pedidos: 5 pendente, 5 orado, 5 respondido (com resposta se a coluna existir)."""
    rng = random.Random(7)
    pedidos: list[dict] = []

    fieis_embaralhados = fieis.copy()
    rng.shuffle(fieis_embaralhados)
    pool = (fieis_embaralhados * 2)[:15]  # 15 pedidos, fiéis se repetem

    idx = 0
    for texto in PEDIDOS_PENDENTES:
        f = pool[idx]
        pedidos.append(
            {
                "membro_id": f["id"],
                "membro_nome": f["nome"],
                "igreja_id": igreja_id,
                "pedido": texto,
                "status": "pendente",
            }
        )
        idx += 1

    for texto in PEDIDOS_ORADO:
        f = pool[idx]
        pedidos.append(
            {
                "membro_id": f["id"],
                "membro_nome": f["nome"],
                "igreja_id": igreja_id,
                "pedido": texto,
                "status": "orado",
            }
        )
        idx += 1

    for texto, resposta in PEDIDOS_RESPONDIDOS:
        f = pool[idx]
        registro = {
            "membro_id": f["id"],
            "membro_nome": f["nome"],
            "igreja_id": igreja_id,
            "pedido": texto,
            "status": "respondido",
        }
        if "resposta" in colunas_extras:
            registro["resposta"] = resposta
        if "respondido_em" in colunas_extras:
            registro["respondido_em"] = "now()"
        pedidos.append(registro)
        idx += 1

    return pedidos


# -----------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------


def main() -> int:
    if "--reset" in sys.argv:
        return comando_reset()
    return comando_seed()


if __name__ == "__main__":
    sys.exit(main())
