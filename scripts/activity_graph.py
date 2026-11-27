"""Render a 31-day contribution activity graph as SVG (no dependencies)."""
import json, os, sys, urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "TabishShahMohsin")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "profile/activity.svg"
DAYS = 31

def fetch():
    q = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    return [(d["date"], d["contributionCount"]) for d in days][-DAYS:]

def render(points):
    W, H, L, R, T, B = 900, 300, 50, 20, 20, 45
    pw, ph = W - L - R, H - T - B
    top = max(4, max(c for _, c in points))
    top += (-top) % 4  # round up so 4 gridlines get integer labels
    xs = [L + i * pw / (len(points) - 1) for i in range(len(points))]
    ys = [T + ph - c / top * ph for _, c in points]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    area = f"{L},{T+ph} {line} {L+pw},{T+ph}"
    g = '<g stroke="#1f1f1f" stroke-width="1">'
    lab = ""
    for i in range(5):
        y = T + ph - i * ph / 4
        g += f'<line x1="{L}" y1="{y:.1f}" x2="{L+pw}" y2="{y:.1f}"/>'
        lab += f'<text x="{L-10}" y="{y+4:.1f}" text-anchor="end">{top*i//4}</text>'
    g += "</g>"
    for i, (d, _) in enumerate(points):
        if i % 3 == 0 or i == len(points) - 1:
            lab += f'<text x="{xs[i]:.1f}" y="{T+ph+22}" text-anchor="middle">{date.fromisoformat(d).day}</text>'
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3"/>' for x, y in zip(xs, ys))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#00FF41" stop-opacity=".35"/><stop offset="1" stop-color="#00FF41" stop-opacity="0"/></linearGradient></defs>
<rect width="100%" height="100%" fill="#0d0d0d" rx="6"/>{g}
<g fill="#9a9a9a" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="11">{lab}
<text x="{L+pw/2}" y="{H-6}" text-anchor="middle">Last {DAYS} days</text></g>
<polygon points="{area}" fill="url(#a)"/>
<polyline points="{line}" fill="none" stroke="#00FF41" stroke-width="2" stroke-linejoin="round"/>
<g fill="#00FF41">{dots}</g></svg>'''

if __name__ == "__main__":
    pts = json.loads(os.environ["FAKE"]) if os.environ.get("FAKE") else fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    open(OUT, "w").write(render(pts))
    print("wrote", OUT)
