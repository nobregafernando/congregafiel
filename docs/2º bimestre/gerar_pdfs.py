"""
Gera os PDFs do 2º bimestre com identidade visual do site CongregaFiel.
Paleta: rosa terroso (#C4837A / #A86B63), dourado (#C8956C),
creme (#FDF8F3 / #F5EDE3), texto marrom escuro (#3D2E22).
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Frame, PageTemplate,
                                BaseDocTemplate)
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.pdfgen import canvas
import os

PASTA = os.path.dirname(os.path.abspath(__file__))

# --- Paleta do site ---
BG_SOFT     = HexColor('#FDF8F3')
BG_CREAM    = HexColor('#F5EDE3')
PRIMARY     = HexColor('#C4837A')
PRIMARY_2   = HexColor('#A86B63')
ACCENT      = HexColor('#C8956C')
TEXT        = HexColor('#3D2E22')
HEADING     = HexColor('#1A0F06')
MUTED       = HexColor('#8A7B6D')
LINE        = HexColor('#E8DDD0')

EQUIPE = [
    'Catieli Gama Cora',
    'Fernando Alves da Nóbrega',
    'Gabriel Franklin Barcellos',
    'Jhenniffer Lopes da Silva Vargas',
    'João Pedro Aranda',
]

# ---------- Estilos de parágrafo ----------
estilos = getSampleStyleSheet()

st_titulo_capa = ParagraphStyle(
    'TituloCapa', parent=estilos['Title'], fontName='Times-Bold',
    fontSize=32, textColor=white, alignment=TA_CENTER, leading=38, spaceAfter=10)
st_subt_capa = ParagraphStyle(
    'SubtCapa', parent=estilos['Normal'], fontName='Times-Italic',
    fontSize=15, textColor=white, alignment=TA_CENTER, leading=22, spaceAfter=6)
st_label_capa = ParagraphStyle(
    'LabelCapa', parent=estilos['Normal'], fontName='Helvetica-Bold',
    fontSize=10, textColor=PRIMARY_2, alignment=TA_CENTER, leading=14, spaceAfter=4)
st_equipe = ParagraphStyle(
    'Equipe', parent=estilos['Normal'], fontName='Helvetica',
    fontSize=12, textColor=TEXT, alignment=TA_CENTER, leading=20)

st_h1 = ParagraphStyle(
    'H1', parent=estilos['Heading1'], fontName='Times-Bold', fontSize=20,
    textColor=HEADING, spaceAfter=14, spaceBefore=8, leading=24)
st_h2 = ParagraphStyle(
    'H2', parent=estilos['Heading2'], fontName='Times-Bold', fontSize=15,
    textColor=PRIMARY_2, spaceAfter=10, spaceBefore=14, leading=19)
st_h3 = ParagraphStyle(
    'H3', parent=estilos['Heading3'], fontName='Helvetica-Bold', fontSize=12,
    textColor=ACCENT, spaceAfter=6, spaceBefore=10, leading=15)
st_texto = ParagraphStyle(
    'Texto', parent=estilos['Normal'], fontName='Helvetica', fontSize=11,
    textColor=TEXT, alignment=TA_JUSTIFY, spaceAfter=8, leading=16)
st_item = ParagraphStyle(
    'Item', parent=estilos['Normal'], fontName='Helvetica', fontSize=11,
    textColor=TEXT, leftIndent=18, spaceAfter=4, leading=15, bulletIndent=6)


# ---------- Decorações de página ----------
def desenhar_capa(c: canvas.Canvas, doc):
    largura, altura = A4
    # Fundo creme
    c.setFillColor(BG_SOFT)
    c.rect(0, 0, largura, altura, fill=1, stroke=0)

    # Faixa superior em gradiente simulado (dois retângulos)
    c.setFillColor(PRIMARY)
    c.rect(0, altura - 12.5*cm, largura, 12.5*cm, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, altura - 12.5*cm, largura, 0.15*cm, fill=1, stroke=0)
    c.setFillColor(PRIMARY_2)
    c.rect(0, altura - 12.65*cm, largura, 0.25*cm, fill=1, stroke=0)

    # Selo dourado decorativo
    c.setFillColor(ACCENT)
    c.circle(largura - 3*cm, altura - 3*cm, 0.4*cm, fill=1, stroke=0)

    # Logo "CF" canto superior esquerdo
    c.setFillColor(white)
    c.roundRect(2*cm, altura - 2.6*cm, 1.4*cm, 1.4*cm, 0.3*cm, fill=1, stroke=0)
    c.setFillColor(PRIMARY_2)
    c.setFont('Times-Bold', 14)
    c.drawCentredString(2.7*cm, altura - 2.0*cm, 'CF')

    c.setFillColor(white)
    c.setFont('Times-Bold', 12)
    c.drawString(3.8*cm, altura - 1.85*cm, 'CongregaFiel')
    c.setFont('Helvetica', 8)
    c.drawString(3.8*cm, altura - 2.25*cm, 'Sistema de Gestão para Igrejas')

    # Linha decorativa rodapé
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2)
    c.line(2*cm, 1.8*cm, largura - 2*cm, 1.8*cm)
    c.setFillColor(MUTED)
    c.setFont('Helvetica', 8)
    c.drawCentredString(largura/2, 1.3*cm,
                        'Faculdade INSTED  •  Projeto CongregaFiel  •  2º Bimestre 2026')


def desenhar_pagina(c: canvas.Canvas, doc):
    largura, altura = A4
    # Fundo branco-creme
    c.setFillColor(BG_SOFT)
    c.rect(0, 0, largura, altura, fill=1, stroke=0)

    # Cabeçalho
    c.setFillColor(PRIMARY_2)
    c.rect(0, altura - 1.4*cm, largura, 1.4*cm, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, altura - 1.5*cm, largura, 0.1*cm, fill=1, stroke=0)

    c.setFillColor(white)
    c.setFont('Times-Bold', 11)
    c.drawString(2*cm, altura - 0.95*cm, 'CongregaFiel')
    c.setFont('Helvetica', 9)
    c.drawRightString(largura - 2*cm, altura - 0.95*cm, '2º Bimestre 2026')

    # Rodapé
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(2*cm, 1.3*cm, largura - 2*cm, 1.3*cm)
    c.setFillColor(MUTED)
    c.setFont('Helvetica', 8)
    c.drawString(2*cm, 0.9*cm, 'Projeto CongregaFiel — Faculdade INSTED')
    c.drawRightString(largura - 2*cm, 0.9*cm, f'Página {doc.page}')


# ---------- Construtor com capa + corpo ----------
def construir_doc(caminho, conteudo_capa, conteudo_corpo):
    largura, altura = A4
    doc = BaseDocTemplate(caminho, pagesize=A4,
                          leftMargin=2.2*cm, rightMargin=2.2*cm,
                          topMargin=2.2*cm, bottomMargin=2.2*cm)

    frame_capa = Frame(2.2*cm, 2.2*cm, largura - 4.4*cm, altura - 4.4*cm,
                       id='capa', showBoundary=0)
    frame_corpo = Frame(2.2*cm, 2*cm, largura - 4.4*cm, altura - 4.2*cm,
                        id='corpo', showBoundary=0)

    doc.addPageTemplates([
        PageTemplate(id='Capa', frames=[frame_capa], onPage=desenhar_capa),
        PageTemplate(id='Corpo', frames=[frame_corpo], onPage=desenhar_pagina),
    ])

    historia = []
    historia += conteudo_capa
    historia.append(PageBreak())
    historia.append(Paragraph('', estilos['Normal']))  # força mudança template
    # mudar para template Corpo
    from reportlab.platypus import NextPageTemplate
    historia = conteudo_capa + [NextPageTemplate('Corpo'), PageBreak()] + conteudo_corpo
    doc.build(historia)
    print(f'Gerado: {caminho}')


# ---------- Bloco de capa reutilizável ----------
def bloco_capa(titulo, subtitulo, data_str):
    blocos = []
    # Espaço para o título caber dentro da faixa colorida
    blocos.append(Spacer(1, 5*cm))
    blocos.append(Paragraph(titulo, st_titulo_capa))
    blocos.append(Spacer(1, 0.4*cm))
    blocos.append(Paragraph(subtitulo, st_subt_capa))
    blocos.append(Spacer(1, 5*cm))

    blocos.append(Paragraph('EQUIPE', st_label_capa))
    for nome in EQUIPE:
        blocos.append(Paragraph(nome, st_equipe))
    blocos.append(Spacer(1, 0.8*cm))

    blocos.append(Paragraph('DATA', st_label_capa))
    blocos.append(Paragraph(data_str, st_equipe))
    return blocos


# ---------- Caixinha estilizada (card) ----------
def card(titulo, itens):
    dados = [[Paragraph(f'<b>{titulo}</b>', ParagraphStyle(
        'cardTit', parent=st_h3, textColor=white, fontSize=12))]]
    for it in itens:
        dados.append([Paragraph(f'• {it}', st_item)])
    t = Table(dados, colWidths=[16*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), PRIMARY_2),
        ('BACKGROUND', (0, 1), (0, -1), white),
        ('LINEBELOW', (0, 0), (0, 0), 2, ACCENT),
        ('BOX', (0, 0), (-1, -1), 0.6, LINE),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return t


# ---------- Aula 1 ----------
def gerar_aula1():
    caminho = os.path.join(PASTA, '01 - Aula 1 04-05-2026.pdf')

    capa = bloco_capa(
        'Aula 1',
        'Planejamento das Sprints — 2º Bimestre',
        '04 de Maio de 2026')

    corpo = []
    corpo.append(Paragraph('Aula 1 — 04/05/2026', st_h1))
    corpo.append(Paragraph(
        'Planejamento das sprints e definição do escopo do 2º bimestre.',
        st_texto))

    corpo.append(Paragraph('Resumo da Aula', st_h2))
    corpo.append(Paragraph(
        'O professor solicitou a definição das sprints para o bimestre. '
        'A aula de hoje foi dedicada ao planejamento do que iremos desenvolver '
        'e ajustar para os próximos semestres. Realizamos discussões em grupo, '
        'levantamos ideias e chegamos a um conjunto de definições sobre as '
        'funcionalidades, melhorias de segurança, estratégia de backup e '
        'recursos de acessibilidade que serão implementados.', st_texto))

    corpo.append(Paragraph('Definições do Planejamento', st_h2))

    corpo.append(card('1. Novas Funcionalidades', [
        'Arpa Cristã',
        'Bíblia',
        'E-mail de recuperação de senha',
    ]))
    corpo.append(Spacer(1, 0.4*cm))

    corpo.append(card('2. Segurança', [
        'Sanitização dos campos de entrada',
        'Validações no servidor',
        'HTTPS',
        '2FA (autenticação de dois fatores)',
        'Critérios de senha (senha forte)',
    ]))
    corpo.append(Spacer(1, 0.4*cm))

    corpo.append(card('3. Backup', [
        'GitHub',
        'README',
    ]))
    corpo.append(Spacer(1, 0.4*cm))

    corpo.append(card('4. Acessibilidade', [
        'Botão flutuante de acessibilidade',
    ]))
    corpo.append(Spacer(1, 0.6*cm))

    corpo.append(Paragraph('Próximas Aulas', st_h2))
    corpo.append(Paragraph(
        'As próximas aulas ocorrerão todas as segundas-feiras, sendo '
        'a última no dia <b>08/06/2026</b>.', st_texto))

    construir_doc(caminho, capa, corpo)


# ---------- Scrum ----------
def gerar_scrum():
    caminho = os.path.join(PASTA, '02 - Scrum.pdf')

    capa = bloco_capa(
        'Scrum',
        'Planejamento das Sprints — 2º Bimestre',
        '04/05/2026 a 08/06/2026')

    corpo = []
    corpo.append(Paragraph('Scrum — Projeto CongregaFiel', st_h1))
    corpo.append(Paragraph(
        'Este documento apresenta o planejamento Scrum do 2º bimestre do '
        'projeto CongregaFiel. As aulas ocorrem todas as segundas-feiras, '
        'iniciando em <b>04/05/2026</b> e finalizando em <b>08/06/2026</b>, '
        'totalizando 6 encontros (sprints).', st_texto))

    corpo.append(Paragraph('Cronograma das Sprints', st_h2))

    dados = [
        ['Sprint', 'Data', 'Tema'],
        ['Sprint 1', '04/05/2026', 'Planejamento e definição do backlog'],
        ['Sprint 2', '11/05/2026', 'Funcionalidade: Arpa Cristã'],
        ['Sprint 3', '18/05/2026', 'Funcionalidade: Bíblia'],
        ['Sprint 4', '25/05/2026', 'E-mail de recuperação + Segurança'],
        ['Sprint 5', '01/06/2026', 'Backup (GitHub + README) e Acessibilidade'],
        ['Sprint 6', '08/06/2026', 'Revisão, testes e entrega final'],
    ]
    tabela = Table(dados, colWidths=[2.6*cm, 2.8*cm, 10.6*cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_2),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('LINEBELOW', (0, 0), (-1, 0), 2, ACCENT),
        ('GRID', (0, 1), (-1, -1), 0.4, LINE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [BG_CREAM, white]),
        ('TEXTCOLOR', (0, 1), (-1, -1), TEXT),
    ]))
    corpo.append(tabela)
    corpo.append(Spacer(1, 0.6*cm))

    corpo.append(Paragraph('Backlog do Produto', st_h2))

    corpo.append(card('Novas Funcionalidades', [
        'Arpa Cristã — integração de hinário digital ao sistema',
        'Bíblia — acesso à Bíblia digital pelos membros',
        'E-mail de recuperação de senha — fluxo seguro de redefinição',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(card('Segurança', [
        'Sanitização dos campos de entrada (prevenção de XSS e SQL Injection)',
        'Validações no servidor (back-end como fonte de verdade)',
        'HTTPS (tráfego criptografado)',
        '2FA (autenticação de dois fatores)',
        'Critérios de senha forte (tamanho mínimo, caracteres especiais, etc.)',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(card('Backup', [
        'GitHub — versionamento e backup do código-fonte',
        'README — documentação do projeto e instruções',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(card('Acessibilidade', [
        'Botão flutuante de acessibilidade (ajuste de fonte, contraste, etc.)',
    ]))
    corpo.append(PageBreak())

    corpo.append(Paragraph('Papéis Scrum', st_h2))
    for it in [
        '<b>Product Owner:</b> define prioridades do backlog',
        '<b>Scrum Master:</b> facilita as cerimônias e remove impedimentos',
        '<b>Time de Desenvolvimento:</b> implementa as funcionalidades',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    corpo.append(Paragraph('Cerimônias', st_h2))
    for it in [
        '<b>Sprint Planning:</b> planejamento no início de cada sprint',
        '<b>Daily:</b> alinhamento rápido entre os encontros',
        '<b>Sprint Review:</b> apresentação do incremento ao final da sprint',
        '<b>Retrospectiva:</b> análise do que pode melhorar na próxima sprint',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    corpo.append(Paragraph('Definição de Pronto (DoD)', st_h2))
    for it in [
        'Código revisado e versionado no GitHub',
        'Funcionalidade testada (manual e/ou automatizada)',
        'Documentação atualizada (README)',
        'Deploy realizado em ambiente de produção',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    construir_doc(caminho, capa, corpo)


# ---------- Documentação Sprint 2 ----------
def gerar_documentacao_sprint2():
    caminho = os.path.join(PASTA, '03 - Documentacao Sprint 2 11-05-2026.pdf')

    capa = bloco_capa(
        'Documentação — Sprint 2',
        'Harpa Cristã, Bíblia, Mensagem do Dia e Recuperação de Senha',
        '11 de Maio de 2026')

    corpo = []
    corpo.append(Paragraph('Documentação — Sprint 2', st_h1))
    corpo.append(Paragraph(
        'Este documento descreve, de forma técnica e funcional, todas as '
        'funcionalidades entregues na Sprint 2 do 2º bimestre do projeto '
        '<b>CongregaFiel</b>. Não se trata de um documento de planejamento '
        'Scrum — o foco aqui é registrar o que foi efetivamente implementado, '
        'os arquivos modificados, os endpoints expostos e as decisões '
        'tomadas durante a execução.', st_texto))

    corpo.append(Paragraph('Visão Geral da Sprint', st_h2))
    corpo.append(Paragraph(
        'A Sprint 2 entregou quatro grandes blocos de funcionalidades, todos '
        'integrados ao Supabase (banco PostgreSQL + Storage + Realtime) e '
        'consumidos pelo frontend HTML/CSS/JS puro através das duas APIs do '
        'projeto (Express e FastAPI):', st_texto))
    for it in [
        '<b>Harpa Cristã</b> — 640 hinos com leitor próprio e modo "Pastor refletindo" em tempo real.',
        '<b>Bíblia Sagrada (ACF)</b> — 66 livros e ~31.106 versículos com busca full-text.',
        '<b>Mensagem do Dia</b> — pastor publica texto + foto e o fiel vê no painel em tempo real.',
        '<b>Recuperação de Senha por E-mail</b> — fluxo completo com link seguro e tela de redefinição.',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))
    corpo.append(Spacer(1, 0.4*cm))

    # =========================================================
    # 1. HARPA CRISTÃ
    # =========================================================
    corpo.append(PageBreak())
    corpo.append(Paragraph('1. Harpa Cristã', st_h1))
    corpo.append(Paragraph(
        'A Harpa Cristã é o hinário tradicional usado em diversas igrejas '
        'evangélicas. Foram integrados <b>640 hinos completos</b> ao sistema, '
        'com letra, coro e versos numerados, importados a partir do '
        'repositório público <i>DanielLiberato/Harpa-Crista-JSON-640-Hinos-Completa</i>. '
        'O conteúdo é compartilhado entre todas as igrejas (não é por igreja).', st_texto))

    corpo.append(Paragraph('1.1. Banco de Dados', st_h2))
    corpo.append(Paragraph(
        'Foi criada a migração <b>database/migracao-harpa.sql</b> com a '
        'tabela <b>hinos</b>:', st_texto))
    corpo.append(card('Tabela hinos', [
        '<b>id</b> UUID (PK) — gerado automaticamente',
        '<b>numero</b> INTEGER UNIQUE — 1 a 640',
        '<b>titulo</b> VARCHAR(300)',
        '<b>coro</b> TEXT — refrão (pode ser vazio)',
        '<b>versos</b> JSONB — versos numerados',
        '<b>letra_completa</b> TEXT — letra montada para exibição',
        '<b>criado_em</b> / <b>atualizado_em</b> — auditoria',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'Foram criados índices GIN com <b>to_tsvector(\'portuguese\', ...)</b> '
        'sobre <i>titulo</i> e <i>letra_completa</i> para busca textual rápida. '
        'A tabela tem <b>RLS</b> habilitado com policy de leitura pública '
        '(<i>hinos_leitura_publica</i>) — qualquer usuário, autenticado ou '
        'não, consegue ler os hinos. A escrita só ocorre via <i>service_role</i>.', st_texto))

    corpo.append(Paragraph('1.2. Importação dos Hinos', st_h2))
    corpo.append(Paragraph(
        'O script <b>seeds/importar_harpa.py</b> lê o arquivo '
        '<b>seeds/harpa_crista_640_hinos.json</b> e insere os hinos em lote '
        'na tabela. Pode ser re-executado com segurança (faz upsert pelo '
        'campo <i>numero</i>).', st_texto))

    corpo.append(Paragraph('1.3. Endpoints (públicos, sem JWT)', st_h2))
    corpo.append(card('Rotas FastAPI — tag "Harpa Cristã"', [
        '<b>GET /api/hinos</b> — lista todos os hinos (índice resumido)',
        '<b>GET /api/hinos?busca=AMOR</b> — busca por número, título ou letra',
        '<b>GET /api/hinos/:numero</b> — retorna o hino completo com a letra',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'O Express expõe os mesmos endpoints como <i>proxy</i> '
        '(<b>api-express/servidor.js</b>, próximo à linha 587). No frontend, '
        '<b>public/js/servicos/api-servico.js</b> expõe três helpers: '
        '<i>obterIndiceHinos()</i>, <i>obterHino(num)</i> e <i>buscarHinos(termo)</i>.', st_texto))

    corpo.append(Paragraph('1.4. Tela do Fiel — /membros/harpa.html', st_h2))
    corpo.append(Paragraph(
        'A página <b>public/membros/harpa.html</b> apresenta uma listagem '
        'lateral com busca em tempo real (por número, título ou trecho de '
        'letra) e um leitor à direita com o conteúdo do hino selecionado. '
        'O leitor inclui controles para <b>aumentar/diminuir fonte</b> e '
        '<b>impressão</b> do hino. A página foi adicionada ao menu lateral '
        'das 8 telas da área do fiel.', st_texto))

    corpo.append(Paragraph('1.5. Modo "Pastor está refletindo"', st_h2))
    corpo.append(Paragraph(
        'Funcionalidade de <b>tempo real</b>: enquanto o pastor está '
        'pregando, ele pode selecionar um hino na sua interface '
        '(<b>/igreja/harpa.html</b>) e marcá-lo como "em destaque". Imediatamente, '
        'todos os fiéis daquela igreja que estiverem com a página aberta '
        'recebem um banner pulsante no topo: <i>"Pastor está refletindo agora: '
        'Hino X — Título"</i>. A implementação usa Supabase Realtime via '
        'WebSocket, sem precisar de polling.', st_texto))
    corpo.append(card('Migração database/migracao-harpa-destaque.sql', [
        'Tabela <b>hino_em_destaque</b> — uma linha por igreja (PK = igreja_id)',
        'Campos: <b>numero_hino</b>, <b>titulo_hino</b>, <b>atualizado_em</b>',
        'Tabela adicionada à <i>publication supabase_realtime</i>',
        '<b>REPLICA IDENTITY FULL</b> — UPDATEs entregam o registro completo no WS',
        'RLS: leitura pública; escrita exclusiva via service_role (backend)',
    ]))

    # =========================================================
    # 2. BÍBLIA
    # =========================================================
    corpo.append(PageBreak())
    corpo.append(Paragraph('2. Bíblia Sagrada (ACF)', st_h1))
    corpo.append(Paragraph(
        'Foi integrada a Bíblia completa na tradução <b>Almeida Corrigida e '
        'Fiel (ACF)</b> — texto base em domínio público. São <b>66 livros</b> '
        '(39 do Antigo Testamento + 27 do Novo Testamento) e cerca de '
        '<b>31.106 versículos</b>, todos armazenados no Supabase para leitura '
        'pública. O conteúdo é compartilhado entre todas as igrejas.', st_texto))

    corpo.append(Paragraph('2.1. Banco de Dados', st_h2))
    corpo.append(Paragraph(
        'A migração <b>database/migracao-biblia.sql</b> cria duas tabelas '
        'normalizadas:', st_texto))
    corpo.append(card('Tabela biblia_livros (66 linhas)', [
        '<b>id</b> SERIAL (PK)',
        '<b>abreviacao</b> VARCHAR(8) UNIQUE — ex.: "gn", "sl", "ap"',
        '<b>nome</b> VARCHAR(60) — ex.: "Gênesis", "Salmos", "Apocalipse"',
        '<b>testamento</b> — "antigo" ou "novo"',
        '<b>ordem</b> INTEGER (1 a 66) — ordem canônica',
        '<b>total_capitulos</b> INTEGER',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(card('Tabela biblia_versiculos (~31k linhas)', [
        '<b>id</b> UUID (PK)',
        '<b>livro_id</b> INTEGER FK → biblia_livros',
        '<b>capitulo</b>, <b>versiculo</b> — INTEGER positivos',
        '<b>texto</b> TEXT — texto do versículo',
        'UNIQUE (livro_id, capitulo, versiculo) — evita duplicatas',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'Foi criado um <b>índice GIN com to_tsvector(\'portuguese\', texto)</b> '
        'para busca full-text com suporte a acentos, plurais e conjugações. '
        'RLS habilitado com leitura pública para <i>anon</i> e <i>authenticated</i>.', st_texto))

    corpo.append(Paragraph('2.2. Importação dos Versículos', st_h2))
    corpo.append(Paragraph(
        'O script <b>seeds/importar_biblia.py</b> consome o arquivo '
        '<b>seeds/biblia_acf.json</b> e popula as duas tabelas em lote. '
        'A operação leva alguns minutos por causa do volume de versículos.', st_texto))

    corpo.append(Paragraph('2.3. Endpoints', st_h2))
    corpo.append(card('Rotas FastAPI — tag "Bíblia"', [
        '<b>GET /api/biblia/livros</b> — lista os 66 livros (filtro opcional ?testamento=antigo|novo)',
        '<b>GET /api/biblia/livros/:abreviacao</b> — detalhes do livro com lista de capítulos',
        '<b>GET /api/biblia/livros/:abreviacao/capitulos/:n</b> — capítulo inteiro com todos os versículos',
        '<b>GET /api/biblia/buscar?termo=...</b> — pesquisa textual com até 200 resultados',
        '<b>GET /api/biblia/aleatorio</b> — versículo aleatório (versículo do dia)',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'O endpoint <b>/api/biblia/aleatorio</b> evita <i>ORDER BY RANDOM()</i> '
        '(que seria caro em 31k linhas) — sorteia um livro, pega a contagem, '
        'e usa <i>OFFSET</i> aleatório dentro da janela conhecida.', st_texto))

    corpo.append(Paragraph('2.4. Tela do Fiel — /membros/biblia.html', st_h2))
    corpo.append(Paragraph(
        'A página de Bíblia oferece navegação por livro → capítulo → '
        'versículos, busca textual e botão de "versículo aleatório" para '
        'inspiração diária. O mesmo módulo está disponível na área do pastor '
        '(<b>/igreja/biblia.html</b>).', st_texto))

    # =========================================================
    # 3. MENSAGEM DO DIA
    # =========================================================
    corpo.append(PageBreak())
    corpo.append(Paragraph('3. Mensagem do Dia', st_h1))
    corpo.append(Paragraph(
        'O pastor pode publicar diariamente uma <b>mensagem com texto e '
        'foto opcional</b>. A mensagem aparece em destaque no painel '
        'principal de todos os fiéis daquela igreja, em <b>tempo real</b> — '
        'no momento em que o pastor clica em "Publicar", o card aparece '
        'no painel do fiel sem necessidade de recarregar a página.', st_texto))

    corpo.append(Paragraph('3.1. Banco de Dados', st_h2))
    corpo.append(Paragraph(
        'Migração: <b>database/migracao-mensagem-dia.sql</b>.', st_texto))
    corpo.append(card('Tabela mensagens_dia', [
        '<b>id</b> UUID (PK)',
        '<b>igreja_id</b> UUID FK → igrejas (ON DELETE CASCADE)',
        '<b>texto</b> TEXT obrigatório (CHECK length(trim) > 0)',
        '<b>foto_url</b>, <b>foto_path</b> — caminho público no Storage',
        '<b>ativa</b> BOOLEAN — só uma mensagem ativa por igreja',
        'Índices: por igreja, por (igreja, ativa) parcial e por criado_em DESC',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'Foi criado o trigger <b>desativar_mensagens_anteriores</b>: '
        'sempre que uma mensagem é inserida ou atualizada com '
        '<i>ativa = TRUE</i>, todas as outras mensagens daquela igreja '
        'são automaticamente desativadas. Isso garante a invariante de '
        'apenas uma mensagem ativa por igreja, sem corrida no backend.', st_texto))

    corpo.append(Paragraph('3.2. Storage (upload de fotos)', st_h2))
    corpo.append(card('Bucket mensagens-dia', [
        'Público para leitura (qualquer um pode visualizar a foto)',
        'Limite: <b>5 MB</b> por arquivo',
        'MIME types permitidos: jpeg, png, webp, gif',
        'Path no bucket: <b>{igreja_id}/{filename}</b>',
        'Policy de upload/delete: <i>auth.uid()::text = (string_to_array(name, \'/\'))[1]</i>',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'O upload acontece direto do navegador do pastor para o Supabase '
        'Storage usando o <b>JWT do pastor</b> — o backend nunca recebe '
        'o arquivo. A função <i>RealtimeServico.uploadFotoMensagem()</i> '
        'faz <b>compressão client-side</b> antes do envio (redimensiona '
        'para 1600px de largura máxima e exporta como JPEG qualidade 0.85), '
        'reduzindo significativamente o tempo de upload em conexões móveis.', st_texto))

    corpo.append(Paragraph('3.3. Realtime', st_h2))
    corpo.append(Paragraph(
        'A tabela <b>mensagens_dia</b> foi adicionada à publication '
        '<i>supabase_realtime</i> com <b>REPLICA IDENTITY FULL</b>. No '
        'frontend do fiel (<b>painel.js</b>), o helper '
        '<i>RealtimeServico.subscreverMensagemDia(igrejaId, callback)</i> '
        'inscreve a página em eventos <i>INSERT / UPDATE / DELETE</i> '
        'filtrados pela igreja. Quando algo muda, o card é re-renderizado '
        'sem reload.', st_texto))

    corpo.append(Paragraph('3.4. Endpoints', st_h2))
    corpo.append(card('Rotas FastAPI', [
        '<b>GET /api/igrejas/:id/mensagens-dia/atual</b> — pega a mensagem ativa',
        '<b>GET /api/igrejas/:id/mensagens-dia</b> — histórico completo (pastor)',
        '<b>POST /api/igrejas/:id/mensagens-dia</b> — publica nova (auto desativa anterior)',
        '<b>DELETE /api/mensagens-dia/:msg_id</b> — remove e apaga foto do Storage',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(Paragraph('3.5. Telas', st_h2))
    for it in [
        '<b>Pastor:</b> /igreja/mensagem-dia.html — formulário de publicação + histórico',
        '<b>Fiel:</b> /membros/painel.html — card destacado com a mensagem ativa',
        'Link no menu lateral das 9 páginas da área da igreja',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    # =========================================================
    # 4. RECUPERAÇÃO DE SENHA
    # =========================================================
    corpo.append(PageBreak())
    corpo.append(Paragraph('4. Recuperação de Senha por E-mail', st_h1))
    corpo.append(Paragraph(
        'O fluxo de recuperação de senha foi <b>completamente revisado e '
        'finalizado</b> nesta sprint. Antes, o link enviado pelo Supabase '
        'apontava para uma página inexistente; agora há uma tela dedicada '
        'que recebe o token, valida e permite ao usuário definir uma nova '
        'senha com segurança.', st_texto))

    corpo.append(Paragraph('4.1. Fluxo Completo', st_h2))
    for it in [
        'Usuário acessa <b>/autenticacao/recuperar-senha.html</b> e informa o e-mail',
        'Backend chama <i>supabase.auth.reset_password_for_email()</i> com <b>redirect_to</b> apontando para a página de redefinição',
        'Supabase envia e-mail com link contendo <b>access_token</b> no fragmento (#) da URL',
        'Usuário clica → cai em <b>/autenticacao/redefinir-senha.html#access_token=...</b>',
        'A página extrai o token, limpa o hash da URL (segurança) e exibe o formulário',
        'Usuário define nova senha → backend valida o token e atualiza a senha',
        'Tela de sucesso com redirecionamento automático para o login',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(Paragraph('4.2. Endpoints', st_h2))
    corpo.append(card('Rotas FastAPI — tag "Autenticação"', [
        '<b>POST /api/auth/recuperar-senha</b> — corpo: { email } — dispara o e-mail',
        '<b>POST /api/auth/redefinir-senha</b> — corpo: { access_token, senha } — confirma a nova senha',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'O endpoint de redefinição usa <i>supabase.auth.get_user(token)</i> '
        'para validar o token; em caso de token expirado ou inválido, '
        'retorna <b>HTTP 401</b> com mensagem amigável. A atualização da '
        'senha é feita via <i>supabase.auth.admin.update_user_by_id()</i> '
        '(privilégio de service_role).', st_texto))

    corpo.append(Paragraph('4.3. Estados da Tela de Redefinição', st_h2))
    corpo.append(card('redefinir-senha.html — três estados visuais', [
        '<b>formState</b> — formulário com nova senha + confirmação',
        '<b>invalidState</b> — link inválido/expirado, com botão "Solicitar novo link"',
        '<b>successState</b> — sucesso, com redirecionamento automático para login',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(Paragraph(
        'O JavaScript da página suporta tanto o token vindo no <b>hash</b> '
        '(<i>#access_token=...</i>, fluxo padrão do Supabase) quanto na '
        '<b>query string</b> (<i>?access_token=...</i>, fallback). Erros '
        'enviados pelo Supabase no fragmento (<i>#error=...&error_description=...</i>) '
        'são detectados e mostrados em toast amigável.', st_texto))

    corpo.append(Paragraph('4.4. Detalhes de UX/Segurança', st_h2))
    for it in [
        'Toggle "mostrar/ocultar senha" em ambos os campos (ícone de olho)',
        'Senha mínima de 6 caracteres validada no cliente e no servidor',
        'Token removido da URL via <i>history.replaceState()</i> após captura',
        'Mensagem genérica "Se o e-mail estiver cadastrado..." (não enumera contas)',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    # =========================================================
    # ENCERRAMENTO
    # =========================================================
    corpo.append(PageBreak())
    corpo.append(Paragraph('Resumo Técnico', st_h1))

    corpo.append(Paragraph('Migrações criadas no banco', st_h2))
    corpo.append(card('Arquivos em database/', [
        'migracao-harpa.sql — tabela <b>hinos</b>',
        'migracao-harpa-destaque.sql — tabela <b>hino_em_destaque</b> + Realtime',
        'migracao-biblia.sql — tabelas <b>biblia_livros</b> e <b>biblia_versiculos</b>',
        'migracao-mensagem-dia.sql — tabela <b>mensagens_dia</b> + bucket Storage + Realtime',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(Paragraph('Novos arquivos no frontend', st_h2))
    corpo.append(card('public/igreja/ (área do pastor)', [
        'harpa.html / .css / .js — Harpa com modo "refletir"',
        'biblia.html / .css / .js — leitor da Bíblia ACF',
        'mensagem-dia.html / .css / .js — publicar mensagem do dia',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(card('public/membros/ (área do fiel)', [
        'harpa.html / .css / .js — leitor da Harpa + banner Realtime',
        'biblia.html / .css / .js — leitor da Bíblia',
        'painel.html — card "Mensagem do Dia" com Realtime',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(card('public/autenticacao/', [
        'recuperar-senha.html — solicita o link por e-mail',
        'redefinir-senha.html / .js — recebe o link e atualiza a senha',
    ]))
    corpo.append(Spacer(1, 0.3*cm))
    corpo.append(card('public/js/servicos/', [
        'realtime-servico.js — wrappers para Supabase Realtime + upload',
        'api-servico.js — novos helpers: hinos, Bíblia, mensagem do dia',
    ]))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(Paragraph('Importadores (seeds)', st_h2))
    for it in [
        '<b>seeds/importar_harpa.py</b> — popula a tabela <i>hinos</i> a partir do JSON dos 640 hinos',
        '<b>seeds/importar_biblia.py</b> — popula <i>biblia_livros</i> e <i>biblia_versiculos</i> a partir do JSON ACF',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))
    corpo.append(Spacer(1, 0.3*cm))

    corpo.append(Paragraph('Tecnologias e padrões', st_h2))
    for it in [
        '<b>Supabase Postgres</b> — todas as 4 features usam tabelas com RLS',
        '<b>Supabase Realtime</b> — WebSocket para Pastor refletindo e Mensagem do Dia',
        '<b>Supabase Storage</b> — fotos da Mensagem do Dia (bucket mensagens-dia)',
        '<b>Supabase Auth</b> — fluxo de recuperação de senha por e-mail',
        '<b>FastAPI + Express</b> — APIs duplas, ambas com endpoints equivalentes',
        '<b>Frontend HTML/CSS/JS puro</b> — sem framework, sem build step',
    ]:
        corpo.append(Paragraph(f'• {it}', st_item))

    construir_doc(caminho, capa, corpo)


if __name__ == '__main__':
    gerar_aula1()
    gerar_scrum()
    gerar_documentacao_sprint2()
