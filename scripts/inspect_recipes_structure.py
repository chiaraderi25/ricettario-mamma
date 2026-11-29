import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

# Let's inspect paragraphs from 144 to 250
for i in range(144, 250):
    p = doc.paragraphs[i]
    t = p.text.strip()
    if t:
        print(f"P{i} [{p.style.name}]: {t[:100]}")
