"""Gera os SVGs fixos do perfil: cabeçalho, cards de projeto e rodapé.

Tema: impressão 3D camada por camada. Tudo é SVG puro (sem fontes externas
nem JavaScript), porque o GitHub exibe o README dentro de <img> e bloqueia o
resto. As animações usam SMIL e CSS, que funcionam nesse modo.

Uso: python scripts/gerar_svgs.py   (só biblioteca padrão)
"""
import hashlib
import math
import os
import re
from xml.sax.saxutils import escape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")

# ------------------------------------------------------------------ paleta
BG = "#0E0B1C"
BG2 = "#161129"
BORDA = "#2A1D4F"
APAGADO = "#4C3A8A"
MEDIO = "#7C5CD6"
LILAS = "#A78BFA"
CLARO = "#C4B5FD"
TEXTO = "#EDE7FF"
SUAVE = "#9B90C2"
MENTA = "#7EE7C7"
QUENTE = "#FFC97A"
ROSA = "#F472B6"

SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def grade(id_, w, h, passo=20):
    return f"""<pattern id="{id_}" width="{passo}" height="{passo}" patternUnits="userSpaceOnUse">
    <path d="M{passo} 0H0V{passo}" fill="none" stroke="{LILAS}" stroke-opacity=".06"/>
  </pattern>"""


def salvar(nome, conteudo):
    caminho = os.path.join(ASSETS, nome)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print("ok", os.path.relpath(caminho, RAIZ))


# ------------------------------------------------------------- mascote
CLAUDE = "#D97757"
CLAUDE_ESCURO = "#B85C3E"


def _quadros_css(nome, eventos, quadro):
    """Keyframes de opacidade (em degraus) para um quadro da animação das pernas."""
    passos = [f"{p:g}% {{ opacity: {1 if q == quadro else 0}; }}" for p, q in eventos]
    passos.append(f"100% {{ opacity: {1 if eventos[-1][1] == quadro else 0}; }}")
    return f"@keyframes {nome} {{ {' '.join(passos)} }}"


def mascote(x, y, px=4, distancia=180, ciclo=12):
    """Bonequinho do Claude Code em pixel art (14x7 pixels), andando sobre o painel.

    Ciclo: anda para a esquerda, para, pisca, dá um pulinho, volta para a
    direita e descansa. Retorna (svg, css).
    """
    corpo = [(c, r) for r in range(5) for c in range(2, 12)]
    bracos = [(0, 2), (1, 2), (12, 2), (13, 2)]
    olhos = [(4, 1), (9, 1)]
    pernas = (3, 5, 8, 10)

    def ret(c, r, cor, extra=""):
        return f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}" fill="{cor}"{extra}/>'

    def perna_set(levantadas):
        return "".join(ret(c, r, CLAUDE) for c in pernas for r in (5, 6)
                       if not (r == 6 and c in levantadas))

    blocos = "".join(ret(c, r, CLAUDE) for c, r in corpo + bracos)
    sombra = "".join(ret(c, 4, CLAUDE_ESCURO) for c in range(2, 12))
    olho = "".join(ret(c, r, BG, ' class="cc-pisca"') for c, r in olhos)

    # pernas: parado (A) ou passo alternado (B/C) enquanto anda
    eventos = []
    for inicio, fim in ((0, 25), (50, 75)):
        k, p = 0, inicio
        while p < fim:
            eventos.append((p, "B" if k % 2 == 0 else "C"))
            k, p = k + 1, round(p + 2.5, 2)
        eventos.append((fim, "A"))
    css = f"""
    .cc-anda  {{ animation: cc-anda {ciclo}s linear infinite; }}
    @keyframes cc-anda {{ 0% {{ transform: translateX(0); }} 25%, 50% {{ transform: translateX(-{distancia}px); }}
      75%, 100% {{ transform: translateX(0); }} }}
    .cc-pula  {{ animation: cc-pula {ciclo}s ease-in-out infinite; }}
    @keyframes cc-pula {{ 0%, 43% {{ transform: translateY(0); }} 45.5% {{ transform: translateY(-7px); }}
      48%, 100% {{ transform: translateY(0); }} }}
    .cc-olhar {{ animation: cc-olhar {ciclo}s steps(1, end) infinite; }}
    @keyframes cc-olhar {{ 0% {{ transform: translateX(-{px}px); }} 25% {{ transform: none; }}
      50% {{ transform: translateX({px}px); }} 75%, 100% {{ transform: none; }} }}
    .cc-pisca {{ transform-box: fill-box; transform-origin: center; animation: cc-pisca {ciclo}s steps(1, end) infinite; }}
    @keyframes cc-pisca {{ 0% {{ transform: none; }} 34% {{ transform: scaleY(.25); }} 35% {{ transform: none; }}
      88% {{ transform: scaleY(.25); }} 89%, 100% {{ transform: none; }} }}
    .cc-A, .cc-B, .cc-C {{ animation: {ciclo}s steps(1, end) infinite; }}
    .cc-A {{ animation-name: cc-A; }} .cc-B {{ animation-name: cc-B; }} .cc-C {{ animation-name: cc-C; }}
    {_quadros_css("cc-A", eventos, "A")}
    {_quadros_css("cc-B", eventos, "B")}
    {_quadros_css("cc-C", eventos, "C")}"""
    svg = f"""<g transform="translate({x} {y})" shape-rendering="crispEdges">
    <title>Claude Code</title>
    <g class="cc-anda"><g class="cc-pula">
      {blocos}{sombra}
      <g class="cc-olhar">{olho}</g>
      <g class="cc-A">{perna_set(())}</g>
      <g class="cc-B" opacity="0">{perna_set((3, 8))}</g>
      <g class="cc-C" opacity="0">{perna_set((5, 10))}</g>
    </g></g>
  </g>"""
    return svg, css


# ------------------------------------------------------------- cabeçalho
def vaso(cx, base_y, camadas=24, dur=3.2):
    """Vaso torcido em vista isométrica, montado camada por camada."""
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
        cor = mix(APAGADO, CLARO, t)
        inicio = dur * i / camadas
        partes.append(f"""<g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{inicio:.2f}s" dur=".12s" fill="freeze"/>
      <polygon points="{lado}" fill="{mix(BORDA, cor, .35)}"/>
      <polygon points="{topo}" fill="{cor}" stroke="{mix(cor, '#FFFFFF', .25)}" stroke-width=".6"/>
    </g>""")
    # mesa de impressão
    m = 78
    mesa = [(cx + (x - z) * 0.866, base_y + 8 + (x + z) * 0.5)
            for x, z in ((-m, -m), (m, -m), (m, m), (-m, m))]
    linhas = []
    for k in range(-m, m + 1, 26):
        a = (cx + (k - -m) * 0.866, base_y + 8 + (k + -m) * 0.5)
        b = (cx + (k - m) * 0.866, base_y + 8 + (k + m) * 0.5)
        c = (cx + (-m - k) * 0.866, base_y + 8 + (-m + k) * 0.5)
        d = (cx + (m - k) * 0.866, base_y + 8 + (m + k) * 0.5)
        linhas.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
        linhas.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{d[0]:.1f}" y2="{d[1]:.1f}"/>')
    mesa_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in mesa)
    return f"""<g>
    <polygon points="{mesa_pts}" fill="{BG2}" stroke="{APAGADO}" stroke-opacity=".7"/>
    <g stroke="{LILAS}" stroke-opacity=".12">{''.join(linhas)}</g>
    {''.join(partes)}
  </g>"""


def cabecalho():
    W, H = 840, 290
    TOPO = 36  # faixa transparente acima do painel, onde o mascote anda
    dur = 3.2
    cc_svg, cc_css = mascote(W - 120, TOPO - 28)
    topo_txt, base_txt = 72, 146  # faixa vertical ocupada pelo nome
    passos = 18
    ys = [base_txt - (base_txt - topo_txt) * k / passos for k in range(passos + 1)]
    valores_y = ";".join(f"{y:.1f}" for y in ys)
    valores_h = ";".join(f"{base_txt - y:.1f}" for y in ys)
    valores_bico = ";".join(f"0 {y:.1f}" for y in ys)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + TOPO}" viewBox="0 0 {W} {H + TOPO}" role="img" aria-labelledby="t d">
  <title id="t">Mayke Wendrell</title>
  <desc id="d">Nome sendo impresso em 3D camada por camada, ao lado de um vaso torcido. Dev web, IoT, IA, design e impressão 3D. Belém, Pará. Em cima do painel, o mascote do Claude Code anda de um lado para o outro.</desc>
  <defs>
    {grade("g", W, H)}
    <pattern id="camadas" width="6" height="4" patternUnits="userSpaceOnUse">
      <rect width="6" height="4" fill="{LILAS}"/>
      <rect y="3" width="6" height="1" fill="{MEDIO}"/>
    </pattern>
    <linearGradient id="brilho" x1="0" x2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset=".5" stop-color="#FFFFFF" stop-opacity=".35"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="impresso">
      <rect x="0" width="{W}" y="{base_txt}" height="0">
        <animate attributeName="y" values="{valores_y}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
        <animate attributeName="height" values="{valores_h}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>
  <style>
    .nome {{ font: 800 58px {SANS}; letter-spacing: -1px; }}
    .mono {{ font: 500 12px {MONO}; fill: {SUAVE}; }}
    .sub  {{ font: 500 16px {MONO}; fill: {TEXTO}; }}
    .ac   {{ fill: {MENTA}; }}
    .led  {{ animation: pisca 1.2s ease-in-out infinite; }}
    @keyframes pisca {{ 50% {{ opacity: .25; }} }}
{cc_css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>

  {cc_svg}

  <g transform="translate(0 {TOPO})">
  <rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#g)"/>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{BORDA}"/>

  <!-- barra superior -->
  <text x="40" y="38" class="mono">maykilovyz.gcode</text>
  <text x="{W - 40}" y="38" class="mono" text-anchor="end">Belém · PA · Brasil</text>
  <circle cx="{W - 40 - 7.3 * 18 - 18}" cy="34" r="3.5" fill="{MENTA}" class="led"/>

  <!-- nome impresso -->
  <g clip-path="url(#impresso)">
    <text x="36" y="134" class="nome" fill="url(#camadas)">Mayke Wendrell</text>
    <rect x="-200" y="60" width="160" height="100" fill="url(#brilho)" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.9;1" begin="{dur + .2}s" dur="1.4s" fill="freeze"/>
      <animate attributeName="x" from="-200" to="560" begin="{dur + .2}s" dur="1.4s" fill="freeze"/>
    </rect>
  </g>

  <!-- bico da impressora -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{valores_bico}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
    <animate attributeName="opacity" from="1" to="0" begin="{dur}s" dur=".4s" fill="freeze"/>
    <g>
      <animateTransform attributeName="transform" type="translate" values="40 0;520 0;40 0" dur=".36s" repeatCount="indefinite"/>
      <rect x="-9" y="-24" width="18" height="12" rx="2" fill="{APAGADO}" stroke="{LILAS}"/>
      <path d="M-5 -12h10l-3 9h-4z" fill="{LILAS}"/>
      <circle cy="-1" r="2.4" fill="{QUENTE}"/>
      <line x1="0" y1="-24" x2="0" y2="-60" stroke="{APAGADO}" stroke-width="2"/>
    </g>
  </g>

  <!-- subtítulo -->
  <g opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="{dur}s" dur=".6s" fill="freeze"/>
    <text x="40" y="182" class="sub">dev web <tspan class="ac">·</tspan> IoT <tspan class="ac">·</tspan> IA <tspan class="ac">·</tspan> design &amp; impressão 3D</text>
    <text x="40" y="208" class="mono" style="font-size:13px">transformo ideias em código, circuitos e peças que dá pra segurar.</text>
  </g>

  <!-- status da impressão -->
  <text x="40" y="254" class="mono">
    <tspan>status</tspan>
  </text>
  <rect x="92" y="245" width="220" height="10" rx="5" fill="{BG2}" stroke="{BORDA}"/>
  <rect x="94" y="247" width="0" height="6" rx="3" fill="{LILAS}">
    <animate attributeName="width" from="0" to="216" dur="{dur}s" fill="freeze"/>
    <animate attributeName="fill" to="{MENTA}" begin="{dur}s" dur=".3s" fill="freeze"/>
  </rect>
  <text x="326" y="254" class="mono">imprimindo…
    <animate attributeName="opacity" to="0" begin="{dur}s" dur=".01s" fill="freeze"/>
  </text>
  <text x="326" y="254" class="mono" opacity="0" style="fill:{MENTA}">pronto · 100%
    <animate attributeName="opacity" to="1" begin="{dur}s" dur=".3s" fill="freeze"/>
  </text>

  <!-- vaso -->
  {vaso(680, 214, dur=dur)}
  </g>
</svg>
"""


# ------------------------------------------------------------- glifos
def glifo(tipo):
    """Pequena ilustração animada no canto do card (área 56x56 em 0,0)."""
    if tipo == "pulso":
        return f"""<path d="M0 30h14l6-16 8 30 6-20 4 6h18" fill="none" stroke="{ROSA}" stroke-width="2.4"
      stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="120" class="traco"/>"""
    if tipo == "roda":
        pontos = "".join(
            f'<circle cx="{28 + 22 * math.cos(a):.1f}" cy="{28 + 22 * math.sin(a):.1f}" r="{3.2 if k else 4.6}" '
            f'fill="{MENTA if k == 0 else LILAS}" fill-opacity="{1 if k == 0 else .55}"/>'
            for k, a in enumerate(math.radians(-90 + 30 * j) for j in range(12)))
        return f'<g class="gira">{pontos}</g><circle cx="28" cy="28" r="7" fill="none" stroke="{LILAS}"/>'
    if tipo == "cubo":
        return f"""<g class="flutua" stroke="{LILAS}" stroke-width="1.6" stroke-linejoin="round">
      <path d="M28 6 48 17 28 28 8 17z" fill="{mix(BORDA, LILAS, .55)}"/>
      <path d="M8 17v22l20 11V28z" fill="{mix(BORDA, LILAS, .25)}"/>
      <path d="M48 17v22L28 50V28z" fill="{mix(BORDA, LILAS, .4)}"/>
    </g>"""
    if tipo == "chip":
        pinos = "".join(f'<rect x="{14 + 8 * k}" y="4" width="3" height="8" fill="{SUAVE}"/>'
                        f'<rect x="{14 + 8 * k}" y="44" width="3" height="8" fill="{SUAVE}"/>' for k in range(4))
        return f"""{pinos}<rect x="8" y="12" width="40" height="32" rx="4" fill="{BG2}" stroke="{LILAS}" stroke-width="1.6"/>
    <circle cx="28" cy="28" r="4" fill="{MENTA}" class="led"/>"""
    if tipo == "xicara":
        return f"""<path d="M10 22h30v14a12 12 0 0 1-12 12h-6a12 12 0 0 1-12-12z" fill="{mix(BORDA, QUENTE, .3)}" stroke="{QUENTE}" stroke-width="1.6"/>
    <path d="M40 26h4a6 6 0 0 1 0 12h-4" fill="none" stroke="{QUENTE}" stroke-width="1.6"/>
    <path d="M18 16c-3-4 3-6 0-10M26 16c-3-4 3-6 0-10M34 16c-3-4 3-6 0-10" fill="none" stroke="{SUAVE}" stroke-width="1.4"
      stroke-linecap="round" class="vapor"/>"""
    if tipo == "monitor":
        return f"""<rect x="4" y="8" width="48" height="34" rx="4" fill="{BG2}" stroke="{LILAS}" stroke-width="1.6"/>
    <path d="M10 26h9l4-8 6 14 4-6h13" fill="none" stroke="{MENTA}" stroke-width="2" stroke-linecap="round"
      stroke-linejoin="round" stroke-dasharray="80" class="traco"/>
    <path d="M20 50h16M28 42v8" stroke="{LILAS}" stroke-width="1.6"/>"""
    raise ValueError(tipo)


CSS_GLIFOS = f"""
    .traco {{ animation: traco 2.4s linear infinite; }}
    @keyframes traco {{ from {{ stroke-dashoffset: 120; }} to {{ stroke-dashoffset: 0; }} }}
    .gira {{ transform-origin: 28px 28px; animation: gira 12s linear infinite; }}
    @keyframes gira {{ to {{ transform: rotate(360deg); }} }}
    .flutua {{ animation: flutua 3s ease-in-out infinite; }}
    @keyframes flutua {{ 50% {{ transform: translateY(-3px); }} }}
    .led {{ animation: pisca 1.2s ease-in-out infinite; }}
    @keyframes pisca {{ 50% {{ opacity: .25; }} }}
    .vapor {{ animation: vapor 2.4s ease-in-out infinite; }}
    @keyframes vapor {{ 0%,100% {{ opacity: .3; transform: translateY(2px); }} 50% {{ opacity: 1; transform: translateY(-1px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}"""


# ------------------------------------------------------------- cards
STATUS = {
    "online": ("online", MENTA),
    "repo": ("código aberto", LILAS),
    "privado": ("repositório privado", QUENTE),
}


def card(nome, area, titulo, linhas, chips, status, tipo):
    W, H = 410, 160
    rotulo, cor = STATUS[status]
    x = 24
    chips_svg = []
    for chip in chips:
        w = 14 + 7.4 * len(chip)
        chips_svg.append(f'<rect x="{x}" y="120" width="{w:.0f}" height="22" rx="11" fill="{BG2}" stroke="{BORDA}"/>'
                         f'<text x="{x + w / 2:.0f}" y="135" class="chip" text-anchor="middle">{escape(chip)}</text>')
        x += w + 6
    desc = "".join(f'<text x="24" y="{82 + 19 * k}" class="desc">{escape(l)}</text>' for k, l in enumerate(linhas))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{escape(titulo)}: {escape(' '.join(linhas))}</title>
  <defs>{grade("g", W, H)}</defs>
  <style>
    .area {{ font: 600 11px {MONO}; fill: {SUAVE}; letter-spacing: .6px; text-transform: uppercase; }}
    .tit  {{ font: 750 21px {SANS}; fill: {TEXTO}; letter-spacing: -.3px; }}
    .desc {{ font: 400 13.5px {SANS}; fill: {SUAVE}; }}
    .chip {{ font: 500 11.5px {MONO}; fill: {CLARO}; }}
    .st   {{ font: 600 11px {MONO}; }}{CSS_GLIFOS}
  </style>
  <rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
  <rect width="{W}" height="{H}" rx="14" fill="url(#g)"/>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{BORDA}"/>
  <path d="M14 1h60" stroke="{cor}" stroke-width="2" stroke-linecap="round"/>
  <text x="24" y="34" class="area">{escape(area)}</text>
  <text x="24" y="60" class="tit">{escape(titulo)}</text>
  {desc}
  {''.join(chips_svg)}
  <circle cx="{W - 24 - 7.2 * len(rotulo) - 10}" cy="131" r="3.5" fill="{cor}"/>
  <text x="{W - 24}" y="135" class="st" text-anchor="end" fill="{cor}">{rotulo}</text>
  <g transform="translate({W - 80} 20)">{glifo(tipo)}</g>
</svg>
"""
    salvar(f"cards/{nome}.svg", svg)


def rodape():
    W, H = 840, 70
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Obrigado pela visita">
  <style>
    .m {{ font: 500 12px {MONO}; fill: {SUAVE}; }}
    .c {{ animation: cursor 1s steps(1) infinite; }}
    @keyframes cursor {{ 50% {{ opacity: 0; }} }}
  </style>
  <g stroke="{BORDA}">{''.join(f'<line x1="0" x2="{W}" y1="{6 + 4 * k}" y2="{6 + 4 * k}" stroke-opacity="{1 - k * .22:.2f}"/>' for k in range(5))}</g>
  <text x="{W / 2}" y="52" class="m" text-anchor="middle">; fim do arquivo · obrigado pela visita<tspan class="c" fill="{MENTA}"> ▌</tspan></text>
</svg>
"""


def versionar_readme():
    """Põe ?v=<hash> nas imagens locais do README.

    O navegador e o GitHub guardam as imagens em cache pelo endereço. Com o
    hash do conteúdo no endereço, toda imagem alterada ganha um endereço novo
    e aparece na hora; as que não mudaram continuam no cache.
    """
    caminho = os.path.join(RAIZ, "README.md")
    with open(caminho, encoding="utf-8") as f:
        texto = f.read()

    def troca(m):
        arquivo = os.path.join(RAIZ, m.group(2))
        if not os.path.exists(arquivo):
            return m.group(0)
        with open(arquivo, "rb") as f:
            v = hashlib.sha1(f.read()).hexdigest()[:8]
        return f'{m.group(1)}{m.group(2)}?v={v}"'

    novo = re.sub(r'(src=")(assets/[^"?]+\.svg)(?:\?v=[0-9a-f]+)?"', troca, texto)
    if novo != texto:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(novo)
        print("ok README.md (versões das imagens)")


PROJETOS = [
    ("comunica", "acessibilidade · CAA", "Comunica",
     ["Comunicação alternativa para pessoas com", "paralisia cerebral: roda de palavras + joystick."],
     ["HTML", "JS", "ESP32-C3"], "repo", "roda"),
    ("queda", "IoT · IA", "Detector de queda",
     ["ESP32 + MPU6050 + IA para identificar quedas", "em tempo real e avisar quem cuida."],
     ["ESP32", "MPU6050", "IA"], "repo", "pulso"),
    ("printhub3d", "impressão 3D · plataforma", "PrintHub3D",
     ["Conecta clientes a fabricantes de peças", "por impressão 3D, do arquivo à entrega."],
     ["JS", "3D"], "privado", "cubo"),
    ("controle3d", "hardware · visualização 3D", "Controle ESP32 em 3D",
     ["Vista explodida interativa do controle", "e ficha técnica de cada componente."],
     ["Three.js", "GLB"], "online", "chip"),
    ("ccms", "SaaS · engenharia clínica", "CCMS",
     ["Gestão de engenharia clínica e assistência", "técnica mecatrônica, com demo online."],
     ["TypeScript"], "privado", "monitor"),
]


if __name__ == "__main__":
    salvar("cabecalho.svg", cabecalho())
    salvar("rodape.svg", rodape())
    for p in PROJETOS:
        card(*p)
    versionar_readme()
