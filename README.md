# 📄 AVL Folletos Scraper
Este repositorio contiene dos scripts en Python para la descarga y procesamiento de folletos desde la web de la [Acadèmia Valenciana de la Llengua](https://www.avl.gva.es/publicacions/#). También añade un conversor de PDF a Markdown.

El sistema está dividido en dos fases:

1. Scraping de PDFs desde la web
2. Procesamiento y extracción de contenido desde PDF

## 📦 1. Scraper de folletos (Playwright + Requests)
### 🎯 Objetivo

Descargar automáticamente folletos en PDF desde el portal oficial.

### ⚙️ Tecnologías

- `Playwright` (navegación dinámica)
- `requests`
- `urllib`
- `os`

### 🚀 Funcionamiento

1. Accede a la página:
```
https://www.avl.gva.es/publicacions/
```
2. Hace click en el botón de carga de contenido
3. Extrae todos los elementos:
```
.facetwp-template .facetwp-post
```
4. Entra en cada ficha
5. Localiza el botón de descarga PDF
6. Descarga el archivo

### 📁 Estructura de salida

```
Folletos/
    archivo1.pdf
    archivo2.pdf
```

### 🧠 Características

- Evita descargas duplicadas
- Navegación automática con browser headless
- Resolución dinámica de enlaces PDF
- Descarga masiva controlada

## 📄 2. Procesador de PDFs (PyMuPDF + OCR)
### 🎯 Objetivo

Extraer texto estructurado de los PDFs descargados. Separandolos por idioma, además de separar la descripción de la localidad del follero y los metadatos que estos contienen ("toponímia", "elements físics", "presència humana", "paratges",
        "hidrografia", "camí", "camins", "font", "barranc", "lloma", "partides", etc...)

### ⚙️ Tecnologías
- `PyMuPDF (fitz)`
- `pytesseract (OCR)`
- `Pillow (PIL)`
- `langdetect`

### 🧠 Flujo del procesamiento

#### 1. Apertura del PDF

```
fitz.open(pdf_path)
```

#### 2. Extracción de texto
Se intenta primero:
- Texto digital (get_text())
Si falla:
- OCR con Tesseract

#### 3. OCR de páginas escaneadas
```
pytesseract.image_to_string(img, lang="spa+cat")
```

#### 4. Detección de estructura
- Introducción
- Secciones (detectadas por mayúsculas y estilo)
- Metadatos

### 5. Filtrado de páginas y detección de idioma
- Se ignoran mapas o páginas con tamaño distinto
- Se saltan las primeras páginas (skip_pages=2)
- Idiomas soportados:
  - español → es
  - valenciano → va

### 📁 Estructura de salida

```
plain/
├── es/
│   ├── descripcion/
│   └── metadatos/
│
└── va/
    ├── descripcion/
    └── metadatos/
```

## 💰 Financiación

Este recurso está financiado por el Ministerio para la Transformación Digital y de la Función Pública — Financiado por la UE – NextGenerationEU, en el marco del proyecto Desarrollo de Modelos ALIA.

## 🙏 Agradecimientos

Expresamos nuestro agradecimiento a todas las personas e instituciones que han contribuido al desarrollo de este recurso.

Agradecimientos especiales a:

[Proveedores de datos]

[Proveedores de soporte tecnológico]

Asimismo, reconocemos las contribuciones financieras, científicas y técnicas del Ministerio para la Transformación Digital y de la Función Pública – Financiado por la UE – NextGenerationEU dentro del marco del proyecto Desarrollo de Modelos ALIA.

## 📚 Referencia

Por favor, cita este conjunto de datos usando la siguiente entrada BibTeX:

```
@misc{scraper_alia_folletos_avl_2026,
  author       = {Espinosa Zaragoza, Sergio and Sep{\'u}lveda Torres, Robiert and Mu{\~n}oz Guillena, Rafael and Consuegra-Ayala, Juan Pablo},
  title        = {ALIA_Folletos AVL Scraper}, 
  year         = {2026},
  institution  = {Language and Information Systems Group (GPLSI) and Centro de Inteligencia Digital (CENID), University of Alicante (UA)},
  howpublished = {\url{https://github.com/gplsi/scraper-folletos-avl}}
}
```

## ⚠️ Aviso Legal

Este recurso puede contener sesgos o artefactos no intencionados.
Cualquier tercero que utilice o implemente sistemas basados en este recurso es el único responsable de garantizar un uso conforme, seguro y ético, incluyendo el cumplimiento de las normativas relevantes en materia de IA y protección de datos.
