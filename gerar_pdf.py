"""Gera APRESENTACAO.pdf a partir de APRESENTACAO.md usando apenas Python (ReportLab).

Sem HTML e sem CSS: o layout Ã© montado com objetos nativos do ReportLab
(Paragraph, Table, Preformatted, Drawing, cores e fontes do sistema).

Uso:
    .\\.venv\\Scripts\\python.exe gerar_pdf.py

DependÃªncias (jÃ¡ presentes na .venv deste projeto):
    pip install reportlab pypdf pymupdf
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    ListFlowable,
    ListItem,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

RAIZ = Path(__file__).resolve().parent
ORIGEM = RAIZ / "APRESENTACAO.md"
DESTINO = RAIZ / "APRESENTACAO.pdf"

# --------------------------- Identidade visual --------------------------- #
PINK = colors.HexColor("#E75480")
PINK_DARK = colors.HexColor("#B62F5B")
PINK_SOFT = colors.HexColor("#FFF3F7")
PINK_LINE = colors.HexColor("#F4CFDC")
INK = colors.HexColor("#2D2D2D")
MUTED = colors.HexColor("#6D6266")
WHITE = colors.white

LARGURA, ALTURA = A4
MARGEM_X = 18 * mm
MARGEM_TOPO = 18 * mm
MARGEM_BAIXO = 20 * mm
LARGURA_TEXTO = LARGURA - 2 * MARGEM_X


# --------------------------- Fontes (Windows) --------------------------- #
def _registrar_fontes() -> dict[str, str]:
    """Registra fontes do Windows; cai para fontes padrÃ£o se faltar alguma."""
    candidatos = {
        "UI": "C:/Windows/Fonts/segoeui.ttf",
        "UI-Bold": "C:/Windows/Fonts/segoeuib.ttf",
        "UI-Italic": "C:/Windows/Fonts/segoeuii.ttf",
        "UI-BoldItalic": "C:/Windows/Fonts/segoeuiz.ttf",
        "Titulo": "C:/Windows/Fonts/georgia.ttf",
        "Titulo-Bold": "C:/Windows/Fonts/georgiab.ttf",
        "Mono": "C:/Windows/Fonts/consola.ttf",
        "Mono-Bold": "C:/Windows/Fonts/consolab.ttf",
        "Emoji": "C:/Windows/Fonts/seguiemj.ttf",
    }
    nomes = {}
    for nome, caminho in candidatos.items():
        if Path(caminho).exists():
            pdfmetrics.registerFont(TTFont(nome, caminho))
            nomes[nome] = nome
    # fallback seguro
    nomes.setdefault("UI", "Helvetica")
    nomes.setdefault("UI-Bold", "Helvetica-Bold")
    nomes.setdefault("UI-Italic", "Helvetica-Oblique")
    nomes.setdefault("UI-BoldItalic", "Helvetica-BoldOblique")
    nomes.setdefault("Titulo", nomes["UI-Bold"])
    nomes.setdefault("Titulo-Bold", nomes["UI-Bold"])
    nomes.setdefault("Mono", "Courier")
    nomes.setdefault("Mono-Bold", "Courier-Bold")
    nomes.setdefault("Emoji", nomes["UI"])
    return nomes


FONTES = _registrar_fontes()


# --------------------------- Estilos --------------------------- #
def _estilos() -> dict[str, ParagraphStyle]:
    base = dict(fontName=FONTES["UI"], fontSize=10.2, leading=14, textColor=INK)
    return {
        "corpo": ParagraphStyle(
            "corpo", **base, alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=5
        ),
        "corpo_centro": ParagraphStyle(
            "corpo_centro", **base, alignment=TA_CENTER, spaceAfter=5
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName=FONTES["Titulo-Bold"],
            fontSize=16,
            leading=20,
            textColor=PINK_DARK,
            spaceBefore=10,
            spaceAfter=8,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName=FONTES["Titulo-Bold"],
            fontSize=11.5,
            leading=15,
            textColor=colors.HexColor("#8F2B4D"),
            spaceBefore=6,
            spaceAfter=4,
        ),
        "bala": ParagraphStyle(
            "bala",
            fontName=FONTES["UI"],
            fontSize=10.2,
            leading=13.5,
            textColor=INK,
            alignment=TA_LEFT,
            spaceBefore=0,
            spaceAfter=1,
        ),
        "bala_sub": ParagraphStyle(
            "bala_sub",
            fontName=FONTES["UI"],
            fontSize=9.8,
            leading=13,
            textColor=INK,
            leftIndent=8,
            spaceBefore=0,
            spaceAfter=1,
        ),
        "tabela": ParagraphStyle(
            "tabela", fontName=FONTES["UI"], fontSize=9.2, leading=12, textColor=INK
        ),
        "tabela_head": ParagraphStyle(
            "tabela_head",
            fontName=FONTES["UI-Bold"],
            fontSize=9.2,
            leading=12,
            textColor=WHITE,
        ),
        "code": ParagraphStyle(
            "code",
            fontName=FONTES["Mono"],
            fontSize=8.1,
            leading=10.8,
            textColor=colors.HexColor("#40343A"),
        ),
        "quote": ParagraphStyle(
            "quote",
            fontName=FONTES["UI-Italic"],
            fontSize=10.5,
            leading=14.5,
            textColor=colors.HexColor("#4A3A40"),
            spaceBefore=0,
            spaceAfter=0,
        ),
        "toc_titulo": ParagraphStyle(
            "toc_titulo",
            fontName=FONTES["Titulo-Bold"],
            fontSize=24,
            leading=30,
            textColor=PINK_DARK,
            spaceBefore=0,
            spaceAfter=10,
        ),
        "toc_item": ParagraphStyle(
            "toc_item",
            fontName=FONTES["UI"],
            fontSize=10.5,
            leading=15,
            textColor=INK,
            spaceBefore=0,
            spaceAfter=0,
        ),
        "capa_titulo": ParagraphStyle(
            "capa_titulo",
            fontName=FONTES["Titulo-Bold"],
            fontSize=44,
            leading=48,
            textColor=WHITE,
            alignment=TA_LEFT,
        ),
        "capa_sub": ParagraphStyle(
            "capa_sub",
            fontName=FONTES["UI"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#FFE6EF"),
            alignment=TA_LEFT,
            spaceBefore=6,
        ),
        "capa_desc": ParagraphStyle(
            "capa_desc",
            fontName=FONTES["UI"],
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#FFE6EF"),
            alignment=TA_LEFT,
            spaceBefore=10,
        ),
        "capa_info": ParagraphStyle(
            "capa_info",
            fontName=FONTES["UI"],
            fontSize=9,
            leading=12,
            textColor=WHITE,
            alignment=TA_LEFT,
        ),
    }


EST = _estilos()


# --------------------------- UtilitÃ¡rios de texto --------------------------- #
def _eh_emoji(ch: str) -> bool:
    # Cobre os emojis usados no documento (sÃ­mbolos, dingbats, emoticons etc.).
    cat = unicodedata.category(ch)
    if cat in ("So", "Sk"):
        return ord(ch) > 0x2600
    cp = ord(ch)
    return (
        0x1F300 <= cp <= 0x1FAFF
        or 0x2600 <= cp <= 0x27BF
        or 0x231A <= cp <= 0x23FF
        or 0x2B00 <= cp <= 0x2BFF
        or 0xFE00 <= cp <= 0xFE0F
        or cp == 0x200D
    )


def _esc(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _inline(texto: str) -> str:
    """Converte markdown inline para markup do ReportLab (sem CSS)."""
    partes: list[str] = []
    i = 0
    while i < len(texto):
        # negrito+itÃ¡lico / negrito / itÃ¡lico / cÃ³digo
        if texto.startswith("**", i):
            fim = texto.find("**", i + 2)
            if fim != -1:
                partes.append(f"<b>{_inline(texto[i + 2:fim])}</b>")
                i = fim + 2
                continue
        if texto.startswith("`", i):
            fim = texto.find("`", i + 1)
            if fim != -1:
                codigo = _esc(texto[i + 1 : fim])
                partes.append(
                    f'<font name="{FONTES["Mono"]}" color="#9C2549">{codigo}</font>'
                )
                i = fim + 1
                continue
        if texto.startswith("*", i) and not texto.startswith("**", i):
            fim = texto.find("*", i + 1)
            if fim != -1:
                partes.append(f"<i>{_inline(texto[i + 1:fim])}</i>")
                i = fim + 1
                continue

        ch = texto[i]
        if _eh_emoji(ch):
            # Agrupa sequÃªncia de emoji/variaÃ§Ã£o/joiner.
            j = i
            while j < len(texto) and _eh_emoji(texto[j]):
                j += 1
            bloco = _esc(texto[i:j])
            partes.append(f'<font name="{FONTES["Emoji"]}">{bloco}</font>')
            i = j
        else:
            partes.append(_esc(ch))
            i += 1
    return "".join(partes)


def _normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = re.sub(r"[^\w\s\-.,:()/]", " ", t)
    return re.sub(r"\s+", " ", t).strip().lower()


# --------------------------- Flowables auxiliares --------------------------- #
class Linha(Flowable):
    """Linha horizontal colorida (substitui <hr>/border CSS)."""

    def __init__(self, largura: float, cor=colors.HexColor("#F4CFDC"), esp=0.8):
        super().__init__()
        self.largura_linha = largura
        self.cor = cor
        self.esp = esp
        self.width = largura
        self.height = 6

    def draw(self):
        self.canv.setStrokeColor(self.cor)
        self.canv.setLineWidth(self.esp)
        self.canv.line(0, 3, self.largura_linha, 3)


class BlocoCita(Flowable):
    """CitaÃ§Ã£o com barra lateral pink, desenhada nativamente."""

    def __init__(self, texto: str, estilo: ParagraphStyle, largura: float):
        super().__init__()
        self.largura_total = largura
        self.texto = texto
        self.estilo = estilo
        inner = largura - 18
        self.para = Paragraph(_inline(texto), estilo)
        _, self.h = self.para.wrap(inner, 10_000)
        self.height = self.h + 14
        self.width = largura

    def wrap(self, availWidth, availHeight):
        inner = availWidth - 18
        _, self.h = self.para.wrap(inner, availHeight)
        self.height = self.h + 14
        self.width = availWidth
        return self.width, self.height

    def draw(self):
        self.canv.saveState()
        # fundo
        self.canv.setFillColor(PINK_SOFT)
        self.canv.setStrokeColor(PINK_LINE)
        self.canv.setLineWidth(0.4)
        self.canv.roundRect(0, 0, self.largura_total, self.height, 4, fill=1, stroke=1)
        # barra lateral
        self.canv.setFillColor(PINK)
        self.canv.rect(0, 0, 4, self.height, fill=1, stroke=0)
        self.canv.restoreState()
        self.para.drawOn(self.canv, 14, 7)


class MarcadorSecao(Flowable):
    """Marca a posicao da secao para montar o sumario com paginas."""

    def __init__(self, chave: str, mapa: dict[str, int]):
        super().__init__()
        self.chave = chave
        self.mapa = mapa
        self.width = 0
        self.height = 0.1

    def draw(self):
        # pagina exibida: capa=1 (sem numero), sumario=2 => "Pagina 1", conteudo=3 => "Pagina 2"...
        pagina = max(int(self.canv.getPageNumber()) - 1, 1)
        self.mapa[self.chave] = pagina


# --------------------------- Documento / capa --------------------------- #
class DocApresentacao(BaseDocTemplate):
    def __init__(self, arquivo: str, mapa_paginas: dict[str, int] | None = None):
        super().__init__(
            arquivo,
            pagesize=A4,
            leftMargin=MARGEM_X,
            rightMargin=MARGEM_X,
            topMargin=MARGEM_TOPO,
            bottomMargin=MARGEM_BAIXO,
            title="Pink Fashion - Equipe 12 | Documento de apresentaÃ§Ã£o",
            author="Equipe 12",
            subject="Sistema de Loja de Roupas e CalÃ§ados",
        )
        self.mapa_paginas = {} if mapa_paginas is None else mapa_paginas
        frame = Frame(
            MARGEM_X,
            MARGEM_BAIXO,
            LARGURA_TEXTO,
            ALTURA - MARGEM_TOPO - MARGEM_BAIXO,
            id="normal",
        )
        frame_capa = Frame(0, 0, LARGURA, ALTURA, id="capa")
        self.addPageTemplates(
            [
                PageTemplate(id="Capa", frames=[frame_capa], onPage=self._desenhar_capa),
                PageTemplate(id="Conteudo", frames=[frame], onPage=self._desenhar_rodape),
            ]
        )

    def afterFlowable(self, flowable):
        if isinstance(flowable, MarcadorSecao):
            # page Ã© 1-based dentro do PDF fÃ­sico; conteÃºdo comeÃ§a na pÃ¡gina 3.
            pagina_fisica = self.page
            pagina_conteudo = max(pagina_fisica - 2, 1)
            self.mapa_paginas[flowable.chave] = pagina_conteudo

    def _desenhar_capa(self, canv, doc):
        canv.saveState()
        # fundo em faixas (gradiente suave sem CSS)
        etapas = 80
        topo = ALTURA
        for i in range(etapas):
            t = i / max(etapas - 1, 1)
            r = (231 + (248 - 231) * t) / 255
            g = (84 + (174 - 84) * t) / 255
            b = (128 + (198 - 128) * t) / 255
            canv.setFillColor(colors.Color(r, g, b))
            y = topo - (i + 1) * (topo / etapas)
            canv.rect(0, y, LARGURA, topo / etapas + 1, fill=1, stroke=0)

        # cÃ­rculo decorativo
        canv.setFillColor(colors.Color(1, 1, 1, 0.12))
        canv.circle(LARGURA - 20 * mm, 30 * mm, 55 * mm, fill=1, stroke=0)
        canv.setStrokeColor(colors.Color(1, 1, 1, 0.35))
        canv.setLineWidth(1)
        canv.circle(15 * mm, ALTURA * 0.55, 35 * mm, fill=0, stroke=1)

        # selo superior
        canv.setStrokeColor(colors.Color(1, 1, 1, 0.75))
        canv.setLineWidth(0.8)
        canv.roundRect(MARGEM_X, ALTURA - 28 * mm, 42 * mm, 9 * mm, 4.5 * mm, fill=0, stroke=1)
        canv.setFillColor(WHITE)
        canv.setFont(FONTES["UI-Bold"], 9)
        canv.drawCentredString(MARGEM_X + 21 * mm, ALTURA - 24.8 * mm, "EQUIPE 12")

        # flor emoji no canto superior direito
        canv.setFont(FONTES["Emoji"], 22)
        canv.drawRightString(LARGURA - MARGEM_X, ALTURA - 26 * mm, "ðŸŒ¸")

        # tÃ­tulo
        canv.setFillColor(WHITE)
        canv.setFont(FONTES["Titulo-Bold"], 48)
        canv.drawString(MARGEM_X, ALTURA * 0.58 + 18, "Pink")
        canv.drawString(MARGEM_X, ALTURA * 0.58 - 32, "Fashion")

        # subtÃ­tulo
        canv.setFillColor(colors.HexColor("#FFE6EF"))
        canv.setFont(FONTES["UI"], 15)
        canv.drawString(MARGEM_X, ALTURA * 0.58 - 62, "Sistema de Loja de Roupas e CalÃ§ados")

        # linha
        canv.setStrokeColor(WHITE)
        canv.setLineWidth(2)
        canv.line(MARGEM_X, ALTURA * 0.58 - 82, MARGEM_X + 45 * mm, ALTURA * 0.58 - 82)

        # descriÃ§Ã£o
        canv.setFont(FONTES["UI"], 9.5)
        canv.drawString(
            MARGEM_X,
            ALTURA * 0.58 - 104,
            "VENDAS  Â|  GRADE DE TAMANHOS  Â|  TROCAS  Â|  RELATÃ“RIOS",
        )

        # tags
        tags = ["PYTHON", "STREAMLIT", "PANDAS", "PYTEST"]
        x = MARGEM_X
        y = ALTURA * 0.58 - 132
        canv.setFont(FONTES["UI-Bold"], 7.8)
        for tag in tags:
            tw = pdfmetrics.stringWidth(tag, FONTES["UI-Bold"], 7.8)
            pad = 8
            canv.setFillColor(colors.Color(1, 1, 1, 0.18))
            canv.setStrokeColor(colors.Color(1, 1, 1, 0.40))
            canv.roundRect(x, y - 4, tw + pad * 2, 16, 8, fill=1, stroke=1)
            canv.setFillColor(WHITE)
            canv.drawString(x + pad, y, tag)
            x += tw + pad * 2 + 8

        # rodapÃ© da capa
        canv.setStrokeColor(colors.Color(1, 1, 1, 0.5))
        canv.setLineWidth(0.8)
        canv.line(MARGEM_X, 34 * mm, LARGURA - MARGEM_X, 34 * mm)
        canv.setFillColor(WHITE)
        canv.setFont(FONTES["UI-Bold"], 10)
        canv.drawString(MARGEM_X, 26 * mm, "Documento de apoio para a apresentaÃ§Ã£o")
        canv.setFont(FONTES["UI"], 8.5)
        canv.setFillColor(colors.HexColor("#FFE6EF"))
        canv.drawString(MARGEM_X, 21 * mm, "DEZEMBRO DE 2026")
        canv.setFont(FONTES["UI-Bold"], 8.5)
        canv.drawRightString(LARGURA - MARGEM_X, 23 * mm, "PINK FASHION")
        canv.restoreState()

    def _desenhar_rodape(self, canv, doc):
        canv.saveState()
        # nao desenha na capa
        if doc.page == 1:
            canv.restoreState()
            return
        y = 12 * mm
        canv.setStrokeColor(PINK_LINE)
        canv.setLineWidth(0.7)
        canv.line(MARGEM_X, y + 5 * mm, LARGURA - MARGEM_X, y + 5 * mm)
        canv.setFillColor(MUTED)
        canv.setFont(FONTES["UI"], 7.5)
        canv.drawString(MARGEM_X, y, "Pink Fashion · Equipe 12")
        # numeracao: sumario = 1, conteudo = 2...
        numero = doc.page - 1
        total = getattr(doc, "total_conteudo", "?")
        canv.drawRightString(LARGURA - MARGEM_X, y, f"Página {numero} de {total}")
        canv.restoreState()

# --------------------------- Parser do Markdown ---------------------------
def _coletar_blocos(md: str) -> list[dict]:
    linhas = md.splitlines()
    blocos: list[dict] = []
    i = 0
    while i < len(linhas):
        linha = linhas[i]
        if not linha.strip():
            i += 1
            continue
        if linha.strip() == "---":
            i += 1
            continue
        # code fence
        if linha.startswith("```"):
            i += 1
            codigo = []
            while i < len(linhas) and not linhas[i].startswith("```"):
                codigo.append(linhas[i])
                i += 1
            if i < len(linhas):
                i += 1  # fecha ```
            blocos.append({"tipo": "code", "texto": "\n".join(codigo)})
            continue
        # heading
        if linha.startswith("### "):
            blocos.append({"tipo": "h3", "texto": linha[4:].strip()})
            i += 1
            continue
        if linha.startswith("## "):
            blocos.append({"tipo": "h2", "texto": linha[3:].strip()})
            i += 1
            continue
        if linha.startswith("# "):
            blocos.append({"tipo": "h1", "texto": linha[2:].strip()})
            i += 1
            continue
        # table
        if linha.startswith("|"):
            tabela = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                tabela.append(linhas[i].strip())
                i += 1
            blocos.append({"tipo": "tabela", "linhas": tabela})
            continue
        # blockquote
        if linha.startswith("> "):
            partes = []
            while i < len(linhas) and (linhas[i].startswith("> ") or linhas[i].strip() == ">"):
                partes.append(linhas[i][2:].strip() if linhas[i].startswith("> ") else "")
                i += 1
            blocos.append({"tipo": "quote", "texto": " ".join(p for p in partes if p)})
            continue
        # unordered list (com possÃ­vel sublista indentada)
        if linha.startswith("- "):
            itens = []
            while i < len(linhas):
                atual = linhas[i]
                if atual.startswith("- "):
                    itens.append({"texto": atual[2:].strip(), "sub": []})
                    i += 1
                elif atual.startswith("    - ") and itens:
                    itens[-1]["sub"].append(atual[6:].strip())
                    i += 1
                elif not atual.strip():
                    if i + 1 < len(linhas) and (
                        linhas[i + 1].startswith("- ") or linhas[i + 1].startswith("    - ")
                    ):
                        i += 1
                    else:
                        break
                else:
                    break
            blocos.append({"tipo": "ul", "itens": itens})
            continue
        # ordered list
        m = re.match(r"^(\d+)\.\s+(.*)", linha)
        if m:
            itens = []
            while i < len(linhas):
                atual = linhas[i]
                m2 = re.match(r"^(\d+)\.\s+(.*)", atual)
                if m2:
                    itens.append({"texto": m2.group(2).strip(), "sub": []})
                    i += 1
                elif atual.startswith("    - ") and itens:
                    itens[-1]["sub"].append(atual[6:].strip())
                    i += 1
                elif not atual.strip():
                    if i + 1 < len(linhas) and (
                        re.match(r"^\d+\.\s+", linhas[i + 1]) or linhas[i + 1].startswith("    - ")
                    ):
                        i += 1
                    else:
                        break
                else:
                    break
            blocos.append({"tipo": "ol", "itens": itens})
            continue
        # parÃ¡grafo
        partes = [linha.strip()]
        i += 1
        while i < len(linhas):
            prox = linhas[i]
            if not prox.strip():
                break
            if (
                prox.startswith(("#", "```", "|", "> ", "- "))
                or re.match(r"^\d+\.\s+", prox)
                or prox.strip() == "---"
            ):
                break
            partes.append(prox.strip())
            i += 1
        blocos.append({"tipo": "p", "texto": " ".join(partes)})
    return blocos


def _parse_tabela(linhas: list[str]) -> tuple[list[str], list[list[str]]]:
    def separar(linha: str) -> list[str]:
        return [c.strip() for c in linha.strip().strip("|").split("|")]

    cab = separar(linhas[0])
    corpo = []
    for linha in linhas[2:]:  # pula separador |---|
        if linha.strip().startswith("|") and "---" not in linha:
            corpo.append(separar(linha))
    return cab, corpo


def _fluxo_lista(itens: list[dict], ordenada: bool) -> list[Flowable]:
    flow: list[Flowable] = []
    for idx, item in enumerate(itens, start=1):
        marcador = f"{idx}." if ordenada else "â€¢"
        txt = (
            f'<font name="{FONTES["UI-Bold"]}" color="#E75480">{_esc(marcador)}</font>'
            f"  {_inline(item['texto'])}"
        )
        flow.append(Paragraph(txt, EST["bala"]))
        for sub in item.get("sub", []):
            subtxt = f'<font color="#E75480">â€“</font>  {_inline(sub)}'
            flow.append(Paragraph(subtxt, EST["bala_sub"]))
    flow.append(Spacer(1, 2 * mm))
    return flow


def _montar_story(mapa_paginas: dict[str, int] | None = None) -> list[Flowable]:
    mapa = {} if mapa_paginas is None else mapa_paginas
    md = ORIGEM.read_text(encoding="utf-8")
    blocos = _coletar_blocos(md)

    story: list[Flowable] = []

    # CAPA
    story.append(NextPageTemplate("Conteudo"))
    # ocupa o frame da capa (desenho Ã© feito no onPage da capa)
    story.append(Spacer(1, 1))
    story.append(PageBreak())

    # SUMARIO
    titulos_h2 = [
        b["texto"]
        for b in blocos
        if b["tipo"] == "h2" and not b["texto"].startswith("Sistema de Loja")
    ]
    story.append(Paragraph("Sumário", EST["toc_titulo"]))
    story.append(Linha(LARGURA_TEXTO, cor=PINK, esp=1.2))
    story.append(Spacer(1, 4 * mm))

    for titulo in titulos_h2:
        chave = _normalizar(titulo)
        pagina = mapa.get(chave)
        num = str(pagina) if pagina else "-"
        esquerda = Paragraph(_inline(titulo), EST["toc_item"])
        direita = Paragraph(
            f'<font name="{FONTES["UI-Bold"]}" color="#B62F5B">{_esc(num)}</font>',
            ParagraphStyle("tocn", parent=EST["toc_item"], alignment=2),
        )
        t = Table([[esquerda, direita]], colWidths=[LARGURA_TEXTO - 18 * mm, 18 * mm])
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.4, PINK_LINE),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        story.append(t)

    story.append(PageBreak())

    # CONTEÃšDO
    pular_primeiro_h2 = True
    intro_pendente: list[str] = []

    for bloco in blocos:
        tipo = bloco["tipo"]

        if tipo == "h1":
            continue

        if tipo == "h2" and pular_primeiro_h2 and "Sistema de Loja" in bloco["texto"]:
            pular_primeiro_h2 = False
            continue

        # bloco de introduÃ§Ã£o (dois parÃ¡grafos iniciais) em cartÃ£o
        if tipo == "p" and bloco["texto"].startswith("**Documento de apoio"):
            intro_pendente.append(bloco["texto"])
            continue
        if intro_pendente and tipo == "p":
            intro_pendente.append(bloco["texto"])
            texto_intro = "<br/><br/>".join(_inline(x) for x in intro_pendente)
            cartao = Table(
                [[Paragraph(texto_intro, ParagraphStyle("intro", parent=EST["corpo"], alignment=TA_LEFT, spaceAfter=0))]],
                colWidths=[LARGURA_TEXTO],
            )
            cartao.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), PINK_SOFT),
                        ("BOX", (0, 0), (-1, -1), 0.6, PINK_LINE),
                        ("LINEBEFORE", (0, 0), (0, -1), 4, PINK),
                        ("TOPPADDING", (0, 0), (-1, -1), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                        ("LEFTPADDING", (0, 0), (-1, -1), 12),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ]
                )
            )
            story.append(cartao)
            story.append(Spacer(1, 4 * mm))
            intro_pendente = []
            continue

        if tipo == "h2":
            chave = _normalizar(bloco["texto"])
            story.append(Spacer(1, 1 * mm))
            story.append(MarcadorSecao(chave, mapa))
            story.append(Paragraph(_inline(bloco["texto"]), EST["h2"]))
            story.append(Linha(LARGURA_TEXTO, cor=PINK_LINE, esp=1))
            story.append(Spacer(1, 1.5 * mm))
            continue

        if tipo == "h3":
            story.append(Paragraph(_inline(bloco["texto"]), EST["h3"]))
            continue

        if tipo == "p":
            story.append(Paragraph(_inline(bloco["texto"]), EST["corpo"]))
            continue

        if tipo == "ul":
            story.extend(_fluxo_lista(bloco["itens"], ordenada=False))
            continue

        if tipo == "ol":
            story.extend(_fluxo_lista(bloco["itens"], ordenada=True))
            continue

        if tipo == "tabela":
            cab, corpo = _parse_tabela(bloco["linhas"])
            if not cab:
                continue
            ncols = len(cab)
            if ncols == 2:
                larguras = [LARGURA_TEXTO * 0.38, LARGURA_TEXTO * 0.62]
            else:
                larguras = [LARGURA_TEXTO / ncols] * ncols
            dados = [[Paragraph(_inline(c), EST["tabela_head"]) for c in cab]]
            for linha in corpo:
                linha = (linha + [""] * ncols)[:ncols]
                dados.append([Paragraph(_inline(c), EST["tabela"]) for c in linha])
            tabela = Table(dados, colWidths=larguras, repeatRows=1)
            tabela.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), PINK),
                        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PINK_SOFT]),
                        ("FONTNAME", (0, 0), (-1, 0), FONTES["UI-Bold"]),
                        ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("INNERGRID", (0, 0), (-1, -1), 0.4, PINK_LINE),
                        ("BOX", (0, 0), (-1, -1), 0.6, PINK_LINE),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            story.append(tabela)
            story.append(Spacer(1, 3 * mm))
            continue

        if tipo == "code":
            estilo_code = ParagraphStyle(
                "codeblk",
                fontName=FONTES["Mono"],
                fontSize=7.6,
                leading=10.2,
                textColor=colors.HexColor("#3E343A"),
            )
            pre = Preformatted(bloco["texto"], estilo_code)
            caixa = Table([[pre]], colWidths=[LARGURA_TEXTO])
            caixa.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FBF4F7")),
                        ("BOX", (0, 0), (-1, -1), 0.5, PINK_LINE),
                        ("LINEBEFORE", (0, 0), (0, -1), 3, PINK),
                        ("TOPPADDING", (0, 0), (-1, -1), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                        ("LEFTPADDING", (0, 0), (-1, -1), 10),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            story.append(caixa)
            story.append(Spacer(1, 3 * mm))
            continue

        if tipo == "quote":
            story.append(Spacer(1, 1 * mm))
            story.append(BlocoCita(bloco["texto"], EST["quote"], LARGURA_TEXTO))
            story.append(Spacer(1, 2 * mm))
            continue

    return story



def _construir(mapa_paginas: dict[str, int] | None = None, total: int | None = None) -> dict[str, int]:
    mapa: dict[str, int] = {} if mapa_paginas is None else mapa_paginas
    doc = DocApresentacao(str(DESTINO), mapa_paginas=mapa)
    if total is not None:
        doc.total_conteudo = total
    story = _montar_story(mapa_paginas=mapa)
    doc.build(story)
    return mapa


def _mapear_paginas_por_texto(pdf: Path, titulos: list[str]) -> dict[str, int]:
    """Le o PDF gerado e encontra a pagina real de cada secao."""
    import pymupdf

    doc = pymupdf.open(str(pdf))
    mapa: dict[str, int] = {}
    try:
        for titulo in titulos:
            chave = _normalizar(titulo)
            agulha = _normalizar(titulo)
            for i in range(2, len(doc)):  # pula capa e sumario
                texto = _normalizar(doc[i].get_text())
                if agulha in texto:
                    mapa[chave] = i  # pagina exibida: sumario=1, conteudo=2...
                    break
    finally:
        doc.close()
    return mapa


def main() -> None:
    if not ORIGEM.exists():
        raise SystemExit(f"Arquivo nao encontrado: {ORIGEM}")

    md = ORIGEM.read_text(encoding="utf-8")
    titulos = [
        b["texto"]
        for b in _coletar_blocos(md)
        if b["tipo"] == "h2" and not b["texto"].startswith("Sistema de Loja")
    ]

    # Passagem 1: gera para descobrir a paginacao real.
    _construir(mapa_paginas={}, total=None)

    mapa = _mapear_paginas_por_texto(DESTINO, titulos)
    total_conteudo = len(PdfReader(str(DESTINO)).pages) - 1

    # Passagem 2: reconstroi com sumario e rodape corretos.
    _construir(mapa_paginas=mapa, total=total_conteudo)

    # Passagem final de seguranca.
    mapa2 = _mapear_paginas_por_texto(DESTINO, titulos)
    total_final = len(PdfReader(str(DESTINO)).pages) - 1
    if mapa2 != mapa or total_final != total_conteudo:
        _construir(mapa_paginas=mapa2, total=total_final)

    paginas = len(PdfReader(str(DESTINO)).pages)
    tamanho = DESTINO.stat().st_size / 1024
    print(f"PDF gerado: {DESTINO}")
    print(f"{paginas} paginas | {tamanho:.0f} KB")
    print("Tecnologia: Python nativo + ReportLab (sem HTML/CSS)")
    print("Sumario:")
    for tt in titulos:
        print(f"  - {tt} -> p.{mapa2.get(_normalizar(tt), '?')}")


if __name__ == "__main__":
    main()
