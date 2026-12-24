"""Estilo "caderno de oficina": paleta, fontes embutidas e traços à mão.

O GitHub mostra os SVGs dentro de <img>, que não baixa nada de fora. Por isso
as fontes vão embutidas em base64, cortadas para levar só as letras que cada
SVG usa (fica leve). Fontes em fontes/ (licença OFL).
"""
import base64
import hashlib
import html
import io
import logging
import os
import random
import re
import subprocess

from fontTools import subset
from fontTools.ttLib import TTFont

logging.getLogger("fontTools.subset").setLevel(logging.ERROR)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")
FONTES = os.path.join(RAIZ, "fontes")

# ------------------------------------------------------------------ paleta
# Paleta escura (dez/2026), tirada da referência do banner do LinkedIn:
# fundo grafite quase preto, traço claro, destaques laranja e azul.
# Os nomes continuam os do "caderno de oficina" para não mexer no desenho.
PAPEL = "#181920"        # superfície das folhas e fichas
PAPEL_2 = "#121318"      # folha na sombra
QUADRICULA = "#25272D"   # linhas do bloco de engenharia
PAUTA = "#282C2F"        # pauta das fichas
KRAFT = "#1D1F25"        # painéis (bancada)
KRAFT_2 = "#2A2C33"
FURO = "#0B0C0F"
FITA = "#50535C"         # fita (cinza fosco, translúcida)
GRAFITE = "#DDDFE0"      # texto principal
GRAFITE_2 = "#A9ABAE"    # texto secundário
LAPIS = "#727377"        # rótulos e traços apagados
TERRACOTA = "#FF693D"    # destaque laranja
TERRACOTA_CLARO = "#FF9C7A"
FOLHA = "#63B489"        # verde (ok / no ar)
CANETA = "#5B8AFE"       # destaque azul
ACAI = "#9AA3B5"
OCRE = "#E3B341"
SOMBRA = "#000000"
FUNDO = "#0F1014"        # fundo mais escuro (bordas, furos)
LUZ = "#23252D"          # brilho sutil sobre as superfícies

# famílias embutidas: nome curto no CSS -> arquivo
FAMILIAS = {
    "NR": "Newsreader-Regular.ttf",
    "NRD": "Newsreader-Display.ttf",
    "NRI": "Newsreader-Italic.ttf",
    "KA": "Kalam-Regular.ttf",
    "KAB": "Kalam-Bold.ttf",
    "PM": "IBMPlexMono-Regular.ttf",
    "PMM": "IBMPlexMono-Medium.ttf",
}
_cache_fonte = {}


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


# ------------------------------------------------------------------ fontes
def _subconjunto(arquivo, texto):
    chave = (arquivo, texto)
    if chave not in _cache_fonte:
        opts = subset.Options()
        opts.flavor = "woff"
        opts.layout_features = ["kern", "liga", "calt", "locl"]
        opts.name_IDs = []
        opts.hinting = False
        opts.notdef_outline = True
        fonte = TTFont(os.path.join(FONTES, arquivo))
        sub = subset.Subsetter(opts)
        sub.populate(text=texto)
        sub.subset(fonte)
        buf = io.BytesIO()
        fonte.flavor = "woff"
        fonte.save(buf)
        _cache_fonte[chave] = base64.b64encode(buf.getvalue()).decode()
    return _cache_fonte[chave]


def embutir_fontes(svg):
    """Troca /*FONTES*/ pelos @font-face das famílias citadas no SVG."""
    sem_estilo = re.sub(r"<(style|title|desc)\b.*?</\1>", "", svg, flags=re.S)
    texto = html.unescape(re.sub(r"<[^>]+>", "", sem_estilo))
    letras = "".join(sorted(set(texto) - set("\n\r\t"))) + " "
    regras = []
    for nome, arquivo in FAMILIAS.items():
        if re.search(rf"font-family:\s*'{nome}'", svg) or f"'{nome}'" in svg:
            b64 = _subconjunto(arquivo, letras)
            regras.append(f"@font-face{{font-family:'{nome}';src:url(data:font/woff;base64,{b64}) format('woff');}}")
    return svg.replace("/*FONTES*/", "\n    ".join(regras))


# ------------------------------------------------------------------ traços à mão
def traco(pontos, semente, tremor=0.7):
    """Caminho que passa pelos pontos com um tremidinho de mão."""
    r = random.Random(semente)
    pts = [(x + r.uniform(-tremor, tremor), y + r.uniform(-tremor, tremor)) for x, y in pontos]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2 + r.uniform(-tremor, tremor)
        my = (y0 + y1) / 2 + r.uniform(-tremor, tremor)
        d += f" Q{mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}"
    return d


def linha_mao(x1, y1, x2, y2, semente, tremor=0.7, partes=3):
    pts = [(x1 + (x2 - x1) * k / partes, y1 + (y2 - y1) * k / partes) for k in range(partes + 1)]
    return traco(pts, semente, tremor)


def retangulo_mao(x, y, w, h, semente, tremor=0.8):
    r = random.Random(semente)
    sobra = r.uniform(2, 5)  # o traço passa um pouco do ponto inicial, como à mão
    return traco([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y - 1), (x + sobra, y)], semente, tremor)


def circulo_mao(cx, cy, rx, ry, semente, voltas=1.08, tremor=0.9):
    import math
    r = random.Random(semente)
    ini = r.uniform(0, math.tau)
    n = 14
    pts = [(cx + rx * math.cos(ini + voltas * math.tau * k / n), cy + ry * math.sin(ini + voltas * math.tau * k / n))
           for k in range(n + 1)]
    return traco(pts, semente, tremor)


# ------------------------------------------------------------------ papel
def defs_papel(prefixo=""):
    """Filtros comuns: sombra macia e textura de papel."""
    return f"""<filter id="{prefixo}sombra" x="-8%" y="-8%" width="116%" height="130%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="{SOMBRA}" flood-opacity=".45"/>
    </filter>
    <filter id="{prefixo}grao" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7" result="ruido"/>
      <feColorMatrix in="ruido" type="matrix" values="0 0 0 0 .23  0 0 0 0 .18  0 0 0 0 .13  0 0 0 .09 0"/>
      <feComposite in2="SourceGraphic" operator="in"/>
    </filter>"""


def fita(x, y, w, h, angulo, semente, cor=FITA, opacidade=.5):
    """Pedaço de fita crepe com as pontas rasgadas."""
    r = random.Random(semente)
    pts = []
    for k in range(7):  # ponta esquerda, de cima para baixo
        pts.append((x + r.uniform(0, 3.5), y + h * k / 6))
    for k in range(7):  # ponta direita, de baixo para cima
        pts.append((x + w - r.uniform(0, 3.5), y + h - h * k / 6))
    p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    cx, cy = x + w / 2, y + h / 2
    return f"""<g transform="rotate({angulo} {cx:.1f} {cy:.1f})">
      <polygon points="{p}" fill="{cor}" fill-opacity="{opacidade}"/>
      <rect x="{x + 3}" y="{y + 2}" width="{w - 6}" height="{h * .32:.1f}" fill="#FFFFFF" fill-opacity=".22"/>
    </g>"""


def svg_base(w, h, titulo, corpo, css="", desc="", defs=""):
    d = f'<desc id="d">{html.escape(desc)}</desc>' if desc else ""
    rotulo = 't d' if desc else 't'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{rotulo}">
  <title id="t">{html.escape(titulo)}</title>{d}
  <defs>{defs}</defs>
  <style>
    /*FONTES*/
    {css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
{corpo}
</svg>
"""
    return embutir_fontes(svg)


# ------------------------------------------------------------------ arquivos
def salvar(nome, conteudo):
    caminho = os.path.join(ASSETS, nome)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"ok {os.path.relpath(caminho, RAIZ)} ({len(conteudo) // 1024} KB)")


def versionar_readme():
    """Publica cada imagem do README com a versão no nome: assets/v/<nome>.<hash>.svg.

    O CDN do GitHub ignora "?v=" e segura a cópia antiga por minutos; com nome novo
    não existe cópia antiga. O hash pula as fontes embutidas, que mudam de bytes a cada
    execução sem mudar o desenho. As versões do último commit ficam, para quem ainda
    estiver com a página anterior aberta.
    """
    caminho = os.path.join(RAIZ, "README.md")
    with open(caminho, encoding="utf-8") as f:
        texto = f.read()
    pasta = os.path.join(ASSETS, "v")
    os.makedirs(pasta, exist_ok=True)
    usados = set()

    def trocar(m):
        nome = m.group(1)                         # ex.: cards__comunica
        with open(os.path.join(ASSETS, *nome.split("__")) + ".svg", encoding="utf-8") as f:
            svg = f.read()
        desenho = re.sub(r"base64,[A-Za-z0-9+/=]+", "", svg)
        arquivo = f"{nome}.{hashlib.sha1(desenho.encode()).hexdigest()[:8]}.svg"
        destino = os.path.join(pasta, arquivo)
        if not os.path.exists(destino):
            with open(destino, "w", encoding="utf-8") as f:
                f.write(svg)
        usados.add(arquivo)
        return f"assets/v/{arquivo}"

    novo = re.sub(r"assets/v/(\w[\w-]*)\.[0-9a-f]{8}\.svg", trocar, texto)
    anterior = subprocess.run(["git", "show", "HEAD:README.md"], cwd=RAIZ, capture_output=True, text=True)
    if anterior.returncode == 0:
        usados |= set(re.findall(r"assets/v/([\w.-]+\.svg)", anterior.stdout))
        for arquivo in os.listdir(pasta):
            if arquivo not in usados:
                os.remove(os.path.join(pasta, arquivo))
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(novo)
    print("ok README.md (versões das imagens)")
