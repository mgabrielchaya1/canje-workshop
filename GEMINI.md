# Especificaciones del Proyecto

## Estructura
- `/frontend/index.html`: HTML5 + Tailwind CDN + Vanilla JS (1 archivo, mobile-first).
- `/backend/Code.gs`: Google Apps Script Web App.
- `/qr-generator/generar_qrs.py`: Python (`qrcode` + `reportlab`).

## Reglas técnicas obligatorias
1. **Flujo**: QR apunta a `https://DOMINIO/?code=XXXX-YYYY`. Precarga/valida el código; alumno ingresa Nombre y Gmail -> POST a Apps Script -> marca `USADO` (fecha, nombre, email) -> otorga acceso Viewer a la carpeta de Drive -> devuelve link directo de la carpeta.
2. **Google Sheets**: Pestaña `Codigos` con columnas `[codigo, estado, nombre, email, fecha_canje]`. Estados: `DISPONIBLE` / `USADO`.
3. **Anti-CORS y concurrencia**: Frontend envía POST con `Content-Type: text/plain;charset=utf-8` (JSON stringificado) para evitar preflight `OPTIONS`. Backend usa `LockService.getScriptLock()` para evitar doble canje simultáneo.
4. **Validación**: Exigir email `@gmail.com` (acceso inmediato en Drive) y manejar errores con mensajes claros en español.
5. **Costo $0**: Sin frameworks ni servidores pagos.
