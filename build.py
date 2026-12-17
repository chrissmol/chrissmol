"""Gera os SVGs do perfil a partir de profile.json + API do GitHub. Sem dependências."""
import json, os, subprocess, urllib.request, html, sys
from datetime import date

P = json.load(open("profile.json", encoding="utf-8"))
OUT = "assets"; W = 820
BG, PANEL, LINE, TXT, MUT, GRN, CYN, PUR = "#0d1117", "#11161d", "#222b36", "#e6edf3", "#8b949e", "#3fb950", "#58a6ff", "#a371f7"
FONT = "font-family=\"'JetBrains Mono','Cascadia Code',Consolas,monospace\""
e = html.escape

def svg(w, h, body, name):
    open(f"{OUT}/{name}", "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}>{body}</svg>')

def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t: return t
    try: return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except Exception: return None

def api(path, data=None):
    req = urllib.request.Request("https://api.github.com" + path, data=json.dumps(data).encode() if data else None,
        headers={"Authorization": f"Bearer {token()}", "User-Agent": "profile-build"})
    return json.load(urllib.request.urlopen(req, timeout=30))

# ---------- header (digitando animado) ----------
def header():
    lines = P["typing"]; n = len(lines); dur = 3.2 * n
    t = ""
    for i, l in enumerate(lines):
        a, b = i / n, (i + 1) / n
        t += (f'<text x="60" y="238" fill="{GRN}" font-size="15" opacity="0">&gt; {e(l)}<animate attributeName="opacity" '
              f'values="0;0;1;1;0;0" keyTimes="0;{a:.3f};{a+.02:.3f};{b-.03:.3f};{b-.01:.3f};1" dur="{dur}s" repeatCount="indefinite"/></text>')
    body = f'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b1236"/><stop offset="1" stop-color="#0b2a2c"/></linearGradient>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{CYN}"/><stop offset="1" stop-color="{GRN}"/></linearGradient></defs>
<rect width="{W}" height="290" rx="14" fill="url(#g)" stroke="{LINE}"/>
<text x="60" y="70" fill="{MUT}" font-size="12">// {P["user"]} · online · {e(P["location"])}</text>
<text x="60" y="150" fill="url(#t)" font-size="50" font-weight="800">{e(P["name"])}</text>
<text x="60" y="190" fill="{MUT}" font-size="14">{e(P["tagline"])}</text>{t}
<rect x="60" y="256" width="9" height="16" fill="{GRN}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
<rect x="470" y="50" width="320" height="190" rx="10" fill="#0a0e14" stroke="{LINE}"/>
<circle cx="488" cy="68" r="5" fill="#ff5f56"/><circle cx="506" cy="68" r="5" fill="#ffbd2e"/><circle cx="524" cy="68" r="5" fill="#27c93f"/>
''' + "".join(f'<text x="488" y="{102+i*22}" font-size="11" fill="{TXT}"><tspan fill="{PUR}">{e(k.lower())}</tspan>: {e(v[:36])}</text>' for i, (k, v) in enumerate(P["whoami"]))
    svg(W, 290, body, "header.svg")

# ---------- barra de seção estilo terminal ----------
def section(n, cmd, right, name):
    body = (f'<rect width="{W}" height="36" rx="8" fill="{PANEL}" stroke="{LINE}"/><rect width="3" height="36" fill="{PUR}"/>'
            f'<text x="18" y="23" font-size="13" fill="{MUT}">{n:02d}</text><text x="48" y="23" font-size="13" fill="{GRN}" font-weight="700">{P["user"]}@github</text>'
            f'<text x="170" y="23" font-size="13" fill="{TXT}">:~$ {e(cmd)}</text><text x="{W-16}" y="23" font-size="11" fill="{MUT}" text-anchor="end">{e(right)}</text>')
    svg(W, 36, body, name)

def whoami():
    rows = "".join(f'<text x="24" y="{44+i*28}" font-size="12" fill="{CYN}" font-weight="700">◆ {e(k)}</text>'
                   f'<text x="170" y="{44+i*28}" font-size="13" fill="{TXT}">{e(v)}</text>' for i, (k, v) in enumerate(P["whoami"]))
    h = 30 + 28 * len(P["whoami"])
    svg(W, h, f'<rect width="{W}" height="{h}" rx="10" fill="{PANEL}" stroke="{LINE}"/>{rows}', "whoami.svg")

# ---------- cards ----------
def wrap(s, n=46):
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + [cur]

def cards(items, name, badge, color):
    cw, ch, gap = (W - 16) // 2, 170, 16
    rows = (len(items) + 1) // 2; body = ""
    for i, c in enumerate(items):
        x, y = (i % 2) * (cw + gap), (i // 2) * (ch + gap)
        d = "".join(f'<text x="18" y="{82+k*17}" font-size="12" fill="{MUT}">{e(l)}</text>' for k, l in enumerate(wrap(c["desc"])[:3]))
        px, tags = 18, ""
        for s in c["stack"][:4]:
            w = len(s) * 7 + 16
            tags += f'<rect x="{px}" y="{ch-34}" width="{w}" height="20" rx="10" fill="none" stroke="{color}" opacity=".7"/><text x="{px+w/2}" y="{ch-20}" font-size="11" fill="{color}" text-anchor="middle">{e(s)}</text>'
            px += w + 6
        b = c.get("status", badge)
        body += (f'<g transform="translate({x},{y})"><rect width="{cw}" height="{ch}" rx="10" fill="{PANEL}" stroke="{LINE}"/><rect width="{cw}" height="3" rx="1.5" fill="{color}"/>'
                 f'<text x="18" y="28" font-size="10" fill="{MUT}" letter-spacing="1">{e(c["tag"])}</text>'
                 f'<text x="{cw-18}" y="28" font-size="10" fill="{color}" text-anchor="end">● {e(b.upper())}</text>'
                 f'<text x="18" y="56" font-size="19" font-weight="800" fill="{TXT}">{e(c["title"])}</text>{d}{tags}</g>')
    svg(W, rows * (ch + gap) - gap, body, name)

# ---------- stats + linguagens ----------
LC = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "C#": "#178600", "Swift": "#F05138", "Kotlin": "#A97BFF", "HTML": "#e34c26", "PowerShell": "#012456", "CSS": "#563d7c"}
def stats(repos, langs, cal):
    total = cal["totalContributions"]; days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best, cur, run = 0, 0, 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0; best = max(best, run)
    for d in reversed(days):
        if d["contributionCount"]: cur += 1
        elif d is not days[-1]: break
    tiles = [(len(repos), "repositórios"), (total, "contribuições (1 ano)"), (cur, "dias seguidos"), (best, "maior sequência")]
    body = "".join(f'<g transform="translate({i*(W//4)},0)"><text x="10" y="34" font-size="30" font-weight="800" fill="{CYN}">{v}</text><text x="10" y="54" font-size="11" fill="{MUT}">{e(l)}</text></g>' for i, (v, l) in enumerate(tiles))
    tot = sum(langs.values()) or 1; x, bar, leg = 0, "", ""
    for i, (l, b) in enumerate(sorted(langs.items(), key=lambda kv: -kv[1])[:6]):
        c = LC.get(l, "#8b949e"); w = (W - 20) * b / tot
        bar += f'<rect x="{10+x}" y="80" width="{max(w,2):.1f}" height="8" fill="{c}"/>'; x += w
        leg += f'<circle cx="{16+(i%3)*270}" cy="{112+(i//3)*20}" r="5" fill="{c}"/><text x="28" y="0" font-size="12" fill="{TXT}" transform="translate({(i%3)*270},{116+(i//3)*20})">{e(l)} <tspan fill="{MUT}">{100*b/tot:.0f}%</tspan></text>'
    svg(W, 160, f'<rect width="{W}" height="160" rx="10" fill="{PANEL}" stroke="{LINE}"/>{body}<clipPath id="r"><rect x="10" y="80" width="{W-20}" height="8" rx="4"/></clipPath><g clip-path="url(#r)">{bar}</g>{leg}', "stats.svg")

# ---------- contribuições 3D isométrico ----------
def contrib3d(cal):
    weeks = cal["weeks"]; mx = max([d["contributionCount"] for w in weeks for d in w["contributionDays"]] + [1])
    sx, sy, bw, dx, dy, oy = 13, 11, 9, 4, -3, 100  # oblíquo: semanas na horizontal, dias na vertical
    shades = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]; out = []
    P = lambda pts, f: f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{f}"/>'
    for j in range(7):
        for i, w in enumerate(weeks):
            if j >= len(w["contributionDays"]): continue
            n = w["contributionDays"][j]["contributionCount"]; lv = 0 if n == 0 else min(4, 1 + int(3 * n / mx))
            h = 2 + 70 * n / mx if n else 1.5; x, y = 20 + i * sx, oy + j * sy; c = shades[lv]
            out.append(f'<rect x="{x}" y="{y-h:.1f}" width="{bw}" height="{h:.1f}" fill="{c}"/>'
                       + P([(x, y-h), (x+dx, y-h+dy), (x+bw+dx, y-h+dy), (x+bw, y-h)], c + "ee")
                       + P([(x+bw, y-h), (x+bw+dx, y-h+dy), (x+bw+dx, y+dy), (x+bw, y)], c + "88"))
    wd, ht = 40 + len(weeks) * sx, oy + 7 * sy + 20
    svg(wd, ht, f'<rect width="{wd}" height="{ht}" rx="10" fill="{PANEL}" stroke="{LINE}"/>{"".join(out)}', "contrib3d.svg")

def chips():
    rows, cur, x = [], [], 0
    for s in P["stack"]:
        w = len(s) * 8 + 24
        if x + w > W and cur: rows.append(cur); cur, x = [], 0
        cur.append((s, w)); x += w + 8
    rows.append(cur); body = ""
    for r, row in enumerate(rows):
        x = (W - (sum(w for _, w in row) + 8 * (len(row) - 1))) / 2; y = r * 34
        for s, w in row:
            body += f'<rect x="{x:.1f}" y="{y}" width="{w}" height="26" rx="13" fill="{PANEL}" stroke="{CYN}"/><text x="{x+w/2:.1f}" y="{y+17}" font-size="12" fill="{CYN}" text-anchor="middle">{e(s)}</text>'
            x += w + 8
    svg(W, len(rows) * 34 - 8, body, "stack.svg")

def main():
    os.makedirs(OUT, exist_ok=True)
    header(); whoami(); chips()
    for i, (cmd, r, nm) in enumerate([("whoami", "SOBRE", "s1"), ("ls trabalho/", "TRABALHO", "s2"), ("ls pessoais/", "PROJETOS PESSOAIS", "s3"), ("cat stack.json", "TECNOLOGIAS", "s4"), ("./stats.sh", "ATUALIZADO DIARIAMENTE", "s5")], 1):
        section(i, cmd, r, f"{nm}.svg")
    cards(P["featured"], "projects.svg", "", GRN); cards(P["building"], "building.svg", "", PUR)
    u = P["user"]
    try:
        repos = api(f"/user/repos?affiliation=owner&per_page=100"); repos = [r for r in repos if not r["fork"]]
        langs = {}
        for r in repos:
            for l, b in api(f"/repos/{r['full_name']}/languages").items(): langs[l] = langs.get(l, 0) + b
        q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}', "variables": {"u": u}}
        cal = api("/graphql", q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        stats(repos, langs, cal); contrib3d(cal)
    except Exception as ex:
        print("sem dados da API, stats/3D não gerados:", ex, file=sys.stderr)

main()
