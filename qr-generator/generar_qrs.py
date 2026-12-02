import csv
import secrets
from pathlib import Path

import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

BASE_URL = "https://tu-usuario.github.io/canje-workshop/"
CANTIDAD = 30
PREFIJO = "FM"
TITULO = "Workshop · Facundo Maidana"

ALFABETO = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def generar_codigos(cantidad: int, prefijo: str) -> list[str]:
    """Genera códigos únicos con formato PREFIJO-XXXX-XXXX sin caracteres ambiguos."""
    codigos = set()
    while len(codigos) < cantidad:
        bloque1 = "".join(secrets.choice(ALFABETO) for _ in range(4))
        bloque2 = "".join(secrets.choice(ALFABETO) for _ in range(4))
        codigos.add(f"{prefijo}-{bloque1}-{bloque2}")
    return sorted(codigos)


def generar_qr_png(url: str, destino: Path) -> None:
    """Genera un archivo PNG con el código QR para la URL indicada."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(destino)


def exportar_csv(codigos: list[str], destino: Path) -> None:
    """Exporta los códigos en formato CSV listos para importar en Google Sheets."""
    with destino.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["codigo", "estado", "nombre", "email", "fecha_canje"])
        for codigo in codigos:
            writer.writerow([codigo, "DISPONIBLE", "", "", ""])


def exportar_pdf_imprenta(codigos: list[str], qrs_dir: Path, destino: Path) -> None:
    """Genera un PDF A4 con grilla 3x4 de tarjetas y líneas punteadas de corte."""
    page_w, page_h = A4
    cols, rows = 3, 4
    margin_x, margin_y = 24, 24
    card_w = (page_w - 2 * margin_x) / cols
    card_h = (page_h - 2 * margin_y) / rows
    qr_size = 110

    c = canvas.Canvas(str(destino), pagesize=A4)

    def dibujar_guias_corte() -> None:
        c.saveState()
        c.setStrokeColorRGB(0.7, 0.7, 0.7)
        c.setLineWidth(0.6)
        c.setDash(3, 3)
        for col in range(cols + 1):
            x = margin_x + col * card_w
            c.line(x, margin_y, x, page_h - margin_y)
        for row in range(rows + 1):
            y = margin_y + row * card_h
            c.line(margin_x, y, page_w - margin_x, y)
        c.restoreState()

    por_pagina = cols * rows
    for idx, codigo in enumerate(codigos):
        pos = idx % por_pagina
        if pos == 0:
            if idx > 0:
                c.showPage()
            dibujar_guias_corte()

        col = pos % cols
        row = rows - 1 - (pos // cols)
        x = margin_x + col * card_w
        y = margin_y + row * card_h

        c.setFillColorRGB(0.07, 0.09, 0.15)
        c.setFont("Helvetica-Bold", 9.5)
        c.drawCentredString(x + card_w / 2, y + card_h - 24, TITULO)

        qr_path = qrs_dir / f"{codigo}.png"
        qr_x = x + (card_w - qr_size) / 2
        qr_y = y + (card_h - qr_size) / 2 - 4
        c.drawImage(str(qr_path), qr_x, qr_y, width=qr_size, height=qr_size)

        c.setFont("Courier-Bold", 11)
        c.drawCentredString(x + card_w / 2, y + 18, codigo)

    c.save()


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "output"
    qrs_dir = output_dir / "qrs_png"
    qrs_dir.mkdir(parents=True, exist_ok=True)

    codigos = generar_codigos(CANTIDAD, PREFIJO)
    base_url = BASE_URL.rstrip("/")

    for codigo in codigos:
        url = f"{base_url}/?code={codigo}"
        generar_qr_png(url, qrs_dir / f"{codigo}.png")

    exportar_csv(codigos, output_dir / "codigos.csv")
    exportar_pdf_imprenta(codigos, qrs_dir, output_dir / "tarjetas_imprenta.pdf")

    print(f"Generados {len(codigos)} códigos en: {output_dir}")


if __name__ == "__main__":
    main()
