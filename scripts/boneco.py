"""Mayke em bloquinhos 3D, impresso camada por camada na mesa do cabeçalho.

O boneco é uma grade de cubos (v = direita de quem olha, y = frente, z = cima)
desenhada em projeção ortográfica. A câmera olha de cima, então uma camada nunca
fica atrás da de baixo: basta desenhar as camadas em ordem.
"""
import math
import random

from estilo import GRAFITE_2, KRAFT, LAPIS, PAPEL_2, mix, traco

PELE, PELE_2 = "#D28D61", "#AD6A43"
CAMISA, JEANS = "#363A47", "#3F5C8C"
TENIS, SOLA = "#ECEAE6", "#A3A3A6"
OLHO, DENTES = "#1E1412", "#FFFDF8"
CABELO = ("#29252D", "#2F2A33", "#25222A", "#332E37")

AZ, EL = math.radians(27), math.radians(17)     # giro e altura da câmera


def _cubos():
    r, c = random.Random(7), {}

    def bloco(v, y, z, cor):
        for i in range(v[0], v[1] + 1):
            for j in range(y[0], y[1] + 1):
                for k in range(z[0], z[1] + 1):
                    c[i, j, k] = r.choice(CABELO) if cor is CABELO else cor

    def tira(*cs):
        for x in cs:
            c.pop(x, None)

    for s in (-1, 1):
        def lado(a, b):
            return min(s * a, s * b), max(s * a, s * b)
        bloco(lado(1, 4), (-2, 2), (0, 0), SOLA)
        bloco(lado(1, 4), (-2, 2), (1, 1), TENIS)
        bloco(lado(1, 4), (-2, 1), (2, 5), JEANS)
        bloco(lado(5, 6), (-2, 1), (11, 13), CAMISA)
        bloco(lado(5, 5), (-2, 1), (14, 14), CAMISA)
        bloco(lado(5, 6), (-1, 1), (9, 10), PELE)
    bloco((-4, 4), (-2, 1), (6, 6), JEANS)
    bloco((-4, 4), (-2, 1), (7, 14), CAMISA)
    bloco((-1, 1), (1, 1), (14, 14), PELE)
    bloco((-2, 2), (-2, 1), (15, 15), PELE_2)
    # braços cruzados: um por baixo, o outro subindo por cima
    bloco((-3, 6), (2, 3), (9, 10), PELE_2)
    bloco((5, 6), (-1, 3), (9, 10), PELE)
    bloco((-6, -4), (2, 4), (9, 10), PELE)
    bloco((-3, -1), (2, 4), (10, 11), PELE)
    bloco((0, 3), (2, 4), (11, 12), PELE)
    # cabeça
    bloco((-5, 5), (-4, 4), (16, 25), PELE)
    tira(*[(v, y, 16) for y in range(-4, 5) for v in (-5, 5)], (-4, 4, 16), (4, 4, 16),
         *[(v, 4, z) for z in range(16, 26) for v in (-5, 5)])
    for s in (-1, 1):
        bloco((s * 6, s * 6), (0, 1), (18, 20), PELE)
        bloco((s * 3, s * 3), (4, 4), (20, 21), OLHO)
        for v in (2, 3, 4):
            c[s * v, 4, 23] = OLHO
    bloco((-2, 2), (4, 4), (18, 18), DENTES)
    bloco((-1, 1), (4, 4), (17, 17), DENTES)
    c[0, 5, 20] = PELE_2
    # cabelo ondulado
    bloco((-6, 6), (-5, 4), (26, 27), CABELO)
    bloco((-5, 5), (-4, 4), (28, 28), CABELO)
    bloco((-3, 4), (-3, 3), (29, 29), CABELO)
    bloco((-5, 5), (-5, -5), (17, 26), CABELO)
    for s in (-1, 1):
        for y, z in (((-5, -1), 18), ((0, 1), 21), ((2, 3), 22)):
            bloco((s * 6, s * 6), y, (z, 26), CABELO)
        bloco((s * 5, s * 5), (4, 4), (23, 27), CABELO)
    for v, z in zip(range(-6, 7), (24, 24, 25, 26, 26, 25, 25, 26, 26, 26, 26, 25, 25)):
        bloco((v, v), (5, 5), (z, 27), CABELO)
    for x in ((-5, 6, 26), (-4, 6, 26), (-3, 6, 26), (-1, 6, 26), (-1, 6, 27), (2, 6, 27), (3, 6, 26),
              (3, 6, 27), (4, 6, 26), (-4, 5, 28), (-3, 5, 28), (-1, 5, 28), (1, 5, 28), (2, 5, 28), (4, 5, 28),
              (-2, 4, 29), (2, 4, 29), (5, 0, 29), (-4, -1, 29), (-4, 1, 29),
              (7, 3, 25), (7, 3, 24), (7, 2, 25), (7, 2, 26), (7, 1, 26), (7, 0, 24), (7, -1, 23), (7, -1, 24),
              (7, -2, 22), (7, -2, 25), (7, -3, 24), (7, -3, 20), (7, -4, 22),
              (-7, 3, 25), (-7, 3, 24), (-7, 2, 25), (-7, 1, 26), (-7, 0, 24)):
        c[x] = r.choice(CABELO)
    tira((-6, 5, 27), (6, 5, 27), (-6, -5, 27), (6, -5, 27))
    return c


def boneco(cx, base_y, a=5.9, dur=3.2):
    """(svg, css) do boneco de pé na mesa, com o centro dos pés em (cx, base_y)."""
    cubos = _cubos()
    ca, sa, ce, se = math.cos(AZ), math.sin(AZ), math.cos(EL), math.sin(EL)

    def tela(v, y, z):
        return cx + a * (v * ca - y * sa), base_y - a * (z * ce - (v * sa + y * ca) * se)

    V, Y, Z = (a * ca, a * sa * se), (-a * sa, a * ca * se), (0, -a * ce)   # arestas na tela
    faces = (((0, 0, 1), (-.5, -.5, 1), V, Y, 0),       # topo
             ((1, 0, 0), (.5, -.5, 0), Y, Z, 1),        # lado
             ((0, 1, 0), (-.5, .5, 0), V, Z, 2))        # frente

    def tinta(cor, face):
        return (mix(cor, "#FFFFFF", .16), mix(cor, "#07080C", .34), cor)[face]

    def camada(z, so=None):
        partes, atual, d = [], None, ""
        nivel = sorted((p for p in cubos if p[2] == z), key=lambda p: p[0] * sa + p[1] * ca)
        for v, y, _ in nivel:
            for (dv, dy, dz), (ov, oy, oz), e1, e2, f in faces:
                if (dv or dy) and (v + dv, y + dy, z + dz) in cubos:
                    continue
                cor = tinta(cubos[v, y, z], f)
                if cor != atual:
                    if d:
                        partes.append(f'<path fill="{atual}" d="{d}"/>')
                    atual, d = cor, ""
                x0, y0 = tela(v + ov, y + oy, z + oz)
                d += (f"M{x0:.1f} {y0:.1f}l{e1[0]:.1f} {e1[1]:.1f} {e2[0]:.1f} {e2[1]:.1f} "
                      f"{-e1[0]:.1f} {-e1[1]:.1f}z")
        partes.append(f'<path fill="{atual}" d="{d}"/>')
        return "".join(partes)

    total = max(p[2] for p in cubos) + 1
    camadas = []
    for z in range(total):
        pisca = ""
        if z in (20, 21):       # pálpebra: a frente do olho em cor de pele, por um instante
            for v in (-3, 3):
                x0, y0 = tela(v - .5, 4.5, z)
                pisca += (f"M{x0:.1f} {y0:.1f}l{V[0]:.1f} {V[1]:.1f} 0 {Z[1]:.1f} {-V[0]:.1f} {-V[1]:.1f}z")
            pisca = f'<path class="palpebra" fill="{PELE if z == 21 else PELE_2}" d="{pisca}"/>'
        camadas.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
                       f'begin="{dur * z / total:.2f}s" dur=".12s" fill="freeze"/>{camada(z)}{pisca}</g>')

    # mesa de impressão
    m = 12
    cantos = [tela(*p, 0) for p in ((-m, -m), (m, -m), (m, m), (-m, m), (-m, -m))]
    linhas = "".join(f'<path d="{traco([tela(k, -m, 0), tela(k, m, 0)], k + 50, .3)}"/>'
                     f'<path d="{traco([tela(-m, k, 0), tela(m, k, 0)], k + 99, .3)}"/>' for k in range(-m + 4, m, 4))
    sx, sy = tela(-1.5, -1.5, 0)
    svg = f"""<g>
    <path d="{traco(cantos, 5, .5)}Z" fill="{mix(PAPEL_2, KRAFT, .25)}" fill-opacity=".7" stroke="{GRAFITE_2}" stroke-width="1.2" stroke-linejoin="round"/>
    <g fill="none" stroke="{LAPIS}" stroke-opacity=".45" stroke-width=".8">{linhas}</g>
    <ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{a * 7.5:.1f}" ry="{a * 2.4:.1f}" fill="#000" fill-opacity=".35"/>
    <g stroke="#000" stroke-opacity=".2" stroke-width=".4" stroke-linejoin="round">{''.join(camadas)}</g>
  </g>"""
    css = """
    .palpebra { opacity: 0; animation: palpebra 5s step-end infinite; }
    @keyframes palpebra { 0%, 100% { opacity: 0; } 94% { opacity: 1; } 97% { opacity: 0; } }"""
    return svg, css
