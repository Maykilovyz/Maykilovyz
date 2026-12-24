"""Gera assets/gerado/radar.svg: o "diário de bordo" com dados ao vivo do GitHub.

Uma página de caderno com os repositórios públicos mexidos por último e a
mistura de linguagens pintada a lápis de cor. Roda todo dia pelo GitHub
Actions (.github/workflows/perfil.yml). Só lê repositórios PÚBLICOS.

Uso local: GITHUB_TOKEN=$(gh auth token) python scripts/radar.py
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import (ACAI, CANETA, FOLHA, GRAFITE, GRAFITE_2, LAPIS, LUZ, OCRE, PAPEL,  # noqa: E402
                    PAPEL_2, PAUTA, TERRACOTA, defs_papel, mix, salvar, svg_base, versionar_readme)

USUARIO = os.environ.get("PERFIL_USUARIO", "Maykilovyz")
# repositórios que não aparecem no diário (o do próprio perfil e os que preferir esconder)
IGNORAR = {USUARIO.lower(), "flor-do-cafe-cardapio"}

# lápis de cor
CORES = {
    "HTML": TERRACOTA, "JavaScript": OCRE, "TypeScript": CANETA, "Python": FOLHA,
    "CSS": ACAI, "C++": GRAFITE_2, "C": GRAFITE_2, "PHP": "#7C6F9C", "Shell": "#7D8A6A", "PLpgSQL": "#8FB8C9",
}
OUTRAS = LAPIS


def api(caminho):
    req = urllib.request.Request(f"https://api.github.com{caminho}",
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "perfil-radar"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ha_quanto(iso, agora):
    dias = (agora - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if dias <= 0:
        return "hoje"
    if dias == 1:
        return "ontem"
    if dias < 30:
        return f"há {dias} dias"
    meses = dias // 30
    return "há 1 mês" if meses == 1 else f"há {meses} meses"


def cortar(texto, n):
    texto = (texto or "").strip()
    return texto if len(texto) <= n else texto[: n - 1].rstrip() + "…"


def main():
    agora = dt.datetime.now(dt.timezone.utc)
    repos = api(f"/users/{USUARIO}/repos?type=owner&sort=pushed&per_page=100")
    repos = [r for r in repos
             if not r["fork"] and not r["private"] and not r["archived"] and r["name"].lower() not in IGNORAR]

    recentes = repos[:5]
    linguagens = {}
    for r in repos:
        for ling, bytes_ in api(f"/repos/{USUARIO}/{r['name']}/languages").items():
            linguagens[ling] = linguagens.get(ling, 0) + bytes_
    total = sum(linguagens.values()) or 1
    top = sorted(linguagens.items(), key=lambda x: -x[1])[:3]
    resto = total - sum(b for _, b in top)
    if resto > 0:
        top.append(("outras", resto))

    W, H = 840, 236
    X, Y, PW, PH = 6, 6, 828, 218
    Y0, PASSO = 47, 34               # primeira linha e espaçamento

    entradas = []
    for i, r in enumerate(recentes):
        y = Y0 + PASSO * i
        entradas.append(f"""<text x="24" y="{y}" class="repo">{escape(cortar(r['name'], 40))}</text>
  <text x="478" y="{y}" class="quando" text-anchor="end">{ha_quanto(r['pushed_at'], agora)}</text>""")

    # linguagens: uma barra só, com a legenda alinhada às linhas da esquerda
    bx, bw, bh = 554, 250, 8
    faixas, legenda = [], []
    x = float(bx)
    for i, (ling, b) in enumerate(top):
        cor = CORES.get(ling, OUTRAS)
        w = bw * b / total
        faixas.append(f'<rect x="{x:.1f}" y="{Y0 - 10}" width="{w:.1f}" height="{bh}" fill="{cor}"/>')
        x += w
        y = Y0 + PASSO * (i + 1)
        legenda.append(f'<circle cx="{bx + 4}" cy="{y - 4}" r="4" fill="{cor}"/>'
                       f'<text x="{bx + 18}" y="{y}" class="leg">{escape(ling)}</text>'
                       f'<text x="{bx + bw}" y="{y}" class="quando" text-anchor="end">{100 * b / total:.0f}%</text>')

    css = f"""
    .repo   {{ font: 17px 'NRD'; fill: {GRAFITE}; }}
    .leg    {{ font: 15px 'NR'; fill: {GRAFITE_2}; }}
    .quando {{ font: 11.5px 'PM'; fill: {mix(LAPIS, GRAFITE, .35)}; }}"""
    defs = f"""{defs_papel()}
    <radialGradient id="papel-luz" cx=".28" cy=".18" r="1.1">
      <stop offset="0" stop-color="{LUZ}"/><stop offset=".6" stop-color="{PAPEL}"/>
      <stop offset="1" stop-color="{PAPEL_2}"/>
    </radialGradient>
    <clipPath id="barra"><rect x="{bx}" y="{Y0 - 10}" width="{bw}" height="{bh}" rx="4"/></clipPath>"""
    corpo = f"""  <g transform="translate({X} {Y})">
  <g filter="url(#sombra)"><rect width="{PW}" height="{PH}" rx="6" fill="url(#papel-luz)"/></g>
  <rect width="{PW}" height="{PH}" rx="6" fill="#000" filter="url(#grao)"/>
  {''.join(entradas)}
  <path d="M516 24V{PH - 24}" stroke="{PAUTA}"/>
  <g clip-path="url(#barra)">{''.join(faixas)}</g>
  {''.join(legenda)}
  </g>"""
    salvar("gerado/radar.svg", svg_base(
        W, H, "Diário de bordo: repositórios públicos mexidos por último e linguagens mais usadas",
        corpo, css, defs=defs))
    versionar_readme()


if __name__ == "__main__":
    main()
