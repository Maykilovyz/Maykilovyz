"""Bonequinho do Claude Code em pixel art, com os movimentos do app do Claude."""
from estilo import GRAFITE

CLAUDE = "#D97757"
CLAUDE_ESCURO = "#B85C3E"


VASSOURA = "#8E8A99"


def _sprite(px, corpo_cor, partes):
    """partes: lista de (col, linha, cor, largura, altura) em pixels do sprite."""
    return "".join(
        f'<rect x="{c * px:g}" y="{r * px:g}" width="{w * px:g}" height="{h * px:g}" fill="{cor}"/>'
        for c, r, cor, w, h in partes)


def _quadros_mascote(px):
    """Quadros do bonequinho (14x7 pixels de frente; coluna 0 = ponta do braço esquerdo)."""
    C, E, O = CLAUDE, CLAUDE_ESCURO, "#1A1714"

    def frente(olho_dx=0, piscando=False, pernas_levantadas=(), bracos=True):
        p = [(2, 0, C, 10, 5), (2, 4, E, 10, 1)]
        if bracos:
            p += [(0, 2, C, 2, 1), (12, 2, C, 2, 1)]
        for c in (3, 5, 8, 10):
            p.append((c, 5, C, 1, 2 if c not in pernas_levantadas else 1))
        for c in (4, 9):
            if piscando:
                p.append((c + olho_dx, 1.35, O, 1, .3))
            else:
                p.append((c + olho_dx, 1, O, 1, 1))
        return p

    def de_lado(braco_frente, vassoura_dx):
        # vista de três quartos: rosto à esquerda, lateral escura à direita
        p = [(2, 0, C, 8, 5), (10, 0, E, 2, 5), (1, 2, C, 1, 2), (2, 4, E, 8, 1)]
        for c in (3, 5, 7, 9):
            p += [(c, 5, C, 1, 2), (c + 1, 6, E, .5, 1)]
        p += [(2, 1, O, 1, 1), (6, 1, O, 1, 1)]
        if braco_frente:
            p.append((0, 4, C, 2, 1))
        return p, vassoura_dx

    def vassoura(dx):
        # cabo inclinado + cerdas no chão
        x0 = dx * px
        return (f'<path d="M{x0 - 5 * px:g} {2.6 * px:g}L{x0 - 2.6 * px:g} {6.6 * px:g}H{x0 + 2 * px:g}" '
                f'fill="none" stroke="{VASSOURA}" stroke-width="{px / 2:g}" stroke-linejoin="round"/>')

    q = {
        "parado": _sprite(px, C, frente()),
        "pisca": _sprite(px, C, frente(piscando=True)),
        "esq1": _sprite(px, C, frente(-1, pernas_levantadas=(3, 8))),
        "esq2": _sprite(px, C, frente(-1, pernas_levantadas=(5, 10))),
        "dir1": _sprite(px, C, frente(1, pernas_levantadas=(3, 8))),
        "dir2": _sprite(px, C, frente(1, pernas_levantadas=(5, 10))),
    }
    bracos_cima = frente(bracos=False) + [(2, -1, C, 2, 1), (10, -1, C, 2, 1), (11, -1, E, 1, 6)]
    q["alonga"] = vassoura(-1) + _sprite(px, C, bracos_cima)
    for nome, (partes, dx) in (("varre1", de_lado(True, -1)), ("varre2", de_lado(False, 0))):
        q[nome] = vassoura(dx) + _sprite(px, C, partes)
    q["vira"] = _sprite(px, C, de_lado(False, 0)[0])
    return q


def mascote(x, y, px=4, distancia=180, ciclo=16.0):
    """Bonequinho do Claude Code em pixel art andando sobre o painel.

    Ciclo (como no app do Claude): anda para a esquerda, para e pisca, levanta
    os braços, vira de lado e varre o chão com uma vassourinha, desvira, dá um
    pulinho, volta para a direita e descansa. Retorna (svg, css).
    """
    quadros = _quadros_mascote(px)

    # linha do tempo em segundos: (início, quadro)
    eventos = []

    def andar(ini, fim, lado):
        t, k = ini, 0
        while t < fim - 1e-9:
            eventos.append((t, f"{lado}{1 + k % 2}"))
            t, k = round(t + .25, 3), k + 1

    andar(0, 3.2, "esq")
    eventos += [(3.2, "parado"), (3.7, "pisca"), (3.82, "parado"), (4.1, "alonga")]
    t, k = 4.6, 0
    while t < 7.6 - 1e-9:  # vai e vem da vassoura
        eventos.append((t, f"varre{1 + k % 2}"))
        t, k = round(t + .25, 3), k + 1
    eventos += [(7.6, "vira"), (7.85, "parado")]
    andar(8.8, 12.0, "dir")
    eventos += [(12.0, "parado"), (14.0, "pisca"), (14.12, "parado")]

    def pct(s):
        return f"{100 * s / ciclo:.3f}".rstrip("0").rstrip(".") + "%"

    css = [f"""
    .cc-anda {{ animation: cc-anda {ciclo:g}s linear infinite; }}
    @keyframes cc-anda {{ 0% {{ transform: translateX(0); }}
      {pct(3.2)}, {pct(8.8)} {{ transform: translateX(-{distancia}px); }}
      {pct(12)}, 100% {{ transform: translateX(0); }} }}
    .cc-pula {{ animation: cc-pula {ciclo:g}s ease-in-out infinite; }}
    @keyframes cc-pula {{ 0%, {pct(8.15)} {{ transform: translateY(0); }} {pct(8.4)} {{ transform: translateY(-7px); }}
      {pct(8.65)}, 100% {{ transform: translateY(0); }} }}
    .cc-q {{ opacity: 0; animation: {ciclo:g}s steps(1, end) infinite; }}
    .cc-parado {{ opacity: 1; }}"""]
    grupos = []
    for nome, desenho in quadros.items():
        passos = [f"{pct(s)} {{ opacity: {1 if q == nome else 0}; }}" for s, q in eventos]
        passos.append(f"100% {{ opacity: {1 if eventos[-1][1] == nome else 0}; }}")
        css.append(f"    .cc-{nome} {{ animation-name: cc-{nome}; }}\n"
                   f"    @keyframes cc-{nome} {{ {' '.join(passos)} }}")
        grupos.append(f'<g class="cc-q cc-{nome}">{desenho}</g>')

    svg = f"""<g transform="translate({x} {y})" shape-rendering="crispEdges">
    <title>Claude Code</title>
    <g class="cc-anda"><g class="cc-pula">
      {chr(10).join('      ' + g for g in grupos).lstrip()}
    </g></g>
  </g>"""
    return svg, "\n".join(css)


