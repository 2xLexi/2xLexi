#!/usr/bin/env python3
"""Regenerate assets/card-terminal.svg with live GitHub numbers.

Needs the GitHub CLI logged in (gh auth login). Usage: python3 scripts/update_card.py
Commits are counted per calendar year from account creation, public + private
(private ones count only if "Include private contributions" is on in profile settings).
"""
import json, subprocess, sys, datetime, pathlib

LOGIN = "2xLexi"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "card-terminal.svg"

def gql(query):
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("gh graphql failed: " + r.stderr.strip())
    return json.loads(r.stdout)["data"]["user"]

head = gql('{user(login:"%s"){createdAt repositories(ownerAffiliations:OWNER){totalCount}}}' % LOGIN)
created = datetime.datetime.fromisoformat(head["createdAt"].replace("Z", "+00:00"))
now = datetime.datetime.now(datetime.timezone.utc)

commits = prs = 0
year = created.year
while year <= now.year:
    start = max(created, datetime.datetime(year, 1, 1, tzinfo=datetime.timezone.utc))
    end = min(now, datetime.datetime(year, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc))
    c = gql('{user(login:"%s"){contributionsCollection(from:"%s",to:"%s"){totalCommitContributions restrictedContributionsCount totalPullRequestContributions}}}'
            % (LOGIN, start.strftime("%Y-%m-%dT%H:%M:%SZ"), end.strftime("%Y-%m-%dT%H:%M:%SZ")))["contributionsCollection"]
    commits += c["totalCommitContributions"] + c["restrictedContributionsCount"]
    prs += c["totalPullRequestContributions"]
    year += 1

repos = head["repositories"]["totalCount"]
stats = f"{commits} commits \u00b7 {repos} repos"
cursor_x = round(36 + len("$ stats \u2192 " + stats) * 12.2)

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="720" height="240" viewBox="0 0 720 240" role="img" aria-label="2xLexi: Full-Stack Developer and Builder. Discord 2xLexi. __STATS__.">
  <defs>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fa8072"/>
      <stop offset="1" stop-color="#ffb6a8"/>
    </linearGradient>
    <linearGradient id="glow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fa8072" stop-opacity="0.18"/>
      <stop offset="1" stop-color="#fa8072" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="1.5" y="1.5" width="717" height="237" rx="18" fill="#0d1117" stroke="url(#edge)" stroke-width="2"/>
  <rect x="2" y="2" width="716" height="236" rx="17" fill="url(#glow)"/>
  <rect x="2" y="2" width="716" height="40" rx="17" fill="#161b22"/>
  <rect x="2" y="26" width="716" height="16" fill="#161b22"/>
  <circle cx="28" cy="22" r="6" fill="#fa8072"/>
  <circle cx="50" cy="22" r="6" fill="#ffb6a8"/>
  <circle cx="72" cy="22" r="6" fill="#30363d"/>
  <text x="360" y="27" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="13" fill="#8b949e">2xLexi@github: ~</text>
  <g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="19">
    <text x="36" y="72"><tspan fill="#fa8072">$</tspan><tspan fill="#8b949e"> whoami</tspan></text>
    <text x="36" y="98" fill="#ffffff" font-weight="700" font-size="22">2xLexi</text>
    <text x="36" y="130"><tspan fill="#fa8072">$</tspan><tspan fill="#8b949e"> role</tspan></text>
    <text x="36" y="156" fill="#ffffff">Full-Stack Developer \u00b7 Builder</text>
    <text x="36" y="188"><tspan fill="#fa8072">$</tspan><tspan fill="#8b949e"> discord</tspan><tspan fill="#ffb6a8"> \u2192 2xLexi</tspan></text>
    <text x="36" y="220"><tspan fill="#fa8072">$</tspan><tspan fill="#8b949e"> stats</tspan><tspan fill="#ffb6a8"> \u2192 __STATS__</tspan></text>
    <rect x="__CURSOR__" y="204" width="11" height="22" fill="#fa8072">
      <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
"""
OUT.write_text(TEMPLATE.replace("__STATS__", stats).replace("__CURSOR__", str(cursor_x)), encoding="utf-8")
print(f"commits={commits} prs={prs} repos={repos} -> wrote {OUT}")
