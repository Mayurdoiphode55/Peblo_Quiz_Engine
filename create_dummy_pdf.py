from reportlab.pdfgen import canvas

c = canvas.Canvas("dummy.pdf")
c.drawString(100, 750, "Peblo Quiz Engine Dummy Content.")
c.drawString(100, 730, "This is a test document to verify the PDF extraction logic. It contains multiple words and sentences.")
c.drawString(100, 710, "We will use this to see how the text is chunked into smaller pieces.")
c.drawString(100, 690, "A chunk is just a string of words. Let's add enough words to make at least two chunks if we set the limit low.")
c.save()
print("dummy.pdf created.")
