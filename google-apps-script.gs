/**
 * BACKEND GRATUITO — REGISTRO DE INVITADOS Y MENSAJES
 * Baby shower de Sebastian Amir
 * =========================================================
 * Adaptado del sistema de XV años:
 *   - Una sola lista de invitados ligada por ID de 8 caracteres.
 *   - Si la misma persona vuelve a confirmar desde su celular, se
 *     ACTUALIZA su misma fila (no se duplica).
 *   - Los mensajes/dedicatorias se leen desde la misma pestaña "Invitados".
 *
 * INSTALACIÓN:
 * 1. Crea una hoja nueva en Google Sheets (ej. "Baby Shower Sebastian Amir").
 *    NO crees pestañas ni encabezados: "Invitados" se crea sola.
 * 2. Menú Extensiones > Apps Script.
 * 3. Borra todo y pega TODO este archivo. Guarda (Ctrl + S).
 * 4. Configuración del proyecto (engrane) > Zona horaria: Ciudad de México (GMT-06:00).
 * 5. Implementar > Nueva implementación > Aplicación web:
 *      - Ejecutar como: "Yo"
 *      - Quién tiene acceso: "Cualquier usuario"  <-- imprescindible
 * 6. Copia la URL que termina en /exec y pégala en ajustes.js.
 *
 * PROBAR:
 *   Abre tu URL /exec?prueba=1 en el navegador.
 *
 * ⚠️ Cada vez que edites este código:
 *    Implementar > Gestionar implementaciones > lápiz > Versión: Nueva versión > Implementar.
 */

const HOJA_INVITADOS = "Invitados";
const ENCABEZADOS = ["ID", "Fecha", "Nombre", "Teléfono", "Adultos", "Niños", "Total", "Mensaje", "Estado", "Actualizado"];
const COL = { id: 0, fecha: 1, nombre: 2, telefono: 3, adultos: 4, ninos: 5, total: 6, mensaje: 7, estado: 8, actualizado: 9 };

/** Después de esta fecha (hora de México) ya no se aceptan confirmaciones. "" = nunca cierra. */
const CIERRE_CONFIRMACIONES = "2027-01-03T00:00:00-06:00";

/* ============================================================
   ESCRITURA (POST)
   ============================================================ */
function doPost(e) {
  const datos = JSON.parse(e.postData.contents);
  if (datos.accion === "eliminarInvitado") return responderJSON(cambiarEstado(datos.id, "Eliminado"));
  return responderJSON(confirmar(datos));
}

/* ============================================================
   LECTURA (GET)
   ============================================================ */
function doGet(e) {
  const p = e.parameter;

  if (p.prueba) {
    const r = confirmar({
      id: "PRUEBA-" + Date.now().toString(36),
      nombre: "PRUEBA",
      adultos: 2,
      ninos: 1,
      mensaje: "¡Muchas felicidades por la llegada de Sebastian Amir!"
    });
    return ContentService.createTextOutput(r.ok ? "✅ Fila de prueba agregada. Revisa tu hoja de cálculo." : "⚠️ " + r.error)
      .setMimeType(ContentService.MimeType.TEXT);
  }
  if (p.accion === "invitados") return responderJSON({ ok: true, invitados: leerInvitados() });
  if (p.accion === "invitado") {
    const inv = leerInvitados().find(i => i.id === p.id);
    return responderJSON(inv ? { ok: true, invitado: inv } : { ok: false, error: "No existe ese invitado" });
  }

  return ContentService
    .createTextOutput("Endpoint activo · Baby shower de Sebastian Amir. Usa ?prueba=1 o ?accion=invitados.")
    .setMimeType(ContentService.MimeType.TEXT);
}

/* ============================================================
   INVITADOS
   ============================================================ */
function hojaInvitados() {
  const libro = SpreadsheetApp.getActiveSpreadsheet();
  let hoja = libro.getSheetByName(HOJA_INVITADOS);
  if (!hoja) {
    hoja = libro.insertSheet(HOJA_INVITADOS, 0);
    hoja.getRange(1, 1, 1, ENCABEZADOS.length).setValues([ENCABEZADOS]).setFontWeight("bold");
    hoja.setFrozenRows(1);
  }
  return hoja;
}

function filaAInvitado(f) {
  const adultos = Number(f[COL.adultos]) || 0;
  const ninos = Number(f[COL.ninos]) || 0;
  return {
    id: String(f[COL.id] || ""),
    fecha: f[COL.fecha] instanceof Date ? f[COL.fecha].toISOString() : String(f[COL.fecha] || ""),
    nombre: String(f[COL.nombre] || ""),
    telefono: String(f[COL.telefono] || ""),
    adultos: adultos,
    ninos: ninos,
    total: Number(f[COL.total]) || (adultos + ninos),
    mensaje: String(f[COL.mensaje] || ""),
    estado: String(f[COL.estado] || "Confirmado"),
    actualizado: f[COL.actualizado] instanceof Date ? f[COL.actualizado].toISOString() : String(f[COL.actualizado] || "")
  };
}

function leerInvitados() {
  const hoja = hojaInvitados();
  const filas = hoja.getDataRange().getValues().slice(1);
  return filas
    .filter(f => f[COL.id])
    .map(filaAInvitado)
    .filter(i => i.estado !== "Eliminado")
    .reverse();
}

function confirmar(datos) {
  if (CIERRE_CONFIRMACIONES && new Date() >= new Date(CIERRE_CONFIRMACIONES))
    return { ok: false, error: "Las confirmaciones ya cerraron. Comunícate con la familia." };

  const id = String(datos.id || "").trim();
  const nombre = String(datos.nombre || "").trim();
  if (!id || !nombre) return { ok: false, error: "Falta id o nombre" };

  const adultos = Math.max(0, parseInt(datos.adultos, 10) || 0);
  const ninos = Math.max(0, parseInt(datos.ninos, 10) || 0);
  const adultosFinal = (adultos || ninos) ? adultos : Math.max(1, parseInt(datos.pases, 10) || 1);

  const candado = LockService.getScriptLock();
  try { candado.waitLock(10000); } catch (err) { return { ok: false, error: "Sistema ocupado, intenta de nuevo." }; }
  try {
    const hoja = hojaInvitados();
    const ids = hoja.getRange(1, 1, Math.max(hoja.getLastRow(), 1), 1).getValues().map(f => String(f[0]));
    const fila = ids.indexOf(id) + 1;
    const ahora = new Date();
    if (fila > 1) {
      hoja.getRange(fila, COL.nombre + 1, 1, 8).setValues([[
        nombre, String(datos.telefono || ""), adultosFinal, ninos, adultosFinal + ninos,
        String(datos.mensaje || ""), "Confirmado", ahora
      ]]);
      return { ok: true, id: id, actualizado: true };
    }
    hoja.appendRow([
      id, ahora, nombre, String(datos.telefono || ""), adultosFinal, ninos,
      adultosFinal + ninos, String(datos.mensaje || ""), "Confirmado", ahora
    ]);
    return { ok: true, id: id, nuevo: true };
  } finally {
    candado.releaseLock();
  }
}

function cambiarEstado(id, estado) {
  const hoja = hojaInvitados();
  const ids = hoja.getRange(1, 1, Math.max(hoja.getLastRow(), 1), 1).getValues().map(f => String(f[0]));
  const fila = ids.indexOf(String(id)) + 1;
  if (fila < 2) return { ok: false, error: "No existe ese invitado" };
  hoja.getRange(fila, COL.estado + 1, 1, 2).setValues([[estado, new Date()]]);
  return { ok: true };
}

function responderJSON(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
