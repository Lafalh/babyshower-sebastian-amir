# Baby shower de Sebastian Amir — invitación digital

Tema Pokémon en pixel art (letra Jersey 10). Mismo sistema de confirmación que los XV de Amellali
(`../invitacion XV años/Ema`): lista única ligada por ID, backend de Apps Script en Google Sheets.

- **Fecha:** sábado 9 de enero de 2027, 2:30 p. m. (en `CONFIG` de `invitacion.html` y escrita a mano en `mi-confirmacion.html`).
- **Confirmar a más tardar:** sábado 2 de enero de 2027; cierra el 3 a las 00:00 (hora de México). `CONFIG.cierreConfirmaciones` y
  `fechaLimiteConfirmar` en `invitacion.html`, y `CIERRE_CONFIRMACIONES` en el Apps Script (hay que publicar versión nueva en Google).
- **Lugar:** Salón Santa Cruz (https://maps.app.goo.gl/4AHgRZuXenLhhQXRA)

## Publicación (GitHub Pages)

- Repo: https://github.com/Lafalh/babyshower-sebastian-amir (público, rama `main`, raíz `/`, con `.nojekyll`).
- **Link para invitados:** https://lafalh.github.io/babyshower-sebastian-amir/invitacion.html
- **Versión ligera (teléfonos lentos):** mismo link con `?ligera` al final. Se activa sola con ≤2 GB de RAM o ahorro de datos; `?ligera=0` fuerza la normal. Se decide en `ajustes.js` (`window.LIGERA`); no es otro archivo, los datos se cambian una sola vez.
- Panel de organizadores: https://lafalh.github.io/babyshower-sebastian-amir/ (`index.html`, sin clave — no compartir).
- Cada `git push` a `main` republica el sitio solo (tarda ~1 min).
- Si cambia el nombre del repo, actualizar las etiquetas `og:url` y `og:image` de `invitacion.html` e `index.html`.

## Archivos

Las páginas y para quién es cada una están en `CONFIGURACION.md`. Además:

- `ajustes.js`: único lugar donde se pega la URL `/exec` del Apps Script.
- `musica.mp3`: tema de título de Pokémon FireRed/LeafGreen (introducción + una vuelta). El loop se define en `CONFIG` (`musicaLoopInicio`, `musicaLoopFin`); si se cambia la canción hay que ajustar esos segundos.
- `google-apps-script.gs`: backend; se pega en Google, no corre en GitHub.
- `img/vista-previa.jpg` y `img/vista-previa-panel.jpg`: imagen al compartir los links por WhatsApp (1200×630).
- `extraer_sprites.py`, `dibujar_sprites.py`: generan los sprites de `img/`; la página no los usa.
- Probar local: `python -m http.server 8766` (config en `.claude/launch.json`).
