import asyncio
from playwright.sync_api import sync_playwright
import requests
from urllib.parse import urljoin
import os

# URL base de la página donde están los enlaces
BASE_URL = "https://www.avl.gva.es/publicacions/#"

# Carpeta para guardar los PDFs
DOWNLOAD_DIR = "Folletos"

def download_pdf(url):
    filename = url.rstrip("/").split("/")[-1] + ".pdf"
    path = os.path.join(DOWNLOAD_DIR, filename)
    if os.path.exists(path):
        print(f"🟡 Ya descargado: {filename}")
        return
    r = requests.get(url)
    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)
        print(f"✅ Descargado: {filename}")
    else:
        print(f"❌ Error {r.status_code} al descargar: {url}")

def scrape_and_download():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_timeout(1000)

        # Click en botón para mostrar listado
        button = page.query_selector(".elementor-button.elementor-button-link.elementor-size-xs")
        if button:
            button.click()
            page.wait_for_timeout(1000)
        else:
            print("❌ Botón no encontrado.")
            return

        # Obtener los bloques de cada entrada
        templates = page.query_selector_all(".facetwp-template")
        if len(templates) < 2:
            print("❌ No se encontró el contenido esperado en '.facetwp-template'")
            return

        posts = templates[1].query_selector_all(".facetwp-post")
        print(f"🔎 Encontrados {len(posts)} elementos")

        browser2 = p.chromium.launch(headless=True)
        page2 = browser2.new_page()

        for post in posts[6:257]:
            link = post.query_selector("a")
            href = link.get_attribute("href") if link else None
            if not href:
                continue

            # Navegar a la página individual del elemento
            page2.goto(href)
            page2.wait_for_timeout(1000)

            # Buscar botón de descarga del PDF
            pdf_button = page2.query_selector(".elementor-button.elementor-button-link.elementor-size-sm")
            if not pdf_button:
                print(f"⚠️ No se encontró PDF en {href}")
                continue

            pdf_href = pdf_button.get_attribute("href")
            pdf_url = urljoin(BASE_URL, pdf_href)
            download_pdf(pdf_url)

        browser.close()

if __name__ == "__main__":
    scrape_and_download()
