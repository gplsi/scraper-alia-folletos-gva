import os
import fitz  # PyMuPDF
import pytesseract
from langdetect import detect
from PIL import Image
import io

def ocr_page(page):
    """Extraer texto de una página con OCR."""
    pix = page.get_pixmap()
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    return pytesseract.image_to_string(img, lang="spa+cat")  # español + catalán


def extraer_por_secciones(pdf_path, skip_pages=2):
    doc = fitz.open(pdf_path)
    introduccion = []
    secciones = {}
    seccion_actual = None

    # Detectar tamaño estándar (para descartar mapas)
    tamaños = [doc[i].rect for i in range(skip_pages, len(doc) - 1)]
    tamaño_base = max(set(tamaños), key=tamaños.count) if tamaños else doc[0].rect

    for i, page in enumerate(doc):
        if i < skip_pages:
            continue  # saltar primeras páginas

        if page.rect != tamaño_base:
            continue  # descartar mapas

        # Intentar texto normal
        text_dict = page.get_text("dict")
        page_text = page.get_text().strip()

        # Si no hay texto, usar OCR
        if not page_text:
            page_text = ocr_page(page)

        # Si usamos dict, intentamos detectar estilos
        blocks = text_dict.get("blocks", []) if text_dict else []

        if blocks:
            for b in blocks:
                if "lines" not in b:
                    continue
                for l in b["lines"]:
                    for s in l["spans"]:
                        contenido = s["text"].strip()
                        if not contenido:
                            continue

                        # Detectar secciones por estilo
                        if contenido.isupper() and (s["size"] > 12 or s["color"] == 16777215):
                            seccion_actual = contenido
                            if seccion_actual not in secciones:
                                secciones[seccion_actual] = []
                        else:
                            if seccion_actual is None:
                                introduccion.append(contenido)
                            else:
                                secciones[seccion_actual].append(contenido)
        else:
            # Si no hay bloques → usar OCR para buscar secciones
            for line in page_text.splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.isupper() and len(line) > 3:  # título en OCR
                    seccion_actual = line
                    if seccion_actual not in secciones:
                        secciones[seccion_actual] = []
                else:
                    if seccion_actual is None:
                        introduccion.append(line)
                    else:
                        secciones[seccion_actual].append(line)

    return introduccion, secciones


def procesar_folletos(base_folder="."):
    pdf_folder = os.path.join(base_folder)
    for file in os.listdir(pdf_folder):
        if file.lower().endswith(".pdf"):
            pdf_path = os.path.join(pdf_folder, file)
            print(f"📄 Procesando: {file}")

            introduccion, secciones = extraer_por_secciones(pdf_path)

            # Detectar idioma
            texto_muestra = " ".join(introduccion[:200])
            try:
                idioma = detect(texto_muestra)
            except:
                idioma = "es"

            if idioma == "es":
                lang_folder = os.path.join(base_folder, "plain", "es")
            elif idioma == "ca":
                lang_folder = os.path.join(base_folder, "plain", "va")
            else:
                lang_folder = os.path.join(base_folder, "plain", "otros")

            # Crear carpetas
            desc_folder = os.path.join(lang_folder, "descripcion")
            meta_folder = os.path.join(lang_folder, "metadatos")
            os.makedirs(desc_folder, exist_ok=True)
            os.makedirs(meta_folder, exist_ok=True)

            # Guardar con mismo nombre que el PDF
            base_name = os.path.splitext(file)[0]

            desc_path = os.path.join(desc_folder, f"{base_name}.txt")
            with open(desc_path, "w", encoding="utf-8") as f:
                f.write("\n".join(introduccion))

            meta_path = os.path.join(meta_folder, f"{base_name}.txt")
            with open(meta_path, "w", encoding="utf-8") as f:
                for nombre, contenidos in secciones.items():
                    f.write(f"\n===== {nombre} =====\n")
                    f.write("\n".join(contenidos))
                    f.write("\n")

            print(f"✅ Guardado en: {desc_path} y {meta_path}")


if __name__ == "__main__":
    procesar_folletos(".")
