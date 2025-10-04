from io import BytesIO
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

def generate_invoice_pdf(order):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    p.setFont("Helvetica-Bold", 16)
    p.drawString(30*mm, (height - 20*mm), settings.BUSINESS_NAME)

    p.setFont("Helvetica", 10)
    p.drawString(30*mm, (height - 26*mm), settings.ADDRESS_LINE_1)
    p.drawString(30*mm, (height - 31*mm), settings.ADDRESS_LINE_2)
    p.drawString(30*mm, (height - 36*mm), f"GSTIN: {settings.GSTIN}")
    p.drawString(30*mm, (height - 41*mm), f"Phone: {settings.PHONE}  Email: {settings.EMAIL}")

    p.setFont("Helvetica-Bold", 14)
    p.drawString(30*mm, (height - 52*mm), "Tax Invoice (GST)")

    p.setFont("Helvetica", 10)
    p.drawString(30*mm, (height - 60*mm), f"Invoice #: {order.id}")
    p.drawString(90*mm, (height - 60*mm), f"Date: {order.created_at.strftime('%d-%m-%Y %H:%M')}")

    # Bill To
    p.setFont("Helvetica-Bold", 11)
    p.drawString(30*mm, (height - 72*mm), "Bill To:")
    p.setFont("Helvetica", 10)
    p.drawString(30*mm, (height - 78*mm), order.name)
    p.drawString(30*mm, (height - 83*mm), order.address)
    p.drawString(30*mm, (height - 88*mm), f"{order.city} - {order.pincode}")

    # Table Header
    y = height - 100*mm
    p.setFont("Helvetica-Bold", 10)
    p.drawString(30*mm, y, "Item")
    p.drawString(110*mm, y, "Qty")
    p.drawString(130*mm, y, "Price")
    p.drawString(160*mm, y, "Total")
    p.line(25*mm, y-2, 190*mm, y-2)

    # Items
    p.setFont("Helvetica", 10)
    y -= 8
    for it in order.items.all():
        p.drawString(30*mm, y, it.product.name[:35])
        p.drawRightString(120*mm, y, str(it.qty))
        p.drawRightString(150*mm, y, f"₹ {it.price}")
        p.drawRightString(190*mm, y, f"₹ {it.line_total():.2f}")
        y -= 12

    # Totals
    y -= 10
    p.line(120*mm, y, 190*mm, y)
    y -= 14
    p.drawRightString(150*mm, y, "Subtotal:")
    p.drawRightString(190*mm, y, f"₹ {order.subtotal:.2f}")
    y -= 12
    p.drawRightString(150*mm, y, f"GST ({int(settings.GST_RATE*100)}%):")
    p.drawRightString(190*mm, y, f"₹ {order.gst_amount:.2f}")
    y -= 12
    p.setFont("Helvetica-Bold", 11)
    p.drawRightString(150*mm, y, "Total:")
    p.drawRightString(190*mm, y, f"₹ {order.total:.2f}")

    p.showPage()
    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
