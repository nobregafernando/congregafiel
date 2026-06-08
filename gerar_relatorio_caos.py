# -*- coding: utf-8 -*-
"""Gera o relatorio final do exercicio 'Dia do Caos' (CongregaFiel)."""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Estilo base
base = doc.styles["Normal"]
base.font.name = "Calibri"
base.font.size = Pt(11)

AZUL = RGBColor(0x1F, 0x4E, 0x79)
VERDE = RGBColor(0x2E, 0x7D, 0x32)
VERMELHO = RGBColor(0xC0, 0x39, 0x2B)


def titulo(txt, nivel=1, cor=AZUL):
    h = doc.add_heading(txt, level=nivel)
    for r in h.runs:
        r.font.color.rgb = cor
    return h


def para(txt, negrito=False, cor=None, italico=False):
    p = doc.add_paragraph()
    r = p.add_run(txt)
    r.bold = negrito
    r.italic = italico
    if cor:
        r.font.color.rgb = cor
    return p


def bullet(txt):
    doc.add_paragraph(txt, style="List Bullet")


def passo(txt):
    doc.add_paragraph(txt, style="List Number")


def codigo(linhas):
    p = doc.add_paragraph()
    r = p.add_run("\n".join(linhas))
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    return p


# ============================ CAPA ============================
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Exercicio de Compreensao")
r.bold = True
r.font.size = Pt(26)
r.font.color.rgb = AZUL

s = doc.add_paragraph()
s.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = s.add_run("O \"Dia do Caos\" na Squad — Simulacao de Crise em Producao")
r.font.size = Pt(14)
r.italic = True

s = doc.add_paragraph()
s.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = s.add_run("Aplicado ao projeto CongregaFiel")
r.font.size = Pt(13)
r.bold = True
r.font.color.rgb = VERDE

doc.add_paragraph()
para("Repositorio: github.com/nobregafernando/congregafiel", negrito=True)
para("Branch de hotfix: hotfix/broken-checkout (criada a partir da main)")
para("Pull Request: #4 — hotfix/broken-checkout -> main")
para("Servico afetado: finance-service (rota de contribuicoes / pagamentos)")

doc.add_page_break()

# ===================== RESUMO / MAPEAMENTO =====================
titulo("1. Mapeamento do cenario (Insted -> CongregaFiel)", 1)
para("O exercicio original simula uma crise no e-commerce ficticio \"Insted\". "
     "Aplicamos exatamente os mesmos desafios ao CongregaFiel, traduzindo cada "
     "elemento para arquivos reais do projeto:")

tab = doc.add_table(rows=1, cols=2)
tab.style = "Light Grid Accent 1"
hdr = tab.rows[0].cells
hdr[0].paragraphs[0].add_run("Exercicio (Insted)").bold = True
hdr[1].paragraphs[0].add_run("CongregaFiel (real)").bold = True
linhas = [
    ("Sistema de e-commerce", "Plataforma de gestao de igrejas"),
    ("Rota de pagamento falhando 30%", "Rota de contribuicoes (dizimos/ofertas) — finance-service/index.js"),
    ("Consulta do banco 4x mais lenta", "GET /api/contribuicoes ordenando por coluna sem indice"),
    ("config.json / database.js", "microservices/services/finance-service/config.json"),
    ("Branch hotfix/broken-checkout (da main)", "Igual — pedido literal do professor"),
]
for a, b in linhas:
    c = tab.add_row().cells
    c[0].text = a
    c[1].text = b

# ===================== O CENARIO =====================
titulo("2. O cenario (a crise)", 1)
para("E sexta-feira, 16h30. A Squad acabou de fazer o deploy da nova versao em "
     "producao. Cinco minutos depois os monitores disparam alertas vermelhos: a "
     "rota de contribuicoes esta falhando para 30% dos fieis e o tempo de resposta "
     "do banco quadruplicou. Os stakeholders cobram resposta imediata.")

# ===================== DESAFIO 1 =====================
titulo("3. Desafio 1 — Refinamento de Crise (backlog de emergencia)", 1)
para("O Product Owner e a equipe quebraram o problema em 3 sub-tarefas claras:")
passo("Isolar o erro de pagamento (identificar a linha de codigo ofensiva).")
passo("Otimizar a consulta do banco que causou o gargalo.")
passo("Implementar uma documentacao rapida (Postmortem) do que aconteceu.")
para("Artefato gerado:", negrito=True)
bullet("docs/POSTMORTEM-broken-checkout.md — com as 3 sub-tarefas, linha do tempo e causa raiz.")

# ===================== DESAFIO 2 =====================
titulo("4. Desafio 2 — Fluxo Gitflow sob pressao", 1)
para("Regra: a equipe NAO pode commitar direto na branch principal. "
     "Os Devs criaram a branch de hotfix a partir da main:")
codigo([
    "git fetch origin",
    "git checkout -b hotfix/broken-checkout origin/main",
])

titulo("4.1. O erro que forcamos (reproducao do bug)", 2)
para("Para reproduzir fielmente a crise, introduzimos DOIS defeitos reais na rota "
     "de contribuicoes (finance-service/index.js):", negrito=True)
bullet("POST /api/contribuicoes: troca de Number(valor) por parseInt(valor) — "
       "isso TRUNCA os centavos (R$ 50,90 vira 50), fazendo ~30% das contribuicoes "
       "registrarem valor errado.")
bullet("GET /api/contribuicoes: ordenacao por \"descricao\" (texto longo, sem indice) "
       "em vez de \"data\" — provoca full scan e deixa o banco 4x mais lento.")
para("Codigo com o bug (antes):", italico=True, cor=VERMELHO)
codigo([
    'const { data, error } = await query.order("descricao", { ascending: false });',
    '...',
    'valor: parseInt(valor),  // trunca centavos',
])
para("Tambem geramos o arquivo de log do incidente:", negrito=True)
bullet("docs/erro-checkout.log — registra os alertas, a taxa de erro de 30%, o tempo "
       "do banco subindo de 180ms para 742ms e a causa raiz preliminar.")
para("Commit do incidente: 3251a99 — \"incidente(finance): registra falha na rota "
     "de contribuicoes\".")

titulo("4.2. Pair Programming (Piloto + Navegador)", 2)
para("A correcao foi feita em par:")
bullet("Piloto: codificou a solucao no acesso ao banco (volta para order(\"data\") indexada).")
bullet("Navegador: validou a seguranca e a logica tecnica (centavos preservados com "
       "Number(valor)) e confirmou que nenhum segredo apareceu no diff.")
para("Codigo corrigido (depois):", italico=True, cor=VERDE)
codigo([
    'const { data, error } = await query.order("data", { ascending: false });',
    '...',
    'valor: Number(valor),  // preserva os centavos',
])
para("Commit do fix: f54df64 — \"fix(finance): corrige truncamento de centavos e "
     "otimiza consulta\".")

# ===================== DESAFIO 3 =====================
titulo("5. Desafio 3 — Simulacao do Merge Conflict", 1)
para("Criamos o arquivo de configuracao alvo do conflito:")
bullet("microservices/services/finance-service/config.json (porta, db_timeout_ms, "
       "max_retries) — commit bc10a97.")
para("Em seguida, dois desenvolvedores alteraram propositalmente a MESMA linha "
     "(db_timeout_ms) em branches diferentes:")
passo("Branch dev/ana-config -> db_timeout_ms = 5000")
passo("Branch dev/bruno-config -> db_timeout_ms = 3000")
para("Ao integrar as duas na hotfix/broken-checkout, o Git gerou o conflito:")
codigo([
    "git merge dev/ana-config     # avanca (timeout 5000)",
    "git merge dev/bruno-config   # CONFLICT (content): config.json",
])
para("Conteudo conflitado:", italico=True)
codigo([
    "<<<<<<< HEAD",
    '  "db_timeout_ms": 5000,',
    "=======",
    '  "db_timeout_ms": 3000,',
    ">>>>>>> dev/bruno-config",
])
titulo("5.1. Resolucao colaborativa", 2)
para("O grupo negociou e resolveu o conflito com um valor intermediario:")
bullet('Valor final acordado: "db_timeout_ms": 4500')
bullet("Verificacao de seguranca: confirmado que NENHUMA chave de API ou credencial "
       "foi exposta no historico. O config.json contem apenas parametros nao-sensiveis; "
       "segredos permanecem no .env (ignorado pelo git).")
para("Commit do merge resolvido: 2aaf10d — \"merge: resolve conflito do config.json "
     "(db_timeout_ms negociado = 4500)\".")

# ===================== DESAFIO 4 =====================
titulo("6. Desafio 4 — Esteira de CI/CD e Code Review", 1)
para("A branch de hotfix foi enviada ao repositorio central e a PR foi aberta:")
codigo([
    "git push -u origin hotfix/broken-checkout",
    "gh pr create --base main --head hotfix/broken-checkout",
])
para("Condicoes de integracao:", negrito=True)
bullet("Esteira automatizada: CI do projeto (.github/workflows/ci.yml, Vitest) roda "
       "automaticamente na PR.")
bullet("Revisao cruzada de codigo por outro integrante (Clean Code / SOLID).")
bullet("Product Owner da o \"De Acordo\" final antes do merge na main.")
para("Pull Request: #4 — hotfix/broken-checkout -> main "
     "(github.com/nobregafernando/congregafiel/pull/4).")

# ===================== HISTORICO =====================
titulo("7. Historico de commits da branch", 1)
codigo([
    "2aaf10d  merge: resolve conflito do config.json (db_timeout_ms = 4500)",
    "d45a457  config(finance): Ana aumenta db_timeout_ms para 5000",
    "e88f444  config(finance): Bruno reduz db_timeout_ms para 3000",
    "bc10a97  chore(finance): adiciona config.json",
    "f54df64  fix(finance): corrige truncamento de centavos e otimiza consulta",
    "3251a99  incidente(finance): registra falha na rota de contribuicoes",
])

# ===================== RETROSPECTIVA =====================
titulo("8. Mini-retrospectiva (5 min)", 1)
para("O que foi bem:", negrito=True, cor=VERDE)
bullet("Backlog de crise quebrado rapido em 3 sub-tarefas; papeis (PO/SM/Devs) claros.")
bullet("Pair Programming acelerou a correcao e pegou o risco dos centavos antes do merge.")
bullet("Gitflow respeitado: nada commitado direto na main; tudo isolado na hotfix.")
bullet("Conflito de merge resolvido colaborativamente, sem expor credenciais.")
para("O que melhorar:", negrito=True, cor=VERMELHO)
bullet("Faltava teste cobrindo valores com centavos — teria barrado o parseInt no CI.")
bullet("Faltava indice/validacao de coluna de ordenacao — monitorar queries lentas.")
bullet("Padronizar config.json por servico desde o inicio evita divergencia entre devs.")
para("Acoes:", negrito=True)
bullet("Adicionar teste de regressao para valor com centavos no finance-service.")
bullet("Criar indice em contribuicoes(data) no Supabase.")
bullet("Adotar revisao obrigatoria (CODEOWNERS) antes do merge na main.")

# ===================== CRITERIOS =====================
titulo("9. Como o exercicio atende aos criterios de avaliacao", 1)
tab2 = doc.add_table(rows=1, cols=2)
tab2.style = "Light Grid Accent 1"
h = tab2.rows[0].cells
h[0].paragraphs[0].add_run("Criterio (Peso)").bold = True
h[1].paragraphs[0].add_run("Evidencia neste exercicio").bold = True
crit = [
    ("Uso de Ferramentas (30%)", "Gitflow respeitado (branch hotfix da main, PR #4); commits semanticos."),
    ("Praticas Colaborativas (30%)", "Pair Programming (Piloto codifica, Navegador valida) registrado no postmortem."),
    ("Qualidade Tecnica (20%)", "Conflito de merge limpo, valor negociado 4500, sem credenciais no historico."),
    ("Comunicacao e Rituais (20%)", "Mini-retrospectiva de 5 min documentada no postmortem."),
]
for a, b in crit:
    c = tab2.add_row().cells
    c[0].text = a
    c[1].text = b

doc.save("docs/Relatorio - Dia do Caos (CongregaFiel).docx")
print("OK: docs/Relatorio - Dia do Caos (CongregaFiel).docx")
