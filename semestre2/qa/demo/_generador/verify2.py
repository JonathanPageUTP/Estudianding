import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

D = Path(r"C:\JPROJECTS\Estudianding\semestre2\qa\demo")
U = lambda n: (D / f"{n}.html").as_uri()

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(channel="msedge")
        ctx = await br.new_context(viewport={"width": 412, "height": 740})
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        # ---- ensayo: completo, rápido, mental
        await pg.goto(U("ensayo"))
        for mode in ["full", "quick", "mental"]:
            await pg.click(f'button[data-mode="{mode}"]')
            for i in range(12):
                if await pg.is_visible("#vRes"): break
                await pg.click("#btnReveal")
                kws = await pg.query_selector_all("#bKw input, #bKw label, #bKw button")
                if kws and i % 2 == 0: await kws[0].click()
                await pg.click("#btnNext")
            print("ensayo", mode, await pg.is_visible("#vRes"), (await pg.inner_text("#rTime"))[:20])
            await pg.click("#again")
        print("hist:", (await pg.inner_text("#hist"))[:300].replace("\n", " | "))
        # estado sobrevive a recarga
        await pg.click('button[data-mode="full"]'); await pg.click("#btnReveal"); await pg.reload()
        print("resume visible:", await pg.is_visible("#resume"))
        # fit on phone sizes
        for w, h in [(412, 740), (412, 600), (360, 560)]:
            await pg.set_viewport_size({"width": w, "height": h})
            await pg.goto(U("ensayo")); await pg.click("#btnDiscard") if await pg.is_visible("#resume") else None
            await pg.click('button[data-mode="full"]'); await pg.click("#btnReveal")
            r = await pg.evaluate("() => ({vs: document.documentElement.scrollHeight > innerHeight+1, nb: document.querySelector('#btnNext').getBoundingClientRect().bottom <= innerHeight})")
            print("ensayo", w, h, r)
            await pg.goto(U("flash"))
            await pg.click("#card3d")
            r = await pg.evaluate("() => ({vs: document.documentElement.scrollHeight > innerHeight+1, nb: document.querySelector('#btnNext').getBoundingClientRect().bottom <= innerHeight, cnt: document.querySelector('#counter').textContent})")
            print("flash", w, h, r)
        # flash filter
        await pg.goto(U("flash") + "#cat-5-gestionar-el-ciclo-de-vida")
        await pg.click('.tab[data-filter="all"]')
        print("flash filtro:", await pg.inner_text("#counter"), await pg.input_value("#catSel"))
        async with pg.expect_download() as dl:
            await pg.click("#btnMore"); await pg.click("#btnAnki")
        d = await dl.value; print("tsv:", d.suggested_filename)
        # como-estudiar 8 combos
        await pg.goto(U("como-estudiar"))
        for l in ["transit", "office"]:
            for t in ["5", "15", "30", "90"]:
                await pg.click(f'#segLugar button[data-v="{l}"]'); await pg.click(f'#segTiempo button[data-v="{t}"]')
                txt = await pg.inner_text("#plan")
                assert "Ejemplo" in txt, (l, t)
        await pg.check('#check input[data-i="0"]'); await pg.reload()
        print("check persiste:", await pg.is_checked('#check input[data-i="0"]'))
        # guion modos y escenario
        await pg.goto(U("guion"))
        await pg.click('.seg button[data-m="transit"]')
        print("transit cerrados:", await pg.evaluate("document.querySelectorAll('section.blk.closed').length"))
        await pg.click('.seg button[data-m="office"]')
        print("detalles abiertos:", await pg.evaluate("document.querySelectorAll('details[open]').length"))
        await pg.click("#goStage"); await pg.click("#tapR")
        print("escenario:", (await pg.inner_text("#sPos")), "|", (await pg.inner_text("#sDo"))[:80])
        # voz dump
        for n in ["guion", "puntos", "resumen", "tema"]:
            await pg.goto(U(n)); await pg.wait_for_function("window.Voz")
            dd = await pg.evaluate("Voz.dump()")
            print(n, "secciones:", len(dd), "ejemplo:", list(dd.values())[1]["texts"][0][:120])
        print("errores:", errs)
        await br.close()
asyncio.run(main())
