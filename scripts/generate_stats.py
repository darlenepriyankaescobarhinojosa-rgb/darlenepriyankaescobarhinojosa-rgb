"""Render GitHub profile statistics from public REST API data, without dependencies.

The language chart measures bytes reported by GitHub; it does not measure
developer expertise. Forks, non-public repos and the profile README repository
are excluded from the language breakdown. Counts of public repositories and
stars include all public repositories owned by the user.
"""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone, date, timedelta
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
import json
import os
from render_panels import THEMES, opening, panel, header, T
from render_localized import localize_svg

API="https://api.github.com"

def api(path):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"PriUniverseProfile/5"}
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

def top_languages(languages,limit=5):
    ordered=sorted(languages.items(),key=lambda x:(-x[1],x[0]))
    head=ordered[:limit]
    if rest:=sum(b for _,b in ordered[limit:]): head.append(("Other languages",rest))
    return head

def allocate_cells(ranked):
    # Largest-remainder rounding: exactly 100 cells without invented shares.
    total=sum(v for _,v in ranked)
    if not total: return []
    counts=[100*v//total for _,v in ranked]
    remainder_order=sorted(range(len(ranked)),key=lambda i:(-(100*ranked[i][1]%total),i))
    for i in remainder_order[:100-sum(counts)]: counts[i]+=1
    return counts

def animate_dot(delay,duration=7.0):
    start=min(.75,delay)
    end=min(.83,start+.065)
    return f'<animate attributeName="opacity" values="0;0;1;1;1" keyTimes="0;{start:.3f};{end:.3f};.93;1" dur="{duration:g}s" repeatCount="indefinite"/>'

def render(data,t,updated):
    ranked=top_languages(data["languages"])
    total=sum(data["languages"].values())
    a=opening(t,406,"Public GitHub statistics and language composition")
    a+=header(t,"$ git stats --public",updated)
    for idx,(label,key) in enumerate([("Public repositories","repos"),("Stars received","stars"),("Followers","followers")]):
        x=27+idx*303
        a+=panel(t,x,63,294,91)
        a+=T(x+15,88,label,t,14,t["muted"],mono=True)
        a+=T(x+15,135,f'{data[key]:,}',t,44,t["accent"],"bold")
    a+=T(27,183,"LANGUAGE COMPOSITION",t,16,t["accent"],"bold",True)
    a+=T(27,204,"1 square ≈ 1% of code bytes in qualifying public repositories.",t,14,t["muted"])
    if not total:
        a+=panel(t,27,222,906,153)+T(45,264,"No public language data available yet.",t,20,t["muted"])
    else:
        counts=allocate_cells(ranked)
        assignment=[idx for idx,count in enumerate(counts) for _ in range(count)]
        a+=panel(t,27,220,502,155)+panel(t,541,220,392,155)
        for n,idx in enumerate(assignment):
            x=39+(n%20)*24
            y=233+(n//20)*26
            a+=f'<rect x="{x}" y="{y}" width="20" height="20" rx="2" fill="{t["low"]}"/>'
            a+=f'<rect x="{x}" y="{y}" width="20" height="20" rx="2" fill="{t["colors"][idx]}">{animate_dot(.015+n*.007)}</rect>'
        for i,(label,amount) in enumerate(ranked):
            y=240+i*24
            percent=amount/total*100
            label=label if len(label)<=25 else label[:22]+"..."
            a+=f'<rect x="555" y="{y-11}" width="12" height="12" rx="2" fill="{t["colors"][i]}"/>'
            a+=T(578,y,label,t,15,t["ink"],mono=True)
            a+=T(918,y,("<0.1%" if 0<percent<.1 else f"{percent:.1f}%"),t,15,t["accent"],mono=True,anchor="end")
    a+=T(27,393,"Public non-fork repositories · profile repo excluded · not a proficiency score",t,11,t["muted"],mono=True)
    return a+"</svg>"

CALENDAR_QUERY="""query PriCalendar($login:String!) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
  }
}"""

def fetch_calendar(user):
    token=os.environ.get("GITHUB_TOKEN")
    if not token: raise RuntimeError("GitHub token is required for GraphQL")
    body=json.dumps({"query":CALENDAR_QUERY,"variables":{"login":user}}).encode()
    req=Request(API+"/graphql",data=body,headers={"Authorization":f"Bearer {token}","Content-Type":"application/json","User-Agent":"PriUniverseProfile/5"})
    with urlopen(req,timeout=30) as result: payload=json.load(result)
    if payload.get("errors"): raise RuntimeError("GitHub GraphQL returned an error")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]

LEVELS={"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
def streaks(calendar,as_of=None):
    today=as_of or datetime.now(timezone.utc).date()
    counts={date.fromisoformat(d["date"]):d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"] if date.fromisoformat(d["date"])<=today}
    longest=run=0
    prev=None
    for day,count in sorted(counts.items()):
        if count>0:
            run=(run+1) if prev is not None and day-prev==timedelta(days=1) else 1
            longest=max(run,longest)
        else: run=0
        prev=day
    current=0
    day=today if counts.get(today,0)>0 else today-timedelta(days=1)
    while counts.get(day,0)>0:
        current+=1
        day-=timedelta(days=1)
    return current,longest

def render_calendar(calendar,t,updated,as_of=None):
    a=opening(t,286,"GitHub contribution calendar")
    a+=header(t,"$ git activity --streak",updated)
    if calendar is None:
        a+=panel(t,27,65,906,185)+T(45,115,"Contribution calendar not available yet.",t,20,t["accent"],"bold")
        a+=T(45,145,"Connect or rerun GitHub Actions to retrieve visible contribution counts.",t,16,t["muted"])
        return a+"</svg>"
    weeks=calendar["weeks"][-54:]
    current,longest=streaks(calendar,as_of)
    palette=[t["low"],t["colors"][3],t["colors"][1],t["colors"][0],t["colors"][2]]
    if t["bg"]=="#141017": palette=["#29212c","#58374f","#965c7f","#ca8ea9","#f0bfd3"]
    else: palette=["#eadce1","#d8b0c4","#b7809d","#955173","#742f57"]
    a+=panel(t,27,63,686,191)
    a+=T(40,85,"VISIBLE CONTRIBUTIONS · LAST 12 MONTHS",t,12,t["accent"],"bold",True)
    last_month=None; label_x=-100
    for col,week in enumerate(weeks):
        for d in week["contributionDays"]:
            day=date.fromisoformat(d["date"])
            if day.month!=last_month and day.day<=7 and 47+col*12.2-label_x>=38:
                label_x=47+col*12.2
                a+=T(label_x,104,day.strftime("%b"),t,10,t["muted"],mono=True)
                last_month=day.month
            row=d["weekday"]
            if not 0<=row<=6: continue
            x=42+col*12.2; y=111+row*17
            level=LEVELS.get(d["contributionLevel"])
            if level is None: level=0 if not d["contributionCount"] else 1
            a+=f'<rect x="{x:.1f}" y="{y:.1f}" width="10.5" height="14" rx="1.5" fill="{palette[0]}"/>'
            if level:
                a+=f'<rect x="{x:.1f}" y="{y:.1f}" width="10.5" height="14" rx="1.5" fill="{palette[level]}"><title>{day.isoformat()}: {d["contributionCount"]} contributions</title>{animate_dot(.015+col*.013)}</rect>'
    a+=T(41,243,"Less",t,11,t["muted"],mono=True)+T(149,243,"More",t,11,t["muted"],mono=True)
    for i,color in enumerate(palette): a+=f'<rect x="{77+i*14}" y="231" width="11" height="11" rx="2" fill="{color}"/>'
    a+=panel(t,727,63,206,191)
    for i,(label,num) in enumerate([("Contributions",calendar["totalContributions"]),("Current streak",f"{current} day" if current==1 else f"{current} days"),("Longest streak",f"{longest} day" if longest==1 else f"{longest} days")]):
        y=85+i*58
        a+=T(742,y,label,t,12,t["muted"],mono=True)
        a+=T(742,y+27,num,t,25,t["accent"],"bold")
    a+=T(27,274,"Streaks are calculated within the visible calendar (UTC).",t,11,t["muted"],mono=True)
    return a+"</svg>"

def pending(t,kind):
    a=opening(t,120,kind)+header(t,kind,"FIRST RUN")
    a+=T(27,82,"Waiting for the first GitHub Actions run.",t,19,t["accent"],"bold")
    a+=T(27,104,"Real data appears here once the workflow completes.",t,14,t["muted"])
    return a+"</svg>"

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--user")
    p.add_argument("--output",type=Path,default=Path("assets"))
    p.add_argument("--pending",action="store_true")
    args=p.parse_args()
    if not args.pending and not args.user: p.error("--user is required unless --pending is used")
    args.output.mkdir(parents=True,exist_ok=True)
    if args.pending:
        for theme,t in THEMES.items():
            for name,title in [("stats","$ git stats --public"),("calendar","$ git activity --streak"),("snake","$ run contribution-snake")]:
                svg=pending(t,title)
                (args.output/f"github-{name}-{theme}.svg").write_text(svg,encoding="utf-8")
                (args.output/f"github-{name}-es-{theme}.svg").write_text(localize_svg(svg),encoding="utf-8")
    else:
        data=collect(args.user)
        try: calendar=fetch_calendar(args.user)
        except Exception as exc:
            print(f"Contribution calendar not available ({type(exc).__name__}); showing unavailable state instead of invented data.")
            calendar=None
        updated=datetime.now(timezone.utc).strftime("UPDATED %Y-%m-%d UTC")
        for theme,t in THEMES.items():
            for name,svg in [("stats",render(data,t,updated)),("calendar",render_calendar(calendar,t,updated))]:
                (args.output/f"github-{name}-{theme}.svg").write_text(svg,encoding="utf-8")
                (args.output/f"github-{name}-es-{theme}.svg").write_text(localize_svg(svg),encoding="utf-8")
if __name__=="__main__":
    main()
