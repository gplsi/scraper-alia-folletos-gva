import os
import pymupdf4llm
import urllib.parse
import re

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))

    input_folder = os.path.join(base_dir, "Folletos")
    output_root = os.path.join(input_folder, "md")

    os.makedirs(output_root, exist_ok=True)

    # Recorrer todos los PDFs
    for filename in os.listdir(input_folder):
        if not filename.lower().endswith(".pdf"):
            continue

        pdf_path = os.path.join(input_folder, filename)
        base_name = os.path.splitext(filename)[0]

        print(f"Procesando: {filename}")

        # Crear carpeta del folleto
        folleto_dir = os.path.join(output_root, base_name)
        imgs_dir = os.path.join(folleto_dir, "imgs")

        os.makedirs(folleto_dir, exist_ok=True)
        os.makedirs(imgs_dir, exist_ok=True)

        # Convertir PDF a Markdown + imágenes
        md_text = pymupdf4llm.to_markdown(
            pdf_path,
            write_images=True,
            image_path=imgs_dir,
            image_format="png",
            dpi=400
        )

        # Buscar rutas de imágenes en el Markdown
        image_paths_in_md = re.findall(r'!\[.*?\]\((.*?)\)', md_text)

        final_md_text = md_text

        # Renombrar imágenes
        for i, old_path in enumerate(image_paths_in_md, start=1):
            old_path = old_path.replace("\\", "/")

            new_name = f"{base_name}_{i}.png"
            new_path = os.path.join(imgs_dir, new_name)

            if os.path.exists(old_path):
                os.rename(old_path, new_path)
            else:
                old_file = os.path.basename(old_path)
                possible_path = os.path.join(imgs_dir, old_file)
                if os.path.exists(possible_path):
                    os.rename(possible_path, new_path)
                else:
                    print(f"⚠️ No se encontró la imagen: {old_path}")
                    continue

            # Ruta relativa para Markdown
            relative_path = f"imgs/{new_name}"
            encoded_path = urllib.parse.quote(relative_path)

            final_md_text = final_md_text.replace(old_path, encoded_path)

        # Guardar Markdown
        md_output_path = os.path.join(folleto_dir, f"{base_name}.md")
        with open(md_output_path, "w", encoding="utf-8") as f:
            f.write(final_md_text)

        print(f"✅ {filename} convertido correctamente")

    print("\n🎉 Todos los folletos convertidos a Markdown con imágenes ordenadas.")