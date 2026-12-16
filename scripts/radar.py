"""Gera assets/gerado/radar.svg com dados ao vivo do GitHub.

Mostra os repositórios públicos mexidos por último e a mistura de linguagens.
Roda todo dia pelo GitHub Actions (.github/workflows/perfil.yml).
Só lê repositórios PÚBLICOS: nada privado aparece no perfil.

Uso local: GITHUB_TOKEN=$(gh auth token) python scripts/radar.py
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_svgs import (versionar_readme, BG, BG2, BORDA, LILAS, MENTA, MONO, SANS, SUAVE,  # noqa: E402
                        TEXTO, grade, salvar)

USUARIO = os.environ.get("PERFIL_USUARIO", "Maykilovyz")
# repositórios que não aparecem no radar (o do próprio perfil e os que preferir esconder)
IGNORAR = {USUARIO.lower(), "flor-do-cafe-cardapio"}

CORES = {
    "HTML": "#F472B6", "JavaScript": "#FFC97A", "TypeScript": "#60A5FA",
    "Python": "#7EE7C7", "C++": "#A78BFA", "C": "#C4B5FD", "CSS": "#818CF8",
    "PHP": "#9B8CFF", "Shell": "#86EFAC",
}
OUTRAS = "#4C3A8A"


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

    W, H = 840, 268
    linhas = []
    for i, r in enumerate(recentes):
        y = 86 + i * 36
        cor = CORES.get(r["language"], OUTRAS)
        linhas.append(f"""<g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{.1 * i:.1f}s" dur=".4s" fill="freeze"/>
      <circle cx="30" cy="{y - 4}" r="4" fill="{cor}"/>
      <text x="44" y="{y}" class="repo">{escape(cortar(r['name'], 30))}</text>
      <text x="44" y="{y + 15}" class="desc">{escape(cortar(r['description'], 52) or (r['language'] or ''))}</text>
      <text x="470" y="{y}" class="quando" text-anchor="end">{ha_quanto(r['pushed_at'], agora)}</text>
    </g>""")

    x, barra, legenda = 520.0, [], []
    for i, (ling, b) in enumerate(top):
        w = 296 * b / total
        cor = CORES.get(ling, OUTRAS)
        barra.append(f'<rect x="{x:.1f}" y="84" width="{max(w - 2, 1):.1f}" height="12" fill="{cor}"/>')
        x += w
        ly = 128 + i * 21
        legenda.append(f'<circle cx="526" cy="{ly - 4}" r="4" fill="{cor}"/>'
                       f'<text x="540" y="{ly}" class="leg">{escape(ling)}</text>'
                       f'<text x="816" y="{ly}" class="leg" text-anchor="end">{100 * b / total:.1f}%</text>')

    data = agora.astimezone(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m/%Y")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Radar: repositórios atualizados recentemente e linguagens mais usadas, atualizado em {data}</title>
  <defs>{grade("g", W, H)}
    <clipPath id="arredonda"><rect x="520" y="84" width="296" height="12" rx="6"/></clipPath>
  </defs>
  <style>
    .cab   {{ font: 600 11px {MONO}; fill: {SUAVE}; letter-spacing: .6px; text-transform: uppercase; }}
    .repo  {{ font: 650 14px {SANS}; fill: {TEXTO}; }}
    .desc  {{ font: 400 12px {SANS}; fill: {SUAVE}; }}
    .quando, .leg {{ font: 500 12px {MONO}; fill: {SUAVE}; }}
    .led {{ animation: pisca 1.2s ease-in-out infinite; }}
    @keyframes pisca {{ 50% {{ opacity: .25; }} }}
  </style>
  <rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
  <rect width="{W}" height="{H}" rx="14" fill="url(#g)"/>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{BORDA}"/>
  <text x="24" y="36" class="cab">últimos movimentos</text>
  <text x="520" y="36" class="cab">linguagens · {len(repos)} repos públicos</text>
  <circle cx="{W - 24 - 7.3 * 15 - 10}" cy="{H - 22}" r="3.5" fill="{MENTA}" class="led"/>
  <text x="{W - 24}" y="{H - 18}" class="quando" text-anchor="end">sync {data}</text>
  <line x1="24" x2="470" y1="52" y2="52" stroke="{BORDA}"/>
  <line x1="520" x2="816" y1="52" y2="52" stroke="{BORDA}"/>
  {''.join(linhas)}
  <rect x="520" y="84" width="296" height="12" rx="6" fill="{BG2}"/>
  <g clip-path="url(#arredonda)">{''.join(barra)}</g>
  {''.join(legenda)}
</svg>
"""
    salvar("gerado/radar.svg", svg)
    versionar_readme()


if __name__ == "__main__":
    main()
