const FOLDER_ID = "TU_FOLDER_ID";
const SHEET_NAME = "Codigos";

function setupSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
    const headers = ["codigo", "estado", "nombre", "email", "fecha_canje"];
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]).setFontWeight("bold");
    sheet.setFrozenRows(1);
  }
}

function doGet() {
  return jsonResponse({ ok: true, status: "online" });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(15000);

    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse({ ok: false, error: "Solicitud vacía." });
    }

    let payload;
    try {
      payload = JSON.parse(e.postData.contents);
    } catch (_err) {
      return jsonResponse({ ok: false, error: "Formato JSON inválido." });
    }

    const code = String(payload.code || "").trim().toUpperCase();
    const nombre = String(payload.nombre || "").trim();
    const email = String(payload.email || "").trim().toLowerCase();

    if (!code) {
      return jsonResponse({ ok: false, error: "El código es obligatorio." });
    }
    if (!nombre) {
      return jsonResponse({ ok: false, error: "El nombre completo es obligatorio." });
    }
    if (!/^[^\s@]+@gmail\.com$/i.test(email)) {
      return jsonResponse({ ok: false, error: "Debés ingresar un correo válido @gmail.com." });
    }

    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    if (!sheet) {
      return jsonResponse({ ok: false, error: "Hoja 'Codigos' no encontrada. Ejecutá setupSheet()." });
    }

    const lastRow = sheet.getLastRow();
    if (lastRow < 2) {
      return jsonResponse({ ok: false, error: "El código ingresado no es válido." });
    }

    const values = sheet.getRange(2, 1, lastRow - 1, 5).getValues();
    let targetRow = -1;
    let currentStatus = "";

    for (let i = 0; i < values.length; i++) {
      const rowCode = String(values[i][0] || "").trim().toUpperCase();
      if (rowCode === code) {
        targetRow = i + 2;
        currentStatus = String(values[i][1] || "").trim().toUpperCase();
        break;
      }
    }

    if (targetRow === -1) {
      return jsonResponse({ ok: false, error: "El código ingresado no es válido." });
    }
    if (currentStatus !== "DISPONIBLE") {
      return jsonResponse({ ok: false, error: "Este código ya fue utilizado." });
    }

    const folder = DriveApp.getFolderById(FOLDER_ID);
    folder.addViewer(email);

    const fechaCanje = Utilities.formatDate(
      new Date(),
      Session.getScriptTimeZone(),
      "dd/MM/yyyy HH:mm:ss"
    );

    sheet.getRange(targetRow, 2, 1, 4).setValues([["USADO", nombre, email, fechaCanje]]);

    return jsonResponse({ ok: true, driveUrl: folder.getUrl() });
  } catch (err) {
    return jsonResponse({
      ok: false,
      error: "No se pudo procesar el canje. Intentá nuevamente. (" + err.message + ")"
    });
  } finally {
    if (lock.hasLock()) {
      lock.releaseLock();
    }
  }
}

function jsonResponse(data) {
  return ContentService
    .createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}
