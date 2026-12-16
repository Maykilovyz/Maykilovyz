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
from estilo import (LUZ, ACAI, CANETA, FOLHA, GRAFITE, GRAFITE_2, KRAFT_2, LAPIS, OCRE, PAPEL,  # noqa: E402
                    PAPEL_2, PAUTA, TERRACOTA, defs_papel, linha_mao, mix, retangulo_mao,
                    salvar, svg_base, traco, versionar_readme)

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
             if not r["fork"] and not r["private"] and r["name"].lower() not in IGNORAR]

    recentes = repos[:5]
    linguagens = {}
    for r in repos:
        for ling, bytes_ in api(f"/repos/{USUARIO}/{r['name']}/languages").items():
            linguagens[ling] = linguagens.get(ling, 0) + bytes_
    total = sum(linguagens.values()) or 1
    top = sorted(linguagens.items(), key=lambda x: -x[1])[:5]
    resto = total - sum(b for _, b in top)
    if resto > 0:
        top.append(("outras", resto))

    W, H = 840, 352
    X, Y, PW, PH = 8, 6, 824, 330
    PAUTA_0, PASSO = 78, 44          # primeira linha da pauta e espaçamento
    MARGEM = 92                      # linha vermelha da margem

    pauta = "".join(f'<path d="M0 {PAUTA_0 + PASSO * k}H{PW}" stroke="{PAUTA}" stroke-width=".9"/>'
                    for k in range(6))
    furos = "".join(f'<circle cx="34" cy="{y}" r="9"/>' for y in (66, 166, 266))

    entradas = []
    for i, r in enumerate(recentes):
        base = PAUTA_0 + PASSO * (i + 1) - 7
        entradas.append(f"""<g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{.12 * i:.2f}s" dur=".5s" fill="freeze"/>
      <text x="{MARGEM + 14}" y="{base - 6}" class="quando">{ha_quanto(r['pushed_at'], agora)}</text>
      <text x="{MARGEM + 108}" y="{base - 14}" class="repo">{escape(cortar(r['name'], 30))}</text>
      <text x="{MARGEM + 108}" y="{base + 3}" class="desc">{escape(cortar(r['description'], 58) or (r['language'] or ''))}</text>
    </g>""")

    # linguagens pintadas a lápis: uma faixa hachurada por linguagem
    bx, by, bw, bh = 574, PAUTA_0 + 8, 214, 18
    padroes, faixas, legenda = [], [], []
    x = float(bx)
    for i, (ling, b) in enumerate(top):
        cor = CORES.get(ling, OUTRAS)
        w = bw * b / total
        padroes.append(f"""<pattern id="h{i}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate({35 + 9 * i})">
      <rect width="5" height="5" fill="{cor}" fill-opacity=".18"/><path d="M0 0V5" stroke="{cor}" stroke-width="2.6" stroke-opacity=".8"/></pattern>""")
        faixas.append(f'<rect x="{x:.1f}" y="{by}" width="{max(w, 1.5):.1f}" height="{bh}" fill="url(#h{i})"/>')
        x += w
        ly = PAUTA_0 + PASSO + 24 + 26 * i
        legenda.append(f'<rect x="{bx}" y="{ly - 11}" width="14" height="12" rx="2" fill="url(#h{i})"/>'
                       f'<text x="{bx + 22}" y="{ly}" class="leg">{escape(ling)}</text>'
                       f'<text x="{bx + bw}" y="{ly}" class="pct" text-anchor="end">{100 * b / total:.1f}%</text>')

    data = agora.astimezone(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m")
    css = f"""
    .cab   {{ font: 10.5px 'PMM'; fill: {LAPIS}; letter-spacing: 1.2px; }}
    .quando {{ font: 16px 'KA'; fill: {CANETA}; }}
    .repo  {{ font: 17px 'NRD'; fill: {GRAFITE}; }}
    .desc  {{ font: 12.5px 'NRI'; fill: {GRAFITE_2}; }}
    .leg   {{ font: 15px 'KA'; fill: {GRAFITE}; }}
    .pct   {{ font: 11.5px 'PM'; fill: {GRAFITE_2}; }}
    .nota  {{ font: 14px 'KA'; fill: {LAPIS}; }}"""
    defs = f"""{defs_papel()}
    <radialGradient id="papel-luz" cx=".3" cy=".2" r="1.1">
      <stop offset="0" stop-color="{LUZ}"/><stop offset=".6" stop-color="{PAPEL}"/>
      <stop offset="1" stop-color="{PAPEL_2}"/>
    </radialGradient>
    <mask id="furos"><rect x="-20" y="-20" width="{PW + 40}" height="{PH + 40}" fill="#fff"/><g fill="#000">{furos}</g></mask>
    {''.join(padroes)}"""
    corpo = f"""  <g transform="translate({X} {Y})">
  <g mask="url(#furos)">
    <g filter="url(#sombra)"><rect width="{PW}" height="{PH}" rx="5" fill="url(#papel-luz)"/></g>
    <rect width="{PW}" height="{PH}" rx="5" fill="#000" filter="url(#grao)"/>
    {pauta}
    <path d="M{MARGEM} 0V{PH}" stroke="{TERRACOTA}" stroke-opacity=".45" stroke-width="1.1"/>
  </g>
  <g fill="none" stroke="{mix(PAPEL_2, GRAFITE, .25)}" stroke-width="1">{furos}</g>
  <text x="{MARGEM + 14}" y="48" class="cab">ÚLTIMOS MOVIMENTOS</text>
  <text x="{bx}" y="48" class="cab">LINGUAGENS · {len(repos)} REPOS PÚBLICOS</text>
  <path d="{linha_mao(548, 32, 548, PAUTA_0 + PASSO * 5 - 8, 4, .9, 4)}" stroke="{LAPIS}" stroke-opacity=".5" stroke-width="1.1" fill="none"/>
  {''.join(entradas)}
  {''.join(faixas)}
  <path d="{retangulo_mao(bx, by, bw, bh, 7, .7)}" fill="none" stroke="{GRAFITE_2}" stroke-width="1.2" stroke-linecap="round"/>
  {''.join(legenda)}
  <text x="{PW - 28}" y="{PH - 14}" class="nota" text-anchor="end">anotado sozinho em {data}</text>
  <path d="{traco([(PW - 196, PH - 20), (PW - 191, PH - 14), (PW - 182, PH - 27)], 3, .4)}" fill="none" stroke="{FOLHA}" stroke-width="1.8" stroke-linecap="round"/>
  </g>"""
    salvar("gerado/radar.svg", svg_base(
        W, H, f"Diário de bordo: repositórios públicos mexidos por último e linguagens mais usadas, anotado em {data}",
        corpo, css, defs=defs))
    versionar_readme()


if __name__ == "__main__":
    main()
