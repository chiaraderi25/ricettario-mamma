import docx
import re
import json
import unicodedata

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

IMAGE_MAP = {
    "ORECCHIETTE": "assets/image2.jpeg",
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

# Patterns that strongly indicate a preparation step
STEP_PATTERNS = [
    r'^(per\s+(prima\s+cosa|la\s+preparazione|preparare|realizzare|fare|i\s+topini|il\s+risotto|le\s+lasagne|l\'impasto|la\s+pasta|la\s+glassa|la\s+farcia|la\s+crema)\b)',
    r'^(prima\s+di\s+tutto|innanzitutto|per\s+iniziare|cominciate|iniziate|iniziare)\b',
    r'^(il\s+giorno\s+(prima|precedente|della\s+cottura)|la\s+sera\s+prima)\b',
    r'^(in\s+(una|un)\s+(ciotola|pentola|pentolino|padella|tegame|teglia|pirofila|casseruola|mixer|boccale|recipiente|coppa|planetaria))\b',
    r'^(su\s+(una|un)\s+(spianatoia|piano|tagliere|placca))\b',
    r'^(dopo\s+(circa|aver)|trascorso|una\s+volta|appena|quando|nel\s+frattempo|infine|poi|quindi|successivamente|a\s+questo\s+punto|a\s+piacere\s+si)\b',
    r'^(non\s+soffritto|terminare\s+con|coprite|coprire|passate|passare|et\s+voilà|potete\s+prepararli|si\s+\w+)\b',
    r'\b(cuocere|cuocete|cuoce|cuociono|infornare|infornate|inforniamo|sfornare|sfornate)\b',
    r'\b(mescolare|mescolate|mescolando|amalgamare|amalgamate|sbattere|sbattete|montare|montate|frullare|frullate)\b',
    r'\b(impastare|impastate|impastando|lavorare|lavorate|lavorando|stendere|stendete|stendiamo|arrotolare|arrotolate)\b',
    r'\b(tagliamo|tagliare|tagliate|affettare|affettate|tritare|tritate|sbucciare|sbucciate|pelare|pelate|pulire|pulite|lavare|lavate|mondare|mondate|privare|privali)\b',
    r'\b(rosolare|rosolate|soffriggere|soffriggete|appassire|imbiondire|sfumare|sfumate|lessare|lessate|bollire|sbollentare|scolare|scolate)\b',
    r'\b(versare|versate|versiamo|aggiungere|aggiungete|aggiungiamo|unire|unite|uniamo|incorporare|incorporate|setacciare|setacciate|setaccia)\b',
    r'\b(mettere|mettete|mettiamo|porre|ponete|posizionare|posizionate|disporre|disponete|adagiare|adagiate|sistemare|sistemate|trasferire|trasferite)\b',
    r'\b(lasciare|lasciate|lasciar|far\s+(riposare|raffreddare|intiepidire|sciogliere|scaldare|cuocere|rosolare|appassire|evaporare|rassodare|lievitare))\b',
    r'\b(sciogliere|sciogliete|scaldare|scaldate|preriscaldare|preriscaldato|spennellare|spennellate|pennellare|farcire|farcite|spalmare|spalmate|ricoprire|ricoprite|decorare|decorate|spolverizzare|spolverizzate)\b',
    r'\b(foderare|foderate|imburrare|imburrate|oliare|oliate|infarinare|infarinate|bucherellare|bucherellate|sigillare|sigillate)\b',
    r'\b(togliere|togliete|eliminare|eliminate|rimuovere|rimuovete|servire|servite|gustare|conservare|imbottigliare)\b',
    r'\b(legare|legate|massaggiare|massaggiate|condire|condite|salare|salate|pepate|fiammeggiare)\b',
    r'\b(fate|fai|lavora|setaccia|versa|unisci|aggiungi|mescola|cuoci|inforna|lascia|metti|prendi|taglia|forma|stendi|copri|servi)\b',
]

# Phrases that look like verbs/words in ingredients and should NOT trigger step detection alone
INGREDIENT_EXCEPTIONS = [
    r'^(ingredienti|per\s+(la|il|le|gli|lo|i|l\')|frolla|ripieno|glassa|crema|base|farcitura|copertura|decorazione)\b',
]

def is_ingredient_heading(text):
    t = text.strip().lower()
    # Short heading like "Per la frolla:", "Ripieno", "Glassa", etc.
    if len(t) <= 60:
        if re.match(r'^(ingredienti(\s+per.*)?|per\s+(la|il|le|gli|lo|i|l\')[^:]*|frolla.*|ripieno.*|glassa.*|crema.*|base.*|farcitura.*|copertura.*|decorazione.*):?$', t):
            # Make sure it's not a step like "Per la pasta di nocciole: frullare..."
            if not any(w in t for w in ['frullare', 'lavorare', 'montare', 'cuocere', 'mettere', 'impastare', 'sciogliere', 'mescolare', 'versare']):
                return True
    return False

def is_step_line(text, style):
    t = text.strip()
    tl = t.lower()
    
    if is_ingredient_heading(t):
        return False
        
    # If it's a long sentence (> 95 chars), it's almost certainly a step
    if len(t) > 95:
        return True
        
    # Check explicit step patterns
    for pat in STEP_PATTERNS:
        if re.search(pat, tl, re.IGNORECASE):
            # Avoid false positives on short ingredient lines like "250 g di farina per dolci" or "1 uovo sbattuto" or "mandorle tostate" or "lievito"
            # Check if it starts with a quantity (digit or fraction or q.b.)
            if re.match(r'^(\d+|½|¼|¾|un\s|una\s|uno\s|q\.b\.)', tl) and len(t) < 85:
                # e.g., "1 uovo lesso (si può anche non mettere)" -> ingredient!
                # e.g., "300 g di farina (per fare...)" -> ingredient!
                if not re.search(r'\.\s+[A-Z]', t): # unless multiple sentences
                    return False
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
        tl = text.lower()
        # Notes / machine bread params
        if tl.startswith(('programma:', 'peso:', 'doratura:', '💡', 'consiglio:')):
            current_recipe["notes"].append(text)
            continue
            
        # Filter out generic "Ingredienti:" or "Ingredienti"
        if tl in ['ingredienti:', 'ingredienti']:
            continue
            
        if len(current_recipe["steps"]) > 0:
            current_recipe["steps"].append(text)
        elif is_step_line(text, style):
            current_recipe["steps"].append(text)
        else:
            current_recipe["ingredients"].append(text)

if current_recipe:
    recipes.append(current_recipe)

# Handle the 5 recipes that had no procedure text in the docx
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

# Deduplicate IDs
id_counts = {}
for r in recipes:
    base_id = r['id']
    if base_id in id_counts:
        id_counts[base_id] += 1
        r['id'] = f"{base_id}-{id_counts[base_id]}"
    else:
        id_counts[base_id] = 1

print(f"Total recipes: {len(recipes)}")
print("Checking for any remaining suspicious ingredients (>60 chars or period):")
for r in recipes:
    for idx, ing in enumerate(r['ingredients']):
        if len(ing) > 60 or ('.' in ing and not re.search(r'\bq\.b\.|\bgr\.|\bkg\.|\bml\.|\bmin\.|\bh\.|\bcirca\b', ing.lower())):
            print(f"  [{r['id']}] ing#{idx}: {ing}")

print("\nChecking for recipes with 0 ingredients or 0 steps:")
for r in recipes:
    if not r['ingredients'] or not r['steps']:
        print(f"  [{r['id']}] ings={len(r['ingredients'])}, steps={len(r['steps'])}")

print("\nChecking first step of every recipe if it looks like an ingredient (short & starts with digit):")
for r in recipes:
    if r['steps']:
        s0 = r['steps'][0]
        if len(s0) < 50 and re.match(r'^(\d+|½|¼|¾)', s0):
            print(f"  [{r['id']}] step#0: {s0}")
