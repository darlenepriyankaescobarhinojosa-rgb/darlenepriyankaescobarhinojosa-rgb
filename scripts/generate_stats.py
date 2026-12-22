"""Render GitHub profile statistics from public REST API data, without dependencies.

The language chart measures bytes reported by GitHub; it does not measure
developer expertise. Forks, non-public repos and the profile README repository
are excluded from the language breakdown. Counts of public repositories and
stars include all public repositories owned by the user.
"""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
import json
import os

THEMES = {
    "dark": dict(bg="#141017", panel="#201722", line="#473645", ink="#fff1e8",
                 muted="#c9b9c6", accent="#e6a7c3", colors=("#e6a7c3","#b985ae","#c2b4d1","#9d6488","#f0c8c1","#82788d")),
    "light": dict(bg="#f8f0ed", panel="#f0e3e4", line="#cbb0bb", ink="#301e2a",
                  muted="#65475a", accent="#8b3e63", colors=("#8b3e63","#a8739b","#82658c","#aa567b","#b77c79","#897d99")),
}
API="https://api.github.com"

def api(path):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"PriUniverseProfile/4"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(API + path, headers=headers),timeout=30) as response:
        return json.load(response)

def collect(user, fetch=api):
    user_path=quote(user,safe="")
    account=fetch(f"/users/{user_path}")
    repos=[]
    page=1
    while True:
        batch=fetch(f"/users/{user_path}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(batch,list):
            raise ValueError("Repository API response is not a list")
        repos.extend(r for r in batch if r.get("private") is False and r.get("owner",{}).get("login","").casefold()==user.casefold())
        if len(batch)<100:
            break
        page+=1
    languages=Counter()
    for repo in repos:
        if repo.get("fork") or repo["name"].casefold()==user.casefold():
            continue
        path=quote(repo["name"],safe="")
        for lang,byte_count in fetch(f"/repos/{user_path}/{path}/languages").items():
            if isinstance(byte_count,int) and byte_count>0:
                languages[lang]+=byte_count
    return {"repos":len(repos),"stars":sum(r["stargazers_count"] for r in repos),
            "followers":account["followers"],"languages":dict(languages)}

def xml_start(t,height,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img" aria-label="{escape(title,quote=True)}"><rect x="1" y="1" width="958" height="{height-2}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/>'

def text(x,y,value,t,*,size=18,weight="normal",color=None,anchor="start",mono=False):
    family="monospace" if mono else "sans-serif"
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color or t["ink"]}">{escape(str(value))}</text>'

def top_languages(languages,limit=5):
    ordered=sorted(languages.items(), key=lambda x:(-x[1], x[0]))
    head=ordered[:limit]
    rest=sum(b for _,b in ordered[limit:])
    if rest: head.append(("Other languages",rest))
    return head

def render(data,t,updated):
    all_langs=data["languages"]
    ranked=top_languages(all_langs)
    total=sum(all_langs.values())
    chart_height=max(105,len(ranked)*35+24)
    height=224+chart_height
    parts=[xml_start(t,height,"Public GitHub statistics")]
    parts += [text(27,37,"GITHUB / PUBLIC ACTIVITY",t,size=13,mono=True,color=t["accent"],weight="bold"),
              text(933,37,f"Updated {updated} UTC",t,size=11,mono=True,anchor="end",color=t["muted"])]
    for x,label,key in [(26,"Public repositories","repos"),(330,"Stars received","stars"),(634,"Followers","followers")]:
        parts.append(f'<rect x="{x}" y="53" width="300" height="94" rx="8" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        parts += [text(x+16,79,label,t,size=15,color=t["muted"]),text(x+16,125,f'{data[key]:,}',t,size=40,weight="bold",color=t["accent"])]
    parts += [text(27,179,"Language composition",t,size=22,weight="bold"),
              text(27,200,"Share of code bytes · public non-fork repositories, excluding this profile",t,size=13,color=t["muted"])]
    if not total:
        parts.append(text(27,245,"No language data in qualifying public repositories yet.",t,size=17,color=t["muted"]))
    else:
        for i,(lang,amount) in enumerate(ranked):
            y=232+i*35
            pct=amount/total*100
            # Keep tiny percentages visible without inventing a minimum bar length.
            fill=t["colors"][i % len(t["colors"])]
            label=lang if len(lang)<32 else lang[:29]+"..."
            parts += [text(27,y+6,label,t,size=16),
                      f'<rect x="282" y="{y-9}" width="544" height="16" rx="4" fill="{t["panel"]}"/>',
                      f'<rect x="282" y="{y-9}" width="{544*amount/total:.2f}" height="16" rx="4" fill="{fill}"/>',
                      text(930,y+6,("<0.1%" if 0<pct<.1 else f"{pct:.1f}%"),t,size=14,mono=True,anchor="end",color=t["muted"])]
    parts.append("</svg>")
    return "".join(parts)

def pending(t,kind):
    p=[xml_start(t,116,"Awaiting first GitHub Actions run")]
    p += [text(26,40,kind,t,size=22,weight="bold",color=t["accent"]),
          text(26,70,"Waiting for the first GitHub Actions run.",t,size=18),
          text(26,93,"Real data will appear here after the workflow completes.",t,size=14,color=t["muted"])]
    return "".join(p)+"</svg>"

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--user")
    p.add_argument("--output",type=Path,default=Path("assets"))
    p.add_argument("--pending",action="store_true")
    args=p.parse_args()
    if not args.pending and not args.user:
        p.error("--user is required unless --pending is used")
    args.output.mkdir(parents=True,exist_ok=True)
    if args.pending:
        for theme,t in THEMES.items():
            (args.output/f"github-stats-{theme}.svg").write_text(pending(t,"Public GitHub statistics"),encoding="utf-8")
            (args.output/f"github-snake-{theme}.svg").write_text(pending(t,"Contribution snake"),encoding="utf-8")
    else:
        data=collect(args.user)
        updated=datetime.now(timezone.utc).strftime("%Y-%m-%d")
        for theme,t in THEMES.items():
            (args.output/f"github-stats-{theme}.svg").write_text(render(data,t,updated),encoding="utf-8")
if __name__=="__main__":
    main()
