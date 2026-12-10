# Demo DefectDojo · estado de avance

Archivo de control por si se apaga la PC: dice qué está subido y qué falta.
Se actualiza y se hace push en cada paso.

## Hecho y subido
- [x] Página «Demo en Imágenes» (`visual.html`) con botón en el menú (también en el generador).
- [x] Corregida la severidad del ZAP en todas las páginas y en `_generador`: Zap3 CSP = Medium; Zap1, Zap2 y Zap5 = Low (según el XML y Test _ DefectDojo.pdf).
- [x] Páginas: index, como-estudiar, guion, claves, tema, resumen, puntos, flash, ensayo, dudas (vacía).
- [x] Botón «Demo · DefectDojo» en `semestre2/qa/index.html`.
- [x] Verificación: 412 / 768 / 1366 px sin scroll horizontal ni errores JS; flash y ensayo caben en 412×740, 412×600 y 360×560; ensayo completo, rápido y mental; filtro `#cat-…` y TSV; 8 rutinas de cómo estudiar; modo escenario.
- [x] MP3 de las 4 páginas con sus manifiestos `audio/*.js`: guion 6 min, puntos 14 min, resumen 4 min, tema 22 min.
- [x] Generador en `_generador/` (gen_demo.py + datos). Para regenerar: `python _generador/gen_demo.py` (escribe en esta carpeta).

- [x] Cifras verificadas con los analizadores reales de la instalación (DefectDojo 3.5.400, solo lectura, sin crear datos): ZAP 4 (1 media, 3 bajas) · Bandit 214 (155 medias, 59 bajas) · Trivy 5 (1 crítica, 1 alta, 3 medias) · Gitleaks 3 (3 altas) · ZAP first-scan 15 · second-scan 18. Puestas en guion, puntos, claves y flashcards (53 tarjetas); MP3 de puntos regenerados.
- [x] El generador ya no pisa `audio/generar_paginas.py` (la charla agregó a-fondo y presentacion-final a su lista; la demo usa solo guion, puntos, resumen, tema).

## Falta
- [ ] Regenerar MP3 de guion, puntos y resumen: el texto ya dice Zap1 = Low y Zap3 = Medium, pero el audio viejo todavía dice «Zap1 Medium». Correr `python audio/generar_paginas.py guion puntos resumen`.
- [ ] Ensayar la demo en DefectDojo real (pendiente del seguimiento).

Nota: correr los generadores con `PYTHONIOENCODING=utf-8` (si no, la consola de Windows falla al imprimir emojis).

## Notas
- Fuente: `charla/seguimiento-defectdojo.md` (NO se sube: contiene la contraseña de admin) y el repo `C:\Users\jonat\django-DefectDojo`.
- Si se edita el texto de guion/puntos/resumen/tema, volver a correr `audio/generar_paginas.py` y commitear los MP3.

- Si se cambia `visual.html`, regenerar `Demo_en_Imagenes.pdf` (Playwright, A4, con fondo) y subir el `?v=` del enlace en index y en `_generador/gen_demo.py`.
