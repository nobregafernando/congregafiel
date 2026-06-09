# -*- coding: utf-8 -*-
"""Insere projeto + integrantes na capa do relatorio JA EDITADO (preserva imagens)."""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

PATH = "docs/Relatorio - Dia do Caos (CongregaFiel).docx"
AZUL = RGBColor(0x1F, 0x4E, 0x79)

d = Document(PATH)

# Ancora: paragrafo "Aplicado ao projeto CongregaFiel" (busca pelo texto, nao por indice fixo)
anchor = None
for p in d.paragraphs:
    if "Aplicado ao projeto" in p.text:
        anchor = p
        break
if anchor is None:
    # fallback: subtitulo do Dia do Caos
    for p in d.paragraphs:
        if "Dia do Caos" in p.text:
            anchor = p
            break
if anchor is None:
    raise SystemExit("Ancora da capa nao encontrada — abortado para nao danificar o doc.")

# Evita duplicar se rodar de novo
if any("Integrantes do grupo" in p.text for p in d.paragraphs):
    raise SystemExit("Bloco de integrantes ja existe — nada a fazer.")


def nova_apos(ref, texto, bold=False, size=12, color=None):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(texto)
    r.bold = bold
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    ref._p.addnext(p._p)  # move o novo paragrafo para logo apos 'ref'
    return p


itens = [
    ("", False, 11, None),
    ("Projeto: CongregaFiel", True, 15, AZUL),
    ("", False, 6, None),
    ("Integrantes do grupo", True, 13, AZUL),
    ("Catieli Gama Cora", False, 12, None),
    ("Fernando Alves da Nóbrega", False, 12, None),
    ("Gabriel Franklin Barcellos", False, 12, None),
    ("Jhenniffer Lopes da Silva Vargas", False, 12, None),
    ("João Pedro Aranda", False, 12, None),
    ("", False, 11, None),
]

ref = anchor
for texto, bold, size, color in itens:
    ref = nova_apos(ref, texto, bold=bold, size=size, color=color)

d.save(PATH)
print("Capa atualizada com sucesso.")
