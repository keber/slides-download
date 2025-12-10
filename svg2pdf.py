import os
import re
import base64
import requests
from bs4 import BeautifulSoup
import cairosvg

# Carpeta donde están los .svg
input_dir = "svg_slides"
output_pdf = "tmp.pdf"

# Carpeta temporal con SVGs ya embebidos
temp_dir = "svg_embebidos"
os.makedirs(temp_dir, exist_ok=True)

# Función para incrustar imágenes externas en base64 dentro del SVG
def embed_images_in_svg(svg_content):
    soup = BeautifulSoup(svg_content, "xml")
    for image_tag in soup.find_all("image"):
        href = image_tag.get("xlink:href") or image_tag.get("href")
        if href and href.startswith("http"):
            try:
                img_data = requests.get(href).content
                mime = "image/png" if ".png" in href else "image/jpeg"
                b64_data = base64.b64encode(img_data).decode("utf-8")
                image_tag["xlink:href"] = f"data:{mime};base64,{b64_data}"
            except Exception as e:
                print(f"Error al descargar {href}: {e}")
    return str(soup)

# Procesar todos los SVGs
svg_files = sorted(f for f in os.listdir(input_dir) if f.endswith(".svg"))
pdf_pages = []

for svg_file in svg_files:
    path_in = os.path.join(input_dir, svg_file)
    with open(path_in, "r", encoding="utf-8") as f:
        svg_content = f.read()

    svg_embebido = embed_images_in_svg(svg_content)
    
    # Guardar SVG embebido temporal
    path_temp = os.path.join(temp_dir, svg_file)
    with open(path_temp, "w", encoding="utf-8") as f:
        f.write(svg_embebido)

    # Convertir a PDF como bytes
    pdf_bytes = cairosvg.svg2pdf(bytestring=svg_embebido.encode("utf-8"))
    pdf_pages.append(pdf_bytes)

# Combinar PDFs en un solo archivo final
from PyPDF2 import PdfMerger
from io import BytesIO

merger = PdfMerger()
for page_bytes in pdf_pages:
    merger.append(BytesIO(page_bytes))

with open(output_pdf, "wb") as f:
    merger.write(f)

print(f"✅ PDF intermedio generado: {output_pdf}")
