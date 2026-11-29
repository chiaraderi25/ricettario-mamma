import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

toc_recipes = []
toc_categories = []

for p in doc.paragraphs:
    if p.style.name == 'toc 1':
        toc_categories.append(p.text.split('\t')[0].strip())
    elif p.style.name == 'toc 2':
        toc_recipes.append(p.text.split('\t')[0].strip())

h1_categories = []
h2_recipes = []

for p in doc.paragraphs[140:]:
    if p.style.name == 'Heading 1':
        h1_categories.append(p.text.strip())
    elif p.style.name == 'Heading 2':
        h2_recipes.append(p.text.strip())

print(f"TOC Categories ({len(toc_categories)}):", toc_categories)
print(f"H1 Categories ({len(h1_categories)}):", h1_categories)
print(f"\nTOC Recipes count: {len(toc_recipes)}")
print(f"H2 Recipes count: {len(h2_recipes)}")

# Check differences between TOC and H2
print("\nRecipes in TOC but not in H2:")
h2_set = set(h2_recipes)
for r in toc_recipes:
    if r not in h2_set:
        print("  TOC only:", r)

print("\nRecipes in H2 but not in TOC:")
toc_set = set(toc_recipes)
for r in h2_recipes:
    if r not in toc_set:
        print("  H2 only:", r)
