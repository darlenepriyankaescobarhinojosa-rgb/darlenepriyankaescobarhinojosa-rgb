"""Generate the matching light/dark terminal panels for the profile README."""
from pathlib import Path
from html import escape

ROOT=Path(__file__).resolve().parents[1]
THEMES={
 "dark":{"bg":"#141017","panel":"#1c1520","line":"#473645","ink":"#fff1e8","muted":"#c9b9c6","accent":"#e6a7c3","silver":"#d6cbd7","low":"#2c2230","colors":["#e6a7c3","#caa7d1","#d9d1e2","#b97f9f","#e8beb3","#9483a8"]},
 "light":{"bg":"#f8f0ed","panel":"#f3e5e8","line":"#cbb0bb","ink":"#301e2a","muted":"#65475a","accent":"#8b3e63","silver":"#67556e","low":"#e5d4de","colors":["#8b3e63","#946a9e","#695d80","#a2597a","#a06864","#726381"]}
}

def opening(t,h,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{h}" viewBox="0 0 960 {h}" role="img" aria-label="{escape(title,quote=True)}"><defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{t["line"]}" stroke-width=".5" opacity=".32"/></pattern></defs><rect x="1" y="1" width="958" height="{h-2}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/><rect x="9" y="9" width="942" height="{h-18}" rx="8" fill="url(#grid)"/>'

def T(x,y,v,t,size=18,color=None,weight="normal",mono=False,anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{"monospace" if mono else "sans-serif"}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color or t["ink"]}">{escape(str(v))}</text>'

def panel(t,x,y,w,h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{t["panel"]}" stroke="{t["line"]}"/>'

def header(t,cmd,section):
    return f'<rect x="27" y="24" width="8" height="8" fill="{t["accent"]}"/>'+T(46,35,cmd,t,19,t["accent"],"bold",True)+T(931,35,section,t,12,t["muted"],mono=True,anchor="end")+f'<path d="M26 48H934" stroke="{t["line"]}"/>'

def about(t):
    a=opening(t,224,"About Darlene Escobar")+header(t,"$ whoami","PROFILE / ABOUT")
    # Original profile terminal ledger, no fake commits or simulated employment.
    labels=[("NAME","Darlene Escobar Hinojosa"),("EDUCATION","Computer Science · UTEC"),("LOCATION","Peru"),("FOCUS","AI · Backend · Cloud")]
    for i,(k,v) in enumerate(labels):
        y=79+i*34
        a+=f'<circle cx="36" cy="{y-6}" r="4" fill="{t["accent"]}"/>'+T(51,y,k,t,13,t["muted"],mono=True)+T(159,y,v,t,18,t["ink"],"bold")
    a+=f'<path d="M36 79V175" stroke="{t["accent"]}" stroke-width="1" opacity=".65"/>'
    a+=panel(t,498,64,435,141)
    a+=T(517,90,"// BUILD WITH PURPOSE",t,13,t["accent"],"bold",True)
    for i,line in enumerate(["I build practical software and explore how","AI and automation can solve real problems.","I enjoy hackathons, teamwork and entrepreneurship."]):
        a+=T(517,119+i*24,line,t,16,t["ink"])
    return a+"</svg>"

def stack(t):
    a=opening(t,386,"Engineering toolkit")+header(t,"$ cat stack.yaml","TECHNOLOGIES / TOOLKIT")
    cards=[
      ("PROGRAMMING",["Python","C++","Java","JavaScript","TypeScript"]),
      ("BACKEND / DATA",["FastAPI","SQLAlchemy","PostgreSQL","SQLite","Firebase"]),
      ("FRONTEND",["React","Next.js","Vite","Tailwind CSS","Expo"]),
      ("DEVELOPMENT",["Docker","Git","GitHub"])]
    for idx,(label,tools) in enumerate(cards):
        x=27+(idx%2)*455; y=65+(idx//2)*144
        a+=panel(t,x,y,443,132)
        a+=f'<rect x="{x}" y="{y+13}" width="3" height="28" rx="1" fill="{t["colors"][idx]}"/>'
        a+=T(x+15,y+30,label,t,15,t["colors"][idx],"bold",True)
        for j,tool in enumerate(tools):
            tx=x+15+(j%3)*139; ty=y+43+(j//3)*40
            a+=f'<rect x="{tx}" y="{ty}" width="128" height="32" rx="5" fill="{t["bg"]}" stroke="{t["line"]}"/><circle cx="{tx+11}" cy="{ty+16}" r="3.5" fill="{t["colors"][j%6]}"/>'
            a+=T(tx+22,ty+21,tool,t,14,t["ink"],"normal",True)
    a+=T(27,369,"Tools used across personal, university and hackathon projects.",t,13,t["muted"],mono=True)
    return a+"</svg>"

def projects(t):
    data=[
      ("GluKai","","Featured project"),
      ("RIKUY","FASTAPI · FIREBASE","Dengue detection and alerts"),
      ("HABITA AI","GEOSPATIAL · AI","Housing risk guidance for families"),
      ("INKA NIKKEI","SQLITE · TESTING","Restaurant management software"),
      ("SmartConta","FASTAPI · POSTGRESQL","Financial management dashboard"),
      ("DoppelMind","FASTAPI · NEXT.JS","Hackathon software project")
    ]
    a=opening(t,435,"Selected projects")+header(t,"$ ls ./projects","SELECTED WORK")
    for i,(name,tech,summary) in enumerate(data):
        x=27+(i%2)*455; y=64+(i//2)*115; w=443
        a+=panel(t,x,y,w,105)
        a+=f'<rect x="{x+13}" y="{y+15}" width="9" height="9" rx="2" fill="{t["colors"][i%6]}"/>'
        a+=T(x+33,y+27,name,t,20,t["ink"],"bold")
        a+=T(x+15,y+51,summary,t,16,t["muted"])
        if tech: a+=T(x+15,y+82,tech,t,13,t["colors"][i%6],"bold",True)
    a+=T(27,422,"Explore the public repositories linked below.",t,13,t["muted"],mono=True)
    return a+"</svg>"

if __name__=="__main__":
    (ROOT/"assets").mkdir(exist_ok=True)
    for theme,t in THEMES.items():
        for n,f in [("about",about),("stack",stack),("projects",projects)]:
            (ROOT/"assets"/f"{n}-{theme}.svg").write_text(f(t),encoding="utf-8")
