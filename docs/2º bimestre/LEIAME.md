# LEIAME — Design e Layout dos PDFs do 2º Bimestre

Este documento ensina como reproduzir o design visual e o layout usados nos PDFs `01 - Aula 1 04-05-2026.pdf` e `02 - Scrum.pdf`. Toda a geração é feita pelo script `gerar_pdfs.py` (Python + ReportLab), com identidade visual herdada do site CongregaFiel (`public/index.css`).

---

## 1. Pré-requisitos

- Python 3.10+ (no Windows usa-se `py`)
- Biblioteca **reportlab**

Instalação:
```
py -m pip install reportlab
```

Geração dos PDFs:
```
cd "docs/2º bimestre"
py gerar_pdfs.py
```

---

## 2. Identidade Visual (paleta extraída do site)

As cores são as mesmas variáveis CSS de `public/index.css`:

| Nome no script | Hex       | Uso |
|----------------|-----------|-----|
| `BG_SOFT`      | `#FDF8F3` | Fundo creme das páginas |
| `BG_CREAM`     | `#F5EDE3` | Linhas alternadas em tabelas |
| `PRIMARY`      | `#C4837A` | Faixa principal da capa (rosa terroso) |
| `PRIMARY_2`    | `#A86B63` | Cabeçalho das páginas e títulos H2 |
| `ACCENT`       | `#C8956C` | Detalhes dourados (linhas, selos) |
| `TEXT`         | `#3D2E22` | Texto corrido |
| `HEADING`      | `#1A0F06` | Títulos H1 |
| `MUTED`        | `#8A7B6D` | Rodapé, legendas |
| `LINE`         | `#E8DDD0` | Bordas suaves |

Tipografia: **Times** (serif) nos títulos para imitar a *Lora* do site, e **Helvetica** nos corpos de texto.

---

## 3. Estrutura do PDF

Cada PDF tem **dois templates de página** distintos, ambos definidos via `BaseDocTemplate`:

### 3.1. Template `Capa` (somente a primeira página)

Renderizado pela função `desenhar_capa(canvas, doc)`:

1. **Fundo creme** cobrindo toda a página (`BG_SOFT`).
2. **Faixa rosa** ocupando os 12,5 cm superiores — espaço para título e subtítulo. Importante: a faixa precisa ser alta o suficiente para caber o subtítulo + folga; testes anteriores com 10 cm cortaram o subtítulo "Planejamento das Sprints — 2º Bimestre".
3. **Linhas decorativas** ao final da faixa (1 dourada fina + 1 rosa escura) imitando um detalhe de borda.
4. **Selo dourado circular** no canto superior direito.
5. **Logo "CF"** em caixa branca arredondada no canto superior esquerdo, com texto "CongregaFiel" e tagline ao lado.
6. **Linha dourada de rodapé** + crédito da faculdade/projeto.

### 3.2. Template `Corpo` (demais páginas)

Renderizado pela função `desenhar_pagina(canvas, doc)`:

1. Fundo creme.
2. **Cabeçalho rosa escuro** (1,4 cm de altura) com "CongregaFiel" à esquerda e "2º Bimestre 2026" à direita, acompanhado de uma linha dourada de 1 mm logo abaixo.
3. **Rodapé** com linha cinza, crédito e numeração de páginas (`doc.page`).

---

## 4. Bloco de Capa (conteúdo)

A função `bloco_capa(titulo, subtitulo, data_str)` monta o conteúdo que vai *dentro* da faixa colorida e abaixo dela:

```
Spacer 5 cm           ← empurra o título para o centro da faixa
Paragraph(titulo)     ← Times-Bold 32pt, branco, centralizado
Spacer 0,4 cm
Paragraph(subtitulo)  ← Times-Italic 15pt, branco, centralizado
Spacer 5 cm           ← empurra o resto para fora da faixa
Paragraph("EQUIPE")   ← rótulo rosa
Paragraph(nome) x5    ← um por linha, centralizado
Spacer 0,8 cm
Paragraph("DATA")
Paragraph(data_str)
```

**Regra prática:** se o subtítulo for longo ou tiver duas linhas, aumente a altura da faixa (`12.5*cm` → `13.5*cm`) e o `Spacer` superior proporcionalmente.

---

## 5. Componentes Reutilizáveis

### 5.1. `card(titulo, itens)`

Cria uma "caixinha" com cabeçalho rosa escuro, linha dourada e lista de bullets. Usado para agrupar definições (ex.: *Funcionalidades*, *Segurança*, *Backup*, *Acessibilidade*).

```python
corpo.append(card('Segurança', ['Sanitização', 'HTTPS', '2FA']))
corpo.append(Spacer(1, 0.4*cm))
```

### 5.2. Tabela de cronograma

Cabeçalho rosa escuro + texto branco, linha dourada inferior, linhas alternadas em creme/branco. Estilo aplicado via `TableStyle` com `ROWBACKGROUNDS`.

### 5.3. Estilos de parágrafo

| Estilo        | Função                                  |
|---------------|------------------------------------------|
| `st_h1`       | Título principal de seção (Times-Bold 20pt) |
| `st_h2`       | Subtítulo rosa escuro (Times-Bold 15pt)  |
| `st_h3`       | Sub-rótulo dourado (Helvetica-Bold 12pt) |
| `st_texto`    | Parágrafo justificado (Helvetica 11pt)   |
| `st_item`     | Item de lista com indentação             |

---

## 6. Como criar um novo PDF seguindo o mesmo padrão

1. **Criar a função** `def gerar_meu_doc():` em `gerar_pdfs.py`.
2. **Montar a capa** chamando `bloco_capa('Título', 'Subtítulo', 'Data')`.
3. **Montar o corpo** com `Paragraph`, `Spacer`, `card(...)` e `Table`.
4. **Chamar `construir_doc(caminho, capa, corpo)`** — a função já cuida de:
   - aplicar o template `Capa` na primeira página,
   - inserir um `PageBreak` + `NextPageTemplate('Corpo')`,
   - aplicar o template `Corpo` no restante.
5. **Adicionar a chamada** em `if __name__ == '__main__':`.

Exemplo mínimo:

```python
def gerar_aula2():
    caminho = os.path.join(PASTA, '03 - Aula 2 11-05-2026.pdf')

    capa = bloco_capa('Aula 2', 'Sprint Arpa Cristã', '11/05/2026')

    corpo = []
    corpo.append(Paragraph('Aula 2 — 11/05/2026', st_h1))
    corpo.append(Paragraph('Resumo da segunda sprint...', st_texto))
    corpo.append(card('Tarefas concluídas', ['Item 1', 'Item 2']))

    construir_doc(caminho, capa, corpo)
```

---

## 7. Convenções dos arquivos

- **Nome de arquivo:** `NN - Nome dd-mm-aaaa.pdf` (NN = número sequencial com 2 dígitos).
- **Local:** sempre dentro de `docs/2º bimestre/`.
- **Equipe:** os 5 nomes ficam centralizados na constante `EQUIPE` no topo do script — basta editar lá para refletir em todos os PDFs.
- **Datas:** as aulas ocorrem todas as segundas-feiras entre 04/05/2026 e 08/06/2026.

---

## 8. Resolução de problemas

- **`PermissionError` ao salvar:** o PDF está aberto em algum visualizador. Feche-o e rode novamente.
- **Subtítulo cortado pela faixa:** aumente a altura da faixa rosa em `desenhar_capa` (`12.5*cm`) e o `Spacer` superior em `bloco_capa`.
- **Texto saindo da página:** verifique as margens do `BaseDocTemplate` (atualmente 2,2 cm em todos os lados).
- **Fontes serif diferentes:** ReportLab usa Times por padrão; para usar a fonte Lora real é preciso registrar o `.ttf` via `pdfmetrics.registerFont`.
