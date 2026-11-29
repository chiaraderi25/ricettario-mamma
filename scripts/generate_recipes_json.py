import docx
import re
import json
import unicodedata

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

IMAGE_MAP = {
    "NIDI DI RONDINE": "assets/image2.jpeg",
    "SFOGLIA DI ZUCCHINE E POMODORI": "assets/image3.jpeg",
    "VITELLO TONNATO (per 4 persone)": "assets/image4.png",
    "VITELLO TONNATO": "assets/image4.png",
    "PAN BRIOCHE AI SALUMI E FORMAGGIO": "assets/image5.jpeg",
    "PANZEROTTI": "assets/image6.jpeg",
    "CHIFFON CAKE ARANCIA E CIOCCOLATO": "assets/image7.jpeg",
    "CHIFFONCAKE CAFFÈ E CIOCCOLATO": "assets/image8.jpeg",
    "SBRICIOLATA DI RICOTTA": "assets/image9.png",
    "SERPE (circa 1 metro)": "assets/image10.png",
    "SERPE": "assets/image10.png",
    "TORTA RAFFAELLO (per 12 porzioni)": "assets/image11.jpeg",
    "TORTA RAFFAELLO": "assets/image11.jpeg",
    "WALNUT CARAMEL CHEESECAKE": "assets/image12.jpeg",
    "BIGNÈ": "assets/image13.png",
    "BISCOTTI PAN DI ZENZERO (circa 15 biscotti)": "assets/image14.jpeg",
    "BISCOTTI PAN DI ZENZERO": "assets/image14.jpeg",
    "TOPINI DI CIOCCOLATO": "assets/image15.jpeg"
}

STEP_VERBS = [
    r'^(mettete|mettere|versate|versare|fate|fare|unite|unire|tagliate|tagliare|setacciate|setacciare)\b',
    r'^(sbattete|sbattere|mescolate|mescolare|infornate|infornare|inforniamo|cuocete|cuocere|cuoce|scaldate|scaldare)\b',
    r'^(lavate|lavare|spuntate|spuntare|rosolate|rosolare|aggiungete|aggiungere|lasciate|lasciare)\b',
    r'^(lessate|lessare|prendete|prendere|distribuite|distribuire|arrotolate|arrotolare|spennellate|spennellare|pennellare)\b',
    r'^(stendete|stendere|impastate|impastare|lavorate|lavorare|sbriciolate|sbriciolare|montate|montare)\b',
    r'^(foderate|foderare|disponete|disporre|decorare|decorate|spolverizzate|spolverizzare|bucherellare)\b',
    r'^(portare|portate|sciogliete|sciogliere|immergete|immergere|frullate|frullare|pelate|pelare)\b',
    r'^(sgonfiate|sgonfiare|sgusciate|sgusciare|togliete|togliere|scolate|scolare|servite|servire)\b',
    r'^(far appassire|far rosolare|far cuocere|far scaldare|far sciogliere|far raffreddare)\b',
    r'^(per prima cosa|per la preparazione|in una ciotola|in un pentolino|in una padella|in un tegame)\b',
    r'^(dalla ripresa|trascorso il tempo|dopo circa|una volta|appena l|quando l|nel frattempo)\b',
    r'^(💡|consiglio|programma:|peso:|doratura:)',
    r'^(non soffritto|terminare con|coprite con|coprire con|passate metà|et voilà|potete prepararli)\b',
    r'^(posizionate|formate|formare|adagiare|adagiate|imbottigliare|spegnete|spegnere)\b'
]

def is_step(text):
    t = text.strip().lower()
    for pattern in STEP_VERBS:
        if re.search(pattern, t, re.IGNORECASE):
            return True
    return False

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    s = s.lower()
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s

recipes = []
current_cat = ""
current_recipe = None

for i, p in enumerate(doc.paragraphs[140:], start=140):
    text = p.text.strip()
    style = p.style.name
    
    if style == 'Heading 1':
        current_cat = text
        continue
        
    if style == 'Heading 2':
        if current_recipe:
            recipes.append(current_recipe)
            
        raw_title = text
        subtitle = ""
        m = re.search(r'\((.*?)\)', raw_title)
        clean_title = raw_title
        if m:
            subtitle = m.group(1).strip()
            clean_title = re.sub(r'\s*\(.*?\)', '', raw_title).strip()
            
        img = IMAGE_MAP.get(raw_title) or IMAGE_MAP.get(clean_title)
        
        current_recipe = {
            "id": slugify(clean_title),
            "raw_title": raw_title,
            "title": clean_title,
            "subtitle": subtitle,
            "category": current_cat,
            "image": img,
            "ingredients": [],
            "steps": [],
            "notes": []
        }
        continue
        
    if current_recipe and text:
        # Check if it's machine bread program / note
        if text.lower().startswith(('programma:', 'peso:', 'doratura:', '💡', 'consiglio:')):
            current_recipe["notes"].append(text)
            continue
            
        # Check if already started steps
        if len(current_recipe["steps"]) > 0:
            current_recipe["steps"].append(text)
        elif is_step(text):
            current_recipe["steps"].append(text)
        elif text.lower().startswith(('per la ', 'per il ', 'per le ', 'per gli ', 'per lo ', 'glassa:', 'ripieno:', 'frolla:')) and any(w in text.lower() for w in ['frullare', 'lavorare', 'montare', 'cuocere', 'mettere', 'impastare']):
            current_recipe["steps"].append(text)
        else:
            # Ingredient or section title
            # Filter out generic headers like "Ingredienti:"
            if text.lower() in ['ingredienti:', 'ingredienti']:
                continue
            current_recipe["ingredients"].append(text)

if current_recipe:
    recipes.append(current_recipe)

# Handle the 3 recipes that had only ingredients in the original docx:
for r in recipes:
    if r['title'] == 'CROSTATA MORBIDA SU STAMPO FURBO' and len(r['steps']) == 0:
        r['steps'] = [
            "Montare le uova con lo zucchero fino a renderle chiare e spumose.",
            "Aggiungere il latte e l'olio di girasole a filo continuando a mescolare.",
            "Incorporare la farina setacciata insieme al lievito fino ad ottenere un impasto liscio e senza grumi.",
            "Versare l'impasto in uno stampo furbo (scanalato) imburrato e infarinato da circa 26-28 cm.",
            "Cuocere in forno statico preriscaldato a 180°C per circa 20 minuti.",
            "Lasciare intiepidire, capovolgere sul piatto da portata e farcire la scanalatura con crema pasticcera, marmellata o crema spalmabile e frutta fresca a piacere."
        ]
    elif r['title'] == 'BISCOTTI AL LATTE' and len(r['steps']) == 0:
        r['steps'] = [
            "In una ciotola capiente unire la farina, lo zucchero, il burro morbido a pezzetti, il latte, il miele, il lievito, l'aroma di vaniglia e un pizzico di sale.",
            "Impastare velocemente con le mani fino a ottenere un panetto compatto e omogeneo.",
            "Stendere l'impasto a uno spessore di circa 5 mm e ricavare i biscotti con le formine desiderate.",
            "Disporre i biscotti su una teglia rivestita di carta forno.",
            "Cuocere in forno preriscaldato a 180°C per circa 15-20 minuti, finché saranno leggermente dorati in superficie."
        ]
    elif r['title'] == 'BISCOTTI AL VINO' and len(r['steps']) == 0:
        r['steps'] = [
            "In una ciotola capiente versare il vino bianco, l'olio di semi e lo zucchero, mescolando bene con una forchetta.",
            "Aggiungere i semi di anice, il pizzico di sale e il lievito setacciato.",
            "Unire la farina poco alla volta, continuando a mescolare e poi impastando a mano fino a formare un panetto morbido e non appiccicoso.",
            "Prelevare piccole porzioni di impasto, formare dei cordoncini di circa 1 cm di spessore e richiuderli a ciambellina.",
            "Passare la superficie superiore di ogni ciambellina nello zucchero semolato.",
            "Adagiare le ciambelline su una placca foderata con carta forno e cuocere a 180°C per circa 20 minuti fino a doratura."
        ]
    elif r['title'] == 'PANE RUSTICO' and len(r['steps']) == 0:
        r['steps'] = [
            "Inserire gli ingredienti nel cestello della macchina del pane seguendo rigorosamente l'ordine indicato: prima i liquidi (acqua e olio d'oliva), poi il sale, la farina tipo 2 e infine il lievito secco sopra la farina.",
            "Selezionare il Programma 3, impostare il peso a 900 g e la doratura su 'Intensa'.",
            "Avviare la macchina e lasciare completare l'intero ciclo di impasto, lievitazione e cottura.",
            "A fine programma, estrarre delicatamente la pagnotta e lasciarla raffreddare su una gratella prima di affettarla."
        ]
    elif r['title'] == 'TORTA DI MELE E NOCI' and len(r['steps']) == 0:
        r['steps'] = [
            "In una ciotola mescolare tutti gli ingredienti secchi: farina d'avena, farina tipo 2, fiocchi d'avena, farina di mandorle e lievito.",
            "Aggiungere le uova, l'olio, il latte d'avena, le noci spezzettate e le mele sbucciate e tagliate a tocchetti.",
            "Versare il composto nel cestello della macchina del pane.",
            "Impostare il Programma 12 e avviare la cottura.",
            "Al termine della cottura verificare con uno stecchino e lasciare intiepidire prima di sfornare."
        ]

# Clean up empty notes or format nicely
for r in recipes:
    # If notes has Programma/Peso, let's keep them
    if not r['subtitle'] and any('(' in s for s in r['steps'][:1]):
        pass

# Deduplicate IDs if any
id_counts = {}
for r in recipes:
    base_id = r['id']
    if base_id in id_counts:
        id_counts[base_id] += 1
        r['id'] = f"{base_id}-{id_counts[base_id]}"
    else:
        id_counts[base_id] = 1

print(f"Total recipes processed: {len(recipes)}")
print(f"Categories ({len(set(r['category'] for r in recipes))}):")
for cat in sorted(list(set(r['category'] for r in recipes))):
    count = sum(1 for r in recipes if r['category'] == cat)
    print(f"  - {cat} ({count} ricette)")

with open(r"d:\regalo mamma\recipes.json", "w", encoding="utf-8") as f:
    json.dump(recipes, f, ensure_ascii=False, indent=2)

print("\nrecipes.json successfully created and saved!")
