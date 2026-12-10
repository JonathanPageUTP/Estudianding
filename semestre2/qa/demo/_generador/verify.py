import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

D = Path(r"C:\JPROJECTS\Estudianding\semestre2\qa\demo")
PAGES = ["index", "como-estudiar", "guion", "claves", "tema", "resumen", "puntos", "flash", "ensayo", "dudas"]

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(channel="msedge")
        for w, h in [(412, 740), (768, 1000), (1366, 800)]:
            for n in PAGES:
                pg = await br.new_page(viewport={"width": w, "height": h})
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                await pg.goto((D / f"{n}.html").as_uri())
                await pg.wait_for_timeout(250)
                r = await pg.evaluate("""() => {
                  const de = document.documentElement;
                  const over = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('.tblwrap,nav.chips,.chips,.steps,.tabs,.tools'); }).slice(0,3).map(e => e.tagName + '.' + e.className);
                  const side = document.querySelector('aside.side');
                  return {hs: de.scrollWidth > innerWidth + 1, over, side: side ? getComputedStyle(side).display : null, vs: de.scrollHeight > innerHeight + 1};
                }""")
                flag = r["hs"] or r["over"] or errs
                if flag or (w == 1366 and n in ("guion", "puntos", "tema")) or n in ("flash", "ensayo"):
                    print(w, n, r, errs[:3])
                await pg.close()
        await br.close()
asyncio.run(main())
