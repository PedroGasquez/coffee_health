"""Utilitários de formatação ABNT (NBR 14724, 6024, 6027 e 6028) sobre o python-docx.

Os valores de layout vêm do arquivo .env (veja .env.example); o valor ao lado de cada
variável só é usado quando o .env não existe.
"""

import os
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

try:
    from dotenv import load_dotenv
except ImportError:  # o .env é opcional: sem python-dotenv valem os padrões abaixo
    load_dotenv = None

RAIZ = Path(__file__).resolve().parent.parent
if load_dotenv:
    load_dotenv(RAIZ / ".env")

FONTE = os.getenv("ABNT_FONTE", "Arial")
TAMANHO_TEXTO = float(os.getenv("ABNT_TAMANHO_TEXTO", "12"))
TAMANHO_MENOR = float(os.getenv("ABNT_TAMANHO_MENOR", "10"))
TAMANHO_TABELA_MEDIA = float(os.getenv("ABNT_TAMANHO_TABELA_MEDIA", "9"))
TAMANHO_TABELA_LARGA = float(os.getenv("ABNT_TAMANHO_TABELA_LARGA", "8"))
ESPACAMENTO = float(os.getenv("ABNT_ESPACAMENTO", "1.5"))
ESPACAMENTO_SIMPLES = float(os.getenv("ABNT_ESPACAMENTO_SIMPLES", "1"))
MARGEM_SUPERIOR_CM = float(os.getenv("ABNT_MARGEM_SUPERIOR_CM", "3"))
MARGEM_ESQUERDA_CM = float(os.getenv("ABNT_MARGEM_ESQUERDA_CM", "3"))
MARGEM_INFERIOR_CM = float(os.getenv("ABNT_MARGEM_INFERIOR_CM", "2"))
MARGEM_DIREITA_CM = float(os.getenv("ABNT_MARGEM_DIREITA_CM", "2"))
DISTANCIA_CABECALHO_CM = float(os.getenv("ABNT_DISTANCIA_CABECALHO_CM", "2"))
RECUO_PARAGRAFO_CM = float(os.getenv("ABNT_RECUO_PARAGRAFO_CM", "1.25"))
RECUO_NATUREZA_CM = float(os.getenv("ABNT_RECUO_NATUREZA_CM", "8"))
LARGURA_PAGINA_CM = float(os.getenv("ABNT_LARGURA_PAGINA_CM", "21"))
ALTURA_PAGINA_CM = float(os.getenv("ABNT_ALTURA_PAGINA_CM", "29.7"))
LARGURA_FIGURA_CM = float(os.getenv("ABNT_LARGURA_FIGURA_CM", "16"))
ESPACO_TITULO_PT = float(os.getenv("ABNT_ESPACO_TITULO_PT", "18"))
ESPACO_LEGENDA_PT = float(os.getenv("ABNT_ESPACO_LEGENDA_PT", "6"))
ESPACO_APOS_FONTE_PT = float(os.getenv("ABNT_ESPACO_APOS_FONTE_PT", "12"))
ESPESSURA_BORDA = os.getenv("ABNT_ESPESSURA_BORDA", "6")  # em oitavos de ponto
MARGEM_CELULA_CM = float(os.getenv("ABNT_MARGEM_CELULA_CM", "0.12"))
MAX_LINHAS_TABELA_UNIDA = int(os.getenv("ABNT_MAX_LINHAS_TABELA_UNIDA", "6"))
PAGINA_INICIAL_CAPA = os.getenv("ABNT_PAGINA_INICIAL_CAPA", "0")  # a capa não é contada

LARGURA_TEXTO_CM = LARGURA_PAGINA_CM - MARGEM_ESQUERDA_CM - MARGEM_DIREITA_CM
PRETO = RGBColor(0, 0, 0)
MARCADOR_ITALICO = "*"
MARCADOR_NEGRITO = "**"
NIVEIS_TITULO = (1, 2, 3)


class DocumentoABNT:
    """Documento Word com estilos, seções e elementos no padrão ABNT."""

    def __init__(self):
        self.doc = Document()
        self._configurar_pagina(self.doc.sections[0])
        self.doc.sections[0].different_first_page_header_footer = False
        self._definir_inicio_da_numeracao(self.doc.sections[0])
        self._configurar_estilos()
        self._pedir_atualizacao_de_campos()

    # ------------------------------------------------------------------ página
    def _configurar_pagina(self, secao):
        secao.page_width = Cm(LARGURA_PAGINA_CM)
        secao.page_height = Cm(ALTURA_PAGINA_CM)
        secao.top_margin = Cm(MARGEM_SUPERIOR_CM)
        secao.left_margin = Cm(MARGEM_ESQUERDA_CM)
        secao.bottom_margin = Cm(MARGEM_INFERIOR_CM)
        secao.right_margin = Cm(MARGEM_DIREITA_CM)
        secao.header_distance = Cm(DISTANCIA_CABECALHO_CM)

    def _definir_inicio_da_numeracao(self, secao):
        numeracao = OxmlElement("w:pgNumType")
        numeracao.set(qn("w:start"), PAGINA_INICIAL_CAPA)
        secao._sectPr.find(qn("w:pgMar")).addnext(numeracao)  # a ordem dos elementos é fixa no esquema

    def _pedir_atualizacao_de_campos(self):
        atualizar = OxmlElement("w:updateFields")
        atualizar.set(qn("w:val"), "true")
        self.doc.settings.element.append(atualizar)

    def iniciar_parte_textual(self):
        """Abre a seção textual: a partir dela o número da página aparece no canto superior direito."""
        secao = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._configurar_pagina(secao)
        for herdado in secao._sectPr.findall(qn("w:pgNumType")):
            secao._sectPr.remove(herdado)  # a contagem continua a da parte pré-textual
        secao.header.is_linked_to_previous = False
        paragrafo = secao.header.paragraphs[0]
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        self._campo(paragrafo, "PAGE", tamanho=TAMANHO_MENOR)

    # ------------------------------------------------------------------ estilos
    def _formatar_fonte(self, estilo, tamanho=TAMANHO_TEXTO, negrito=False):
        estilo.font.name = FONTE
        estilo.font.size = Pt(tamanho)
        estilo.font.bold = negrito
        estilo.font.italic = False
        estilo.font.color.rgb = PRETO
        fontes = estilo.element.get_or_add_rPr().get_or_add_rFonts()
        for atributo in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fontes.set(qn(atributo), FONTE)
        for tema in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if fontes.get(qn(tema)) is not None:
                del fontes.attrib[qn(tema)]

    def _configurar_estilos(self):
        estilos = self.doc.styles

        normal = estilos["Normal"]
        self._formatar_fonte(normal)
        normal.paragraph_format.line_spacing = ESPACAMENTO
        normal.paragraph_format.space_before = Pt(0)
        normal.paragraph_format.space_after = Pt(0)

        texto = estilos.add_style("Texto ABNT", 1)
        texto.base_style = normal
        texto.paragraph_format.first_line_indent = Cm(RECUO_PARAGRAFO_CM)
        texto.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        for nivel in NIVEIS_TITULO:
            titulo = estilos[f"Heading {nivel}"]
            self._formatar_fonte(titulo, negrito=nivel != 2)
            formato = titulo.paragraph_format
            formato.alignment = WD_ALIGN_PARAGRAPH.LEFT
            formato.line_spacing = ESPACAMENTO
            formato.space_before = Pt(0 if nivel == 1 else ESPACO_TITULO_PT)
            formato.space_after = Pt(ESPACO_TITULO_PT)
            formato.keep_with_next = True
            formato.page_break_before = nivel == 1

        pre_textual = estilos.add_style("Título pré-textual", 1)
        pre_textual.base_style = normal
        self._formatar_fonte(pre_textual, negrito=True)
        pre_textual.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pre_textual.paragraph_format.space_after = Pt(ESPACO_TITULO_PT)
        pre_textual.paragraph_format.page_break_before = True

        legenda = estilos["Caption"]
        self._formatar_fonte(legenda, tamanho=TAMANHO_MENOR)
        legenda.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        legenda.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        legenda.paragraph_format.space_before = Pt(ESPACO_LEGENDA_PT)
        legenda.paragraph_format.space_after = Pt(ESPACO_LEGENDA_PT)
        legenda.paragraph_format.keep_with_next = True

        fonte = estilos.add_style("Fonte ABNT", 1)
        fonte.base_style = normal
        self._formatar_fonte(fonte, tamanho=TAMANHO_MENOR)
        fonte.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fonte.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        fonte.paragraph_format.space_before = Pt(ESPACO_LEGENDA_PT)
        fonte.paragraph_format.space_after = Pt(ESPACO_APOS_FONTE_PT)

        referencia = estilos.add_style("Referência ABNT", 1)
        referencia.base_style = normal
        referencia.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        referencia.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        referencia.paragraph_format.space_after = Pt(TAMANHO_TEXTO)

    # ------------------------------------------------------------------ texto
    def _escrever(self, paragrafo, texto, negrito=None, tamanho=None):
        """Escreve o texto; **trechos** saem em negrito e *trechos* em itálico (termos estrangeiros)."""
        for indice_negrito, parte in enumerate(texto.split(MARCADOR_NEGRITO)):
            for indice_italico, trecho in enumerate(parte.split(MARCADOR_ITALICO)):
                if not trecho:
                    continue
                corrida = paragrafo.add_run(trecho)
                corrida.italic = indice_italico % 2 == 1
                if negrito is not None or indice_negrito % 2 == 1:
                    corrida.bold = True if indice_negrito % 2 == 1 else negrito
                if tamanho is not None:
                    corrida.font.size = Pt(tamanho)
        return paragrafo

    def _campo(self, paragrafo, instrucao, tamanho=None, provisorio=""):
        """Insere um campo do Word (PAGE, SEQ, TOC)."""
        partes = [("begin", None), (None, instrucao), ("separate", None), (None, None), ("end", None)]
        for tipo, codigo in partes:
            corrida = paragrafo.add_run()
            if tamanho is not None:
                corrida.font.size = Pt(tamanho)
            if tipo:
                marca = OxmlElement("w:fldChar")
                marca.set(qn("w:fldCharType"), tipo)
                if tipo == "begin":
                    marca.set(qn("w:dirty"), "true")
                corrida._r.append(marca)
            elif codigo:
                instr = OxmlElement("w:instrText")
                instr.set(qn("xml:space"), "preserve")
                instr.text = f" {codigo} "
                corrida._r.append(instr)
            else:
                corrida.text = provisorio

    def paragrafo(self, texto):
        return self._escrever(self.doc.add_paragraph(style="Texto ABNT"), texto)

    def alineas(self, itens):
        """Alíneas a), b), c)... conforme a NBR 6024."""
        for posicao, item in enumerate(itens):
            paragrafo = self.doc.add_paragraph(style="Normal")
            paragrafo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragrafo.paragraph_format.left_indent = Cm(2 * RECUO_PARAGRAFO_CM)
            paragrafo.paragraph_format.first_line_indent = Cm(-RECUO_PARAGRAFO_CM / 2)
            self._escrever(paragrafo, f"{chr(ord('a') + posicao)}) {item}")

    def titulo(self, texto, nivel=1):
        return self.doc.add_heading(texto, level=nivel)

    def titulo_centralizado(self, texto, no_sumario=False):
        """Título sem indicativo numérico (resumo, listas, sumário, referências)."""
        if not no_sumario:
            return self._escrever(self.doc.add_paragraph(style="Título pré-textual"), texto)
        paragrafo = self.doc.add_heading(texto, level=1)
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return paragrafo

    def linha(self, texto="", negrito=False, antes_pt=0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, tamanho=None, nova_pagina=False):
        """Linha solta de capa e folha de rosto."""
        paragrafo = self.doc.add_paragraph(style="Normal")
        paragrafo.alignment = alinhamento
        paragrafo.paragraph_format.page_break_before = nova_pagina
        paragrafo.paragraph_format.space_before = Pt(antes_pt)
        return self._escrever(paragrafo, texto, negrito=negrito, tamanho=tamanho)

    def natureza(self, texto, antes_pt=0):
        """Nota de natureza do trabalho: recuada do meio da mancha, fonte menor e espaço simples."""
        paragrafo = self.linha(texto, antes_pt=antes_pt, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, tamanho=TAMANHO_MENOR)
        paragrafo.paragraph_format.left_indent = Cm(RECUO_NATUREZA_CM)
        paragrafo.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        return paragrafo

    def bloco_simples(self, texto):
        """Parágrafo único, sem recuo, em espaço simples (resumo)."""
        paragrafo = self.doc.add_paragraph(style="Normal")
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragrafo.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        paragrafo.paragraph_format.space_after = Pt(TAMANHO_TEXTO)
        return self._escrever(paragrafo, texto)

    def palavras_chave(self, rotulo, termos):
        paragrafo = self.doc.add_paragraph(style="Normal")
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragrafo.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        paragrafo.add_run(f"{rotulo}: ").bold = True
        paragrafo.add_run(termos)

    def referencia(self, texto):
        return self._escrever(self.doc.add_paragraph(style="Referência ABNT"), texto)

    # ------------------------------------------------------------------ sumário e listas
    def sumario(self):
        paragrafo = self.doc.add_paragraph(style="Normal")
        self._campo(paragrafo, 'TOC \\o "1-3" \\h \\z \\u', provisorio="Atualize o campo (F9) para gerar o sumário.")

    def lista_de(self, rotulo):
        paragrafo = self.doc.add_paragraph(style="Normal")
        self._campo(paragrafo, f'TOC \\h \\z \\c "{rotulo}"', provisorio="Atualize o campo (F9) para gerar a lista.")

    # ------------------------------------------------------------------ ilustrações e tabelas
    def _legenda(self, rotulo, titulo):
        paragrafo = self.doc.add_paragraph(style="Caption")
        paragrafo.add_run(f"{rotulo} ")
        self._campo(paragrafo, f"SEQ {rotulo} \\* ARABIC", provisorio="0")
        self._escrever(paragrafo, f" – {titulo}")

    def _fonte(self, texto):
        self._escrever(self.doc.add_paragraph(style="Fonte ABNT"), f"Fonte: {texto}")

    def figura(self, caminho, titulo, fonte, largura_cm=LARGURA_FIGURA_CM):
        self._legenda("Figura", titulo)
        paragrafo = self.doc.add_paragraph(style="Normal")
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragrafo.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
        paragrafo.paragraph_format.keep_with_next = True
        paragrafo.add_run().add_picture(str(caminho), width=Cm(largura_cm))
        self._fonte(fonte)

    def tabela(self, titulo, cabecalho, linhas, larguras_cm, fonte, rotulo="Tabela", tamanho=TAMANHO_MENOR, esquerda=(0,)):
        """Tabela (dados numéricos, laterais abertas) ou Quadro (texto, bordas fechadas).

        `esquerda` indica as colunas alinhadas à esquerda; as demais são centralizadas.
        """
        self._legenda(rotulo, titulo)
        tabela = self.doc.add_table(rows=1 + len(linhas), cols=len(cabecalho))
        tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
        tabela.autofit = False
        self._margens_de_celula(tabela)

        fechada = rotulo == "Quadro"
        unida = not fechada and len(linhas) <= MAX_LINHAS_TABELA_UNIDA  # tabelas curtas não se dividem entre páginas
        for indice_linha, valores in enumerate([cabecalho] + list(linhas)):
            linha = tabela.rows[indice_linha]
            self._linha_indivisivel(linha, repetir=indice_linha == 0)
            for indice_coluna, valor in enumerate(valores):
                celula = linha.cells[indice_coluna]
                celula.width = Cm(larguras_cm[indice_coluna])
                paragrafo = celula.paragraphs[0]
                paragrafo.paragraph_format.line_spacing = ESPACAMENTO_SIMPLES
                paragrafo.paragraph_format.keep_with_next = indice_linha == 0 or (unida and indice_linha < len(linhas))
                cabeca = indice_linha == 0
                alinhar_esquerda = indice_coluna in esquerda and not cabeca
                paragrafo.alignment = WD_ALIGN_PARAGRAPH.LEFT if alinhar_esquerda else WD_ALIGN_PARAGRAPH.CENTER
                self._escrever(paragrafo, str(valor), negrito=cabeca, tamanho=tamanho)
                self._bordas(celula, fechada, cabeca, ultima=indice_linha == len(linhas))
        self._fonte(fonte)

    def quadro(self, titulo, cabecalho, linhas, larguras_cm, fonte, tamanho=TAMANHO_MENOR, esquerda=None):
        colunas_esquerda = tuple(range(len(cabecalho))) if esquerda is None else esquerda
        self.tabela(titulo, cabecalho, linhas, larguras_cm, fonte, rotulo="Quadro", tamanho=tamanho, esquerda=colunas_esquerda)

    def _margens_de_celula(self, tabela):
        propriedades = tabela._tbl.tblPr
        margens = OxmlElement("w:tblCellMar")
        for lado in ("top", "left", "bottom", "right"):
            margem = OxmlElement(f"w:{lado}")
            margem.set(qn("w:w"), str(int(Cm(MARGEM_CELULA_CM).twips)))
            margem.set(qn("w:type"), "dxa")
            margens.append(margem)
        propriedades.append(margens)

    def _linha_indivisivel(self, linha, repetir=False):
        propriedades = linha._tr.get_or_add_trPr()
        propriedades.append(OxmlElement("w:cantSplit"))
        if repetir:
            propriedades.append(OxmlElement("w:tblHeader"))

    def _bordas(self, celula, fechada, cabeca, ultima):
        lados = {"top": cabeca or fechada, "bottom": cabeca or ultima or fechada, "left": fechada, "right": fechada}
        bordas = OxmlElement("w:tcBorders")
        for lado in ("top", "left", "bottom", "right"):
            borda = OxmlElement(f"w:{lado}")
            borda.set(qn("w:val"), "single" if lados[lado] else "nil")
            if lados[lado]:
                borda.set(qn("w:sz"), ESPESSURA_BORDA)
                borda.set(qn("w:space"), "0")
                borda.set(qn("w:color"), "000000")
            bordas.append(borda)
        celula._tc.get_or_add_tcPr().append(bordas)

    def salvar(self, caminho):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(caminho))
