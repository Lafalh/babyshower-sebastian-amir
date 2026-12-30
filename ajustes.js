/* ================================================================
   AJUSTES COMPARTIDOS — ÚNICO lugar donde se pega la URL del Apps Script
   ================================================================
   Todas las páginas (invitacion.html, mi-confirmacion.html,
   confirmacion.html e index.html) leen este archivo.
   Después de implementar google-apps-script.gs como aplicación web,
   pega aquí la URL que termina en /exec (entre las comillas).
   Ver CONFIGURACION.md.
   ================================================================ */
window.AJUSTES = {
  urlAppsScript: "https://script.google.com/macros/s/AKfycbzu6hbgw4Su76qInM21EtzxElEpv7gVM-7QjTchqJ2PSnci6Sc4U559qUSgpazvRpIb6Q/exec"
};

/* Versión ligera para teléfonos lentos: sin mapa de Google, sprites fijos y música sin descomprimir en memoria.
   Se activa sola con 2 GB de RAM o menos, o con el ahorro de datos (solo Chrome y similares lo informan).
   A mano: invitacion.html?ligera   ·   Forzar la normal: invitacion.html?ligera=0 */
window.LIGERA = (() => {
  const p = new URLSearchParams(location.search).get("ligera");
  if (p !== null) return p !== "0";
  return navigator.deviceMemory <= 2 || !!(navigator.connection && navigator.connection.saveData);
})();
document.documentElement.classList.toggle("ligera", window.LIGERA);
