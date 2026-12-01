import sys
import json
from pathlib import Path

import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from config import DOCUMENTS_DIR, BASE_DIR


def create_digital_invoice(invoice, output_path):

    pdf = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, height - 60, invoice["vendor"])

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, height - 100, "INVOICE")

    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        50, height - 130,
        f"Invoice ID: {invoice['invoice_id']}"
    )

    pdf.drawString(
        50, height - 150,
        f"Date: {invoice['invoice_date']}"
    )

    pdf.drawString(
        50, height - 170,
        f"Currency: {invoice['currency']}"
    )

    y = height - 220

    pdf.setFont("Helvetica-Bold", 11)

    pdf.drawString(50, y, "Description")
    pdf.drawString(280, y, "Quantity")
    pdf.drawString(370, y, "Unit Price")
    pdf.drawString(480, y, "Amount")

    pdf.line(50, y - 10, 550, y - 10)

    pdf.setFont("Helvetica", 11)

    for item in invoice["items"]:

        y -= 35

        pdf.drawString(50, y, item["description"])
        pdf.drawString(280, y, str(item["quantity"]))
        pdf.drawString(370, y, f"{item['unit_price']:.2f}")
        pdf.drawString(480, y, f"{item['amount']:.2f}")

    y -= 60

    fields = [
        ("Subtotal", invoice["subtotal"]),
        ("Discount", invoice["discount"]),
        ("Tax Rate (%)", invoice["tax_rate"]),
        ("Tax Amount", invoice["tax_amount"]),
        ("Total", invoice["total"])
    ]

    for label, value in fields:

        pdf.drawString(350, y, label)
        pdf.drawRightString(550, y, f"{value:.2f}")

        y -= 25

    pdf.setFont("Helvetica", 9)

    pdf.drawString(
        50, 40,
        "Synthetic invoice generated for testing."
    )

    pdf.save()


def create_scanned_invoice(source_path, output_path):

    with pymupdf.open(source_path) as source:

        with pymupdf.open() as scanned:

            for page in source:

                pixmap = page.get_pixmap(
                    dpi=300,
                    colorspace=pymupdf.csGRAY,
                    alpha=False
                )

                new_page = scanned.new_page(
                    width=page.rect.width,
                    height=page.rect.height
                )

                new_page.insert_image(
                    new_page.rect,
                    stream=pixmap.tobytes("png")
                )

            scanned.save(
                str(output_path),
                garbage=4,
                deflate=True
            )
            
def create_mixed_document(
    digital_path,
    scanned_path,
    output_path
):

    with pymupdf.open() as mixed:

        with pymupdf.open(digital_path) as digital:
            mixed.insert_pdf(digital)

        with pymupdf.open(scanned_path) as scanned:
            mixed.insert_pdf(scanned)

        mixed.save(
    str(output_path),
    garbage=4,
    deflate=True
)


def main():

    with open(
        BASE_DIR / "data" / "invoices.json",
        encoding="utf-8"
    ) as file:

        invoices = json.load(file)

    digital_path = DOCUMENTS_DIR / "digital_invoice.pdf"
    scanned_source = DOCUMENTS_DIR / "scanned_source.pdf"
    scanned_path = DOCUMENTS_DIR / "scanned_invoice.pdf"
    mixed_path = DOCUMENTS_DIR / "mixed_invoice.pdf"

    create_digital_invoice(invoices[0], digital_path)

    create_digital_invoice(invoices[1], scanned_source)

    create_scanned_invoice(scanned_source, scanned_path)

    create_mixed_document(
        digital_path,
        scanned_path,
        mixed_path
    )

    scanned_source.unlink()

    print("Sample documents generated successfully.")

    for path in DOCUMENTS_DIR.glob("*.pdf"):
        print(path.name)


if __name__ == "__main__":
    main()