# 🍋 Ricette di Fabiola — Ricettario di Famiglia (Mobile-First NFC)

Un sito web statico, elegante e responsive, progettato appositamente per essere associato a un **tag NFC** come regalo per la mamma.

## ✨ Caratteristiche Principali

- **Mobile-First & Touch-Friendly:** Progettato specificamente per smartphone con bottoni ampi, zero scroll orizzontale e massima leggibilità.
- **128 Ricette estratte al 100%:** Tutte le ricette suddivise nelle 8 categorie originali (Antipasti, Primi, Secondi, Lievitati, Dolci, Biscotti, Liquori, Macchina del Pane).
- **Lista Ingredienti Interattiva:** Ogni ingrediente ha una checkbox per essere spuntato durante la preparazione in cucina.
- **Navigazione con Hash (`#ricetta`):** Compatibile con il tasto "Indietro" o le gesture dello smartphone senza ricaricare la pagina.
- **Ricerca Istantanea & Filtro Categorie:** Cerca in tempo reale sia per nome della ricetta che per singoli ingredienti.
- **Schermo Sempre Attivo (Wake Lock API):** Un pulsante speciale permette di impedire al telefono di spegnersi mentre si cucina con le mani occupate.
- **I Miei Preferiti (Cuore):** Salvataggio locale delle ricette del cuore.
- **Tasto "Sorprendimi!":** Per scegliere una ricetta a caso quando non si sa cosa cucinare.
- **Regolazione Font (A- / A+):** Per ingrandire i passaggi e leggerli da lontano sul piano di lavoro.
- **Condivisione WhatsApp:** Per condividere facilmente le ricette in famiglia.

---

## 🎨 Personalizzazione Grafica (Figma / Canva)

Nella cartella `assets/`:
- `copertina.png`: È l'illustrazione iniziale. Puoi sostituirla in qualsiasi momento con una tua esportazione in formato PNG/JPG da Canva o Figma mantenendo lo stesso nome file.
- `favicon.svg`: Icona per la schermata home del telefono.

---

## 🚀 Pubblicazione su GitHub Pages

Segui questi passaggi da terminale (PowerShell o Git Bash) all'interno della cartella del progetto:

```bash
# 1. Inizializza il repository git
git init

# 2. Aggiungi tutti i file
git add .

# 3. Fai il primo commit
git commit -m "Ricettario di Fabiola - Versione iniziale per tag NFC"

# 4. Crea un nuovo repository vuoto su GitHub (es. 'ricettario-fabiola')
# Collega il repository remoto (sostituisci TUO-USERNAME e NOME-REPO):
git remote add origin https://github.com/TUO-USERNAME/NOME-REPO.git

# 5. Rinomina il ramo in main e fai il push
git branch -M main
git push -u origin main
```

### Attivare GitHub Pages:
1. Vai sul tuo repository su GitHub.
2. Clicca su **Settings** > **Pages** (nel menu a sinistra).
3. Sotto **Build and deployment** > **Source**, seleziona **Deploy from a branch**.
4. Seleziona il ramo `main` e la cartella `/ (root)`, poi clicca su **Save**.
5. Dopo circa 1-2 minuti, il tuo sito sarà online all'indirizzo:
   `https://TUO-USERNAME.github.io/NOME-REPO/`

---

## 🏷️ Scrittura sul Tag NFC

1. Scarica un'app gratuita per NFC sul tuo telefono (es. **NFC Tools** per iPhone o Android).
2. Seleziona **Scrivi** > **Aggiungi record** > **URL / Link**.
3. Incolla l'indirizzo del tuo sito GitHub Pages (`https://TUO-USERNAME.github.io/NOME-REPO/`).
4. Avvicina il tag NFC al retro del telefono per scriverlo.
5. Fatto! Chiunque avvicinerà il telefono al tag vedrà aprirsi all'istante il Ricettario di Fabiola!
