from reportlab.pdfgen import canvas

pdf = canvas.Canvas("test.pdf")

pdf.drawString(100, 750, "Hello! ReportLab is working.")

pdf.save()

print("PDF created successfully!")