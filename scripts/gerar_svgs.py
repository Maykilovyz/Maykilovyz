"""Gera os SVGs do perfil no estilo "caderno de oficina".

Folha de bloco de engenharia no cabeçalho, fichas pautadas com fita crepe nos
projetos, títulos escritos em fita, uma bancada de painel perfurado com as
ferramentas penduradas e etiquetas de contato. Tudo SVG puro com as fontes
embutidas, porque o GitHub mostra o README dentro de <img>.

Uso: python scripts/gerar_svgs.py   (precisa de: pip install fonttools)
"""
import datetime as dt
import math
import os
import re
from xml.sax.saxutils import escape

from estilo import (ACAI, ASSETS, CANETA, FITA, FOLHA, FURO, GRAFITE, GRAFITE_2, KRAFT,
                    KRAFT_2, LAPIS, OCRE, PAPEL, PAPEL_2, PAUTA, QUADRICULA, TERRACOTA,
                    TERRACOTA_CLARO, circulo_mao, defs_papel, fita, linha_mao, mix,
                    retangulo_mao, salvar, svg_base, traco, versionar_readme)
from mascote import mascote

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def papel(x, y, w, h, rx=5, grad="papel-luz", grao="grao", sombra="sombra"):
    return f"""<g filter="url(#{sombra})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{grad})"/></g>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#000" filter="url(#{grao})"/>"""


GRAD_PAPEL = f"""<radialGradient id="papel-luz" cx=".28" cy=".18" r="1.1">
      <stop offset="0" stop-color="{mix(PAPEL, '#FFFFFF', .45)}"/>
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
    hoje = dt.date.today()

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
    .mao {{ font: 18px 'KA'; fill: {CANETA}; }}
    .nota {{ font: 15px 'KA'; fill: {GRAFITE_2}; }}
    {cc_css}"""

    progresso = retangulo_mao(0, 0, 170, 12, 21, .6)
    corpo = f"""  {cc_svg}
  <g transform="translate({X0} {TOPO})">
  {papel(0, 0, PW, PH)}
  <g clip-path="url(#folha)">
    <rect width="{PW}" height="{PH}" fill="url(#quadricula)"/>
    <rect width="{PW}" height="{PH}" fill="url(#quadricula-80)"/>
    <!-- cabeçalho do bloco de engenharia -->
    <rect width="{PW}" height="30" fill="{PAPEL}" fill-opacity=".92"/>
    <path d="M0 30.5H{PW}" stroke="{mix(QUADRICULA, GRAFITE, .3)}" stroke-width="1"/>
    <text x="30" y="19.5" class="campo">projeto <tspan class="v">perfil</tspan>   ·   folha <tspan class="v">01</tspan>   ·   data <tspan class="v">{MESES[hoje.month - 1]}/{hoje.year}</tspan></text>
    <text x="{PW - 28}" y="20" class="campo" text-anchor="end">Belém <tspan class="v">·</tspan> Pará <tspan class="v">·</tspan> Brasil</text>
    <path d="M{PW - 178} 8c-4 0-6.5 2.8-6.5 6.2 0 4.4 6.5 10.3 6.5 10.3s6.5-5.9 6.5-10.3C{PW - 171.5} 10.8 {PW - 174} 8 {PW - 178} 8z" fill="none" stroke="{TERRACOTA}" stroke-width="1.4"/>
    <circle cx="{PW - 178}" cy="14.4" r="2" fill="{TERRACOTA}"/>
  </g>
  {fita(-18, 6, 92, 26, -38, 3)}
  {fita(PW - 60, PH - 26, 86, 24, -32, 8)}

  <!-- nome impresso camada por camada -->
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

  <!-- o que eu faço -->
  <g opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="{dur - .4}s" dur=".8s" fill="freeze"/>
    <text x="32" y="180" class="sub">estudante, maker e dev em Belém do Pará</text>
    <text x="32" y="212" class="mao">código, circuito e peça 3D, de preferência pra ajudar alguém</text>
    <path d="{traco([(32, 220), (200, 223), (420, 219), (470, 221)], 4, .9)}" fill="none" stroke="{CANETA}" stroke-opacity=".55" stroke-width="1.3" stroke-linecap="round"/>
  </g>

  <!-- andamento da impressão -->
  <text x="32" y="251" class="nota">impressão</text>
  <g transform="translate(108 240)">
    <clipPath id="barra"><rect x="1" y="1" width="168" height="10" rx="2"/></clipPath>
    <g clip-path="url(#barra)">
      <rect x="1" y="1" width="0" height="10" fill="{TERRACOTA_CLARO}">
        <animate attributeName="width" from="0" to="168" dur="{dur}s" fill="freeze"/>
        <animate attributeName="fill" to="{mix(FOLHA, PAPEL, .35)}" begin="{dur}s" dur=".4s" fill="freeze"/>
      </rect>
    </g>
    <path d="{progresso}" fill="none" stroke="{GRAFITE_2}" stroke-width="1.2" stroke-linecap="round"/>
  </g>
  <text x="290" y="251" class="nota">em andamento…
    <animate attributeName="opacity" to="0" begin="{dur}s" dur=".01s" fill="freeze"/>
  </text>
  <g opacity="0">
    <animate attributeName="opacity" to="1" begin="{dur}s" dur=".4s" fill="freeze"/>
    <text x="290" y="251" class="nota" style="fill:{FOLHA}">pronta!</text>
    <path d="{traco([(346, 244), (351, 250), (363, 236)], 2, .5)}" fill="none" stroke="{FOLHA}" stroke-width="2" stroke-linecap="round"/>
  </g>

  <!-- anotação do desenho -->
  <text x="512" y="76" class="nota" style="fill:{CANETA}">vaso torcido</text>
  <text x="512" y="94" class="nota" style="fill:{CANETA};font-size:13.5px">24 camadas, PLA</text>
  <path d="{traco([(556, 102), (566, 120), (590, 128)], 9, .6)}" fill="none" stroke="{CANETA}" stroke-width="1.3" stroke-linecap="round"/>
  <path d="{traco([(582, 122), (591, 128), (582, 133)], 10, .4)}" fill="none" stroke="{CANETA}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>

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
    raise ValueError(tipo)


CSS_RABISCOS = """
    .traco-anim { animation: traco 3s ease-in-out infinite; }
    @keyframes traco { from { stroke-dashoffset: 130; } 60%, to { stroke-dashoffset: 0; } }
    .gira { transform-origin: 28px 28px; animation: gira 18s linear infinite; }
    @keyframes gira { to { transform: rotate(360deg); } }
    .flutua { animation: flutua 3.5s ease-in-out infinite; }
    @keyframes flutua { 50% { transform: translateY(-2.5px); } }
    .led { animation: pisca 1.6s ease-in-out infinite; }
    @keyframes pisca { 50% { opacity: .3; } }"""


# ------------------------------------------------------------- fichas de projeto
STATUS = {
    "online": ("no ar", FOLHA),
    "repo": ("código aberto", CANETA),
    "privado": ("privado", GRAFITE_2),
}


def card(nome, area, titulo, linhas, ferramentas, status, tipo, angulo, semente):
    W, H = 410, 182
    x, y, w, h = 14, 16, 382, 150
    rotulo, cor = STATUS[status]
    pauta = "".join(f'<path d="M{x} {y + 92 + 22 * k}H{x + w}" stroke="{PAUTA}" stroke-width=".9"/>' for k in range(3))
    desc = "".join(f'<text x="{x + 20}" y="{y + 89 + 22 * k}" class="desc">{escape(l)}</text>'
                   for k, l in enumerate(linhas))
    ferr = "  ·  ".join(ferramentas)
    sx = x + w - 20  # status alinhado à direita
    if status == "privado":
        icone = (f'<g transform="translate({sx - 8.2 * len(rotulo) - 20} {y + 126})" fill="none" stroke="{cor}" '
                 f'stroke-width="1.4" stroke-linecap="round"><rect x="0" y="5" width="11" height="9" rx="1.5"/>'
                 f'<path d="M2.5 5V3a3 3 0 0 1 6 0v2"/></g>')
    elif status == "online":
        icone = f'<circle cx="{sx - 8.2 * len(rotulo) - 12}" cy="{y + 135}" r="3.6" fill="{cor}" class="led"/>'
    else:
        icone = (f'<path d="{traco([(sx - 8.2 * len(rotulo) - 22, y + 131), (sx - 8.2 * len(rotulo) - 26, y + 135), (sx - 8.2 * len(rotulo) - 22, y + 139)], 3, .3)}'
                 f'M{sx - 8.2 * len(rotulo) - 15} {y + 131}l4 4-4 4" fill="none" stroke="{cor}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    css = f"""
    .area {{ font: 10.5px 'PMM'; fill: {LAPIS}; letter-spacing: 1.2px; }}
    .tit  {{ font: 25px 'NRD'; fill: {GRAFITE}; letter-spacing: -.3px; }}
    .desc {{ font: 15px 'NR'; fill: {GRAFITE_2}; }}
    .ferr {{ font: 15.5px 'KA'; fill: {GRAFITE_2}; }}
    .st   {{ font: 15.5px 'KAB'; }}{CSS_RABISCOS}"""
    corpo = f"""  <g transform="rotate({angulo} {W / 2} {H / 2})">
  {papel(x, y, w, h, rx=4)}
  {pauta}
  <path d="M{x} {y + 52}H{x + w}" stroke="{TERRACOTA}" stroke-opacity=".55" stroke-width="1.1"/>
  <text x="{x + 20}" y="{y + 22}" class="area">{escape(area.upper())}</text>
  <text x="{x + 20}" y="{y + 47}" class="tit">{escape(titulo)}</text>
  {desc}
  <text x="{x + 20}" y="{y + 139}" class="ferr">{escape(ferr)}</text>
  {icone}
  <text x="{sx}" y="{y + 139}" class="st" text-anchor="end" fill="{cor}">{rotulo}</text>
  <g transform="translate({x + w - 74} {y + 4})">{rabisco(tipo)}</g>
  {fita(x + w / 2 - 38, y - 12, 76, 22, angulo * -2 + 2, semente)}
  </g>"""
    svg = svg_base(W, H, f"{titulo}: {' '.join(linhas)}", corpo, css,
                   defs=defs_papel() + GRAD_PAPEL)
    salvar(f"cards/{nome}.svg", svg)


PROJETOS = [
    ("comunica", "acessibilidade · CAA", "Comunica",
     ["Comunicação alternativa para pessoas com", "paralisia cerebral: roda de palavras e joystick."],
     ["HTML", "JS", "ESP32-C3"], "repo", "roda", -1.1, 11),
    ("queda", "IoT · IA", "Detector de queda",
     ["ESP32, MPU6050 e IA para perceber uma queda", "na hora e avisar quem cuida."],
     ["ESP32", "MPU6050", "IA"], "repo", "pulso", .9, 12),
    ("controle3d", "hardware · visualização 3D", "Controle ESP32 em 3D",
     ["Vista explodida interativa do controle,", "com a ficha técnica de cada peça."],
     ["Three.js", "GLB"], "online", "chip", .7, 13),
    ("printhub3d", "impressão 3D · plataforma", "PrintHub3D",
     ["Liga quem precisa de uma peça a quem tem", "impressora 3D, do arquivo à entrega."],
     ["JS", "3D"], "privado", "cubo", -.8, 14),
    ("ccms", "SaaS · engenharia clínica", "CCMS",
     ["Gestão de engenharia clínica e assistência", "técnica mecatrônica, com demo no ar."],
     ["TypeScript"], "privado", "monitor", -.5, 15),
]


# ------------------------------------------------------------- crachás de hackathon
def cracha(nome, evento, papel_, titulo, lema, linhas, ferramentas, cor, carimbo, nota, semente, atraso):
    """Crachá de evento pendurado no cordão, com o projeto do hackathon."""
    W, H = 410, 352
    cx = W / 2
    bx, by, bw, bh = 28, 92, 354, 240        # cartão do crachá
    escura = mix(cor, GRAFITE, .35)
    desc = "".join(f'<text x="{bx + 22}" y="{by + 146 + 20 * k}" class="desc">{escape(l)}</text>'
                   for k, l in enumerate(linhas))
    codigo = "".join(f'<rect x="{bx + 22 + k * 4.6:.1f}" y="{by + bh - 30}" width="{(1.2, 2.4, 1.2, 3)[(k * 7 + semente) % 4]}" height="16" fill="{GRAFITE_2}" fill-opacity=".55"/>'
                     for k in range(22))
    selo = ""
    if carimbo:
        sx, sy = bx + bw - 78, by + bh - 34
        selo = f"""<g transform="rotate(-9 {sx} {sy})" class="carimbo">
      <path d="{circulo_mao(sx, sy, 58, 21, semente + 40, 1.02, .8)}" fill="none" stroke="{TERRACOTA}" stroke-width="2.4"/>
      <text x="{sx}" y="{sy + 7}" class="selo" text-anchor="middle">{escape(carimbo)}</text>
    </g>"""
    if nota:
        selo += f"""<text x="{bx + bw - 22}" y="{by + bh - 17}" class="nota" text-anchor="end">{escape(nota)}</text>"""
    css = f"""
    .ev   {{ font: 11px 'PMM'; fill: {PAPEL}; letter-spacing: 1.6px; }}
    .papel {{ font: 10.5px 'PMM'; fill: {LAPIS}; letter-spacing: 1.4px; }}
    .tit  {{ font: 38px 'NRD'; fill: {GRAFITE}; letter-spacing: -.7px; }}
    .lema {{ font: 17px 'NRI'; fill: {escura}; }}
    .desc {{ font: 15px 'NR'; fill: {GRAFITE_2}; }}
    .ferr {{ font: 15px 'KA'; fill: {GRAFITE_2}; }}
    .nota {{ font: 15px 'KAB'; fill: {FOLHA}; }}
    .selo {{ font: 19px 'KAB'; fill: {TERRACOTA}; letter-spacing: 1.5px; }}
    .carimbo {{ opacity: .9; }}
    .balanca {{ transform-origin: {cx}px 0px; animation: balanca 5s ease-in-out infinite; animation-delay: -{atraso}s; }}
    @keyframes balanca {{ 0%, 100% {{ transform: rotate(-1.4deg); }} 50% {{ transform: rotate(1.4deg); }} }}"""
    defs = f"""{defs_papel()}{GRAD_PAPEL}
    <linearGradient id="cordao" x1="0" x2="1"><stop offset="0" stop-color="{escura}"/><stop offset=".5" stop-color="{cor}"/><stop offset="1" stop-color="{escura}"/></linearGradient>
    <linearGradient id="faixa" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{mix(cor, '#FFFFFF', .12)}"/><stop offset="1" stop-color="{escura}"/></linearGradient>
    <linearGradient id="plastico" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity=".35"/><stop offset=".35" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset=".7" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".18"/>
    </linearGradient>
    <clipPath id="cartao"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10"/></clipPath>"""
    corpo = f"""  <g class="balanca">
    <!-- cordão -->
    <path d="M{cx - 64} -4L{cx - 9} 66M{cx + 64} -4L{cx + 9} 66" stroke="url(#cordao)" stroke-width="15" stroke-linecap="round"/>
    <path d="M{cx - 64} -4L{cx - 9} 66M{cx + 64} -4L{cx + 9} 66" stroke="#FFFFFF" stroke-opacity=".18" stroke-width="1" stroke-dasharray="3 5"/>
    <!-- presilha -->
    <rect x="{cx - 13}" y="60" width="26" height="16" rx="4" fill="{mix(GRAFITE_2, '#FFFFFF', .35)}" stroke="{GRAFITE_2}"/>
    <path d="M{cx} 76V{by + 10}" stroke="{GRAFITE_2}" stroke-width="3"/>
    <!-- cartão -->
    <g filter="url(#sombra)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="url(#papel-luz)"/></g>
    <g clip-path="url(#cartao)">
      <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#000" filter="url(#grao)"/>
      <rect x="{bx}" y="{by}" width="{bw}" height="40" fill="url(#faixa)"/>
      <rect x="{cx - 22}" y="{by + 9}" width="44" height="8" rx="4" fill="{PAPEL}" fill-opacity=".85"/>
      <text x="{bx + 22}" y="{by + 32}" class="ev">{escape(evento.upper())}</text>
      <text x="{bx + 22}" y="{by + 64}" class="papel">{escape(papel_.upper())}</text>
      <text x="{bx + 22}" y="{by + 98}" class="tit">{escape(titulo)}</text>
      <text x="{bx + 22}" y="{by + 122}" class="lema">{escape(lema)}</text>
      <path d="{linha_mao(bx + 22, by + 132, bx + bw - 22, by + 132, semente, .5)}" stroke="{mix(cor, PAPEL, .45)}" stroke-width="1.2" fill="none"/>
      {desc}
      <text x="{bx + 22}" y="{by + 198}" class="ferr">{escape("  ·  ".join(ferramentas))}</text>
      {codigo}
      {selo}
      <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#plastico)"/>
    </g>
    <rect x="{bx + .5}" y="{by + .5}" width="{bw - 1}" height="{bh - 1}" rx="9.5" fill="none" stroke="#FFFFFF" stroke-opacity=".5"/>
  </g>"""
    svg = svg_base(W, H, f"Crachá do {evento}: {titulo}. {lema} {' '.join(linhas)}", corpo, css, defs=defs)
    salvar(f"hackathons/{nome}.svg", svg)


HACKATHONS = [
    ("porta-aberta", "Hackathon TJPA 2026", "equipe ByteMe · desafio 3", "Porta Aberta",
     "A IA entende. A regra decide.",
     ["Atendimento único do TJPA: a pessoa conta", "o problema e regras auditáveis decidem."],
     ["Next.js", "TypeScript", "IA"], CANETA, "FINALISTA", "", 51, 0),
    ("katuu", "Hackathon DIB · Belém", "projeto", "Katuu",
     "Certeza no rio.",
     ["Peixe agendado no Ver-o-Peso: quem compra", "reserva hoje e só paga após a conferência."],
     ["TypeScript", "app web"], FOLHA, "", "app no ar ↗", 52, 2.1),
]


# ------------------------------------------------------------- títulos em fita
def titulo_fita(nome, texto, angulo, semente):
    W, H = 330, 62
    largura = 34 + 13.2 * len(texto)
    css = f".t {{ font: 25px 'KAB'; fill: {GRAFITE}; }}"
    corpo = f"""  {fita(8, 12, largura, 38, angulo, semente, opacidade=.95)}
  <text x="{8 + largura / 2:.0f}" y="39" class="t" text-anchor="middle" transform="rotate({angulo} {8 + largura / 2:.0f} 31)">{escape(texto)}</text>"""
    salvar(f"titulos/{nome}.svg", svg_base(W, H, texto, corpo, css))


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
    W, H = 840, 268
    tw, th = 94, 84
    margem = 44
    gap = (W - 2 * margem - 6 * tw) / 5
    furos = []
    for fy in range(14, H - 8, 22):
        for fx in range(14, W - 8, 22):
            furos.append(f'<circle cx="{fx}" cy="{fy}" r="2.6"/>')
    etiquetas = []
    k = 0
    for linha, itens in enumerate(FERRAMENTAS):
        gy = 36 + linha * 122
        for col, (arq, rotulo) in enumerate(itens):
            gx = margem + col * (tw + gap) + tw / 2
            ex, ey = gx - tw / 2, gy + 16
            etiquetas.append(f"""<g class="balanca" style="transform-origin:{gx:.1f}px {gy}px;animation-delay:-{(k * .73) % 4:.2f}s">
      <path d="M{gx:.1f} {gy}L{gx - 9:.1f} {ey + 8}M{gx:.1f} {gy}L{gx + 9:.1f} {ey + 8}" stroke="{GRAFITE_2}" stroke-width="1" fill="none"/>
      <rect x="{ex:.1f}" y="{ey}" width="{tw}" height="{th}" rx="6" fill="{PAPEL}" filter="url(#sombra)"/>
      <circle cx="{gx - 9:.1f}" cy="{ey + 8}" r="2.4" fill="{KRAFT_2}"/><circle cx="{gx + 9:.1f}" cy="{ey + 8}" r="2.4" fill="{KRAFT_2}"/>
      {_icone(arq, round(gx - 18), ey + 16, 36)}
      <text x="{gx:.1f}" y="{ey + 73}" class="rot" text-anchor="middle">{escape(rotulo)}</text>
    </g>
    <path d="M{gx - 4:.1f} {gy - 3}q4 -5 8 0" stroke="{GRAFITE}" stroke-width="2.2" fill="none" stroke-linecap="round"/>""")
            k += 1
    css = f"""
    .rot {{ font: 15px 'KA'; fill: {GRAFITE}; }}
    .balanca {{ animation: balanca 4s ease-in-out infinite; }}
    @keyframes balanca {{ 0%, 100% {{ transform: rotate(-2deg); }} 50% {{ transform: rotate(2deg); }} }}"""
    defs = f"""{defs_papel()}
    <linearGradient id="madeira" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{mix(KRAFT, '#FFFFFF', .15)}"/>
      <stop offset="1" stop-color="{KRAFT_2}"/>
    </linearGradient>"""
    corpo = f"""  <g filter="url(#sombra)"><rect x="4" y="2" width="{W - 8}" height="{H - 10}" rx="10" fill="url(#madeira)"/></g>
  <rect x="4" y="2" width="{W - 8}" height="{H - 10}" rx="10" fill="#000" filter="url(#grao)"/>
  <g fill="{FURO}" fill-opacity=".55">{''.join(furos)}</g>
  {''.join(etiquetas)}"""
    salvar("bancada.svg", svg_base(W, H, "Bancada: HTML, CSS, JavaScript, PHP, C++, Git, ESP32, Arduino, Blender, "
                                         "Ollama, Linux e Obsidian, penduradas num painel perfurado", corpo, css,
                                   defs=defs))


# ------------------------------------------------------------- contato
def etiqueta_contato(nome, texto, detalhe, semente):
    W, H = 220, 84
    corpo = f"""  <g transform="rotate({(semente % 3 - 1) * 1.6} {W / 2} {H / 2})">
  <path d="M20 14h174a8 8 0 0 1 8 8v40a8 8 0 0 1-8 8H20L6 56V28z" fill="url(#kraft)" filter="url(#sombra)"/>
  <circle cx="22" cy="42" r="5" fill="{PAPEL}" stroke="{KRAFT_2}" stroke-width="2"/>
  <path d="M22 42C10 30 6 10 -4 4" fill="none" stroke="{GRAFITE_2}" stroke-width="1.2"/>
  <text x="40" y="44" class="t">{escape(texto)}</text>
  <text x="40" y="61" class="d">{escape(detalhe)}</text>
  <path d="{traco([(178, 34), (188, 24)], semente, .3)}M181 24h7v7" fill="none" stroke="{GRAFITE}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""
    css = f""".t {{ font: 21px 'KAB'; fill: {GRAFITE}; }} .d {{ font: 11px 'PM'; fill: {mix(GRAFITE_2, KRAFT, .2)}; }}"""
    defs = f"""{defs_papel()}<linearGradient id="kraft" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="{mix(KRAFT, '#FFFFFF', .2)}"/><stop offset="1" stop-color="{KRAFT}"/></linearGradient>"""
    salvar(f"contato/{nome}.svg", svg_base(W, H, f"{texto}: {detalhe}", corpo, css, defs=defs))


# ------------------------------------------------------------- rodapé
def rodape(tema):
    """Uma versão por tema; o README escolhe com <picture>, que segue o tema do GitHub."""
    tinta, forte = (GRAFITE_2, GRAFITE) if tema == "claro" else ("#CFC4B3", "#EDE4D3")
    W, H = 840, 120
    ondas = "".join(
        f'<path d="{traco([(x0 + 9 * k, y0 + 2.2 * math.sin(k * 1.1)) for k in range(n)], x0, .25)}" />'
        for x0, y0, n in ((236, 94, 42), (300, 102, 30), (380, 109, 16)))
    corpo = f"""  <g class="tinta" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" opacity=".85">
    <g class="rio">{ondas}</g>
    <g class="canoa">
      <path d="{traco([(366, 76), (382, 90), (458, 90), (476, 74)], 61, .5)}"/>
      <path d="{traco([(374, 82), (468, 82)], 62, .4)}" stroke-opacity=".5"/>
      <path d="M402 52l26 44"/>
      <circle cx="414" cy="58" r="5"/>
      <path d="M414 63v15M414 69l-6 4M414 69l8 2"/>
    </g>
  </g>
  <text x="{W / 2}" y="34" class="obg" text-anchor="middle">obrigado pela visita!</text>
  <text x="{W / 2 + 120}" y="58" class="ass" text-anchor="middle">— Mayke, de Belém</text>"""
    css = f"""
    .tinta {{ stroke: {tinta}; }} .obg {{ font: 24px 'KAB'; fill: {forte}; }} .ass {{ font: 17px 'KA'; fill: {tinta}; }}
    .canoa {{ animation: boia 3.2s ease-in-out infinite; }}
    @keyframes boia {{ 50% {{ transform: translateY(2.5px) rotate(.6deg); }} }}
    .rio {{ animation: rio 5s ease-in-out infinite; }}
    @keyframes rio {{ 50% {{ transform: translateX(-8px); }} }}"""
    salvar(f"rodape-{tema}.svg", svg_base(W, H, "Obrigado pela visita! Mayke, de Belém. Desenho de uma canoa no rio.", corpo, css))


if __name__ == "__main__":
    salvar("cabecalho.svg", cabecalho())
    for p in PROJETOS:
        card(*p)
    for h in HACKATHONS:
        cracha(*h)
    for nome, texto, ang, s in (("projetos", "projetos", -1.5, 1), ("hackathons", "hackathons", 1.3, 6),
                                ("diario", "diário de bordo", 1, 2),
                                ("bancada", "bancada", -1, 3), ("contribuicoes", "contribuições", 1.2, 4),
                                ("contato", "contato", -1.4, 5)):
        titulo_fita(nome, texto, ang, s)
    bancada()
    etiqueta_contato("linkedin", "linkedin", "in/maykewendrell", 1)
    etiqueta_contato("email", "e-mail", "me manda um oi", 2)
    etiqueta_contato("instagram", "instagram", "@maykilovy", 3)
    rodape("claro")
    rodape("escuro")
    versionar_readme()
