import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

print("Paragraphs 0 to 15:")
for i in range(15):
    p = doc.paragraphs[i]
    print(f"P{i}: '{p.text}' (style: {p.style.name})")

# Check headers and footers
for s in doc.sections:
    print("Section header:", [p.text for p in s.header.paragraphs if p.text.strip()])
    print("Section footer:", [p.text for p in s.footer.paragraphs if p.text.strip()])
