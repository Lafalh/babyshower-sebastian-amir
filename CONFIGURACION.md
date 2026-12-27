# Configuración · Baby shower de Sebastian Amir

Sistema de registro de invitados y mensajes (adaptado del proyecto de XV años).
Todo es gratuito y se configura en **5 minutos**:

## 1. Crear la hoja de cálculo
1. Entra a [sheets.google.com](https://sheets.google.com) con la cuenta de Google que administrará el evento.
2. Crea una hoja en blanco (por ejemplo: `Baby Shower Sebastian Amir – Invitados`).
3. No crees pestañas ni encabezados: la pestaña **`Invitados`** se crea sola.

## 2. Instalar el Apps Script
1. En la hoja: menú **Extensiones → Apps Script**.
2. Borra el código que aparece y pega todo el contenido de [google-apps-script.gs](https://github.com/Lafalh/babyshower-sebastian-amir/blob/main/google-apps-script.gs).
3. Guarda con `Ctrl + S`.
4. En **Configuración del proyecto** (engrane), cambia **Zona horaria** a **Ciudad de México (GMT-06:00)**.

## 3. Publicar como aplicación web
1. **Implementar → Nueva implementación**.
2. Tipo: **Aplicación web**.
3. **Ejecutar como:** `Yo`.
4. **Quién tiene acceso:** **`Cualquier usuario`** (imprescindible).
5. **Implementar → Autorizar acceso** → elige tu cuenta → *Configuración avanzada → Ir a… → Permitir*.
6. Copia la URL que termina en **`/exec`**.

## 4. Pegar la URL en `ajustes.js`
Abre [ajustes.js para editar en GitHub](https://github.com/Lafalh/babyshower-sebastian-amir/edit/main/ajustes.js) y reemplaza `PEGA_AQUI_LA_URL_DE_TU_APPS_SCRIPT` por tu URL `/exec` entre comillas:
```js
window.AJUSTES = {
  urlAppsScript: "https://script.google.com/macros/s/.../exec"
};
```
Presiona **Commit changes** y espera 1–2 minutos a que la página se actualice.

> ⚠️ No mandes la invitación antes de este paso: el formulario diría "confirmado" sin guardar nada.

## 5. Probar
- Abre `TU_URL/exec?prueba=1` para comprobar que se crea la pestaña `Invitados`.
- Abre la [invitación](https://lafalh.github.io/babyshower-sebastian-amir/invitacion.html), confirma como "Prueba" y revisa que salga en [Invitados](https://lafalh.github.io/babyshower-sebastian-amir/confirmacion.html). Después elimina las pruebas.
- Los paneles **no funcionan con doble clic local**: ábrelos desde la URL publicada.

## Páginas del proyecto

| Para quién | Archivo | Qué hace |
|---|---|---|
| **Invitados** | [invitacion.html](https://lafalh.github.io/babyshower-sebastian-amir/invitacion.html) | Invitación principal con confirmación RSVP, QR, calendario y mapa |
| **Invitados** | `mi-confirmacion.html?id=...` | Pase personal del invitado con sus pases, mapa y mensaje |
| **Organizadores** | [confirmacion.html](https://lafalh.github.io/babyshower-sebastian-amir/confirmacion.html) | Lista de invitados, totales (adultos/niños), búsqueda, duplicados, WhatsApp y eliminar |
| **Organizadores** | [index.html](https://lafalh.github.io/babyshower-sebastian-amir/) | Carrusel y muro de mensajes/dedicatorias con buscador |
