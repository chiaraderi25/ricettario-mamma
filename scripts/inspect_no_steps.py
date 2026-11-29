import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

check_titles = ['CRECKERS AI SEMI', 'CROSTATA MORBIDA SU STAMPO FURBO', 'FROLLA PER CROSTATA CON AGAVE', 'BISCOTTI AL LATTE', 'BISCOTTI AL VINO', 'BISCOTTI TIPO “PAN DI STELLE”', 'PANE RUSTICO', 'TORTA DI MELE E NOCI']

current_recipe = ""
target_lines = {t: [] for t in check_titles}

for p in doc.paragraphs[140:]:
    text = p.text.strip()
    if p.style.name == 'Heading 2':
        current_recipe = text
    elif current_recipe in check_titles and text:
        target_lines[current_recipe].append((p.style.name, text))

for t, lines in target_lines.items():
    print("="*60)
    print("TITLE:", t)
    for style, line in lines:
        print(f"  [{style}] {line}")
