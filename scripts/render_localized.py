"""Render Spanish variants and first-party SVG contact/navigation buttons."""
from pathlib import Path
from html import escape
import re
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
NS="http://www.w3.org/2000/svg"
ET.register_namespace("",NS)
ET.register_namespace("xlink","http://www.w3.org/1999/xlink")
TRANSLATIONS={
 "PERU · UTEC":"PERÚ · UTEC",
 "DEV_PRI4  /  COMPUTER SCIENCE":"DEV_PRI4  /  CIENCIAS DE LA COMPUTACIÓN",
 "BUILD. LEARN. REPEAT.":"CREAR. APRENDER. REPETIR.",
 "HELLO, WORLD!":"¡HOLA, MUNDO!",
 "CS student & software developer":"Estudiante de Ciencias de la Computación",
 "Building technology for real-world problems.":"Creo tecnología para resolver problemas reales.",
 "AI / ML":"IA / ML",
 "PROFILE / ABOUT":"PERFIL / PRESENTACIÓN",
 "NAME":"NOMBRE", "EDUCATION":"EDUCACIÓN", "LOCATION":"UBICACIÓN", "FOCUS":"ENFOQUE",
 "Computer Science · UTEC":"Ciencias de la Computación · UTEC",
 "Peru":"Perú","AI · Backend · Cloud":"IA · Backend · Cloud",
 "// BUILD WITH PURPOSE":"// CREAR CON PROPÓSITO",
 "I build practical software and explore how":"Creo software práctico y exploro cómo",
 "AI and automation can solve real problems.":"la IA y la automatización resuelven retos.",
 "I enjoy hackathons, teamwork and entrepreneurship.":"Hackatones, trabajo en equipo y emprendimiento.",
 "TECHNOLOGIES / TOOLKIT":"TECNOLOGÍAS / HERRAMIENTAS",
 "PROGRAMMING":"PROGRAMACIÓN","BACKEND / DATA":"BACKEND / DATOS","DEVELOPMENT":"DESARROLLO",
 "Tools used across personal, university and hackathon projects.":"Herramientas de mis proyectos personales, universitarios y hackatones.",
 "SELECTED WORK":"PROYECTOS DESTACADOS",
 "Featured project":"Proyecto destacado",
 "Dengue detection and alerts":"Detección de dengue y alertas",
 "Housing risk guidance for families":"Orientación sobre riesgos de vivienda",
 "GEOSPATIAL · AI":"GEOESPACIAL · IA",
 "Restaurant management software":"Sistema de gestión para restaurantes",
 "SQLITE · TESTING":"SQLITE · PRUEBAS",
 "Financial management dashboard":"Panel de gestión financiera",
 "Hackathon software project":"Proyecto de hackatón",
 "Explore the public repositories linked below.":"Explora mis repositorios públicos en el botón de abajo.",
 "Code with purpose. Create with curiosity.":"Programa con propósito. Crea con curiosidad.",
 "FIRST RUN":"PRIMERA EJECUCIÓN",
 "Waiting for the first GitHub Actions run.":"Activa GitHub Actions para generar tus estadísticas.",
 "Real data appears here once the workflow completes.":"Los datos reales aparecerán aquí al terminar la ejecución.",
 "Public repositories":"Repositorios públicos","Stars received":"Estrellas recibidas","Followers":"Seguidores",
 "LANGUAGE COMPOSITION":"DISTRIBUCIÓN DE LENGUAJES",
 "1 square ≈ 1% of code bytes in qualifying public repositories.":"1 cuadro ≈ 1 % del código de repositorios públicos incluidos.",
 "No public language data available yet.":"Todavía no hay datos públicos de lenguajes.",
 "Other languages":"Otros lenguajes",
 "Public non-fork repositories · profile repo excluded · not a proficiency score":"Repositorios públicos sin forks · excluye este perfil · no mide el dominio",
 "Contribution calendar not available yet.":"El calendario de contribuciones aún no está disponible.",
 "Connect or rerun GitHub Actions to retrieve visible contribution counts.":"Activa o vuelve a ejecutar GitHub Actions para obtener tus contribuciones.",
 "VISIBLE CONTRIBUTIONS · LAST 12 MONTHS":"CONTRIBUCIONES VISIBLES · ÚLTIMOS 12 MESES",
 "Contributions":"Contribuciones","Current streak":"Racha actual","Longest streak":"Racha más larga",
 "Less":"Menos","More":"Más",
 "Streaks are calculated within the visible calendar (UTC).":"Rachas calculadas en el calendario visible (UTC).",
 "Jan":"ene","Feb":"feb","Mar":"mar","Apr":"abr","May":"may","Jun":"jun",
 "Jul":"jul","Aug":"ago","Sep":"sep","Oct":"oct","Nov":"nov","Dec":"dic",
 "About Darlene Escobar":"Sobre Darlene Escobar",
 "Engineering toolkit":"Herramientas de desarrollo",
 "Selected projects":"Proyectos destacados",
 "Public GitHub statistics and language composition":"Estadísticas públicas de GitHub y lenguajes",
 "GitHub contribution calendar":"Calendario de contribuciones de GitHub",
 "Public GitHub statistics":"Estadísticas públicas de GitHub",
 "Contribution snake":"Serpiente de contribuciones",
 "Darlene Escobar — The Pri Universe":"Darlene Escobar — The Pri Universe",
 "Computer Science student at UTEC, interested in AI, backend engineering and cloud. Burgundy interface with a hexadecimal character-art portrait.":"Estudiante de Ciencias de la Computación en UTEC, interesada en IA, backend y cloud. Retrato de personaje en una interfaz color vino.",
}

def translate(value):
    if value in TRANSLATIONS: return TRANSLATIONS[value]
    if value.startswith("UPDATED "): return value.replace("UPDATED ","ACTUALIZADO ",1)
    m=re.fullmatch(r"([\d,]+) days?",value)
    if m: return m[1]+(" día" if m[1]=="1" else " días")
    m=re.fullmatch(r"(\d{4}-\d\d-\d\d): (\d+) contributions",value)
    if m: return f"{m[1]}: {m[2]} contribuciones"
    return value

def localize_svg(svg):
    root=ET.fromstring(svg)
    for node in root.iter():
        if node.tag in (f"{{{NS}}}text",f"{{{NS}}}title",f"{{{NS}}}desc") and node.text:
            node.text=translate(node.text)
        if "aria-label" in node.attrib: node.set("aria-label",translate(node.get("aria-label")))
        # Spanish labels can be longer. Preserve the original geometry while reducing a few font sizes.
        if node.tag==f"{{{NS}}}text":
            if node.text=="Ciencias de la Computación · UTEC": node.set("font-size","16")
            if node.text=="Estudiante de Ciencias de la Computación": node.set("font-size","17")
            if node.text=="DEV_PRI4  /  CIENCIAS DE LA COMPUTACIÓN": node.set("font-size","10")
            if node.text=="Hackatones, trabajo en equipo y emprendimiento.": node.set("font-size","15")
    return ET.tostring(root,encoding="unicode")

def button(label,kind,width=146,selected=False):
    bg="#71394f" if selected else "#231a27"
    line="#e6a7c3" if selected else "#94627e"
    text="#fff2ed"
    icons={
      "mail":'<rect x="13" y="12" width="20" height="14" rx="2" fill="none" stroke="#efb6cd" stroke-width="1.5"/><path d="M14 13l9 7 9-7" fill="none" stroke="#efb6cd" stroke-width="1.5"/>',
      "linkedin":'<rect x="12" y="11" width="21" height="18" rx="3" fill="#e6a7c3"/><text x="22.5" y="24.5" fill="#281b28" text-anchor="middle" font-weight="bold" font-size="13" font-family="sans-serif">in</text>',
      "repo":'<path d="M13 13h8l3 3h9v12H13z" fill="none" stroke="#efb6cd" stroke-width="1.6" stroke-linejoin="round"/>',
      "activity":'<path d="M13 20h4l3-7 5 13 3-6h5" fill="none" stroke="#efb6cd" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
      "lang":'<circle cx="23" cy="20" r="9" stroke="#efb6cd" stroke-width="1.4" fill="none"/><ellipse cx="23" cy="20" rx="4" ry="9" stroke="#efb6cd" stroke-width="1.2" fill="none"/><path d="M14 20h18" stroke="#efb6cd" stroke-width="1.2"/>',
    }
    return f'<svg xmlns="{NS}" width="{width}" height="40" viewBox="0 0 {width} 40" role="img" aria-label="{escape(label,quote=True)}"><rect x="1" y="1" width="{width-2}" height="38" rx="8" fill="{bg}" stroke="{line}" stroke-width="1.5"/>{icons[kind]}<text x="43" y="25" font-family="sans-serif" font-size="14" font-weight="600" fill="{text}">{escape(label)}</text></svg>'

if __name__=="__main__":
    assets=ROOT/"assets"
    for theme in ("dark","light"):
        for name in ("banner","banner-ascii","about","stack","projects","footer","github-stats","github-calendar","github-snake"):
            src=assets/f"{name}-{theme}.svg"
            (assets/f"{name}-es-{theme}.svg").write_text(localize_svg(src.read_text()),encoding="utf-8")
    buttons={
      "linkedin":("LinkedIn","linkedin",120,False),"gmail":("Gmail","mail",104,False),
      "repositories":("Repositories","repo",138,False),"repositories-es":("Repositorios","repo",139,False),
      "activity":("Activity","activity",112,False),"activity-es":("Actividad","activity",113,False),
      "english":("English","lang",109,False),"spanish":("Español","lang",113,False),
      "english-selected":("English","lang",109,True),"spanish-selected":("Español","lang",113,True),
    }
    for k,args in buttons.items(): (assets/f"button-{k}.svg").write_text(button(*args),encoding="utf-8")
