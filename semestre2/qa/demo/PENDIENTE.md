# Demo DefectDojo · estado de avance

Archivo de control por si se apaga la PC: dice qué está subido y qué falta.
Se actualiza y se hace push en cada paso.

## Hecho y subido
- [x] Páginas: index, como-estudiar, guion, claves, tema, resumen, puntos, flash, ensayo, dudas (vacía).
- [x] Botón «Demo · DefectDojo» en `semestre2/qa/index.html`.
- [x] Verificación: 412 / 768 / 1366 px sin scroll horizontal ni errores JS; flash y ensayo caben en 412×740, 412×600 y 360×560; ensayo completo, rápido y mental; filtro `#cat-…` y TSV; 8 rutinas de cómo estudiar; modo escenario.
- [x] MP3 del guion (6 min) y de puntos (14 min) con sus manifiestos `audio/guion.js` y `audio/puntos.js`.
- [x] Generador en `_generador/` (gen_demo.py + datos). Para regenerar: `python _generador/gen_demo.py` (escribe en esta carpeta).

## Falta
- [ ] MP3 de `resumen` y `tema` (`PYTHONIOENCODING=utf-8 python audio/generar_paginas.py resumen tema`, desde esta carpeta) y commitear `audio/resumen*`, `audio/tema*`.
- [ ] Ensayar la demo en DefectDojo real (pendiente del seguimiento).

## Notas
- Fuente: `charla/seguimiento-defectdojo.md` (NO se sube: contiene la contraseña de admin) y el repo `C:\Users\jonat\django-DefectDojo`.
- Si se edita el texto de guion/puntos/resumen/tema, volver a correr `audio/generar_paginas.py` y commitear los MP3.
