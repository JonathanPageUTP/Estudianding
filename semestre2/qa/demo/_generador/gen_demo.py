# -*- coding: utf-8 -*-
"""Genera semestre2/qa/demo a partir de las plantillas de semestre2/qa/charla."""
import json, re, shutil, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from demo_data import B, P, MEZCLA, TRES, TOTAL
from demo_data2 import TEMA, CLAVES, NUMEROS, NOCONF, CARDS

QA = Path(r"C:\JPROJECTS\Estudianding\semestre2\qa")
SRC, OUT = QA / "charla", QA / "demo"
OUT.mkdir(exist_ok=True); (OUT / "audio").mkdir(exist_ok=True)
PRE_OLD, PRE = "qa_charla1_", "qa_demo_"
NAME = "Demo DefectDojo"
SUB = "caso Banco Horizonte"
ART = "Demo · DefectDojo · Banco Horizonte"
MATERIAL = "<b>seguimiento-defectdojo.md</b> (guía de la demo) y el repo <b>django-DefectDojo</b> instalado"

def rd(n): return (SRC / n).read_text(encoding="utf-8")
def wr(n, s): (OUT / n).write_text(s, encoding="utf-8", newline="\n")
def fmt(s): return f"{s // 60}:{s % 60:02d}"
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9ñ ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()
def slug(s): return norm(s).replace(" ", "-")
def strip_tags(s): return re.sub(r"<[^>]+>", "", s)

CODE_CSS = "\ncode{font-family:var(--mono);font-size:.84em;background:var(--surface-2);border:1px solid var(--line);border-radius:5px;padding:0 4px;color:var(--amber);overflow-wrap:anywhere;}\n"
def head(tpl, title, extra=""):
    h = tpl[:tpl.index("<body>")]
    h = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", h, count=1)
    i = h.index("</style>")
    return h[:i] + CODE_CSS + extra + h[i:]

def table(cap, cols, rows):
    th = "".join(f"<th>{c}</th>" for c in cols)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tblwrap"><table><caption>{cap}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
def qa(q, a): return f'<details class="qa"><summary>{q}</summary><div class="ans">{a}</div></details>'
def mnemo(m):
    if not m: return ""
    mm = f'<div class="mm">{m[3]}</div>' if m[3] else ""
    return f'<div class="mnemo"><span class="mk">{m[0]}</span><div><div class="mt">{m[1]}</div><div class="mx">{m[2]}</div>{mm}</div></div>'
def error(e): return f'<div class="error"><b>⚠️ No confundir: {e[0]}</b><br>{e[1]}</div>' if e else ""

acc = 0
for b in B:
    acc += b["sec"]; b["acc"] = acc
    b["cat"] = b["n"] + " · " + b["t"]; b["slug"] = slug(b["cat"])
PAUSE_AFTER = {"jerarquia", "centraliza", "ciclo"}
PAUSA = '<div class="pausa">🚏 Pausa segura: si llegas a tu parada, retoma aquí</div>'

# =============================================================== GUION
def guion():
    t = rd("guion.html")
    extra = ("ol.do{margin:0;padding-left:22px;font-size:.86rem;color:var(--text-dim);}ol.do li{margin:5px 0;}ol.do b{color:var(--cyan);}\n"
             "#stage .sdo{font-size:.95rem;color:#8fd3e8;margin-top:8px;max-height:22vh;overflow:auto;}#stage .sdo code{color:#f5b942;background:#111;border-color:#333;}\n")
    out = [head(t, f"Guion · {NAME}", extra), "<body>\n<div id=\"prog\"></div>\n"]
    out.append(f'''<header class="top"><div class="hd">
  <a class="back" href="index.html" aria-label="Volver al menú de la demo">←</a>
  <h1>Guion · <em>{NAME}</em></h1>
  <span class="tot">⏱ {fmt(TOTAL)}</span>
  <div class="seg" role="group" aria-label="Modo de estudio"><button type="button" data-m="office">🏢 Oficina</button><button type="button" data-m="transit">🚌 Transporte</button></div>
</div></header>
<div class="wrap">
''')
    side = "".join(f'<a href="#b-{b["id"]}" data-id="b-{b["id"]}"><b>{b["n"]}</b> {b["t"]} <i>{fmt(b["sec"])}</i></a>' for b in B)
    out.append(f'<aside class="side" aria-label="Bloques de la demo"><div class="lbl" style="margin:0 0 6px 10px">BLOQUES · {fmt(TOTAL)}</div>{side}</aside>\n<main>\n')
    out.append(f'<p class="hint">Guion de la <b>demo en vivo</b> de DefectDojo con el caso <b>Banco Horizonte</b>, sacado de {MATERIAL}. Cada bloque trae <b>qué hacer en pantalla</b> (los clics, con los nombres tal cual aparecen: varios botones salen en inglés) y <b>qué decir</b> mientras lo haces.</p>\n'
               '<div class="notice" id="notice"></div>\n<div class="actions" id="actions">\n  <button class="btn pri" type="button" id="goStage">🎤 Modo escenario</button>\n'
               '  <button class="btn transit-only" type="button" id="btnCont">▶ Continuar donde quedé</button>\n  <button class="btn office-only" type="button" id="btnPomo">⏱ Pausa en 25 min</button>\n</div>\n')
    for i, b in enumerate(B):
        if b["id"] == "intro": out.append('<div class="unit">APERTURA</div>\n')
        if b["id"] == "jerarquia": out.append('<div class="unit">LA DEMO · PASOS 1 A 10 DE LA GUÍA</div>\n')
        if b["id"] == "cierre": out.append('<div class="unit">CIERRE</div>\n')
        pre = "".join(qa(q, a) for q, a in b["pre"])
        do = "".join(f"<li>{x}</li>" for x in b["do"])
        say = "".join(f"<li>{x}</li>" for x in b["say"])
        keys = "".join(f"<span>{k}</span>" for k in b["keys"])
        trans = f'<div class="lbl">TRANSICIÓN</div><div class="trans">{b["trans"]}</div>\n' if b["trans"] else ""
        more = f'<details class="more"><summary>📋 Ver el detalle (por si preguntan)</summary>{table(*b["more"])}</details>\n' if b["more"] else ""
        mem = "".join(qa(q, a) for q, a in b["mem"])
        out.append(f'''<section class="blk mine" id="b-{b["id"]}" data-i="{i}">
<div class="bh" role="button" tabindex="0" aria-expanded="true"><span class="num">{b["n"]}</span><h2>{b["t"]}</h2><span class="time">⏱ {fmt(b["sec"])} <i>→ {fmt(b["acc"])}</i></span><span class="car" aria-hidden="true">▾</span></div>
<div class="body">
<div class="pre"><div class="lbl">🎯 ANTES DE LEER · intenta responder aunque no sepas</div>{pre}</div>
<div class="slide">{b["paso"]}</div>
<div class="obj">{b["obj"]}</div>
<div class="lbl">🖱️ QUÉ HACER EN PANTALLA</div><ol class="do">{do}</ol>
<div class="lbl">QUÉ DECIR</div><ul class="say">{say}</ul>
<div class="lbl">PALABRAS CLAVE</div><div class="chips">{keys}</div>
<div class="lbl">DATO QUE LO RESPALDA</div><div class="dato">{b["dato"]}<br><small>{b["fuente"]}</small></div>
{trans}{more}<div class="mem"><div class="lbl">🧠 RECUERDA SIN MIRAR</div>{mem}</div>
</div></section>
''')
        if b["id"] in PAUSE_AFTER: out.append(PAUSA + "\n")
    out.append('<div class="unit">CIERRE ACTIVO</div>\n')
    out.append('<div class="cierre" id="c-mezcla"><h2>🔀 Repaso mezclado</h2><p>Preguntas que cruzan puntos distintos. Respóndelas antes de abrirlas.</p>' + "".join(qa(q, a) for q, a in MEZCLA) + '</div>\n')
    out.append(f'<div class="cierre" id="c-3f"><h2>✍️ Dila en 3 frases</h2><p>Di o escribe la demo completa en tres frases. Luego compara.</p>\n  <textarea class="office-only" id="tres" placeholder="Mis 3 frases…" aria-label="Mis tres frases"></textarea>\n  {qa("Ver una versión modelo", TRES)}</div>\n')
    out.append('<div class="cierre" id="c-arr"><h2>🚀 Frase de arranque</h2><p>Edítala a tu gusto; se guarda en este dispositivo.</p>\n  <input class="arr" id="arr" type="text" aria-label="Frase de arranque"></div>\n')
    out.append('<footer>Demo basada en seguimiento-defectdojo.md y en la instalación local del repo django-DefectDojo · UTP · Calidad de Software · 1LS241 · uso académico.</footer>\n</main>\n</div>\n')
    out.append('''<div id="toast" role="status"></div>
<div id="stage" aria-modal="true" role="dialog" aria-label="Modo escenario">
  <div class="sh"><span id="sPos"></span><button type="button" id="sClose">✕ Salir</button></div>
  <div class="st" id="sT"></div><div class="stime" id="sTime"></div>
  <ul id="sSay"></ul><div class="sk" id="sKeys"></div><div class="sdo" id="sDo"></div><div class="stran" id="sTran"></div>
  <div class="sfoot">Toca la derecha → siguiente · izquierda → anterior</div>
  <div class="tap l" id="tapL"></div><div class="tap r" id="tapR"></div>
</div>
''')
    sc = t[t.index('<script src="audio/guion.js">'):]
    stage = [dict(n=b["n"], t=b["t"], sec=b["sec"], say=b["say"], keys=b["keys"], tran=b["trans"], d=b["paso"].split(" · ")[0].replace("🖱️ ", "").replace("🖥️ ", ""), do=[strip_tags(x) for x in b["do"]]) for b in B]
    sc = re.sub(r"var STAGE = \[.*?\];\n", lambda m: "var STAGE = " + json.dumps(stage, ensure_ascii=False) + ";\n", sc, count=1, flags=re.S)
    sc = sc.replace('$("sTran").textContent = b.tran ? "➜ " + b.tran : "";',
                    '$("sTran").textContent = b.tran ? "➜ " + b.tran : "";\n  $("sDo").textContent = b.do && b.do.length ? "🖱️ " + b.do.join("  ·  ") : "";')
    sc = sc.replace('(b.d ? " · 🖥️ " + b.d : "")', '(b.d ? " · " + b.d : "")')
    sc = sc.replace("Cuando me siente en el bus / llegue a la oficina, abro ▶ Continuar y digo la transición del último punto.",
                    "Cuando me siente en el bus / llegue a la oficina, abro ▶ Continuar y digo la transición del último punto.")
    sc = sc.replace("Charla · DefectDojo · Funcionamiento general", ART).replace("🎧 Escuchar toda la charla", "🎧 Escuchar toda la demo")
    sc = sc.replace(PRE_OLD, PRE)
    assert '"do"' in sc and "sDo" in sc
    out.append(sc)
    wr("guion.html", "".join(out))

# =============================================================== PUNTOS
def puntos():
    t = rd("puntos.html")
    out = [head(t, f"Resumen por punto · {NAME}"), "<body>\n"]
    chips = "".join(f'<a href="#p-{b["id"]}">{b["n"]} {b["t"]}</a>' for b in B)
    side = "".join(f'<a href="#p-{b["id"]}" data-id="p-{b["id"]}"><b>{b["n"]}</b> {b["t"]}</a>' for b in B)
    out.append(f'''<header class="top"><div class="hd">
  <a class="back" href="index.html" aria-label="Volver al menú de la demo">←</a>
  <h1>Resumen por punto · <em>{NAME}</em></h1>
  <div class="seg" role="group" aria-label="Modo de estudio"><button type="button" data-m="office">🏢 Oficina</button><button type="button" data-m="transit">🚌 Transporte</button></div>
</div>
<div class="tools"><input type="search" id="q" placeholder="Buscar: CWE, SLA, reimportar, Gitleaks…" aria-label="Buscar en los puntos"><button class="btn" type="button" id="fold">Plegar todo</button></div>
<nav class="chips" aria-label="Puntos">{chips}</nav>
</header>
<div class="wrap">
<aside class="side" aria-label="Puntos">{side}</aside>
<main>
<p class="hint">Basado en {MATERIAL}. Todo lo que dice el material de cada punto de la demo, con las preguntas que puede hacer el profesor repartidas por tema.</p>
<div class="notice" id="notice"></div>
<div class="actions" id="actions"><button class="btn" type="button" id="btnCont">▶ Continuar donde quedé</button></div>
''')
    for b in B:
        p = P[b["id"]]
        det = "".join(f"<li>{x}</li>" for x in p["det"])
        tbls = "".join(table(*x) for x in p["tables"])
        qs = "".join(qa(q, a) for q, a in p["qs"])
        qs = f'<div class="qs"><div class="lbl">🙋 POSIBLES PREGUNTAS DEL PÚBLICO</div>{qs}</div>' if qs else ""
        out.append(f'<section class="pt" id="p-{b["id"]}"><div class="ph" role="button" tabindex="0" aria-expanded="true"><span class="num">{b["n"]}</span><h2>{b["t"]}</h2><span class="car" aria-hidden="true">▾</span></div><div class="body"><div class="src">{p["src"]}</div><ul class="det">{det}</ul>{tbls}{mnemo(p["mnemo"])}{error(p["error"])}{qs}</div></section>\n')
        if b["id"] in PAUSE_AFTER: out.append(PAUSA + "\n")
    out.append('<p class="nores" id="nores">😶 Sin resultados. Prueba con otra sigla o palabra.</p>\n<footer>Resumen por punto generado solo a partir de seguimiento-defectdojo.md y del repo django-DefectDojo · UTP · uso académico.</footer>\n</main></div>\n')
    sc = t[t.index('<script src="audio/puntos.js">'):]
    sc = sc.replace("Resumen por punto · Funcionamiento de DefectDojo", "Resumen por punto · " + ART).replace(PRE_OLD, PRE)
    out.append(sc)
    wr("puntos.html", "".join(out))

# =============================================================== TEMA
def tema():
    t = rd("tema.html")
    out = [head(t, f"Resumen completo · {NAME}"), "<body>\n"]
    def lab(s): return s["t"]
    chips = "".join(f'<a href="#{s["id"]}"{" class=\"mine\"" if s.get("mine") else ""}>{s["num"]} {lab(s)}</a>' for s in TEMA)
    side = "".join(f'<a href="#{s["id"]}" data-id="{s["id"]}"{" class=\"mine\"" if s.get("mine") else ""}><b>{s["num"]}</b> {lab(s)}</a>' for s in TEMA)
    out.append(f'''<header class="top"><div class="hd">
  <a class="back" href="index.html" aria-label="Volver al menú de la demo">←</a>
  <h1>Resumen completo · <em>todo DefectDojo</em></h1>
  <div class="seg" role="group" aria-label="Modo de estudio"><button type="button" data-m="office">🏢 Oficina</button><button type="button" data-m="transit">🚌 Transporte</button></div>
</div>
<div class="tools"><input type="search" id="q" placeholder="Buscar: Celery, EPSS, Benchmarks, roles…" aria-label="Buscar en el tema"><button class="btn" type="button" id="fold">Plegar todo</button></div>
<nav class="chips" aria-label="Partes">{chips}</nav>
</header>
<div class="wrap">
<aside class="side" aria-label="Partes">{side}</aside>
<main>
<p class="hint">Todo el contenido de <b>seguimiento-defectdojo.md</b>, en su orden: el entorno, lo que hizo el grupo en el trabajo escrito, la demo paso a paso (borde verde, versión corta: el detalle está en <a href="puntos.html">Resumen por Punto</a>), las otras herramientas, <b>cada menú del sistema</b> y las 16 preguntas del profesor. Los nombres de botones van tal cual salen en pantalla.</p>
<div class="notice" id="notice"></div>
<div class="actions" id="actions"><button class="btn" type="button" id="btnCont">▶ Continuar donde quedé</button></div>
''')
    for s in TEMA:
        det = "".join(f"<li>{x}</li>" for x in s["det"])
        det = f'<ul class="det">{det}</ul>' if det else ""
        tbls = "".join(table(*x) for x in s["tables"])
        qs = ""
        if s["qs"]:
            lbl = "🙋 RESPONDE ANTES DE ABRIR" if s["id"] == "t-preguntas" else "🙋 POSIBLE PREGUNTA"
            qs = f'<div class="qs"><div class="lbl">{lbl}</div>' + "".join(qa(q, a) for q, a in s["qs"]) + "</div>"
        mine = s.get("mine")
        link = f'<p class="src"><a href="puntos.html#p-{s["link"]}">📋 Detalle completo en Resumen por Punto</a> · <a href="guion.html#b-{s["link"]}">📜 Guion</a></p>' if mine else ""
        you = '<span class="you">TU PARTE</span>' if mine else ""
        src = s["src"] if not mine else "🎤 Tu demo · " + s["src"]
        out.append(f'<section class="pt{" mine" if mine else ""}" id="{s["id"]}"><div class="ph" role="button" tabindex="0" aria-expanded="true"><span class="num">{s["num"]}</span><h2>{s["t"]}</h2>{you}<span class="car" aria-hidden="true">▾</span></div><div class="body"><div class="src">{src}</div>{det}{tbls}{mnemo(s["mnemo"])}{error(s["error"])}{qs}{link}</div></section>\n')
        if s["id"] in ("t-pdf", "t-ciclo", "t-herr", "t-config", "t-hallazgo"): out.append(PAUSA + "\n")
    out.append('<p class="nores" id="nores">😶 Sin resultados. Prueba con otra sigla o palabra.</p>\n<footer>Resumen completo generado solo a partir de seguimiento-defectdojo.md y del repo django-DefectDojo · UTP · uso académico.</footer>\n</main></div>\n')
    sc = t[t.index('<script src="audio/tema.js">'):]
    sc = sc.replace("Resumen completo · DefectDojo · Funcionamiento general", "Resumen completo · " + ART).replace(PRE_OLD, PRE)
    out.append(sc)
    wr("tema.html", "".join(out))

# =============================================================== RESUMEN
def resumen():
    t = rd("resumen.html")
    out = [head(t, f"Resumen general · {NAME}"), "<body>\n"]
    steps = "".join(f'<div class="step"><span class="num">{b["n"]}</span><div><b>{b["t"]}</b> <span class="tm">{fmt(b["sec"])}</span><div class="one">{b["obj"]}</div></div></div>' for b in B)
    pasos = [
        ("Entrar", "Paso 1", ["http://localhost:6767 · usuario admin → se abre el Panel (inicio, no es nivel)."]),
        ("Organización", "Paso 2", ["Activos → Añadir organización: Banco Horizonte → Enviar.", "Nivel 1: la dueña de las aplicaciones (antes Product Type)."]),
        ("Activo", "Paso 3", ["Activos → Añadir activo: Banca en Línea Horizonte, SLA Default, High · Web · Production → Submit.", "Nivel 2: algo de valor que proteger (antes Product)."]),
        ("Compromiso", "Paso 4", ["Compromisos → Añadir nuevo compromiso interactivo: Auditoría de seguridad - Diciembre 2026, 10 al 17/12 → Done.", "Nivel 3: jornada de pruebas; interactivo = persona, CI/CD = pipeline."]),
        ("Importar ZAP", "Paso 5", ["Import Scan Results · ZAP Scan · Info · Development · 0_zap_sample.xml → Import.", "4 hallazgos: 1 media, 3 bajas. Cada archivo = un test (nivel 4)."]),
        ("Otras herramientas", "Paso 6", ["Bandit Scan, Trivy Scan y Gitleaks Scan con sus archivos de unittests\\scans.", "4 tests de 4 herramientas en un compromiso: centralización."]),
        ("Ver hallazgos", "Paso 7", ["Contadores del activo · Ver hallazgos activos · Zap1: Low, CWE-614, mitigación, endpoint mainsite.com.", "Nivel 5: hallazgo, aún por confirmar. Métricas → Panel de métricas."]),
        ("Ciclo de vida", "Paso 8", ["Zap1 Verify · Zap5 False Positive · Zap2 Add Risk Acceptance · Zap3 Close Finding · Add Note."]),
        ("Reimportar", "Paso 9", ["first-scan con Import → Volver a cargar escaneo con second-scan → Importar historial.", "Lo que ya no aparece se cierra solo: así se verifica la corrección."]),
        ("Informe", "Paso 10", ["Informe del activo · Report → Generate Report · Constructor de informes."]),
    ]
    parts = "".join(f'<div class="part mine"><div class="pt-h"><b>{a}</b><span>{p}</span><em class="me">🖱️ en pantalla</em></div><ul>' + "".join(f"<li>{x}</li>" for x in l) + "</ul></div>" for a, p, l in pasos)
    out.append(f'''<header class="top"><div class="hd">
  <a class="back" href="index.html" aria-label="Volver al menú de la demo">←</a>
  <h1>Resumen general · <em>{NAME}</em></h1><span class="tot">⏱ {fmt(TOTAL)}</span>
</div></header>
<main>
<p class="hint">Basado en {MATERIAL}. La demo completa en una o dos pantallas.</p>
<div class="actions" id="actions"></div>
<section class="r" id="r-idea"><div class="rh"><h2>💡 IDEA CENTRAL</h2></div>
  <p class="idea">DefectDojo <b>no escanea</b>: recibe los reportes de <b>ZAP, Bandit, Trivy y Gitleaks</b>, los <b>centraliza</b> en una jerarquía de <b>5 niveles</b>, los <b>deduplica</b> y les da <b>seguimiento</b> hasta verificar que se corrigieron.</p></section>
<div class="grid2">
<section class="r" id="r-mapa"><div class="rh"><h2>🗺️ MAPA DE LA DEMO · {fmt(TOTAL)}</h2></div><div class="flow">{steps}</div></section>
<div>
<section class="r" id="r-contenido"><div class="rh"><h2>📌 LA DEMO EN 7 VIÑETAS</h2></div><ul class="c"><li><b>Jerarquía</b>: Organización Banco Horizonte → Activo Banca en Línea Horizonte → Compromiso Auditoría de seguridad - Diciembre 2026 → Tests → Hallazgos.</li><li><b>ZAP</b>: Import Scan Results con 0_zap_sample.xml da 4 hallazgos, 1 media y 3 bajas.</li><li><b>Centralización</b>: Bandit (SAST), Trivy (contenedor y dependencias) y Gitleaks (secretos) en el mismo compromiso.</li><li><b>Leer</b>: Cookie Without Secure Flag, Low, CWE-614, con mitigación y endpoint.</li><li><b>Gestionar</b>: Verify, False Positive, Risk Acceptance, Close y una nota para la trazabilidad.</li><li><b>Reimportar</b>: el mismo test crea lo nuevo, cierra lo que ya no aparece y reactiva lo que vuelve.</li><li><b>Informe</b>: del activo, del compromiso o con el Constructor de informes.</li></ul></section>
<section class="r" id="r-cierre"><div class="rh"><h2>🎯 MENSAJE DE CIERRE</h2></div>
  <p class="cta">«DefectDojo no escanea: centraliza, deduplica y da seguimiento.»</p>
  <ul class="c"><li>Gratis, de código abierto y automatizable con su API en CI/CD.</li><li>Cierras con: «Quedamos atentos a sus preguntas».</li></ul></section>
<section class="r plan" id="r-plan"><div class="rh"><h2>📅 PLAN DE REPASO</h2></div>
  <label>Fecha de la demo: <input type="date" id="fecha" aria-label="Fecha de la demo"></label>
  <ol id="planList"></ol></section>
</div></div>
<section class="r" id="r-partes"><div class="rh"><h2>📚 LA DEMO, PASO A PASO</h2></div>
  <p style="font-size:.8rem;color:var(--text-faint)">Los 10 pasos de la guía, en su orden, con lo que haces en pantalla. Para todos los menús del sistema y las preguntas: <a href="tema.html">📖 Resumen completo del tema</a>.</p>{parts}</section>
<footer>Resumen basado en seguimiento-defectdojo.md y el repo django-DefectDojo · UTP · uso académico.</footer>
</main>
''')
    sc = t[t.index('<script src="audio/resumen.js">'):]
    sc = sc.replace('DEF = "2026-11-26"', 'DEF = ""').replace("Pon la fecha de la charla para ver el plan.", "Pon la fecha de la demo para ver el plan.")
    sc = sc.replace("Resumen general · Funcionamiento de DefectDojo", "Resumen general · " + ART).replace(PRE_OLD, PRE)
    sc = sc.replace("Día de la charla", "Día de la demo").replace("La charla ya pasó", "La demo ya pasó").replace("Escuchar 🎧 la charla", "Escuchar 🎧 la demo")
    out.append(sc)
    wr("resumen.html", "".join(out))

# =============================================================== CLAVES
def claves():
    t = rd("claves.html")
    def item(k, c, tt, x, m):
        mm = f'<div class="m">{m}</div>' if m else ""
        ttt = f'<div class="tt">{tt}</div>' if tt else ""
        return f'<div class="s"><span class="k{(" " + c) if c else ""}">{k}</span><div class="b">{ttt}<div class="x">{x}</div>{mm}</div></div>'
    chips = "".join(f'<a href="#k-{b["id"]}">{b["n"]} {b["t"]}</a>' for b in B) + '<a href="#k-secuencia">🧭 Secuencia</a><a href="#k-numeros">🔢 Números</a><a href="#k-noconf">⚠️ No confundir</a>'
    out = [head(t, f"Palabras clave · {NAME}"), "<body>\n"]
    out.append(f'''<header class="top"><div class="hd">
  <a class="back" href="index.html" aria-label="Volver al menú de la demo">←</a>
  <h1>Palabras clave · <em>{NAME}</em></h1>
  <button class="btn" type="button" id="prac" aria-pressed="false">🙈 Modo práctica</button>
</div><nav class="chips" aria-label="Puntos">{chips}</nav></header>
<main>
<p class="hint">Lo que no puede faltar en cada punto de la demo. Con <b>🙈 Modo práctica</b> se ocultan las definiciones: intenta decirlas y toca para revelar.</p>
''')
    for b in B:
        kws = "".join(f"<span>{k}</span>" for k in b["keys"])
        items = "".join(item(*x) for x in CLAVES[b["id"]])
        out.append(f'<section id="k-{b["id"]}"><h2><span class="num">{b["n"]}</span> {b["t"]}</h2><div class="kws">{kws}</div><div class="grid">{items}</div></section>\n')
    seq = [("AIJ-LDR-I", "v", "Los 7 verbos, uno por punto", "<b>A</b>rmo (1) · <b>I</b>mporto (2) · <b>J</b>unto (3) · <b>L</b>eo (4) · <b>D</b>ecido (5) · <b>R</b>eimporto (6) · <b>I</b>nformo (7)", "Entre Intro y Cierre"),
           ("1–4 · 5 · 6 · 7 · 8 · 9 · 10", "v", "Pasos de la guía por punto", "Jerarquía = pasos 1–4 · ZAP 5 · Centralizar 6 · Hallazgos 7 · Ciclo 8 · Reimportar 9 · Informe 10", ""),
           ("OACTH", "v", "Orden de arriba hacia abajo", "Organización → Activo → Compromiso → Test → Hallazgo", "«Oye Ana, Cada Test Halla»")]
    out.append('<section id="k-secuencia"><h2>🧭 SECUENCIA DE LA DEMO</h2><div class="grid">' + "".join(item(*x) for x in seq) + "</div></section>\n")
    out.append('<section id="k-numeros"><h2>🔢 NÚMEROS Y DATOS CLAVE</h2><div class="grid">' + "".join(item(k, "a", "", x, "") for k, x in NUMEROS) + "</div></section>\n")
    out.append('<section id="k-noconf"><h2>⚠️ NO CONFUNDIR</h2><div class="grid">' + "".join(item("≠" if "≠" in a else "=", "c", a, x, "") for a, x in NOCONF) + "</div></section>\n")
    out.append('<footer>Palabras clave generadas solo a partir de seguimiento-defectdojo.md y del repo django-DefectDojo · UTP · uso académico.</footer>\n</main>\n')
    out.append(t[t.index("<script>", t.index("</main>")):])
    wr("claves.html", "".join(out))

# =============================================================== ENSAYO
def ensayo():
    t = rd("ensayo.html")
    body = t[t.index("<body>"):t.index("<script>", t.index("<body>"))]
    body = body.replace("<h1>Ensayo · <em>3:00</em></h1>", f"<h1>Ensayo · <em>{fmt(TOTAL)}</em></h1>")
    body = body.replace("Volver al menú de la charla", "Volver al menú de la demo").replace("<h2>Ensaya tu parte</h2>", "<h2>Ensaya la demo</h2>")
    body = body.replace("Los 5 bloques con cronómetro · 3:00", f"Los {len(B)} bloques con cronómetro · {fmt(TOTAL)}")
    body = re.sub(r"<footer>.*?</footer>", "<footer>Basado en seguimiento-defectdojo.md (guía de la demo) y el repo django-DefectDojo.</footer>", body, flags=re.S)
    assert f"Los {len(B)} bloques" in body and fmt(TOTAL) in body
    sc = t[t.index("<script>", t.index("<body>")):]
    blocks = [dict(id="b-" + b["id"], n=b["n"], t=b["t"], sec=b["sec"], say=b["say"], keys=b["keys"], slug=b["slug"]) for b in B]
    sc = re.sub(r"var BLOCKS = \[.*?\];\n", lambda m: "var BLOCKS = " + json.dumps(blocks, ensure_ascii=False) + ";\n", sc, count=1, flags=re.S)
    sc = sc.replace(PRE_OLD, PRE)
    wr("ensayo.html", head(t, f"Ensayo · {NAME}") + body + sc)

# =============================================================== FLASH
def flash():
    t = rd("flash.html")
    h = head(t, f"FlashCards · {NAME}")
    rest = t[t.index("<body>"):]
    rest = rest.replace('Repaso <em>DefectDojo</em>', 'Repaso <em>Demo</em>').replace("Charla · Proyecto Final", "Demo · DefectDojo")
    rest = rest.replace('<p class="subtitle">DefectDojo · lámina 02 · Funcionamiento general</p>', '<p class="subtitle">DefectDojo · demo en vivo · caso Banco Horizonte</p>')
    rest = rest.replace("Volver al menú de la charla", "Volver al menú de la demo").replace("Fecha de la charla", "Fecha de la demo").replace("📅 Charla<", "📅 Demo<")
    rest = rest.replace("fecha de la charla y exportar", "fecha de la demo y exportar")
    cards = "  var CARDS = [\n" + ",\n".join("    " + json.dumps({"cat": c, "q": q, "a": a}, ensure_ascii=False) for c, q, a in CARDS) + "\n  ];\n"
    rest, n = re.subn(r"  var CARDS = \[\n.*?\n  \];\n", lambda m: cards, rest, count=1, flags=re.S)
    assert n == 1
    rest = rest.replace("Fuente: tu lámina 02 + Proyecto Final DefectDojo", "Fuente: seguimiento-defectdojo.md + repo django-DefectDojo")
    rest = rest.replace('  if(load(EXAM_KEY) === null) save(EXAM_KEY, "2026-11-26");\n', "")
    rest = re.sub(r'<div class="counter" id="counter"><b>1</b> de \d+</div>', f'<div class="counter" id="counter"><b>1</b> de {len(CARDS)}</div>', rest)
    rest = rest.replace("charla_defectdojo_funcionamiento.tsv", "demo_defectdojo.tsv")
    rest = rest.replace(PRE_OLD, PRE)
    wr("flash.html", h + rest)

# =============================================================== CÓMO ESTUDIAR
def como():
    t = rd("como-estudiar.html")
    body = t[t.index("<body>"):t.index("<script>", t.index("<body>"))]
    sc = t[t.index("<script>", t.index("<body>")):]
    def sec(id_):  # reemplaza el contenido de una <section id=...>
        return re.compile(r'(<section id="' + id_ + r'">).*?(</section>)', re.S)
    body = body.replace("Volver al menú de la charla", "Volver al menú de la demo").replace("Cómo <em>preparar</em> la charla", "Cómo <em>preparar</em> la demo")
    body = re.sub(r'<div class="hero">.*?</div>', f'''<div class="hero">
    <h2>Reglas y rutinas para dominar tus {fmt(TOTAL)} de demo en vivo: DefectDojo con el caso Banco Horizonte</h2>
    <p>En una demo no basta con saber qué decir: tienes que <b>hacer los clics</b> mientras hablas. Necesitas el <b>orden</b> de los 10 pasos, los <b>nombres exactos de los botones</b> (varios en inglés), las <b>palabras clave</b> y las <b>transiciones</b>, y haberlo <b>ensayado con DefectDojo abierto</b>. Elige abajo dónde estás y cuánto tiempo tienes.</p>
  </div>''', body, count=1, flags=re.S)
    reglas = [
        ("Primero el orden, después los detalles", "Si sabes qué paso sigue, nunca te quedas en blanco frente a la pantalla.", "los 7 verbos: <b>armo, importo, junto, leo, decido, reimporto, informo</b>."),
        ("Dilo antes de leerlo", "Antes de abrir un bloque del guion, responde la 🎯. Equivocarte antes de leer hace que se te quede.", "antes de abrir «5 · Gestionar el ciclo de vida»: ¿qué le haces a Zap1, Zap5, Zap2 y Zap3? → VeFaRiCi."),
        ("Ensaya con DefectDojo abierto", "La demo se aprende con las manos: haz los clics reales mientras hablas, no solo el texto.", "<code>docker compose up -d</code> y sigue el guion en la otra pantalla, paso por paso, en <b>http://localhost:6767</b>."),
        ("Palabras clave, no párrafos", "Memoriza las palabras clave de cada punto y arma la frase en el momento: suena natural y no te pierdes si un clic tarda.", "en Reimportar te basta «Crea, Cierra, Revive»."),
        ("Aprende las transiciones de memoria", "Son las que llenan el silencio mientras cambias de pantalla. Una sola frase: apréndela literal.", "de ZAP a Centralizar: «ZAP es solo una herramienta; veamos qué pasa cuando juntamos varias»."),
        ("Nombres de botones tal cual", "La interfaz mezcla idiomas: di el botón como aparece, así el público lo encuentra.", "<b>Import Scan Results</b>, <b>Volver a cargar escaneo</b>, <b>Add Risk Acceptance...</b>, <b>Enviar / Submit / Done</b>."),
        ("Cronométrate", f"Son {fmt(TOTAL)}. El <a href=\"ensayo.html\">Ensayo</a> te dice qué bloque se pasa de tiempo.", "la jerarquía tiene 2:00 porque son 3 formularios; si te pasas, llena solo los campos obligatorios."),
        ("Repasa espaciado", "Varios ensayos cortos separados rinden más que uno largo. La pestaña <b>📅 Hoy</b> de las flashcards programa los repasos.", ""),
        ("Ten un plan B", "Si algo falla en vivo, sigue hablando: explica qué debería salir con el dato del guion.", "si la importación tarda, di «el resultado esperado son 4 hallazgos, 1 media y 3 bajas»."),
        ("Prepárate para las preguntas", "Las 16 preguntas del profesor están en el Resumen Completo; responde cada una en una sola frase.", "«¿DefectDojo escanea?» → No: gestiona los reportes de otras herramientas."),
    ]
    cards = "".join(f'<div class="card"><h3><span class="n">{i}</span>{a}</h3><p>{p}</p>' + (f'<div class="ej"><b>Ejemplo:</b> {e}</div>' if e else "") + "</div>" for i, (a, p, e) in enumerate(reglas, 1))
    body = sec("reglas").sub(lambda m: m.group(1) + f'\n    <h2>📜 LAS 10 REGLAS QUE DEBES CUMPLIR</h2>\n    <div class="grid">{cards}</div>\n  ' + m.group(2), body)
    body = sec("lugar").sub(lambda m: m.group(1) + '''
    <h2>🏢 OFICINA VS. 🚌 TRANSPORTE</h2>
    <div class="grid">
      <div class="card"><h3>🚌 En el transporte</h3><ul>
        <li>Guion en modo <b>🚌 Transporte</b>: bloques plegados y «🚏 Pausa segura» entre grupos de pasos.</li>
        <li>Al subir, <b>▶ Continuar donde quedé</b>.</li>
        <li>Con audífonos, <b>🎧 Escuchar toda la demo</b> en el guion: sigue sonando con la pantalla apagada.</li>
        <li>Imagina la pantalla: di en tu mente el <b>botón</b> que tocarías en cada paso.</li>
        <li><b>🚌 Ensayo mental</b>, <b>FlashCards</b> de 📅 Hoy y <b>Palabras Clave</b> con 🙈.</li></ul>
        <div class="ej"><b>Ejemplo:</b> una parada = 🎧 el bloque «6 · Reimportar» + decir «Crea, Cierra, Revive».</div></div>
      <div class="card"><h3>🏢 En la oficina o en casa</h3><ul>
        <li>Levanta DefectDojo (<code>docker compose up -d</code>) y ensaya <b>con los clics reales</b>.</li>
        <li>Guion en modo <b>🏢 Oficina</b> en otra pantalla o impreso; o el <b>🎤 Modo escenario</b>, que muestra también los clics.</li>
        <li><b>🎤 Ensayo completo en voz alta</b>, con cronómetro.</li>
        <li>Grábate la pantalla y la voz: ¿hay silencios largos mientras carga algo?</li>
        <li>Al terminar, apaga con <code>docker compose stop</code>.</li></ul>
        <div class="ej"><b>Ejemplo:</b> ensayo completo → bloques en rojo → ⚡ Ensayo rápido solo de esos.</div></div>
    </div>
  ''' + m.group(2), body)
    body = body.replace("Aprender qué decir en cada bloque, con 🎯, 🧠, transiciones y 🎤 Modo escenario", "Aprender qué hacer en pantalla y qué decir en cada bloque, con 🎯, 🧠, transiciones y 🎤 Modo escenario")
    body = body.replace("Memorizar siglas (SAST, DAST, SCA), mnemotecnias y «No confundir» con 🙈 Modo práctica", "Memorizar niveles, botones, estados y «No confundir» con 🙈 Modo práctica")
    body = body.replace("Entender toda la sustentación (las 5 láminas) y lo que solo está en el trabajo escrito: historia, demostración, comparación", "Entender todo DefectDojo: entorno, cada menú del sistema y las 16 preguntas del profesor")
    body = body.replace("Ver tu parte entera, qué dicen las otras láminas y tu plan de repaso", "Ver la demo entera, los 10 pasos y tu plan de repaso")
    body = body.replace("<td>3–5 min</td>", f"<td>{fmt(TOTAL)}</td>")
    body = sec("tecnicas").sub(lambda m: m.group(1) + '''
    <h2>🧠 TÉCNICAS CON EJEMPLOS DE TU DEMO</h2>
    <div class="grid g3">
      <div class="card"><h3>🏛️ Palacio de la memoria</h3><p>Asocia cada nivel a un lugar de un edificio que conoces.</p><div class="ej"><b>Ejemplo:</b> el edificio del Banco Horizonte (organización) → la oficina de la banca en línea (activo) → la sala reservada del 10 al 17 (compromiso) → cada auditor con su herramienta (tests) → las notas que dejan sobre la mesa (hallazgos).</div></div>
      <div class="card"><h3>🧒 Explícalo a alguien</h3><p>Cuéntale la demo a alguien que no sabe de seguridad en 1 minuto.</p><div class="ej"><b>Ejemplo:</b> «Varias herramientas revisan la app del banco; DefectDojo junta sus reportes, quita repetidos, deja decidir qué es real y comprueba al volver a escanear si se corrigió».</div></div>
      <div class="card"><h3>🔗 Analogía propia</h3><p>Si la inventas tú, se te olvida menos.</p><div class="ej"><b>Reimportar:</b> como volver al médico con análisis nuevos: lo que ya salió bien se da de alta, lo nuevo se anota y lo que reapareció se vuelve a tratar.</div></div>
      <div class="card"><h3>✍️ Hoja en blanco</h3><p>En 2 minutos escribe los 10 pasos con su botón principal. Luego compara con el Resumen General.</p></div>
      <div class="card"><h3>🎙️ Grábate la pantalla</h3><p>Graba la demo completa y mírala: detectas silencios, clics perdidos y partes donde corres.</p></div>
      <div class="card"><h3>❓ Anticipa preguntas</h3><p>¿Qué preguntaría el profesor en cada paso? Responde en una frase.</p><div class="ej"><b>Ejemplo:</b> «¿Y si el Scan type no coincide?» → la importación falla o sale vacía.</div></div>
    </div>
  ''' + m.group(2), body)
    body = sec("semana").sub(lambda m: m.group(1) + f'''
    <h2>📅 PLAN HASTA LA DEMO</h2>
    <p class="lead">Pon la fecha en el <a href="resumen.html#r-plan">📅 Plan de repaso</a> del Resumen General y lo arma con fechas reales. Si la demo es hoy, sigue el plan exprés:</p>
    <div class="tblwrap"><table>
      <thead><tr><th>Cuándo</th><th>Qué hacer</th><th>Ejemplo</th></tr></thead>
      <tbody>
        <tr><td><b>Primero (15 min)</b></td><td>Leer el guion completo con 🎯 y 🧠; aprender los 7 verbos</td><td>«OACTH» y «VeFaRiCi»</td></tr>
        <tr><td><b>Luego (20 min)</b></td><td>Una pasada real en DefectDojo siguiendo el guion, sin cronómetro</td><td>Crear Banco Horizonte e importar los 4 reportes</td></tr>
        <tr><td><b>Luego (25 min)</b></td><td>Dos 🎤 ensayos cronometrados ({fmt(TOTAL)}) + ⚡ rápido de los débiles</td><td>Si la jerarquía pasa de 2:00, llena solo lo obligatorio</td></tr>
        <tr><td><b>Antes de entrar</b></td><td>Docker Desktop abierto, <code>docker compose up -d</code>, login probado y las 16 preguntas del Resumen Completo</td><td>Ten a mano la ruta unittests\\scans</td></tr>
      </tbody>
    </table></div>
  ''' + m.group(2), body)
    body = sec("evita").sub(lambda m: m.group(1) + '''
    <h2>🚫 LO QUE DEBES EVITAR</h2>
    <div class="grid">
      <div class="card no"><h3>🔍 Decir que DefectDojo «escanea»</h3><p>Recibe y gestiona los reportes de otras herramientas; no los produce.</p></div>
      <div class="card no"><h3>🐳 Llegar con Docker apagado</h3><p>Abre Docker Desktop y levanta DefectDojo antes de que te toque; prueba el login.</p></div>
      <div class="card no"><h3>🔀 Equivocar el Scan type</h3><p>Si no coincide con el archivo, la importación falla o sale vacía. Revisa la tabla del paso 6.</p></div>
      <div class="card no"><h3>🔑 Mostrar o publicar la contraseña</h3><p>Escríbela fuera de la vista del proyector; no la pongas en las láminas ni en estas páginas.</p></div>
      <div class="card no"><h3>🤐 Quedarte callado mientras carga</h3><p>Usa ese tiempo para la transición o el dato del guion.</p></div>
      <div class="card no"><h3>⏩ Ignorar el reloj</h3><p>Son 10 minutos: los formularios largos se comen el tiempo.</p></div>
    </div>
  ''' + m.group(2), body)
    checks = ["Activé No Molestar antes de empezar", "Dije los 7 verbos de la demo sin mirar", "Hice mis tarjetas de 📅 Hoy", "Hice un ensayo (🎤 en voz alta o 🚌 mental)",
              "Hice al menos una pasada real en DefectDojo", "Repetí las transiciones de memoria", "Respondí al menos 3 de las 16 preguntas del profesor", "Anoté mis dudas en Mis Dudas"]
    lis = "".join(f'\n        <li><label><input type="checkbox" data-i="{i}"><span>{c}</span></label></li>' for i, c in enumerate(checks))
    body = re.sub(r'<ul class="check" id="check">.*?</ul>', f'<ul class="check" id="check">{lis}\n      </ul>', body, count=1, flags=re.S)
    body = re.sub(r"<footer>.*?</footer>", '<footer>Demo · DefectDojo · Guía de método de estudio · <a href="index.html">← Menú de la demo</a></footer>', body, flags=re.S)
    R = {
     "transit": {
      "5": dict(t="🚌 5 minutos · una parada", s=[["Abre el <b>Guion</b> y toca 🔊 en un solo bloque", "0:30"], ["Escúchalo con los ojos cerrados imaginando la pantalla", "1:30"], ["Di en tu mente los <b>botones</b> del paso, sus <b>palabras clave</b> y la <b>transición</b>", "2:00"], ["Al bajarte, repite los 7 verbos: armo, importo, junto, leo, decido, reimporto, informo", "1:00"]],
                ej="Ejemplo: bloque «5 · Gestionar el ciclo de vida» → en tu mente: Verify Finding, Edit Finding → False Positive, Add Risk Acceptance, Close Finding → «¿Y cómo sabemos si una corrección funcionó de verdad? Reimportando».", tip="Si vas sentado y prefieres pantalla: 8 tarjetas de 📅 Hoy en FlashCards."),
      "15": dict(t="🚌 15 minutos · un trayecto corto", s=[["<b>🎧 Escuchar toda la demo</b> en el Guion (sigue con la pantalla apagada)", "9:00"], ["<b>🚌 Ensayo mental</b> de los bloques que menos dominas", "3:00"], ["<b>Palabras Clave</b> (🙈) del punto con menos claves", "3:00"]],
                ej="Ejemplo: en el ensayo mental olvidas «se reactiva» → repasas «Crea, Cierra, Revive».", tip="Si se corta el viaje, el ensayo queda guardado: «⏸️ Tienes un ensayo en curso»."),
      "30": dict(t="🚌 30 minutos · trayecto largo", s=[["Guion en <b>🚌 Transporte</b>: abre cada bloque, responde la 🎯 y lee «Qué hacer» y «Qué decir»", "12:00"], ["<b>🧠 Recuerda sin mirar</b> y <b>🔀 Repaso mezclado</b>", "6:00"], ["<b>FlashCards</b> de 📅 Hoy", "8:00"], ["En el Resumen Completo, 4 de las 16 preguntas del profesor", "4:00"]],
                ej="Ejemplo: 🎯 «¿Qué crea cada archivo que importas?» → un test: una ejecución de una herramienta.", tip="En cada 🚏 Pausa segura puedes bajarte sin perder el hilo."),
      "90": dict(t="🚌 Viaje de una hora o más", s=[["<b>🎧 Escuchar toda la demo</b> dos veces", "18:00"], ["<b>Resumen Completo del Tema</b>: menús del sistema con 🎧", "20:00"], ["Pausa: mira por la ventana, sin pantalla", "5:00"], ["<b>🚌 Ensayo mental</b> completo", "8:00"], ["<b>FlashCards</b> y <b>Palabras Clave</b> (🙈) de tus puntos débiles", "15:00"]],
                ej="Ejemplo: tu punto débil es la jerarquía → en FlashCards el filtro «1 · Armar la jerarquía» y en Palabras Clave «E · S · D».", tip="Alterna audio y pantalla para no cansar la vista."),
     },
     "office": {
      "5": dict(t="🏢 5 minutos · entre tareas", s=[["Abre el <b>Guion</b> y activa <b>🎤 Modo escenario</b>", "0:30"], ["Di en voz baja la <b>intro</b> y el <b>cierre</b>", "2:00"], ["Repite de memoria las <b>transiciones</b>", "2:30"]],
                ej="Ejemplo: intro «La idea clave: DefectDojo no escanea…» y cierre «…Quedamos atentos a sus preguntas».", tip="La intro y el cierre son lo que más recuerda el público: que salgan perfectos."),
      "15": dict(t="🏢 15 minutos · un hueco en el día", s=[["<b>🎤 Ensayo completo en voz alta</b> con cronómetro", "10:00"], ["Revisa el resultado: bloques en ámbar o rojo y palabras clave olvidadas", "2:00"], ["<b>⚡ Ensayo rápido</b> solo de los puntos débiles", "3:00"]],
                ej="Ejemplo: «1 · Armar la jerarquía» en 3:10 de 2:00 → en el ensayo rápido lo dices solo con sus 6 palabras clave.", tip="Hazlo de pie, como el día de la demo."),
      "30": dict(t="🏢 30 minutos · un pomodoro", s=[["Docker Desktop + <code>docker compose up -d</code> y login", "3:00"], ["<b>Una pasada real</b> en DefectDojo siguiendo el guion, diciendo «Qué decir»", "15:00"], ["Anota dónde te perdiste buscando un botón", "3:00"], ["Pausa de 5 min lejos de la pantalla", "5:00"], ["Lee el 📋 detalle de esos pasos en el Resumen por Punto", "4:00"]],
                ej="Ejemplo: no encuentras «Volver a cargar escaneo» → está dentro del test, no del compromiso (allí dice Re-Upload Scan Results).", tip="Si te surge una duda, anótala en Mis Dudas y sigue."),
      "90": dict(t="🏢 60–90 minutos · sesión larga", s=[["Bloque 1 (25 min): <b>Resumen Completo del Tema</b> (menús y 16 preguntas)", "25:00"], ["Pausa 5 min", "5:00"], ["Bloque 2 (25 min): <b>dos demos reales cronometradas</b> en DefectDojo", "25:00"], ["Pausa 5 min", "5:00"], ["Bloque 3 (20 min): demo frente a alguien o grabando la pantalla; responde 3 preguntas improvisadas", "20:00"], ["Cierre: hoja en blanco con los 10 pasos y checklist de hoy", "5:00"]],
                ej="Ejemplo: te preguntan «¿falso positivo y Close no es lo mismo?» → «No: el falso positivo nunca existió; Close es que existía y se corrigió».", tip="Más de 90 minutos seguidos rinde menos: mejor dos sesiones con una pausa larga."),
     }}
    js = "  var R = " + json.dumps(R, ensure_ascii=False, indent=1) + ";\n"
    sc, n = re.subn(r"  var R = \{.*?\n  \};\n", lambda m: js, sc, count=1, flags=re.S)
    assert n == 1
    sc = sc.replace(PRE_OLD, PRE)
    wr("como-estudiar.html", head(t, f"Cómo estudiar · {NAME}") + body + sc)

# =============================================================== DUDAS, INDEX, AUDIO
def dudas():
    t = rd("dudas.html")
    t = t.replace("Preguntas que surgieron preparando la charla · DefectDojo · Funcionamiento general", "Preguntas que surgieron preparando la demo · DefectDojo · caso Banco Horizonte")
    t = t.replace("Mis Dudas · Charla Funcionamiento de DefectDojo", "Mis Dudas · " + ART)
    t = t.replace("qa_charla1_", PRE).replace("qa_charla1", "qa_demo")
    t = re.sub(r"<title>.*?</title>", f"<title>Mis Dudas · {NAME}</title>", t, count=1)
    wr("dudas.html", t)

def index():
    t = rd("index.html")
    t = re.sub(r"<title>.*?</title>", "<title>Demo | DefectDojo en vivo · caso Banco Horizonte</title>", t, count=1)
    t = t.replace("<h1>Charla · DefectDojo: Funcionamiento general</h1>", "<h1>Demo · DefectDojo en vivo</h1>")
    menu = '''<nav class="menu">
            <a href="como-estudiar.html" class="btn">Cómo Estudiar</a>
            <a href="guion.html" class="btn">Guion</a>
            <a href="visual.html" class="btn">Demo en Imágenes</a>
            <a href="Demo_en_Imagenes.pdf?v=20261210" class="btn">Demo en Imágenes (PDF)</a>
            <a href="claves.html" class="btn">Palabras Clave</a>
            <a href="tema.html" class="btn">Resumen Completo del Tema</a>
            <a href="resumen.html" class="btn">Resumen General</a>
            <a href="puntos.html" class="btn">Resumen por Punto</a>
            <a href="flash.html" class="btn">FlashCards</a>
            <a href="ensayo.html" class="btn">Ensayo</a>
            <a href="dudas.html" class="btn">Mis Dudas</a>

            <div class="separator"></div>

            <a href="../charla/index.html" class="btn">Charla teórica · DefectDojo</a>
            <a href="../charla/Proyecto Final Defect Dojo 1LS241 Calidad de Software (1).pdf" class="btn">Proyecto Final · Documento (PDF)</a>
            <a href="../charla/Test _ DefectDojo.pdf" class="btn">Resultado de la prueba (PDF)</a>

        </nav>'''
    t, n = re.subn(r'<nav class="menu">.*?</nav>', lambda m: menu, t, count=1, flags=re.S)
    assert n == 1
    wr("index.html", t)

def audio():
    a = OUT / "audio"
    for f in ("generar_paginas.py", "generar_audio.py"):
        if not (a / f).exists():  # la demo conserva su propia lista PAGES
            shutil.copy(SRC / "audio" / f, a / f)
    v = (SRC / "audio" / "voz.js").read_text(encoding="utf-8")
    v = v.replace('"SLA": "S L A, acuerdo de nivel de servicio,"',
                  '"SLA": "S L A, acuerdo de nivel de servicio,", "CVE": "C V E, identificador de una vulnerabilidad concreta,", '
                  '"CVSS": "C V S S, puntaje de gravedad de cero a diez,", "EPSS": "E P S S, probabilidad de explotación,", "ASVS": "A S V S, estándar de verificación de OWASP,"')
    v = v.replace('.replace(/\\+500/g, "más de 500");',
                  '.replace(/\\+500/g, "más de 500")\n         .replace(/localhost:6767/g, "localhost, puerto 6767").replace(/\\bDD_PORT=6767/g, "D D port igual a 6767").replace(/\\bZap(\\d)\\b/g, "Zap $1").replace(/\\bJSON\\b/g, "jeison");')
    assert "localhost, puerto 6767" in v and '"CVE"' in v
    (a / "voz.js").write_text(v, encoding="utf-8", newline="\n")
    (a / "dudas.js").write_text("window.DUDAS_AUDIO = {};\n", encoding="utf-8")

for f in (guion, puntos, tema, resumen, claves, ensayo, flash, como, dudas, index, audio):
    f()
print("ok", len(CARDS), "tarjetas,", TOTAL, "s")
