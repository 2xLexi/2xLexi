#!/usr/bin/env python3
"""Regenerate assets/profile-card-dark.svg and assets/profile-card-light.svg with live GitHub numbers.

Needs the GitHub CLI authenticated (gh auth login, or GH_TOKEN in the environment).
Total contributions = GitHub's contribution calendar summed from account creation.
Private ones are included only when the token belongs to the account owner and
"Include private contributions" is on in profile settings.
"""
import base64, datetime, json, pathlib, subprocess, sys

LOGIN = "2xLexi"
DISCORD = "2xLexi"  # display name; the username to add is 2xLexiiii, reachable through the profile link
ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGO = ROOT / "assets" / "warpaith-logo-small.png"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

THEMES = {
    "dark":  dict(bg="#0d1117", bar="#161b22", dot3="#30363d", title="#8b949e", prompt="#fa8072", cmd="#8b949e",
                  strong="#ffffff", accent="#ffb6a8", label="#fa8072", muted="#8b949e", sub="#c9d1d9", glow="0.18"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", dot3="#d0d7de", title="#57606a", prompt="#cf4b38", cmd="#57606a",
                  strong="#1f2328", accent="#cf4b38", label="#cf4b38", muted="#57606a", sub="#24292f", glow="0.10"),
}

def gql(query):
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("gh graphql failed: " + r.stderr.strip())
    return json.loads(r.stdout)["data"]["user"]

def fetch():
    created = datetime.datetime.fromisoformat(gql('{user(login:"%s"){createdAt}}' % LOGIN)["createdAt"].replace("Z", "+00:00"))
    now = datetime.datetime.now(datetime.timezone.utc)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    total = 0
    for year in range(created.year, now.year + 1):
        start = max(created, datetime.datetime(year, 1, 1, tzinfo=datetime.timezone.utc))
        end = min(now, datetime.datetime(year, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc))
        c = gql('{user(login:"%s"){contributionsCollection(from:"%s",to:"%s"){contributionCalendar{totalContributions}}}}'
                % (LOGIN, start.strftime(fmt), end.strftime(fmt)))["contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
    return total, f"{created.strftime('%b')} {created.day}, {created.year} - Present"

def render(t, total, since, logo_b64):
    cursor_x = round(36 + len(f"$ discord → {DISCORD}") * 10.9 + len(DISCORD) * 1.5 + 4)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="284" viewBox="0 0 720 284" role="img" aria-label="{LOGIN}, Full-Stack Developer and Builder. Discord {DISCORD}. {total:,} total contributions, {since}. Main project: Warpaith Software.">
  <defs>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fa8072"/>
      <stop offset="1" stop-color="#ffb6a8"/>
    </linearGradient>
    <linearGradient id="glow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fa8072" stop-opacity="{t['glow']}"/>
      <stop offset="1" stop-color="#fa8072" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="1.5" y="1.5" width="717" height="281" rx="18" fill="{t['bg']}" stroke="url(#edge)" stroke-width="2"/>
  <rect x="2" y="2" width="716" height="280" rx="17" fill="url(#glow)"/>
  <rect x="2" y="2" width="716" height="40" rx="17" fill="{t['bar']}"/>
  <rect x="2" y="26" width="716" height="16" fill="{t['bar']}"/>
  <circle cx="28" cy="22" r="6" fill="#fa8072"/>
  <circle cx="50" cy="22" r="6" fill="#ffb6a8"/>
  <circle cx="72" cy="22" r="6" fill="{t['dot3']}"/>
  <text x="360" y="27" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t['title']}">{LOGIN}@github: ~</text>
  <g font-family="{MONO}" font-size="17">
    <text x="36" y="72"><tspan fill="{t['prompt']}">$</tspan><tspan fill="{t['cmd']}"> whoami</tspan></text>
    <text x="36" y="96" fill="{t['strong']}" font-weight="700" font-size="20">{LOGIN}</text>
    <text x="36" y="124"><tspan fill="{t['prompt']}">$</tspan><tspan fill="{t['cmd']}"> role</tspan></text>
    <text x="36" y="148" fill="{t['strong']}">Full-Stack Developer · Builder</text>
    <text x="36" y="176"><tspan fill="{t['prompt']}">$</tspan><tspan fill="{t['cmd']}"> discord</tspan><tspan fill="{t['accent']}"> → </tspan><tspan fill="{t['accent']}" font-weight="700" letter-spacing="1.5">{DISCORD}</tspan></text>
    <rect x="{cursor_x}" y="162" width="10" height="19" fill="#fa8072">
      <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
  </g>
  <line x1="450" y1="66" x2="450" y2="180" stroke="#fa8072" stroke-opacity="0.35"/>
  <g font-family="{SANS}" text-anchor="middle">
    <text x="585" y="112" font-size="46" font-weight="700" fill="{t['strong']}">{total:,}</text>
    <text x="585" y="142" font-size="16" fill="{t['sub']}">Total Contributions</text>
    <text x="585" y="166" font-size="13" fill="{t['muted']}">{since}</text>
  </g>
  <line x1="30" y1="196" x2="690" y2="196" stroke="#fa8072" stroke-opacity="0.35"/>
  <image x="36" y="208" width="48" height="48" href="data:image/png;base64,{logo_b64}"/>
  <g font-family="{MONO}">
    <text x="100" y="222" font-size="11" fill="{t['label']}" letter-spacing="2">MAIN PROJECT</text>
    <text x="100" y="244" font-size="21" font-weight="700" fill="{t['strong']}">Warpaith Software</text>
    <text x="100" y="260" font-size="12" fill="{t['muted']}">built by {LOGIN}</text>
  </g>
</svg>
"""

if __name__ == "__main__":
    total, since = fetch()
    logo_b64 = base64.b64encode(LOGO.read_bytes()).decode()
    for name, t in THEMES.items():
        out = ROOT / "assets" / f"profile-card-{name}.svg"
        out.write_text(render(t, total, since, logo_b64), encoding="utf-8")
        print(f"wrote {out.name}")
    print(f"total={total} since='{since}'")
