import zipfile
import os

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
assets_dir = r"d:\regalo mamma\assets"
os.makedirs(assets_dir, exist_ok=True)

with zipfile.ZipFile(doc_path, 'r') as z:
    for item in z.namelist():
        if item.startswith('word/media/'):
            filename = os.path.basename(item)
            target_path = os.path.join(assets_dir, filename)
            with open(target_path, 'wb') as f:
                f.write(z.read(item))
            print(f"Extracted {filename} ({os.path.getsize(target_path)} bytes)")

print("\nAll media extracted to assets/")
