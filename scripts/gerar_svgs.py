"""Gera os SVGs do perfil no estilo "caderno de oficina".

Folha de bloco de engenharia no cabeçalho, fichas pautadas com fita crepe nos
projetos, títulos escritos em fita, uma bancada de painel perfurado com as
ferramentas penduradas e etiquetas de contato. Tudo SVG puro com as fontes
embutidas, porque o GitHub mostra o README dentro de <img>.

Uso: python scripts/gerar_svgs.py   (precisa de: pip install fonttools)
"""
import math
import os
import re
from xml.sax.saxutils import escape

from estilo import (ASSETS, CANETA, FOLHA, FUNDO, GRAFITE, GRAFITE_2, KRAFT, LAPIS, LUZ, OCRE,
                    PAPEL, PAPEL_2, QUADRICULA, TERRACOTA, TERRACOTA_CLARO, circulo_mao, defs_papel,
                    fita, mix, retangulo_mao, salvar, svg_base, traco, versionar_readme)
from mascote import mascote


def papel(x, y, w, h, rx=5, grad="papel-luz", grao="grao", sombra="sombra"):
    return f"""<g filter="url(#{sombra})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{grad})"/></g>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#000" filter="url(#{grao})"/>"""


GRAD_PAPEL = f"""<radialGradient id="papel-luz" cx=".28" cy=".18" r="1.1">
      <stop offset="0" stop-color="{LUZ}"/>
      <stop offset=".6" stop-color="{PAPEL}"/>
      <stop offset="1" stop-color="{PAPEL_2}"/>
    </radialGradient>"""


# ------------------------------------------------------------- cabeçalho
def vaso(cx, base_y, camadas=24, dur=3.2):
    """Vaso torcido impresso em PLA terracota, montado camada por camada."""
    partes = []
    for i in range(camadas):
        t = i / (camadas - 1)
        r = 26 + 20 * math.sin(math.pi * (0.25 + 0.85 * t))
        ang = math.radians(70 * t)
        y0 = base_y - i * 5.2
        pts = []
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x = sx * r * math.cos(ang) - sz * r * math.sin(ang)
            z = sx * r * math.sin(ang) + sz * r * math.cos(ang)
            pts.append((cx + (x - z) * 0.866, y0 + (x + z) * 0.5))
        topo = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        lado = " ".join(f"{x:.1f},{y + 5:.1f}" for x, y in pts)
        cor = mix("#B4583A", TERRACOTA_CLARO, .15 + .7 * t)
        partes.append(f"""<g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{dur * i / camadas:.2f}s" dur=".15s" fill="freeze"/>
      <polygon points="{lado}" fill="{mix(cor, '#5A2A1A', .35)}"/>
      <polygon points="{topo}" fill="{cor}" stroke="{mix(cor, '#FFF4EA', .3)}" stroke-width=".7"/>
    </g>""")
    # mesa de impressão desenhada a lápis
    m = 76
    def iso(x, z):
        return (cx + (x - z) * 0.866, base_y + 8 + (x + z) * 0.5)
    cantos = [iso(-m, -m), iso(m, -m), iso(m, m), iso(-m, m), iso(-m, -m)]
    linhas = []
    for k in range(-m + 25, m, 25):
        linhas.append(f'<path d="{traco([iso(k, -m), iso(k, m)], k, .4)}"/>')
        linhas.append(f'<path d="{traco([iso(-m, k), iso(m, k)], k + 99, .4)}"/>')
    return f"""<g>
    <path d="{traco(cantos, 5, .6)}Z" fill="{mix(PAPEL_2, KRAFT, .25)}" fill-opacity=".7" stroke="{GRAFITE_2}" stroke-width="1.2" stroke-linejoin="round"/>
    <g fill="none" stroke="{LAPIS}" stroke-opacity=".45" stroke-width=".8">{''.join(linhas)}</g>
    {''.join(partes)}
  </g>"""


def cabecalho():
    W, H = 840, 296
    TOPO = 36                      # faixa acima da folha, onde o mascote anda
    X0, PW, PH = 6, 828, 272       # folha
    dur = 3.2
    topo_txt, base_txt = 70, 150   # faixa vertical ocupada pelo nome
    passos = 20
    ys = [base_txt - (base_txt - topo_txt) * k / passos for k in range(passos + 1)]
    valores_y = ";".join(f"{y:.1f}" for y in ys)
    valores_h = ";".join(f"{base_txt - y:.1f}" for y in ys)
    valores_bico = ";".join(f"0 {y:.1f}" for y in ys)
    cc_svg, cc_css = mascote(W - 120, TOPO - 28)

    defs = f"""{defs_papel()}
    {GRAD_PAPEL}
    <pattern id="quadricula" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M16 0H0V16" fill="none" stroke="{QUADRICULA}" stroke-width=".7"/>
    </pattern>
    <pattern id="quadricula-80" width="80" height="80" patternUnits="userSpaceOnUse">
      <path d="M80 0H0V80" fill="none" stroke="{mix(QUADRICULA, GRAFITE, .12)}" stroke-width=".9"/>
    </pattern>
    <pattern id="camadas" width="8" height="4" patternUnits="userSpaceOnUse">
      <rect width="8" height="4" fill="{GRAFITE}"/>
      <rect y="3.1" width="8" height=".9" fill="{mix(GRAFITE, PAPEL, .3)}"/>
    </pattern>
    <clipPath id="impresso">
      <rect x="0" width="{PW}" y="{base_txt}" height="0">
        <animate attributeName="y" values="{valores_y}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
        <animate attributeName="height" values="{valores_h}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
      </rect>
    </clipPath>
    <clipPath id="folha"><rect width="{PW}" height="{PH}" rx="5"/></clipPath>"""

    css = f"""
    .nome {{ font: 64px 'NRD'; letter-spacing: -1.2px; }}
    .campo {{ font: 10.5px 'PM'; fill: {LAPIS}; letter-spacing: .4px; }}
    .v {{ font-family: 'PMM'; fill: {GRAFITE_2}; }}
    .sub {{ font: 21px 'NRI'; fill: {GRAFITE}; }}
    {cc_css}"""

    corpo = f"""  {cc_svg}
  <g transform="translate({X0} {TOPO})">
  {papel(0, 0, PW, PH)}
  <g clip-path="url(#folha)">
    <rect width="{PW}" height="{PH}" fill="url(#quadricula)"/>
    <rect width="{PW}" height="{PH}" fill="url(#quadricula-80)"/>
    <!-- cabeçalho do bloco de engenharia -->
    <rect width="{PW}" height="30" fill="{PAPEL}" fill-opacity=".92"/>
    <path d="M0 30.5H{PW}" stroke="{mix(QUADRICULA, GRAFITE, .3)}" stroke-width="1"/>
    <text x="{PW - 28}" y="20" class="campo" text-anchor="end">Belém <tspan class="v">·</tspan> Pará <tspan class="v">·</tspan> Brasil</text>
    <path d="M{PW - 178} 8c-4 0-6.5 2.8-6.5 6.2 0 4.4 6.5 10.3 6.5 10.3s6.5-5.9 6.5-10.3C{PW - 171.5} 10.8 {PW - 174} 8 {PW - 178} 8z" fill="none" stroke="{TERRACOTA}" stroke-width="1.4"/>
    <circle cx="{PW - 178}" cy="14.4" r="2" fill="{TERRACOTA}"/>
  </g>
  {fita(-18, 6, 92, 26, -38, 3)}
  {fita(PW - 60, PH - 26, 86, 24, -32, 8)}

  <!-- nome impresso camada por camada (descido para centralizar na folha) -->
  <g transform="translate(0 16)">
  <g clip-path="url(#impresso)">
    <text x="30" y="136" class="nome" fill="url(#camadas)">Mayke Wendrell</text>
  </g>
  <g fill="none" stroke="{GRAFITE}" stroke-width="1.4" stroke-linejoin="round">
    <animateTransform attributeName="transform" type="translate" values="{valores_bico}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
    <animate attributeName="opacity" from="1" to="0" begin="{dur}s" dur=".5s" fill="freeze"/>
    <g>
      <animateTransform attributeName="transform" type="translate" values="34 0;500 0;34 0" dur=".4s" repeatCount="indefinite"/>
      <rect x="-10" y="-26" width="20" height="13" rx="2.5" fill="{PAPEL}"/>
      <path d="M-5 -13h10l-3 9h-4z" fill="{GRAFITE}"/>
      <circle cy="-2" r="2.3" fill="{TERRACOTA}" stroke="none"/>
      <path d="M0 -26V-64"/>
    </g>
  </g>
  </g>

  <!-- o que eu faço -->
  <g opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="{dur - .4}s" dur=".8s" fill="freeze"/>
    <text x="32" y="198" class="sub">estudante, maker e dev em Belém do Pará</text>
  </g>

  {vaso(690, 206, dur=dur)}
  </g>"""
    return svg_base(W, H + TOPO, "Mayke Wendrell", corpo, css,
                    desc="Folha de bloco de engenharia: o nome Mayke Wendrell sendo impresso em 3D camada por camada, "
                         "ao lado de um vaso torcido de PLA. Estudante, maker e dev em Belém do Pará. "
                         "Em cima da folha, o mascote do Claude Code anda, para e varre.",
                    defs=defs)


# ------------------------------------------------------------- rabiscos dos cards
def rabisco(tipo):
    """Desenho a traço no canto da ficha (área ~56x56 com origem em 0,0)."""
    tr = f'fill="none" stroke="{GRAFITE}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if tipo == "roda":
        letras = "".join(
            f'<circle cx="{28 + 21 * math.cos(a):.1f}" cy="{28 + 21 * math.sin(a):.1f}" r="{4.2 if k == 0 else 3}" '
            f'fill="{TERRACOTA if k == 0 else PAPEL}" stroke="{GRAFITE}" stroke-width="1.2"/>'
            for k, a in enumerate(math.radians(-90 + 36 * j) for j in range(10)))
        return f"""<path d="{circulo_mao(28, 28, 21, 21, 31)}" {tr} stroke-opacity=".35"/>
    <g class="gira">{letras}</g>
    <path d="M28 28v-9" {tr}/><circle cx="28" cy="28" r="5" fill="{GRAFITE}"/>"""
    if tipo == "pulso":
        return f"""<path d="{traco([(2, 32), (14, 32), (19, 18), (27, 44), (33, 24), (37, 32), (54, 32)], 12, .5)}"
      fill="none" stroke="{TERRACOTA}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="130" class="traco-anim"/>"""
    if tipo == "cubo":
        return f"""<g class="flutua">
      <path d="M28 7 48 18 28 29 8 18z" fill="{TERRACOTA_CLARO}" {tr[12:]}/>
      <path d="M8 18v22l20 11V29z" fill="{mix(TERRACOTA, PAPEL, .25)}" {tr[12:]}/>
      <path d="M48 18v22L28 51V29z" fill="{TERRACOTA}" {tr[12:]}/>
      <path d="M12 24l12 6.6M12 29l12 6.6M12 34l12 6.6" stroke="{PAPEL}" stroke-opacity=".5" stroke-width="1"/>
    </g>"""
    if tipo == "chip":
        pinos = "".join(f'<path d="M{15 + 8 * k} 5v7M{15 + 8 * k} 44v7" {tr}/>' for k in range(4))
        return f"""{pinos}<path d="{retangulo_mao(8, 12, 40, 32, 41, .6)}" fill="{mix(PAPEL, KRAFT, .3)}" {tr[12:]}/>
    <path d="{retangulo_mao(16, 19, 16, 12, 42, .4)}" fill="none" stroke="{GRAFITE}" stroke-width="1.2" stroke-linecap="round"/>
    <circle cx="40" cy="36" r="3.2" fill="{FOLHA}" class="led"/>"""
    if tipo == "monitor":
        return f"""<path d="{retangulo_mao(4, 7, 48, 34, 51, .6)}" fill="{PAPEL}" {tr[12:]}/>
    <path d="{traco([(10, 26), (19, 26), (23, 17), (29, 33), (33, 24), (46, 24)], 52, .4)}" fill="none" stroke="{FOLHA}"
      stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="80" class="traco-anim"/>
    <path d="M28 41v8M19 50h18" {tr}/>"""
    if tipo == "cnc":
        # pórtico da CNC indo e voltando sobre a chapa de ACM, deixando o corte
        return f"""<path d="M4 48H52" {tr}/>
    <path d="{retangulo_mao(7, 42, 42, 5, 61, .3)}" fill="{mix(LAPIS, PAPEL, .45)}" stroke="{GRAFITE}" stroke-width="1.1"/>
    <path d="M14 44.5H42" stroke="{TERRACOTA}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="28" class="corte"/>
    <path d="M10 48V12M46 48V12M7 12H49" {tr}/>
    <path d="M7 16H49" fill="none" stroke="{GRAFITE}" stroke-width="1" stroke-opacity=".45"/>
    <g class="vai">
      <path d="{retangulo_mao(23, 9, 10, 15, 62, .3)}" fill="{OCRE}" {tr[12:]}/>
      <path d="M28 24v14" stroke="{GRAFITE}" stroke-width="1.6" stroke-linecap="round"/>
      <path d="M26 39.5l2 2 2-2" fill="none" stroke="{TERRACOTA}" stroke-width="1.3" stroke-linecap="round"/>
    </g>"""
    raise ValueError(tipo)


CSS_RABISCOS = """
    .traco-anim { animation: traco 3s ease-in-out infinite; }
    @keyframes traco { from { stroke-dashoffset: 130; } 60%, to { stroke-dashoffset: 0; } }
    .gira { transform-origin: 28px 28px; animation: gira 18s linear infinite; }
    @keyframes gira { to { transform: rotate(360deg); } }
    .flutua { animation: flutua 3.5s ease-in-out infinite; }
    @keyframes flutua { 50% { transform: translateY(-2.5px); } }
    .led { animation: pisca 1.6s ease-in-out infinite; }
    @keyframes pisca { 50% { opacity: .3; } }
    .vai { animation: vai 2.4s ease-in-out infinite alternate; }
    @keyframes vai { from { transform: translateX(-10px); } to { transform: translateX(10px); } }
    .corte { animation: corte 4.8s ease-in-out infinite; }
    @keyframes corte { 0% { stroke-dashoffset: 28; } 50%, 100% { stroke-dashoffset: 0; } }
    .gira-st { transform-box: fill-box; transform-origin: center; animation: gira 6s linear infinite; }"""


# ------------------------------------------------------------- fichas de projeto
STATUS = {
    "online": ("no ar", FOLHA),
    "repo": ("código aberto", CANETA),
    "privado": ("privado", GRAFITE_2),
    "obra": ("em produção", OCRE),
}


CSS_RODAPE = f"""
    .ferr {{ font: 11.5px 'PM'; fill: {mix(LAPIS, GRAFITE, .35)}; letter-spacing: .2px; }}
    .st   {{ font: 11.5px 'PMM'; letter-spacing: .2px; }}"""


def rodape_ficha(x0, x1, y, ferramentas, rotulo, cor):
    """Última linha das fichas: ferramentas à esquerda, situação à direita."""
    return f"""<text x="{x0}" y="{y}" class="ferr">{escape(" · ".join(ferramentas))}</text>
  <circle cx="{x1 - 7.1 * len(rotulo) - 9:.1f}" cy="{y - 4}" r="3" fill="{cor}"/>
  <text x="{x1}" y="{y}" class="st" text-anchor="end" fill="{cor}">{escape(rotulo)}</text>"""


def card(nome, titulo, linhas, ferramentas, status, tipo):
    W, H = 410, 168
    x, y, w, h = 6, 6, 398, 150
    rotulo, cor = STATUS[status]
    desc = "".join(f'<text x="{x + 24}" y="{y + 75 + 21 * k}" class="desc">{escape(l)}</text>'
                   for k, l in enumerate(linhas))
    css = f"""
    .tit  {{ font: 25px 'NRD'; fill: {GRAFITE}; letter-spacing: -.3px; }}
    .desc {{ font: 15px 'NR'; fill: {GRAFITE_2}; }}{CSS_RODAPE}{CSS_RABISCOS}"""
    corpo = f"""  {papel(x, y, w, h, rx=6)}
  <text x="{x + 24}" y="{y + 42}" class="tit">{escape(titulo)}</text>
  {desc}
  {rodape_ficha(x + 24, x + w - 24, y + 128, ferramentas, rotulo, cor)}
  <g transform="translate({x + w - 66} {y + 14}) scale(.8)">{rabisco(tipo)}</g>"""
    svg = svg_base(W, H, f"{titulo}: {' '.join(linhas)}", corpo, css,
                   defs=defs_papel() + GRAD_PAPEL)
    salvar(f"cards/{nome}.svg", svg)


PROJETOS = [
    ("comunica", "Comunica",
     ["Comunicação alternativa para pessoas com", "paralisia cerebral: roda de palavras e joystick."],
     ["HTML", "JS", "ESP32-C3"], "repo", "roda"),
    ("controle3d", "Controle ESP32 em 3D",
     ["Vista explodida interativa do controle,", "com a ficha técnica de cada peça."],
     ["Three.js", "GLB"], "online", "chip"),
    ("cnc", "CNC feita em casa",
     ["Do zero, uma CNC de 2,2 × 6,1 m para cortar", "chapas de ACM de letreiros e fachadas."],
     ["mecânica", "elétrica", "DDCS V3.1"], "obra", "cnc"),
    ("ccms", "CCMS",
     ["Gestão de engenharia clínica e assistência", "técnica mecatrônica, com demo no ar."],
     ["TypeScript"], "privado", "monitor"),
]


# ------------------------------------------------------------- crachás de hackathon
def cracha(nome, evento, titulo, lema, linhas, ferramentas, cor, rotulo, cor_rotulo, atraso):
    """Crachá de evento pendurado no cordão, com o projeto do hackathon."""
    W, H = 410, 304
    cx = W / 2
    bx, by, bw, bh = 16, 80, 378, 204        # cartão do crachá
    fosca = mix(cor, PAPEL, .35)
    desc = "".join(f'<text x="{bx + 24}" y="{by + 128 + 21 * k}" class="desc">{escape(l)}</text>'
                   for k, l in enumerate(linhas))
    css = f"""
    .ev   {{ font: 11.5px 'PMM'; fill: {cor}; letter-spacing: .4px; }}
    .tit  {{ font: 36px 'NRD'; fill: {GRAFITE}; letter-spacing: -.7px; }}
    .lema {{ font: 17px 'NRI'; fill: {GRAFITE}; }}
    .desc {{ font: 15px 'NR'; fill: {GRAFITE_2}; }}{CSS_RODAPE}
    .balanca {{ transform-origin: {cx}px 0px; animation: balanca 6s ease-in-out infinite; animation-delay: -{atraso}s; }}
    @keyframes balanca {{ 0%, 100% {{ transform: rotate(-.8deg); }} 50% {{ transform: rotate(.8deg); }} }}"""
    corpo = f"""  <g class="balanca">
    <path d="M{cx - 46} -4L{cx - 5} 60M{cx + 46} -4L{cx + 5} 60" stroke="{fosca}" stroke-width="9"/>
    <rect x="{cx - 9}" y="55" width="18" height="11" rx="3" fill="{GRAFITE_2}"/>
    <path d="M{cx} 66V{by + 12}" stroke="{GRAFITE_2}" stroke-width="2"/>
    {papel(bx, by, bw, bh, rx=8)}
    <rect x="{cx - 18}" y="{by + 10}" width="36" height="6" rx="3" fill="{FUNDO}"/>
    <text x="{bx + 24}" y="{by + 42}" class="ev">{escape(evento)}</text>
    <text x="{bx + 24}" y="{by + 78}" class="tit">{escape(titulo)}</text>
    <text x="{bx + 24}" y="{by + 102}" class="lema">{escape(lema)}</text>
    {desc}
    {rodape_ficha(bx + 24, bx + bw - 24, by + bh - 22, ferramentas, rotulo, cor_rotulo)}
  </g>"""
    svg = svg_base(W, H, f"Crachá do {evento}: {titulo}. {lema} {' '.join(linhas)}", corpo, css,
                   defs=defs_papel() + GRAD_PAPEL)
    salvar(f"hackathons/{nome}.svg", svg)


HACKATHONS = [
    ("porta-aberta", "Hackathon TJPA 2026", "Porta Aberta", "A IA entende. A regra decide.",
     ["Atendimento único do TJPA: a pessoa conta", "o problema e regras auditáveis decidem."],
     ["Next.js", "TypeScript", "IA"], CANETA, "finalista", TERRACOTA, 0),
    ("katuu", "Hackathon DIB · Belém", "Katuu", "Certeza no rio.",
     ["Peixe agendado no Ver-o-Peso: quem compra", "reserva hoje e só paga após a conferência."],
     ["TypeScript", "app web"], FOLHA, "no ar", FOLHA, 2.1),
]


# ------------------------------------------------------------- títulos das seções
def titulo(nome, texto):
    """Só o texto, sem fundo: uma versão para cada tema do GitHub (via <picture> no README)."""
    for tema, cor in (("claro", FUNDO), ("escuro", GRAFITE)):
        css = f".t {{ font: 29px 'NRD'; fill: {cor}; letter-spacing: -.4px; }}"
        salvar(f"titulos/{nome}-{tema}.svg",
               svg_base(330, 56, texto, f'  <text x="8" y="38" class="t">{escape(texto)}</text>', css))


# ------------------------------------------------------------- bancada
ICONES = os.path.join(ASSETS, "icons")
FERRAMENTAS = [
    [("html5", "HTML"), ("css3", "CSS"), ("javascript", "JavaScript"), ("php", "PHP"), ("cpp", "C++"), ("git", "Git")],
    [("esp32", "ESP32"), ("arduino", "Arduino"), ("blender", "Blender"), ("ollama", "Ollama"), ("linux", "Linux"),
     ("obsidian", "Obsidian")],
]


def _icone(nome, x, y, tam):
    with open(os.path.join(ICONES, f"{nome}.svg"), encoding="utf-8") as f:
        bruto = f.read()
    m = re.search(r'<svg x="[^"]*" y="[^"]*" width="[^"]*" height="[^"]*" (viewBox="[^"]*")>(.*?)</svg>', bruto, re.S)
    return f'<svg x="{x}" y="{y}" width="{tam}" height="{tam}" {m.group(1)}>{m.group(2)}</svg>'


def bancada():
    W, H = 840, 232
    x, y, w, h = 6, 6, 828, 214
    passo = (w - 48) / 6
    itens = []
    for linha, fila in enumerate(FERRAMENTAS):
        for col, (arq, rotulo) in enumerate(fila):
            cx, ty = x + 24 + passo * (col + .5), y + 28 + 92 * linha
            itens.append(f"""{_icone(arq, round(cx - 18), ty, 36)}
  <text x="{cx:.1f}" y="{ty + 59}" class="rot" text-anchor="middle">{escape(rotulo)}</text>""")
    css = f"""
    .rot {{ font: 11.5px 'PM'; fill: {GRAFITE_2}; letter-spacing: .2px; }}
    .o {{ fill: {GRAFITE}; }}"""
    corpo = f"""  {papel(x, y, w, h, rx=6)}
  {"".join(itens)}"""
    nomes = ", ".join(r for fila in FERRAMENTAS for _, r in fila)
    salvar("bancada.svg", svg_base(W, H, f"Bancada: {nomes}", corpo, css, defs=defs_papel() + GRAD_PAPEL))


# ------------------------------------------------------------- contato
def etiqueta_contato(nome, texto, detalhe):
    W, H = 270, 84
    x, y, w, h = 6, 6, 258, 66
    css = f"""
    .t {{ font: 20px 'NRD'; fill: {GRAFITE}; letter-spacing: -.2px; }}
    .d {{ font: 11.5px 'PM'; fill: {mix(LAPIS, GRAFITE, .35)}; }}"""
    corpo = f"""  {papel(x, y, w, h, rx=6)}
  <text x="{x + 20}" y="{y + 31}" class="t">{escape(texto)}</text>
  <text x="{x + 20}" y="{y + 50}" class="d">{escape(detalhe)}</text>
  <path d="M{x + w - 30} {y + 30}l10 -10m-7.5 0h7.5v7.5" fill="none" stroke="{GRAFITE_2}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>"""
    salvar(f"contato/{nome}.svg", svg_base(W, H, f"{texto}: {detalhe}", corpo, css, defs=defs_papel() + GRAD_PAPEL))


if __name__ == "__main__":
    salvar("cabecalho.svg", cabecalho())
    for p in PROJETOS:
        card(*p)
    for h in HACKATHONS:
        cracha(*h)
    for nome, texto in (("projetos", "projetos"), ("hackathons", "hackathons"), ("diario", "diário de bordo"),
                        ("bancada", "bancada"), ("contato", "contato")):
        titulo(nome, texto)
    bancada()
    etiqueta_contato("linkedin", "LinkedIn", "in/maykewendrell")
    etiqueta_contato("email", "E-mail", "me manda um oi")
    etiqueta_contato("instagram", "Instagram", "@maykilovy")
    versionar_readme()
