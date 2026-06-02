"""
Documentacao Final do Projeto CongregaFiel - Estilo ABNT
Reune o trabalho do 1o e 2o bimestre em um unico PDF de ate 40 paginas.

Formatacao ABNT:
- Papel A4
- Margens: 3 cm superior/esquerda, 2 cm inferior/direita
- Fonte Times-Roman (similar a Times New Roman) 12 pt no corpo
- Espacamento 1,5 entre linhas
- Texto justificado com recuo de 1,25 cm na primeira linha
- Paginacao no canto superior direito a partir da introducao
- Titulos de secao em negrito, alinhados a esquerda
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import (Paragraph, Spacer, Table, TableStyle, PageBreak,
                                Frame, PageTemplate, BaseDocTemplate,
                                NextPageTemplate)
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.pdfgen import canvas
import os

PASTA = os.path.dirname(os.path.abspath(__file__))
CAMINHO_PDF = os.path.join(PASTA, 'CongregaFiel - Documentacao Final ABNT.pdf')

# --- Identidade visual leve (apenas para capa e cabecalho) ---
PRIMARY   = HexColor('#A86B63')
ACCENT    = HexColor('#C8956C')
MUTED     = HexColor('#8A7B6D')

EQUIPE = [
    'Catieli Gama Cora',
    'Fernando Alves da Nobrega',
    'Gabriel Franklin Barcellos',
    'Jhenniffer Lopes da Silva Vargas',
    'Joao Pedro Aranda',
]

# =====================================================================
# ESTILOS DE PARAGRAFO
# =====================================================================
estilos = getSampleStyleSheet()

# --- Capa ---
st_capa_inst = ParagraphStyle(
    'CapaInst', parent=estilos['Normal'], fontName='Times-Bold',
    fontSize=14, alignment=TA_CENTER, leading=20, textColor=black)
st_capa_curso = ParagraphStyle(
    'CapaCurso', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=12, alignment=TA_CENTER, leading=18, textColor=black)
st_capa_autores = ParagraphStyle(
    'CapaAutores', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=12, alignment=TA_CENTER, leading=22, textColor=black)
st_capa_titulo = ParagraphStyle(
    'CapaTitulo', parent=estilos['Normal'], fontName='Times-Bold',
    fontSize=18, alignment=TA_CENTER, leading=28, textColor=black, spaceAfter=8)
st_capa_subt = ParagraphStyle(
    'CapaSubt', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=14, alignment=TA_CENTER, leading=22, textColor=black)
st_capa_cidade = ParagraphStyle(
    'CapaCidade', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=12, alignment=TA_CENTER, leading=18, textColor=black)

# --- Folha de Rosto ---
st_natureza = ParagraphStyle(
    'Natureza', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=11, alignment=TA_JUSTIFY, leading=14, leftIndent=8*cm)

# --- Texto corrente ABNT ---
st_corpo = ParagraphStyle(
    'Corpo', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=12, alignment=TA_JUSTIFY, leading=18,
    firstLineIndent=1.25*cm, spaceAfter=6, textColor=black)

st_corpo_sem_recuo = ParagraphStyle(
    'CorpoSemRecuo', parent=st_corpo, firstLineIndent=0)

st_citacao = ParagraphStyle(
    'Citacao', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=10, alignment=TA_JUSTIFY, leading=14, leftIndent=4*cm,
    spaceAfter=6, textColor=black)

# --- Titulos (negrito, alinhamento esquerda, sem recuo) ---
st_secao_primaria = ParagraphStyle(
    'SecaoPrim', parent=estilos['Heading1'], fontName='Times-Bold',
    fontSize=14, alignment=TA_LEFT, leading=20,
    spaceBefore=18, spaceAfter=12, textColor=black, keepWithNext=1)

st_secao_secund = ParagraphStyle(
    'SecaoSec', parent=estilos['Heading2'], fontName='Times-Bold',
    fontSize=12, alignment=TA_LEFT, leading=18,
    spaceBefore=14, spaceAfter=8, textColor=black, keepWithNext=1)

st_secao_terc = ParagraphStyle(
    'SecaoTerc', parent=estilos['Heading3'], fontName='Times-BoldItalic',
    fontSize=12, alignment=TA_LEFT, leading=16,
    spaceBefore=10, spaceAfter=6, textColor=black, keepWithNext=1)

st_titulo_pretex = ParagraphStyle(
    'TituloPretex', parent=estilos['Normal'], fontName='Times-Bold',
    fontSize=14, alignment=TA_CENTER, leading=20,
    spaceAfter=16, textColor=black)

# --- Itens de lista ---
st_item = ParagraphStyle(
    'Item', parent=st_corpo, leftIndent=1.5*cm, firstLineIndent=0,
    bulletIndent=0.6*cm, spaceAfter=4, alignment=TA_JUSTIFY)

# --- Tabela / sumario ---
st_sumario_linha = ParagraphStyle(
    'SumarioLinha', parent=estilos['Normal'], fontName='Times-Roman',
    fontSize=12, alignment=TA_LEFT, leading=22, textColor=black)
st_sumario_titulo = ParagraphStyle(
    'SumarioTit', parent=estilos['Normal'], fontName='Times-Bold',
    fontSize=12, alignment=TA_LEFT, leading=22, textColor=black)


# =====================================================================
# TEMPLATES DE PAGINA
# =====================================================================
def desenhar_pretextual(c: canvas.Canvas, doc):
    """Paginas pre-textuais (capa, folha de rosto, resumo, sumario): sem numeracao."""
    largura, altura = A4
    c.setFillColor(MUTED)
    c.setFont('Times-Italic', 8)
    c.drawCentredString(largura/2, 1*cm, 'Projeto CongregaFiel')


def desenhar_textual(c: canvas.Canvas, doc):
    """Paginas textuais e pos-textuais: numeracao no canto superior direito."""
    largura, altura = A4
    c.setFillColor(black)
    c.setFont('Times-Roman', 10)
    c.drawRightString(largura - 2*cm, altura - 1.5*cm, str(doc.page))
    c.setFillColor(MUTED)
    c.setFont('Times-Italic', 8)
    c.drawCentredString(largura/2, 1*cm, 'CongregaFiel - Documentacao Final')


# =====================================================================
# CONTEUDO: CAPA
# =====================================================================
def montar_capa():
    bloco = []
    bloco.append(Paragraph('FACULDADE INSTED', st_capa_inst))
    bloco.append(Paragraph(
        'Curso Superior de Tecnologia em Analise e Desenvolvimento de Sistemas',
        st_capa_curso))
    bloco.append(Spacer(1, 3*cm))

    for nome in EQUIPE:
        bloco.append(Paragraph(nome, st_capa_autores))

    bloco.append(Spacer(1, 4*cm))
    bloco.append(Paragraph('CONGREGAFIEL', st_capa_titulo))
    bloco.append(Paragraph(
        'Sistema Web para Gestao de Comunidades Eclesiasticas',
        st_capa_subt))
    bloco.append(Paragraph(
        'Documentacao Final - 1.o e 2.o Bimestres', st_capa_subt))

    bloco.append(Spacer(1, 5.5*cm))
    bloco.append(Paragraph('Campo Grande - MS', st_capa_cidade))
    bloco.append(Paragraph('2026', st_capa_cidade))
    return bloco


# =====================================================================
# CONTEUDO: FOLHA DE ROSTO
# =====================================================================
def montar_folha_rosto():
    bloco = []
    for nome in EQUIPE:
        bloco.append(Paragraph(nome, st_capa_autores))

    bloco.append(Spacer(1, 4.5*cm))
    bloco.append(Paragraph('CONGREGAFIEL', st_capa_titulo))
    bloco.append(Paragraph(
        'Sistema Web para Gestao de Comunidades Eclesiasticas',
        st_capa_subt))
    bloco.append(Spacer(1, 1.5*cm))

    natureza = (
        'Documentacao final do projeto integrador apresentada ao Curso '
        'Superior de Tecnologia em Analise e Desenvolvimento de Sistemas '
        'da Faculdade INSTED como requisito parcial para conclusao das '
        'atividades praticas do 1.o e 2.o bimestres de 2026.'
    )
    bloco.append(Paragraph(natureza, st_natureza))
    bloco.append(Spacer(1, 4*cm))
    bloco.append(Paragraph('Campo Grande - MS', st_capa_cidade))
    bloco.append(Paragraph('2026', st_capa_cidade))
    return bloco


# =====================================================================
# CONTEUDO: RESUMO
# =====================================================================
def montar_resumo():
    bloco = []
    bloco.append(Paragraph('RESUMO', st_titulo_pretex))
    bloco.append(Paragraph(
        'Este trabalho apresenta o desenvolvimento do <b>CongregaFiel</b>, '
        'sistema web destinado a gestao administrativa e pastoral de '
        'comunidades eclesiasticas. O projeto foi conduzido em dois '
        'bimestres letivos, totalizando doze sprints, utilizando metodologia '
        'agil Scrum. O 1.o bimestre concentrou-se na construcao do Produto '
        'Minimo Viavel (MVP), abrangendo cadastro de igrejas e membros, '
        'controle de contribuicoes financeiras, gestao de eventos, '
        'comunicados, pedidos de oracao, linha do tempo, mapa de igrejas, '
        'reestruturacao em microsservicos e implantacao em nuvem. O 2.o '
        'bimestre ampliou o escopo com modulos espirituais (Harpa Crista '
        'com 640 hinos, Biblia Sagrada na traducao Almeida Corrigida Fiel '
        'com mais de 31 mil versiculos e Mensagem do Dia em tempo real), '
        'aprimoramentos de seguranca (recuperacao de senha por e-mail, '
        'sanitizacao, HTTPS, criterios de senha forte), backup automatico '
        'via GitHub e recursos de acessibilidade. A arquitetura adotada '
        'integra APIs REST em Express.js e FastAPI, banco PostgreSQL '
        'gerenciado pelo Supabase, autenticacao por JWT, comunicacao em '
        'tempo real via WebSocket e frontend em HTML, CSS e JavaScript '
        'puro hospedado no Firebase Hosting. O resultado e uma plataforma '
        'completa, segura, escalavel e em producao, validada por testes '
        'unitarios e de integracao.',
        st_corpo_sem_recuo))
    bloco.append(Spacer(1, 0.4*cm))
    bloco.append(Paragraph(
        '<b>Palavras-chave:</b> Sistema Web. Gestao Eclesiastica. Scrum. '
        'Microsservicos. Supabase. FastAPI.',
        st_corpo_sem_recuo))
    return bloco


# =====================================================================
# CONTEUDO: SUMARIO
# =====================================================================
def linha_sumario(numero, titulo, pagina, bold=False):
    estilo = st_sumario_titulo if bold else st_sumario_linha
    pontilhado = '.' * max(3, 70 - len(numero) - len(titulo))
    texto = f'{numero}&nbsp;&nbsp;{titulo} {pontilhado} {pagina}'
    return Paragraph(texto, estilo)


def montar_sumario():
    bloco = []
    bloco.append(Paragraph('SUMARIO', st_titulo_pretex))

    itens = [
        ('1', 'INTRODUCAO', '7', True),
        ('2', 'METODOLOGIA SCRUM', '8', True),
        ('3', 'ARQUITETURA E TECNOLOGIAS', '9', True),
        ('4', 'PRIMEIRO BIMESTRE', '11', True),
        ('4.1', 'Sprint 1 - Produto Minimo Viavel', '11', False),
        ('4.2', 'Sprint 2 - Eventos e Comunicados', '13', False),
        ('4.3', 'Sprint 3 - Contribuicoes Financeiras', '15', False),
        ('4.4', 'Sprint 4 - Pedidos de Oracao e Perfil', '17', False),
        ('4.5', 'Sprint 5 - Linha do Tempo e Mapa de Igrejas', '19', False),
        ('4.6', 'Sprint 6 - Microsservicos e API Gateway', '21', False),
        ('5', 'SEGUNDO BIMESTRE', '24', True),
        ('5.1', 'Sprint 1 - Planejamento e Backlog', '24', False),
        ('5.2', 'Sprint 2 - Harpa Crista', '25', False),
        ('5.3', 'Sprint 3 - Biblia Sagrada (ACF)', '27', False),
        ('5.4', 'Sprint 4 - Mensagem do Dia em Tempo Real', '29', False),
        ('5.5', 'Sprint 5 - Recuperacao de Senha por E-mail', '31', False),
        ('5.6', 'Sprint 6 - Seguranca, Backup e Acessibilidade', '32', False),
        ('6', 'RESULTADOS E DEPLOY EM PRODUCAO', '34', True),
        ('7', 'CONSIDERACOES FINAIS', '37', True),
        ('', 'REFERENCIAS', '39', True),
    ]
    for num, titulo, pag, b in itens:
        bloco.append(linha_sumario(num, titulo, pag, b))
    return bloco


# =====================================================================
# CONTEUDO: SECOES DO DESENVOLVIMENTO
# =====================================================================
def p(texto):
    return Paragraph(texto, st_corpo)

def p_sem_recuo(texto):
    return Paragraph(texto, st_corpo_sem_recuo)

def h1(texto):
    return Paragraph(texto, st_secao_primaria)

def h2(texto):
    return Paragraph(texto, st_secao_secund)

def h3(texto):
    return Paragraph(texto, st_secao_terc)

def item(texto):
    return Paragraph(f'&bull;&nbsp; {texto}', st_item)


def secao_introducao():
    b = []
    b.append(h1('1 INTRODUCAO'))
    b.append(p(
        'O presente documento sintetiza o desenvolvimento completo do '
        'projeto <b>CongregaFiel</b>, uma plataforma web destinada a '
        'gestao administrativa e pastoral de comunidades eclesiasticas, '
        'construida ao longo do 1.o e do 2.o bimestres letivos de 2026 '
        'pelos alunos do Curso Superior de Tecnologia em Analise e '
        'Desenvolvimento de Sistemas da Faculdade INSTED.'))
    b.append(p(
        'A gestao de uma comunidade religiosa envolve uma variedade de '
        'atividades administrativas e pastorais que, em muitos contextos, '
        'ainda sao executadas de forma manual ou descentralizada. O '
        'cadastro de membros, o controle de contribuicoes financeiras, a '
        'organizacao de eventos e a comunicacao entre lideres e fieis '
        'demandam tempo, organizacao e, frequentemente, geram retrabalho '
        'ou perda de informacoes. Nesse contexto, o CongregaFiel surge '
        'como uma plataforma digital que centraliza essas atividades em '
        'um unico ambiente web, proporcionando praticidade, seguranca e '
        'transparencia na administracao eclesiastica.'))
    b.append(p(
        'O sistema funciona como uma rede social privada para cada igreja, '
        'onde pastores podem cadastrar suas congregacoes, gerenciar membros '
        'e acompanhar atividades, enquanto os fieis tem acesso a eventos, '
        'historico de contribuicoes, comunicados, pedidos de oracao, '
        'hinario, Biblia e mensagens espirituais diarias. O escopo evoluiu '
        'do Produto Minimo Viavel, entregue no 1.o bimestre, para uma '
        'aplicacao consolidada, com microsservicos, recursos espirituais '
        'em tempo real, seguranca reforcada, backup automatico e '
        'acessibilidade, conforme detalhado nas secoes a seguir.'))
    b.append(p(
        'Este documento esta organizado em sete secoes principais. A Secao '
        '2 apresenta a metodologia agil Scrum adotada. A Secao 3 descreve '
        'a arquitetura e o ecossistema tecnologico. As Secoes 4 e 5 '
        'detalham, respectivamente, as entregas do 1.o e do 2.o bimestre, '
        'sprint a sprint. A Secao 6 expoe os resultados obtidos e o deploy '
        'em producao. A Secao 7 traz as consideracoes finais e perspectivas '
        'de evolucao do produto.'))
    return b


def secao_metodologia():
    b = []
    b.append(h1('2 METODOLOGIA SCRUM'))
    b.append(p(
        'O projeto foi conduzido sob o framework agil <b>Scrum</b>, '
        'caracterizado pela entrega incremental de valor em ciclos curtos '
        'denominados <i>sprints</i>. Cada bimestre comportou seis sprints '
        'semanais, perfazendo doze ciclos entre os meses de fevereiro e '
        'junho de 2026. As cerimonias de planejamento, daily, review e '
        'retrospectiva foram realizadas em sala de aula sob mediacao do '
        'professor orientador.'))

    b.append(h2('2.1 Papeis'))
    b.append(item('<b>Product Owner:</b> responsavel por definir as '
                  'prioridades do backlog em alinhamento com o orientador '
                  'e com as necessidades reais das igrejas.'))
    b.append(item('<b>Scrum Master:</b> facilitou as cerimonias, removeu '
                  'impedimentos e assegurou a aderencia ao framework.'))
    b.append(item('<b>Time de Desenvolvimento:</b> composto pelos cinco '
                  'integrantes, com responsabilidades compartilhadas em '
                  'frontend, backend e banco de dados.'))

    b.append(h2('2.2 Cerimonias'))
    b.append(item('<b>Sprint Planning:</b> definicao das tarefas a serem '
                  'realizadas em cada sprint.'))
    b.append(item('<b>Daily:</b> alinhamentos rapidos via grupo de '
                  'mensagens da equipe.'))
    b.append(item('<b>Sprint Review:</b> apresentacao do incremento '
                  'funcional ao final de cada ciclo.'))
    b.append(item('<b>Retrospectiva:</b> avaliacao do que funcionou bem '
                  'e do que pode ser aperfeicoado na sprint seguinte.'))

    b.append(h2('2.3 Definicao de Pronto (DoD)'))
    b.append(p(
        'Para que uma tarefa fosse considerada concluida, era necessario '
        'cumprir os seguintes criterios: codigo revisado e versionado no '
        'GitHub; funcionalidade testada manualmente e, sempre que '
        'aplicavel, automatizada; documentacao atualizada no README; e '
        'deploy realizado em ambiente de producao.'))
    return b


def secao_arquitetura():
    b = []
    b.append(h1('3 ARQUITETURA E TECNOLOGIAS'))
    b.append(p(
        'O CongregaFiel adota arquitetura distribuida composta por frontend '
        'estatico, dois servidores de API REST, banco de dados relacional '
        'em nuvem, servico de autenticacao, armazenamento de arquivos e '
        'canal de comunicacao em tempo real. Toda a infraestrutura esta '
        'hospedada em provedores comerciais com plano gratuito, garantindo '
        'sustentabilidade financeira ao projeto academico.'))

    b.append(h2('3.1 Frontend'))
    b.append(p(
        'A camada de apresentacao foi desenvolvida em <b>HTML5</b>, '
        '<b>CSS3</b> e <b>JavaScript</b> puro, sem dependencia de '
        'frameworks como React, Vue ou Angular. Essa decisao reduz '
        'complexidade de build, facilita manutencao por equipes iniciantes '
        'e garante carregamento rapido. As paginas estao organizadas em '
        'tres areas: publica (landing page e autenticacao), area do pastor '
        '(painel administrativo) e area do fiel (painel do membro). A '
        'visualizacao de mapas utiliza a biblioteca <b>Leaflet.js</b> '
        'integrada ao <b>OpenStreetMap</b>; codigos QR sao gerados por '
        '<b>qrcode-generator</b> via CDN.'))

    b.append(h2('3.2 Backend'))
    b.append(p(
        'Duas APIs REST equivalentes foram implementadas. A primeira, em '
        '<b>Express.js</b> (Node.js), e a segunda, em <b>FastAPI</b> '
        '(Python). Ambas atendem aos mesmos endpoints e compartilham o '
        'mesmo banco de dados, demonstrando interoperabilidade e oferecendo '
        'experiencia pratica em duas stacks distintas. O FastAPI fornece '
        'documentacao automatica via Swagger UI em <i>/docs</i>.'))

    b.append(h2('3.3 Banco de Dados e Servicos'))
    b.append(p(
        'O banco de dados e o <b>PostgreSQL</b> gerenciado pelo '
        '<b>Supabase</b>, plataforma open-source que tambem provem '
        'autenticacao (Supabase Auth), armazenamento de arquivos '
        '(Storage) e comunicacao em tempo real via WebSocket (Realtime). '
        'O esquema possui tabelas para igrejas, membros, eventos, '
        'contribuicoes, comunicados, pedidos de oracao, hinos da Harpa '
        'Crista, livros e versiculos da Biblia, mensagens do dia e hinos '
        'em destaque. Todas as tabelas possuem campos de auditoria '
        '(criado_em, atualizado_em, criado_por, atualizado_por) e '
        '<b>Row Level Security (RLS)</b> habilitado, garantindo isolamento '
        'de dados por igreja.'))

    b.append(h2('3.4 Infraestrutura'))
    b.append(item('<b>Frontend:</b> Firebase Hosting (https://congregafiel.web.app).'))
    b.append(item('<b>API Express:</b> Vercel (https://api-express-tau.vercel.app).'))
    b.append(item('<b>API FastAPI:</b> Vercel (https://api-fastapi.vercel.app).'))
    b.append(item('<b>Banco e servicos auxiliares:</b> Supabase Cloud.'))
    b.append(item('<b>Versionamento:</b> GitHub com integracao continua '
                  'em ambas as APIs (deploy automatico no push para main).'))
    return b


# =====================================================================
# 1.o BIMESTRE
# =====================================================================
def secao_primeiro_bimestre():
    b = []
    b.append(h1('4 PRIMEIRO BIMESTRE'))
    b.append(p(
        'O 1.o bimestre concentrou-se na construcao do Produto Minimo '
        'Viavel (MVP) do CongregaFiel. Foram seis sprints semanais, '
        'compreendendo desde o levantamento de requisitos ate a entrega '
        'de uma plataforma funcional em producao, reestruturada em '
        'microsservicos.'))

    # ---- Sprint 1 ----
    b.append(h2('4.1 Sprint 1 - Produto Minimo Viavel'))
    b.append(p(
        'A primeira sprint foi destinada ao planejamento estrategico do '
        'projeto, levantamento dos requisitos funcionais e nao funcionais, '
        'definicao das tecnologias, montagem da arquitetura inicial e '
        'distribuicao das responsabilidades entre os integrantes da equipe.'))

    b.append(h3('4.1.1 Problema identificado'))
    b.append(p(
        'Comunidades religiosas, sobretudo igrejas de pequeno e medio '
        'porte, enfrentam dificuldades recorrentes: gestao manual de '
        'membros em planilhas ou cadernos, controle financeiro precario '
        'das contribuicoes, comunicacao fragmentada em redes sociais '
        'genericas, ausencia de plataforma unificada e exposicao de '
        'informacoes sensiveis em canais publicos.'))

    b.append(h3('4.1.2 Solucao proposta'))
    b.append(p(
        'O CongregaFiel foi concebido como rede social privada para '
        'igrejas, com dois perfis distintos: o <b>Pastor</b>, com acesso '
        'completo a gestao da igreja, dos membros e das atividades; e o '
        '<b>Fiel</b>, com visualizacao do seu perfil, eventos da igreja, '
        'historico de contribuicoes e comunicados pastorais.'))

    b.append(h3('4.1.3 Requisitos funcionais do MVP'))
    b.append(item('Cadastro e autenticacao de usuarios (pastores e fieis).'))
    b.append(item('Cadastro e configuracao de igrejas pelo pastor.'))
    b.append(item('Cadastro e gestao de membros vinculados a igreja.'))
    b.append(item('Registro e controle de contribuicoes financeiras.'))
    b.append(item('Criacao e divulgacao de eventos da comunidade.'))
    b.append(item('Painel administrativo para o pastor.'))
    b.append(item('Area do fiel com acesso as suas informacoes.'))

    b.append(h3('4.1.4 Entregas tecnicas'))
    b.append(p(
        'Ao final da Sprint 1, foi entregue a estrutura inicial do '
        'projeto, com o repositorio Git criado, paginas de cadastro e '
        'login funcionais, tabelas de <i>igrejas</i> e <i>membros</i> '
        'modeladas no Supabase e a primeira versao do painel da igreja. '
        'Os identificadores foram definidos como UUID (Universally Unique '
        'Identifier) e nao como inteiros sequenciais, garantindo unicidade '
        'global e seguranca contra enumeracao.'))

    # ---- Sprint 2 ----
    b.append(h2('4.2 Sprint 2 - Eventos e Comunicados'))
    b.append(p(
        'A segunda sprint entregou dois modulos fundamentais para a '
        'comunicacao da comunidade: <b>Eventos</b> e <b>Comunicados</b>. '
        'Ambos sao gerenciados pelo pastor e visualizados pelos fieis em '
        'suas respectivas areas, com atualizacao via consulta REST a API.'))

    b.append(h3('4.2.1 Modulo de Eventos'))
    b.append(p(
        'O pastor cadastra eventos com titulo, descricao, data, horario, '
        'local e categoria (culto, reuniao, evento social, etc.). Os '
        'eventos sao listados no painel da igreja com filtros por data e '
        'categoria. Os fieis veem em seu painel apenas os eventos da '
        'igreja a qual estao vinculados. Foram criadas validacoes para '
        'impedir cadastro de eventos com datas passadas e para garantir '
        'preenchimento de campos obrigatorios.'))

    b.append(h3('4.2.2 Modulo de Comunicados'))
    b.append(p(
        'Os comunicados funcionam como avisos textuais publicados pelo '
        'pastor a toda a comunidade. Possuem titulo, conteudo e data de '
        'publicacao, sendo exibidos em ordem cronologica decrescente no '
        'painel do fiel. Esse modulo substituiu, para a comunidade, '
        'comunicacoes via WhatsApp ou redes sociais publicas, '
        'centralizando informacoes em ambiente privado.'))

    b.append(h3('4.2.3 Estrutura de dados'))
    b.append(p(
        'Foram criadas as tabelas <i>eventos</i> e <i>comunicados</i>, '
        'ambas com chave estrangeira para <i>igrejas</i>, restricao '
        '<i>ON DELETE CASCADE</i> e indices sobre os campos de data para '
        'acelerar listagens. Politicas de RLS garantem que apenas '
        'membros vinculados a uma igreja possam ler seus eventos e '
        'comunicados.'))

    # ---- Sprint 3 ----
    b.append(h2('4.3 Sprint 3 - Contribuicoes Financeiras'))
    b.append(p(
        'A terceira sprint implementou o modulo financeiro do CongregaFiel, '
        'voltado ao registro e ao acompanhamento das contribuicoes dos '
        'fieis. O modulo atende a uma das principais demandas das igrejas: '
        'a prestacao de contas transparente sobre dizimos, ofertas e '
        'doacoes.'))

    b.append(h3('4.3.1 Tipos de contribuicao'))
    b.append(item('<b>Dizimo:</b> contribuicao regular, geralmente mensal.'))
    b.append(item('<b>Oferta:</b> contribuicao espontanea em cultos ou eventos.'))
    b.append(item('<b>Doacao:</b> contribuicao especifica para projetos ou '
                  'campanhas (ex.: reforma do templo).'))

    b.append(h3('4.3.2 Funcionalidades'))
    b.append(p(
        'O pastor registra contribuicoes selecionando o fiel, informando '
        'o valor, o tipo e a data. O sistema gera relatorio financeiro '
        'resumido por mes e por tipo, exibindo o total arrecadado e o '
        'numero de contribuintes. O fiel, por sua vez, visualiza apenas '
        'as suas proprias contribuicoes em uma timeline, podendo extrair '
        'historico para fins pessoais. Foi corrigido um bug detectado '
        'apos a entrega em que o registro de pagamento nao era persistido '
        'em determinados casos.'))

    b.append(h3('4.3.3 Banco de dados'))
    b.append(p(
        'A tabela <i>contribuicoes</i> registra cada lancamento com '
        'identificador UUID, vinculos com <i>igrejas</i> e <i>membros</i>, '
        'valor decimal com precisao monetaria, tipo (enum), data e '
        'campos de auditoria. Foi criado indice composto sobre '
        '(igreja_id, data DESC) para acelerar relatorios mensais.'))

    # ---- Sprint 4 ----
    b.append(h2('4.4 Sprint 4 - Pedidos de Oracao e Perfil'))
    b.append(p(
        'A quarta sprint introduziu o modulo de <b>Pedidos de Oracao</b>, '
        'que permite aos fieis solicitar oracao a comunidade, e ampliou '
        'o perfil dos membros com novos campos demograficos.'))

    b.append(h3('4.4.1 Pedidos de Oracao'))
    b.append(p(
        'O fiel cadastra um pedido com titulo, descricao e nivel de '
        'privacidade (publico para toda a igreja ou somente para o '
        'pastor). O pastor visualiza todos os pedidos em painel proprio '
        'e pode marca-los como <i>respondidos</i> ou <i>em oracao</i>. '
        'Os fieis tem acesso aos pedidos publicos da sua igreja, '
        'promovendo a intercessao mutua, principio essencial da '
        'espiritualidade crista. A tabela <i>pedidos_oracao</i> possui '
        'RLS que respeita o nivel de privacidade selecionado.'))

    b.append(h3('4.4.2 Perfil do membro'))
    b.append(p(
        'O cadastro do membro foi expandido com novos campos: foto de '
        'perfil, data de nascimento, telefone, endereco, cargo eclesial '
        '(diaconato, ancianato, lider de ministerio etc.), data de '
        'batismo e ministerio de atuacao. O fiel pode atualizar seus '
        'proprios dados em sua area, enquanto o pastor mantem visao '
        'completa para fins administrativos.'))

    # ---- Sprint 5 ----
    b.append(h2('4.5 Sprint 5 - Linha do Tempo e Mapa de Igrejas'))
    b.append(p(
        'A quinta sprint trouxe duas funcionalidades que ampliaram '
        'significativamente a experiencia visual do CongregaFiel: a '
        '<b>Linha do Tempo</b> e o <b>Mapa de Igrejas</b>.'))

    b.append(h3('4.5.1 Linha do tempo'))
    b.append(p(
        'A linha do tempo consolida em uma unica visualizacao cronologica '
        'os principais eventos da igreja: novos comunicados, novos '
        'eventos, novas contribuicoes registradas, novos membros e novos '
        'pedidos de oracao. Tanto o pastor quanto o fiel acessam esta '
        'tela, com filtros que ocultam ou exibem cada tipo de evento. '
        'A consulta agrega multiplas tabelas via UNION ALL no PostgreSQL '
        'com ordenacao por <i>criado_em DESC</i>.'))

    b.append(h3('4.5.2 Mapa de igrejas'))
    b.append(p(
        'Foi adicionada ao cadastro de igrejas a localizacao geografica '
        '(latitude e longitude), permitindo a exibicao em mapa interativo '
        'com a biblioteca <b>Leaflet.js</b> e tiles do OpenStreetMap. No '
        'cadastro do fiel, um mapa apresenta todas as igrejas '
        'cadastradas, possibilitando a selecao visual da congregacao '
        'desejada. Foi criado o endpoint publico <i>GET '
        '/api/igrejas/publicas</i>, que retorna os dados sem necessidade '
        'de autenticacao.'))

    b.append(h3('4.5.3 QR Code de convite'))
    b.append(p(
        'Para facilitar o ingresso de novos membros, foi gerado no painel '
        'da igreja um <b>QR Code</b> contendo um link de convite '
        '(<i>/autenticacao/criar-conta.html?tipo=membro&igreja=CODIGO</i>). '
        'O pastor pode imprimir o QR Code e disponibilizar na entrada do '
        'templo; ao ser escaneado, abre a tela de cadastro com a igreja '
        'ja pre-selecionada.'))

    # ---- Sprint 6 ----
    b.append(h2('4.6 Sprint 6 - Microsservicos e API Gateway'))
    b.append(p(
        'A sexta e ultima sprint do 1.o bimestre teve carater arquitetural. '
        'O backend, originalmente monolitico, foi reestruturado em '
        'microsservicos independentes, cada um com responsabilidade '
        'unica, comunicando-se atraves de um <b>API Gateway</b>. Tambem '
        'foram desenvolvidos testes unitarios para validar regras de '
        'negocio criticas.'))

    b.append(h3('4.6.1 Microsservicos implementados'))
    b.append(item('<b>auth-service:</b> responsavel pela autenticacao, '
                  'login, registro e recuperacao de senha.'))
    b.append(item('<b>igreja-service:</b> cadastro e gestao de igrejas.'))
    b.append(item('<b>membro-service:</b> cadastro e gestao de membros.'))
    b.append(item('<b>evento-service:</b> criacao e listagem de eventos.'))
    b.append(item('<b>contribuicao-service:</b> registro e relatorios financeiros.'))
    b.append(item('<b>comunicado-service:</b> publicacao de avisos.'))
    b.append(item('<b>oracao-service:</b> pedidos de oracao.'))

    b.append(h3('4.6.2 API Gateway'))
    b.append(p(
        'O <b>API Gateway</b> centraliza as requisicoes provenientes do '
        'frontend e as roteia para o microsservico responsavel. Tambem '
        'aplica responsabilidades transversais como verificacao de JWT, '
        'rate limiting, logging centralizado e tratamento uniforme de '
        'erros. A organizacao foi feita na pasta <i>microservices/</i>, '
        'com cada servico em diretorio proprio e <i>package.json</i> '
        'individual.'))

    b.append(h3('4.6.3 Testes unitarios'))
    b.append(p(
        'Foram desenvolvidos testes unitarios cobrindo regras de '
        'validacao (formato de e-mail, comprimento de senha, datas), '
        'autenticacao (geracao e verificacao de tokens JWT) e calculo de '
        'totais financeiros. A execucao dos testes integra a esteira '
        'CI/CD, impedindo deploy em caso de falhas.'))

    b.append(h3('4.6.4 Deploy em producao'))
    b.append(p(
        'Ao final desta sprint, todas as APIs e o frontend foram '
        'publicados em ambiente de producao. A API Express ficou '
        'disponivel em <i>api-express-tau.vercel.app</i>; a API FastAPI '
        'em <i>api-fastapi.vercel.app</i>, com documentacao Swagger em '
        '<i>/docs</i>; e o frontend em <i>congregafiel.web.app</i>. As '
        'variaveis de ambiente sensiveis (URLs e chaves do Supabase) '
        'foram configuradas como secrets nas plataformas de hospedagem.'))
    return b


# =====================================================================
# 2.o BIMESTRE
# =====================================================================
def secao_segundo_bimestre():
    b = []
    b.append(h1('5 SEGUNDO BIMESTRE'))
    b.append(p(
        'O 2.o bimestre teve como direcionamento ampliar o escopo do '
        'CongregaFiel com recursos espirituais e melhorias estruturais. '
        'A definicao do backlog priorizou tres eixos: <b>novas '
        'funcionalidades</b> (Harpa Crista, Biblia, Mensagem do Dia e '
        'recuperacao de senha por e-mail), <b>seguranca</b> e <b>backup '
        'com acessibilidade</b>.'))

    # ---- 5.1 ----
    b.append(h2('5.1 Sprint 1 - Planejamento e Backlog'))
    b.append(p(
        'A primeira sprint do bimestre, ocorrida em 04 de maio de 2026, '
        'foi dedicada a definicao do planejamento Scrum, organizando o '
        'que seria entregue ao longo das seis semanas seguintes. O '
        'backlog foi consolidado em quatro grupos: novas funcionalidades, '
        'seguranca, backup e acessibilidade. Ficou estabelecido o '
        'cronograma das aulas, sempre as segundas-feiras, com encerramento '
        'em 08 de junho de 2026.'))

    # ---- 5.2 Harpa ----
    b.append(h2('5.2 Sprint 2 - Harpa Crista'))
    b.append(p(
        'A <b>Harpa Crista</b> e o hinario tradicional utilizado em '
        'diversas igrejas evangelicas, especialmente as de tradicao '
        'pentecostal. Foram integrados ao sistema <b>640 hinos completos</b>, '
        'importados do repositorio publico <i>DanielLiberato/Harpa-Crista-'
        'JSON-640-Hinos-Completa</i>, incluindo titulo, coro, versos '
        'numerados e letra completa formatada.'))

    b.append(h3('5.2.1 Banco de dados'))
    b.append(p(
        'A migracao <i>database/migracao-harpa.sql</i> cria a tabela '
        '<i>hinos</i> com identificador UUID, numero unico de 1 a 640, '
        'titulo, coro, versos em formato JSONB e letra completa em texto '
        'simples. Foram criados indices GIN sobre <i>to_tsvector('
        '\'portuguese\', ...)</i> em titulo e letra para busca textual '
        'rapida, com suporte a acentos, plurais e conjugacoes verbais.'))

    b.append(h3('5.2.2 Endpoints publicos'))
    b.append(item('<b>GET /api/hinos</b> - lista indice resumido dos 640 hinos.'))
    b.append(item('<b>GET /api/hinos?busca=AMOR</b> - busca por numero, titulo ou letra.'))
    b.append(item('<b>GET /api/hinos/:numero</b> - retorna o hino completo.'))

    b.append(h3('5.2.3 Telas'))
    b.append(p(
        'A pagina <i>/membros/harpa.html</i> apresenta listagem lateral '
        'com busca em tempo real e leitor a direita com o conteudo do '
        'hino selecionado. Controles permitem aumentar e diminuir a '
        'fonte, alem de impressao. A pagina foi adicionada ao menu '
        'lateral da area do fiel.'))

    b.append(h3('5.2.4 Modo "Pastor refletindo" em tempo real'))
    b.append(p(
        'Funcionalidade espiritualmente significativa: durante a '
        'pregacao, o pastor pode marcar um hino como "em destaque" em '
        'sua interface <i>/igreja/harpa.html</i>. Imediatamente, todos '
        'os fieis daquela igreja que estiverem com a pagina aberta '
        'recebem um banner pulsante no topo da tela com a mensagem '
        '<i>"Pastor esta refletindo agora: Hino X - Titulo"</i>. A '
        'implementacao utiliza <b>Supabase Realtime via WebSocket</b>, '
        'sem necessidade de polling, garantindo latencia de '
        'milissegundos.'))
    b.append(p(
        'A tabela <i>hino_em_destaque</i> mantem uma unica linha por '
        'igreja (chave primaria igreja_id), com os campos numero_hino, '
        'titulo_hino e atualizado_em. A tabela foi adicionada a '
        '<i>publication supabase_realtime</i> com <b>REPLICA IDENTITY '
        'FULL</b>, garantindo que UPDATEs entreguem o registro completo '
        'pelo WebSocket. RLS garante leitura publica e escrita exclusiva '
        'via <i>service_role</i>, evitando que clientes manipulem o '
        'destaque diretamente.'))

    # ---- 5.3 Biblia ----
    b.append(h2('5.3 Sprint 3 - Biblia Sagrada (ACF)'))
    b.append(p(
        'Foi integrada ao sistema a Biblia Sagrada na traducao <b>Almeida '
        'Corrigida e Fiel (ACF)</b>, de dominio publico. Sao <b>66 livros</b> '
        '(39 do Antigo Testamento e 27 do Novo Testamento) e '
        'aproximadamente <b>31.106 versiculos</b>, todos armazenados no '
        'Supabase com leitura publica, compartilhados entre todas as '
        'igrejas do sistema.'))

    b.append(h3('5.3.1 Estrutura de dados'))
    b.append(p(
        'A migracao <i>database/migracao-biblia.sql</i> cria duas tabelas '
        'normalizadas. A tabela <i>biblia_livros</i> possui id sequencial, '
        'abreviacao unica (gn, sl, ap), nome, testamento, ordem canonica '
        'e total de capitulos. A tabela <i>biblia_versiculos</i> referencia '
        'o livro por chave estrangeira, armazena numero do capitulo, '
        'numero do versiculo e texto, com restricao de unicidade sobre '
        '(livro_id, capitulo, versiculo) para evitar duplicatas. Foi '
        'criado indice GIN com <i>to_tsvector(\'portuguese\', texto)</i> '
        'para busca textual rapida em todo o corpus.'))

    b.append(h3('5.3.2 Endpoints'))
    b.append(item('<b>GET /api/biblia/livros</b> - lista os 66 livros '
                  '(filtro opcional ?testamento=antigo|novo).'))
    b.append(item('<b>GET /api/biblia/livros/:abreviacao</b> - detalhes do '
                  'livro com lista de capitulos.'))
    b.append(item('<b>GET /api/biblia/livros/:abreviacao/capitulos/:n</b> - '
                  'capitulo inteiro com todos os versiculos.'))
    b.append(item('<b>GET /api/biblia/buscar?termo=...</b> - pesquisa '
                  'textual com ate 200 resultados.'))
    b.append(item('<b>GET /api/biblia/aleatorio</b> - versiculo aleatorio '
                  'para inspiracao diaria.'))

    b.append(h3('5.3.3 Decisao de implementacao'))
    b.append(p(
        'O endpoint <i>/api/biblia/aleatorio</i> evita a clausula <i>ORDER '
        'BY RANDOM()</i> do PostgreSQL, custosa em tabelas com dezenas de '
        'milhares de linhas. Em vez disso, sorteia um livro, obtem a '
        'contagem total e utiliza <i>OFFSET</i> aleatorio dentro da janela '
        'conhecida, reduzindo o custo de O(n) para O(log n).'))

    b.append(h3('5.3.4 Tela do fiel'))
    b.append(p(
        'A pagina <i>/membros/biblia.html</i> oferece navegacao por '
        'livro, capitulo e versiculo, busca textual em toda a Biblia e '
        'botao de "versiculo aleatorio". O mesmo modulo esta disponivel '
        'na area pastoral em <i>/igreja/biblia.html</i>, permitindo ao '
        'pastor preparar pregacoes diretamente no sistema. Foi corrigido '
        'um bug no qual o clique sobre o versiculo nao realcava o item '
        'corretamente.'))

    # ---- 5.4 Mensagem do Dia ----
    b.append(h2('5.4 Sprint 4 - Mensagem do Dia em Tempo Real'))
    b.append(p(
        'A <b>Mensagem do Dia</b> permite ao pastor publicar uma '
        'mensagem diaria contendo texto e foto opcional, exibida em '
        'destaque no painel principal de todos os fieis daquela igreja. '
        'No momento em que o pastor clica em "Publicar", o card aparece '
        'no painel do fiel sem necessidade de recarregar a pagina, '
        'caracterizando uma experiencia em <b>tempo real</b>.'))

    b.append(h3('5.4.1 Banco de dados'))
    b.append(p(
        'A migracao <i>database/migracao-mensagem-dia.sql</i> cria a '
        'tabela <i>mensagens_dia</i> com identificador UUID, chave '
        'estrangeira para <i>igrejas</i> (com ON DELETE CASCADE), texto '
        'obrigatorio (CHECK length(trim) > 0), URL e caminho da foto no '
        'Storage e flag booleana <i>ativa</i>. Indices foram criados por '
        'igreja, por (igreja, ativa) parcial e por <i>criado_em DESC</i> '
        'para listagem do historico.'))
    b.append(p(
        'Foi implementado o <i>trigger</i> <b>desativar_mensagens_'
        'anteriores</b>: sempre que uma mensagem e inserida ou atualizada '
        'com <i>ativa = TRUE</i>, todas as outras mensagens daquela '
        'igreja sao automaticamente desativadas. Isso garante a '
        'invariante de apenas uma mensagem ativa por igreja, sem '
        'condicao de corrida no backend.'))

    b.append(h3('5.4.2 Storage de fotos'))
    b.append(p(
        'Foi criado o bucket <b>mensagens-dia</b> no Supabase Storage, '
        'publico para leitura, com limite de 5 MB por arquivo e MIME types '
        'permitidos jpeg, png, webp e gif. O caminho dentro do bucket '
        'segue o padrao <i>{igreja_id}/{filename}</i>, possibilitando '
        'que a politica de upload restrinja modificacoes apenas aos '
        'usuarios da propria igreja, atraves da expressao '
        '<i>auth.uid()::text = (string_to_array(name, \'/\'))[1]</i>.'))
    b.append(p(
        'O upload ocorre diretamente do navegador do pastor para o '
        'Supabase Storage utilizando o JWT do proprio pastor; o backend '
        'nunca recebe o arquivo. Antes do envio, o frontend realiza '
        '<b>compressao client-side</b>, redimensionando a imagem para '
        'no maximo 1600 pixels de largura e exportando-a como JPEG com '
        'qualidade 0,85, o que reduz significativamente o tempo de '
        'upload em conexoes moveis.'))

    b.append(h3('5.4.3 Realtime'))
    b.append(p(
        'A tabela <i>mensagens_dia</i> foi adicionada a publication '
        '<i>supabase_realtime</i> com REPLICA IDENTITY FULL. No frontend '
        'do fiel, o helper <i>RealtimeServico.subscreverMensagemDia('
        'igrejaId, callback)</i> inscreve a pagina em eventos INSERT, '
        'UPDATE e DELETE filtrados pela igreja. Quando ha mudancas, o '
        'card e re-renderizado sem reload.'))

    b.append(h3('5.4.4 Endpoints'))
    b.append(item('<b>GET /api/igrejas/:id/mensagens-dia/atual</b> - mensagem ativa.'))
    b.append(item('<b>GET /api/igrejas/:id/mensagens-dia</b> - historico (pastor).'))
    b.append(item('<b>POST /api/igrejas/:id/mensagens-dia</b> - publica nova mensagem.'))
    b.append(item('<b>DELETE /api/mensagens-dia/:msg_id</b> - remove mensagem e apaga foto.'))

    # ---- 5.5 Recuperacao de Senha ----
    b.append(h2('5.5 Sprint 5 - Recuperacao de Senha por E-mail'))
    b.append(p(
        'O fluxo de <b>recuperacao de senha</b> foi completamente revisado '
        'e finalizado. Anteriormente, o link enviado pelo Supabase '
        'apontava para uma pagina inexistente; agora ha uma tela dedicada '
        'que recebe o token, valida-o e permite ao usuario definir uma '
        'nova senha com seguranca.'))

    b.append(h3('5.5.1 Fluxo completo'))
    b.append(item('Usuario acessa <i>/autenticacao/recuperar-senha.html</i> e informa o e-mail.'))
    b.append(item('Backend chama <i>supabase.auth.reset_password_for_email()</i> com <i>redirect_to</i> apontando para a tela de redefinicao.'))
    b.append(item('Supabase envia e-mail com link contendo <i>access_token</i> no fragmento da URL.'))
    b.append(item('Usuario clica e cai em <i>/autenticacao/redefinir-senha.html#access_token=...</i>'))
    b.append(item('A pagina extrai o token, limpa o hash da URL por seguranca e exibe o formulario.'))
    b.append(item('Usuario define nova senha; backend valida o token e atualiza no Supabase Auth.'))
    b.append(item('Tela de sucesso com redirecionamento automatico para o login.'))

    b.append(h3('5.5.2 Estados da tela'))
    b.append(p(
        'A pagina possui tres estados visuais: <b>formState</b>, com '
        'formulario para nova senha e confirmacao; <b>invalidState</b>, '
        'exibido quando o link e invalido ou expirado, com botao para '
        'solicitar novo link; e <b>successState</b>, mensagem de sucesso '
        'com redirecionamento automatico ao login. O JavaScript suporta '
        'tanto o token vindo no hash da URL (padrao do Supabase) quanto '
        'na query string (fallback), e detecta erros enviados no '
        'fragmento (#error=...) apresentando-os em toast amigavel.'))

    # ---- 5.6 Seguranca/Backup/Acessibilidade ----
    b.append(h2('5.6 Sprint 6 - Seguranca, Backup e Acessibilidade'))
    b.append(p(
        'A ultima sprint do bimestre consolidou tres eixos transversais: '
        'reforco de seguranca, estrategia de backup e recursos de '
        'acessibilidade. Nenhum deles agrega tela nova, mas todos '
        'elevam significativamente a qualidade e a aderencia a boas '
        'praticas.'))

    b.append(h3('5.6.1 Seguranca'))
    b.append(item('<b>Sanitizacao</b> de campos de entrada no servidor e '
                  'no cliente, prevenindo XSS e SQL Injection.'))
    b.append(item('<b>Validacoes no servidor</b> como fonte de verdade, '
                  'evitando que validacoes apenas no cliente possam ser '
                  'contornadas.'))
    b.append(item('<b>HTTPS</b> em todo o trafego (Firebase Hosting, '
                  'Vercel e Supabase oferecem TLS por padrao).'))
    b.append(item('<b>Criterios de senha forte:</b> minimo de 6 '
                  'caracteres, recomendacao de combinacao com numeros e '
                  'caracteres especiais.'))
    b.append(item('Preparacao da base para futura ativacao de <b>2FA</b> '
                  '(autenticacao em dois fatores) via Supabase Auth.'))
    b.append(item('Mensagens genericas em fluxos de autenticacao para '
                  'evitar enumeracao de usuarios cadastrados.'))

    b.append(h3('5.6.2 Backup'))
    b.append(p(
        'Foi formalizada a estrategia de backup do projeto. O codigo-fonte '
        'permanece versionado no <b>GitHub</b>, com historico completo de '
        'commits. O <b>README</b> do repositorio foi atualizado com '
        'instrucoes de execucao local, deploy, variaveis de ambiente e '
        'arquitetura do sistema. As migracoes SQL ficam versionadas em '
        '<i>database/</i>, e o Supabase mantem backups automaticos diarios '
        'do banco PostgreSQL.'))

    b.append(h3('5.6.3 Acessibilidade'))
    b.append(p(
        'Foi adicionado um <b>botao flutuante de acessibilidade</b> que '
        'permite ao usuario ajustar o tamanho da fonte e o contraste das '
        'telas, atendendo a usuarios com deficiencia visual leve ou '
        'idosos, publico significativo nas comunidades religiosas. A '
        'navegacao por teclado foi revisada nas principais telas, e os '
        'controles incluem atributos <i>aria-label</i> apropriados.'))
    return b


# =====================================================================
# RESULTADOS E CONSIDERACOES FINAIS
# =====================================================================
def secao_resultados():
    b = []
    b.append(h1('6 RESULTADOS E DEPLOY EM PRODUCAO'))
    b.append(p(
        'Ao final dos dois bimestres, o CongregaFiel encontra-se em '
        'producao, plenamente funcional e validado por testes. Os '
        'principais indicadores do projeto sao apresentados a seguir.'))

    b.append(h2('6.1 Numeros do projeto'))
    b.append(item('<b>12 sprints</b> entregues (6 por bimestre).'))
    b.append(item('<b>2 APIs REST</b> equivalentes (Express e FastAPI).'))
    b.append(item('<b>7 microsservicos</b> independentes orquestrados por API Gateway.'))
    b.append(item('<b>10 tabelas</b> principais no banco PostgreSQL.'))
    b.append(item('<b>640 hinos</b> da Harpa Crista importados.'))
    b.append(item('<b>66 livros</b> e <b>31.106 versiculos</b> da Biblia ACF importados.'))
    b.append(item('<b>17 paginas</b> HTML na area publica, pastoral e do fiel.'))
    b.append(item('<b>2 canais Realtime</b> ativos (Pastor refletindo e Mensagem do Dia).'))
    b.append(item('<b>1 bucket Storage</b> para fotos das mensagens.'))

    b.append(h2('6.2 URLs em producao'))
    b.append(item('<b>Frontend:</b> https://congregafiel.web.app'))
    b.append(item('<b>API Express:</b> https://api-express-tau.vercel.app'))
    b.append(item('<b>API FastAPI:</b> https://api-fastapi.vercel.app'))
    b.append(item('<b>Documentacao Swagger:</b> https://api-fastapi.vercel.app/docs'))

    b.append(h2('6.3 Validacao funcional'))
    b.append(p(
        'O sistema foi validado em todas as suas funcionalidades por meio '
        'de testes manuais executados em diferentes navegadores '
        '(Chrome, Firefox, Edge) e em dispositivos moveis. Foram criados '
        'usuarios fictcios de pastor e de fiel, cadastradas igrejas em '
        'distintas localizacoes, registradas contribuicoes em multiplas '
        'modalidades, publicados eventos, comunicados, mensagens do dia '
        'e pedidos de oracao, e exercitadas as buscas na Biblia e na '
        'Harpa Crista. Em todos os cenarios, o comportamento esperado '
        'foi observado, com excecao de dois bugs que foram identificados '
        'e corrigidos: persistencia do registro de pagamento e realce do '
        'versiculo clicado.'))

    b.append(h2('6.4 Validacao automatizada'))
    b.append(p(
        'Foram desenvolvidos testes unitarios cobrindo regras de '
        'validacao, autenticacao e calculos financeiros, executados '
        'localmente e na esteira CI/CD vinculada ao GitHub. As '
        'requisicoes a Supabase Realtime foram testadas com conexoes '
        'simultaneas para validar a entrega de mensagens em tempo real.'))

    b.append(h2('6.5 Validacao de seguranca'))
    b.append(p(
        'O <b>Row Level Security</b> habilitado em todas as tabelas foi '
        'testado por meio de tentativas de leitura de dados de igrejas '
        'distintas com tokens de usuarios diferentes; em todos os casos, '
        'as politicas bloquearam o acesso indevido. As politicas do '
        'Storage tambem foram validadas, impedindo que pastores publiquem '
        'arquivos em pastas de outras igrejas. O endpoint publico de '
        'igrejas <i>/api/igrejas/publicas</i> retorna somente os campos '
        'destinados ao mapa, sem expor dados sensiveis.'))
    return b


def secao_consideracoes():
    b = []
    b.append(h1('7 CONSIDERACOES FINAIS'))
    b.append(p(
        'O desenvolvimento do CongregaFiel ao longo dos dois bimestres '
        'consolidou conhecimentos teoricos e praticos em diversas areas '
        'do desenvolvimento de software moderno. A equipe vivenciou todo '
        'o ciclo de vida de um produto digital: desde a identificacao do '
        'problema, passando pelo levantamento de requisitos, escolha de '
        'tecnologias, prototipacao, implementacao, testes e deploy em '
        'producao, ate a evolucao continua do produto em sprints '
        'incrementais.'))
    b.append(p(
        'A metodologia <b>Scrum</b> mostrou-se adequada ao contexto '
        'academico, permitindo entregas regulares e ajustes constantes '
        'de escopo. A divisao em sprints semanais favoreceu a '
        'sincronizacao entre os integrantes, a participacao do '
        'orientador e a aprendizagem progressiva.'))
    b.append(p(
        'Do ponto de vista tecnico, a integracao do <b>Supabase</b> como '
        'backend gerenciado simplificou significativamente o '
        'desenvolvimento, dispensando a montagem de servidor de banco '
        'proprio, ao mesmo tempo em que entregou recursos avancados como '
        'autenticacao, armazenamento de arquivos, comunicacao em tempo '
        'real via WebSocket e politicas de seguranca em nivel de linha. '
        'A coexistencia de duas APIs (Express e FastAPI) compartilhando '
        'o mesmo banco demonstrou a interoperabilidade entre stacks e '
        'forneceu experiencia pratica em duas linguagens de programacao '
        'amplamente utilizadas no mercado.'))
    b.append(p(
        'A reestruturacao em microsservicos com API Gateway preparou a '
        'aplicacao para crescimento horizontal e introduziu padroes '
        'arquiteturais relevantes para o mercado atual, como separacao '
        'de responsabilidades, deploy independente e tratamento '
        'centralizado de questoes transversais.'))
    b.append(p(
        'As funcionalidades espirituais entregues no 2.o bimestre - Harpa '
        'Crista com 640 hinos, Biblia Sagrada completa, Mensagem do Dia '
        'em tempo real e modo "Pastor refletindo" - conferiram ao '
        'CongregaFiel um diferencial competitivo importante frente a '
        'solucoes generalistas de gestao eclesiastica, atendendo a uma '
        'demanda real das comunidades religiosas e fortalecendo o '
        'aspecto devocional do produto.'))

    b.append(h2('7.1 Trabalhos futuros'))
    b.append(item('Implementacao efetiva de <b>2FA</b> via Supabase Auth.'))
    b.append(item('Aplicativo movel nativo (React Native ou Flutter) '
                  'consumindo as mesmas APIs.'))
    b.append(item('Notificacoes <b>push</b> via Firebase Cloud Messaging '
                  'para eventos, comunicados e mensagens do dia.'))
    b.append(item('Modulo de <b>escala de servico</b> (designacao de '
                  'integrantes de ministerios em datas especificas).'))
    b.append(item('Integracao com gateway de pagamento para dizimos e '
                  'ofertas online (Pix, cartao).'))
    b.append(item('Relatorios financeiros avancados em <b>PDF</b> e '
                  'exportacoes em <b>CSV</b>.'))
    b.append(item('Internacionalizacao (i18n) para outras tradicoes '
                  'eclesiasticas, ampliando o publico-alvo.'))

    b.append(h2('7.2 Encerramento'))
    b.append(p(
        'Conclui-se que o projeto CongregaFiel cumpriu integralmente os '
        'objetivos estabelecidos para os dois bimestres letivos, '
        'entregando uma plataforma funcional, segura, em producao e '
        'aderente as boas praticas de engenharia de software. Mais do '
        'que um trabalho academico, o sistema possui potencial de '
        'evolucao para um produto real, contribuindo concretamente para '
        'a vida das comunidades eclesiasticas e fortalecendo a formacao '
        'tecnica e profissional dos integrantes da equipe.'))
    return b


def secao_referencias():
    b = []
    b.append(h1('REFERENCIAS'))
    refs = [
        ('FIREBASE. <b>Documentacao oficial Firebase Hosting.</b> '
         'Disponivel em: https://firebase.google.com/docs/hosting. '
         'Acesso em: 26 maio 2026.'),
        ('LIBERATO, D. <b>Harpa Crista - JSON 640 Hinos Completa.</b> '
         'Repositorio GitHub. Disponivel em: https://github.com/'
         'DanielLiberato/Harpa-Crista-JSON-640-Hinos-Completa. Acesso '
         'em: 11 maio 2026.'),
        ('OPENSTREETMAP FOUNDATION. <b>OpenStreetMap.</b> Disponivel em: '
         'https://www.openstreetmap.org. Acesso em: 26 maio 2026.'),
        ('RAMIREZ, S. <b>FastAPI - Documentacao oficial.</b> Disponivel '
         'em: https://fastapi.tiangolo.com. Acesso em: 26 maio 2026.'),
        ('SCHWABER, K.; SUTHERLAND, J. <b>O Guia do Scrum.</b> Scrum.org, '
         '2020. Disponivel em: https://scrumguides.org. Acesso em: 26 '
         'maio 2026.'),
        ('SOCIEDADE BIBLICA TRINITARIANA DO BRASIL. <b>Biblia Sagrada - '
         'Almeida Corrigida e Fiel (ACF).</b> Sao Paulo: SBTB. '
         '(Tradução em dominio publico).'),
        ('SUPABASE INC. <b>Documentacao oficial Supabase.</b> Disponivel '
         'em: https://supabase.com/docs. Acesso em: 26 maio 2026.'),
        ('VERCEL INC. <b>Documentacao oficial Vercel.</b> Disponivel '
         'em: https://vercel.com/docs. Acesso em: 26 maio 2026.'),
    ]
    estilo_ref = ParagraphStyle(
        'Ref', parent=estilos['Normal'], fontName='Times-Roman',
        fontSize=12, alignment=TA_JUSTIFY, leading=18, spaceAfter=12)
    for r in refs:
        b.append(Paragraph(r, estilo_ref))
    return b


# =====================================================================
# CONSTRUCAO DO DOCUMENTO
# =====================================================================
def construir():
    largura, altura = A4
    doc = BaseDocTemplate(
        CAMINHO_PDF, pagesize=A4,
        leftMargin=3*cm, rightMargin=2*cm,
        topMargin=3*cm, bottomMargin=2*cm)

    frame = Frame(3*cm, 2*cm, largura - 5*cm, altura - 5*cm,
                  id='conteudo', showBoundary=0)

    doc.addPageTemplates([
        PageTemplate(id='Pretextual', frames=[frame], onPage=desenhar_pretextual),
        PageTemplate(id='Textual', frames=[frame], onPage=desenhar_textual),
    ])

    historia = []
    # PRE-TEXTUAL (sem numeracao)
    historia += montar_capa()
    historia += [PageBreak()]
    historia += montar_folha_rosto()
    historia += [PageBreak()]
    historia += montar_resumo()
    historia += [PageBreak()]
    historia += montar_sumario()
    historia += [NextPageTemplate('Textual'), PageBreak()]

    # TEXTUAL (com numeracao)
    historia += secao_introducao()
    historia += secao_metodologia()
    historia += secao_arquitetura()
    historia += secao_primeiro_bimestre()
    historia += secao_segundo_bimestre()
    historia += secao_resultados()
    historia += secao_consideracoes()
    historia += secao_referencias()

    doc.build(historia)
    print(f'Gerado: {CAMINHO_PDF}')


if __name__ == '__main__':
    construir()
