import os
import re
import requests
from bs4 import BeautifulSoup
import codecs
import html
import argparse
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# URL de presentación publicada
#url = "https://docs.google.com/presentation/d/e/2PACX-1vT75LhYA-URzbtz-jJEcvv1JD6ffcGGggVAiTHOVbBHlIQ57jMfCPpl62uMvM_tKT0F2D3XdffO89sp/pubembed?start=false&loop=false&delayms=3000&slide=id.g34c7e55bdf0_0_0"
parser = argparse.ArgumentParser(description="Descarga y convierte slides SVG desde una presentación embebida de Google Slides.")
parser.add_argument("url", help="URL de la presentación de Google Slides")
args = parser.parse_args()

url = args.url


# Carpeta de salida
output_dir = "svg_slides"
os.makedirs(output_dir, exist_ok=True)

# Obtener HTML
res = requests.get(url)
html_text = res.text

# Buscar cadenas SK_svgData
pattern = re.compile(r"SK_svgData\s*=\s*'([^']+)';")
matches = pattern.findall(html_text)

n_svg = 0

if not matches:
    print("No se encontraron datos SVG.")
else:
    for idx, raw in enumerate(matches, 1):
        # Paso 1: decodificar secuencias \xNN
        decoded_bytes = codecs.decode(raw, 'unicode_escape')

        # Paso 2: reemplazar \/ por /
        decoded_clean = decoded_bytes.replace('\\/', '/')

        # Paso 3: des-escape de entidades HTML como &quot;, etc.
        svg_final = html.unescape(decoded_clean)

        # Guardar archivo .svg
        path = os.path.join(output_dir, f"slide_{idx:02}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg_final)
            n_svg = n_svg + 1
        #print(f"✅ Guardado SVG válido: {path}")
    print(f"{n_svg} svgs.")
