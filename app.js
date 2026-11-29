/**
 * RICETTARIO DI FABIOLA - MOBILE FIRST APP
 * Logica interattiva: Ricerca, Filtri, Preferiti, Routing Hash, 
 * Checkbox ingredienti, Wake Lock per la cucina.
 */

(function () {
  'use strict';

  // --- STATO DELL'APPLICAZIONE ---
  let recipes = [];
  let activeCategory = 'Tutte';
  let searchQuery = '';
  let onlyFavorites = false;
  let favorites = new Set();
  let wakeLock = null;
  let currentFontScale = 1.0;

  // Selettori DOM
  const elements = {
    heroSection: document.getElementById('heroSection'),
    searchFilterSection: document.getElementById('searchFilterSection'),
    searchInput: document.getElementById('searchInput'),
    searchClearBtn: document.getElementById('searchClearBtn'),
    categoriesNav: document.getElementById('categoriesNav'),
    recipesList: document.getElementById('recipesList'),
    recipesCount: document.getElementById('recipesCount'),
    btnFilterFav: document.getElementById('btnFilterFav'),
    btnRandom: document.getElementById('btnRandom'),
    emptyState: document.getElementById('emptyState'),
    recipeDetailView: document.getElementById('recipeDetailView'),
    detailContainer: document.getElementById('detailContainer'),
    btnBackTop: document.getElementById('btnBackTop'),
    btnBackBottom: document.getElementById('btnBackBottom'),
    btnDetailFav: document.getElementById('btnDetailFav'),
    btnDetailShare: document.getElementById('btnDetailShare'),
    btnWakeLock: document.getElementById('btnWakeLock'),
    btnFontDec: document.getElementById('btnFontDec'),
    btnFontInc: document.getElementById('btnFontInc'),
    toast: document.getElementById('toast')
  };

  // --- INIZIALIZZAZIONE ---
  function init() {
    loadFavorites();
    loadRecipesData();
    setupEventListeners();
    setupRouting();
  }

  // Carica i dati delle ricette
  function loadRecipesData() {
    if (typeof RECIPES_DATA !== 'undefined' && Array.isArray(RECIPES_DATA)) {
      recipes = RECIPES_DATA;
      populateCategories();
      renderRecipes();
      handleHashNavigation();
    } else {
      // Fallback a fetch se non disponibile la variabile globale
      fetch('recipes.json')
        .then(res => res.json())
        .then(data => {
          recipes = data;
          populateCategories();
          renderRecipes();
          handleHashNavigation();
        })
        .catch(err => {
          console.error("Errore nel caricamento delle ricette:", err);
          elements.recipesList.innerHTML = `
            <div class="empty-state">
              <div class="empty-state-icon">⚠️</div>
              <h3 class="empty-state-title">Impossibile caricare le ricette</h3>
              <p class="empty-state-desc">Ricarica la pagina o verifica la connessione.</p>
            </div>
          `;
        });
    }
  }

  // --- GESTIONE PREFERITI ---
  function loadFavorites() {
    try {
      const saved = localStorage.getItem('fabiola_ricette_fav');
      if (saved) {
        favorites = new Set(JSON.parse(saved));
      }
    } catch (e) {
      console.warn("LocalStorage non accessibile:", e);
    }
  }

  function saveFavorites() {
    try {
      localStorage.setItem('fabiola_ricette_fav', JSON.stringify(Array.from(favorites)));
    } catch (e) {
      console.warn("Impossibile salvare i preferiti:", e);
    }
  }

  function toggleFavorite(id, e) {
    if (e) {
      e.stopPropagation();
      e.preventDefault();
    }
    if (favorites.has(id)) {
      favorites.delete(id);
      showToast('Rimossa dai preferiti');
    } else {
      favorites.add(id);
      showToast('Aggiunta ai preferiti! ❤️');
    }
    saveFavorites();
    updateFavoriteButtons();
    if (onlyFavorites) {
      renderRecipes();
    }
  }

  function updateFavoriteButtons() {
    // Aggiorna pulsante nella vista dettaglio
    const currentId = window.location.hash.replace('#', '');
    if (elements.btnDetailFav) {
      if (favorites.has(currentId)) {
        elements.btnDetailFav.classList.add('active');
        elements.btnDetailFav.innerHTML = getHeartIcon(true);
      } else {
        elements.btnDetailFav.classList.remove('active');
        elements.btnDetailFav.innerHTML = getHeartIcon(false);
      }
    }

    // Aggiorna pulsante filtro preferiti in Hero
    if (elements.btnFilterFav) {
      if (onlyFavorites) {
        elements.btnFilterFav.classList.add('active');
      } else {
        elements.btnFilterFav.classList.remove('active');
      }
    }

    // Aggiorna card nell'elenco
    document.querySelectorAll('.btn-card-fav').forEach(btn => {
      const id = btn.getAttribute('data-id');
      if (favorites.has(id)) {
        btn.classList.add('active');
        btn.innerHTML = getHeartIcon(true);
      } else {
        btn.classList.remove('active');
        btn.innerHTML = getHeartIcon(false);
      }
    });
  }

  // --- CATEGORIE ---
  function populateCategories() {
    const cats = ['Tutte'];
    const catCounts = { 'Tutte': recipes.length };

    recipes.forEach(r => {
      if (!catCounts[r.category]) {
        catCounts[r.category] = 0;
        cats.push(r.category);
      }
      catCounts[r.category]++;
    });

    elements.categoriesNav.innerHTML = '';
    cats.forEach(cat => {
      const pill = document.createElement('button');
      pill.type = 'button';
      pill.className = `category-pill ${cat === activeCategory ? 'active' : ''}`;
      pill.textContent = cat === 'Tutte' ? `Tutte (${catCounts[cat]})` : `${cat} (${catCounts[cat]})`;
      pill.addEventListener('click', () => {
        activeCategory = cat;
        document.querySelectorAll('.category-pill').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        renderRecipes();
        // Scroll leggero per centrare
        pill.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
      });
      elements.categoriesNav.appendChild(pill);
    });
  }

  // --- FILTRO & RENDERING ELENCO RICETTE ---
  function getFilteredRecipes() {
    const q = searchQuery.trim().toLowerCase();
    return recipes.filter(r => {
      // Filtro categoria
      if (activeCategory !== 'Tutte' && r.category !== activeCategory) {
        return false;
      }
      // Filtro preferiti
      if (onlyFavorites && !favorites.has(r.id)) {
        return false;
      }
      // Filtro ricerca testuale
      if (q) {
        const titleMatch = r.title.toLowerCase().includes(q);
        const subMatch = (r.subtitle || '').toLowerCase().includes(q);
        const catMatch = r.category.toLowerCase().includes(q);
        const ingMatch = (r.ingredients || []).some(ing => ing.toLowerCase().includes(q));
        return titleMatch || subMatch || catMatch || ingMatch;
      }
      return true;
    });
  }

  function renderRecipes() {
    const filtered = getFilteredRecipes();
    elements.recipesList.innerHTML = '';

    // Aggiorna contatore
    const totalCount = filtered.length;
    if (searchQuery || onlyFavorites || activeCategory !== 'Tutte') {
      elements.recipesCount.textContent = `${totalCount} ${totalCount === 1 ? 'ricetta trovata' : 'ricette trovate'}`;
    } else {
      elements.recipesCount.textContent = `${totalCount} ricette di famiglia`;
    }

    if (totalCount === 0) {
      elements.emptyState.style.display = 'block';
      return;
    } else {
      elements.emptyState.style.display = 'none';
    }

    // Crea card per ogni ricetta
    filtered.forEach(recipe => {
      const card = document.createElement('a');
      card.href = `#${recipe.id}`;
      card.className = 'recipe-card';
      card.setAttribute('data-id', recipe.id);

      const isFav = favorites.has(recipe.id);

      // Immagine o icona elegante
      let imgHtml = '';
      if (recipe.image) {
        imgHtml = `<img class="recipe-card-thumb" src="${escapeHtml(recipe.image)}" alt="${escapeHtml(recipe.title)}" loading="lazy">`;
      } else {
        imgHtml = `
          <div class="recipe-card-thumb-placeholder">
            ${getCategoryIcon(recipe.category)}
          </div>
        `;
      }

      card.innerHTML = `
        ${imgHtml}
        <div class="recipe-card-content">
          <span class="recipe-card-cat">${escapeHtml(recipe.category)}</span>
          <h3 class="recipe-card-title">${escapeHtml(recipe.title)}</h3>
          ${recipe.subtitle ? `<p class="recipe-card-subtitle">${escapeHtml(recipe.subtitle)}</p>` : ''}
        </div>
        <div class="recipe-card-actions">
          <button type="button" class="btn-card-fav ${isFav ? 'active' : ''}" data-id="${recipe.id}" title="Aggiungi ai preferiti" aria-label="Preferiti">
            ${getHeartIcon(isFav)}
          </button>
          <svg class="card-chevron" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="9 18 15 12 9 6"></polyline>
          </svg>
        </div>
      `;

      // Event listener per il cuore sulla card (senza aprire la ricetta)
      const favBtn = card.querySelector('.btn-card-fav');
      favBtn.addEventListener('click', (e) => toggleFavorite(recipe.id, e));

      elements.recipesList.appendChild(card);
    });
  }

  // --- DETTAGLIO RICETTA ---
  function openRecipe(recipeId) {
    const recipe = recipes.find(r => r.id === recipeId);
    if (!recipe) {
      closeRecipeView();
      return;
    }

    // Stato checked degli ingredienti memorizzato
    const checkedKey = `checked_${recipe.id}`;
    let checkedItems = new Set();
    try {
      const savedChecks = localStorage.getItem(checkedKey);
      if (savedChecks) {
        checkedItems = new Set(JSON.parse(savedChecks));
      }
    } catch (e) { }

    // Genera HTML ingredienti con checkbox
    let ingredientsHtml = '';
    recipe.ingredients.forEach((ing, idx) => {
      const isSubheading = ing.toLowerCase().startsWith('per ') || 
                           ing.toLowerCase().startsWith('frolla') || 
                           ing.toLowerCase().startsWith('ripieno') || 
                           ing.toLowerCase().startsWith('glassa') ||
                           ing.toLowerCase().startsWith('crema') ||
                           ing.toLowerCase().startsWith('copertura') ||
                           ing.toLowerCase().startsWith('base');

      if (isSubheading && !ing.toLowerCase().includes('g di') && !ing.toLowerCase().includes('ml di')) {
        ingredientsHtml += `<div class="ingredient-subheading">${escapeHtml(ing)}</div>`;
      } else {
        const isChecked = checkedItems.has(idx);
        ingredientsHtml += `
          <li class="ingredient-item ${isChecked ? 'checked' : ''}" data-index="${idx}">
            <input type="checkbox" class="ingredient-checkbox" id="ing_${idx}" ${isChecked ? 'checked' : ''}>
            <label class="ingredient-text" for="ing_${idx}">${escapeHtml(ing)}</label>
          </li>
        `;
      }
    });

    // Genera HTML step procedimento
    let stepsHtml = '';
    recipe.steps.forEach((step, idx) => {
      const stepNum = String(idx + 1).padStart(2, '0');
      stepsHtml += `
        <div class="step-card">
          <div class="step-number">${stepNum}</div>
          <div class="step-body">${escapeHtml(step)}</div>
        </div>
      `;
    });

    // Se ci sono note / consigli
    let notesHtml = '';
    if (recipe.notes && recipe.notes.length > 0) {
      notesHtml = `
        <div class="notes-card">
          <div class="notes-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="16" x2="12" y2="12"></line>
              <line x1="12" y1="8" x2="12.01" y2="8"></line>
            </svg>
            Consigli & Note di Cottura
          </div>
          <div class="notes-content">
            ${recipe.notes.map(n => `<p>${escapeHtml(n)}</p>`).join('')}
          </div>
        </div>
      `;
    }

    // Immagine ricetta (se presente)
    let imgSection = '';
    if (recipe.image) {
      imgSection = `
        <div class="detail-img-container">
          <img src="${escapeHtml(recipe.image)}" alt="${escapeHtml(recipe.title)}" class="detail-img">
        </div>
      `;
    }

    // Servings badge
    let servingsBadge = '';
    if (recipe.subtitle) {
      servingsBadge = `
        <div class="detail-servings-badge">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
            <circle cx="9" cy="7" r="4"></circle>
            <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
          </svg>
          ${escapeHtml(recipe.subtitle)}
        </div>
      `;
    }

    // Inserisci contenuto nel DOM
    elements.detailContainer.innerHTML = `
      <div class="detail-content">
        <header class="detail-hero">
          <span class="detail-cat-pill">${escapeHtml(recipe.category)}</span>
          <h1 class="detail-title">${escapeHtml(recipe.title)}</h1>
          ${servingsBadge ? `<div class="detail-subtitle">${servingsBadge}</div>` : ''}
          ${imgSection}
        </header>

        <!-- Barra strumenti lettura & cucina -->
        <div class="recipe-tools-bar">
          <div class="tool-wake-info">
            <span>Dimensione testo:</span>
          </div>
          <div class="font-size-adjuster">
            <button type="button" class="btn-font-size" id="btnFontDecInner">A-</button>
            <button type="button" class="btn-font-size" id="btnFontIncInner">A+</button>
          </div>
        </div>

        <!-- Sezione Ingredienti -->
        <div class="detail-section-card">
          <div class="detail-section-header">
            <h2 class="detail-section-title">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--accent-terracotta)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
              </svg>
              Ingredienti
            </h2>
            <div class="section-quick-actions">
              <button type="button" class="btn-text-sm" id="btnCheckAll">Tutti</button>
              <button type="button" class="btn-text-sm" id="btnUncheckAll">Azzera</button>
            </div>
          </div>
          <ul class="ingredients-list" id="ingredientsList">
            ${ingredientsHtml}
          </ul>
        </div>

        <!-- Sezione Procedimento -->
        <div class="detail-section-card">
          <div class="detail-section-header">
            <h2 class="detail-section-title">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--accent-sage)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
              </svg>
              Procedimento
            </h2>
          </div>
          <div class="steps-list" id="stepsList">
            ${stepsHtml}
          </div>
          ${notesHtml}
        </div>

        <!-- Pulsante Torna alle Ricette in fondo -->
        <div class="detail-bottom-action">
          <button type="button" class="btn-back-bottom" id="btnBackBottomInner">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="19" y1="12" x2="5" y2="12"></line>
              <polyline points="12 19 5 12 12 5"></polyline>
            </svg>
            Torna all'indice delle ricette
          </button>
        </div>
      </div>
    `;

    // Mostra la vista
    elements.recipeDetailView.classList.add('active');
    document.body.style.overflow = 'hidden'; // Blocca scroll body dietro
    elements.recipeDetailView.scrollTop = 0;

    // Aggiorna pulsante cuore
    updateFavoriteButtons();

    // Gestione Checkbox interattivi
    const ingList = document.getElementById('ingredientsList');
    if (ingList) {
      ingList.querySelectorAll('.ingredient-item').forEach(item => {
        const checkbox = item.querySelector('.ingredient-checkbox');
        const idx = parseInt(item.getAttribute('data-index'), 10);

        item.addEventListener('click', (e) => {
          if (e.target !== checkbox) {
            checkbox.checked = !checkbox.checked;
          }
          if (checkbox.checked) {
            item.classList.add('checked');
            checkedItems.add(idx);
          } else {
            item.classList.remove('checked');
            checkedItems.delete(idx);
          }
          saveCheckedState(recipe.id, checkedItems);
        });
      });

      // Spunta tutti / Azzera
      const btnAll = document.getElementById('btnCheckAll');
      const btnNone = document.getElementById('btnUncheckAll');
      if (btnAll) {
        btnAll.addEventListener('click', () => {
          ingList.querySelectorAll('.ingredient-item').forEach(item => {
            const cb = item.querySelector('.ingredient-checkbox');
            const idx = parseInt(item.getAttribute('data-index'), 10);
            cb.checked = true;
            item.classList.add('checked');
            checkedItems.add(idx);
          });
          saveCheckedState(recipe.id, checkedItems);
        });
      }
      if (btnNone) {
        btnNone.addEventListener('click', () => {
          ingList.querySelectorAll('.ingredient-item').forEach(item => {
            const cb = item.querySelector('.ingredient-checkbox');
            cb.checked = false;
            item.classList.remove('checked');
          });
          checkedItems.clear();
          saveCheckedState(recipe.id, checkedItems);
        });
      }
    }

    // Pulsanti font size interni
    const decInner = document.getElementById('btnFontDecInner');
    const incInner = document.getElementById('btnFontIncInner');
    if (decInner) decInner.addEventListener('click', () => adjustFontSize(-0.1));
    if (incInner) incInner.addEventListener('click', () => adjustFontSize(0.1));

    // Pulsante indietro a fondo pagina
    const backBtm = document.getElementById('btnBackBottomInner');
    if (backBtm) {
      backBtm.addEventListener('click', () => {
        window.location.hash = '';
      });
    }
  }

  function saveCheckedState(recipeId, set) {
    try {
      localStorage.setItem(`checked_${recipeId}`, JSON.stringify(Array.from(set)));
    } catch (e) {}
  }

  function closeRecipeView() {
    elements.recipeDetailView.classList.remove('active');
    document.body.style.overflow = '';
  }

  // --- ROUTING HASH (#amatriciana) ---
  function setupRouting() {
    window.addEventListener('hashchange', handleHashNavigation);
    window.addEventListener('popstate', handleHashNavigation);
  }

  function handleHashNavigation() {
    const hash = window.location.hash.replace('#', '').trim();
    if (hash) {
      openRecipe(hash);
    } else {
      closeRecipeView();
    }
  }

  // --- WAKE LOCK API (Schermo sempre acceso mentre cucina) ---
  async function toggleWakeLock() {
    if (!('wakeLock' in navigator)) {
      showToast('Il tuo dispositivo non supporta il blocco schermo automatico');
      return;
    }

    try {
      if (wakeLock === null) {
        wakeLock = await navigator.wakeLock.request('screen');
        wakeLock.addEventListener('release', () => {
          wakeLock = null;
          updateWakeLockButton();
        });
        updateWakeLockButton();
        showToast('Schermo sempre attivo! ☀️');
      } else {
        await wakeLock.release();
        wakeLock = null;
        updateWakeLockButton();
        showToast('Schermo normale ripristinato');
      }
    } catch (err) {
      console.warn("WakeLock error:", err);
      showToast('Impossibile attivare blocco schermo');
    }
  }

  function updateWakeLockButton() {
    if (elements.btnWakeLock) {
      if (wakeLock !== null) {
        elements.btnWakeLock.classList.add('active');
        elements.btnWakeLock.title = 'Schermo sempre attivo: ACCESO';
      } else {
        elements.btnWakeLock.classList.remove('active');
        elements.btnWakeLock.title = 'Attiva schermo sempre acceso per cucinare';
      }
    }
  }

  // --- RIDIMENSIONAMENTO TESTO ---
  function adjustFontSize(delta) {
    currentFontScale = Math.min(1.4, Math.max(0.85, currentFontScale + delta));
    document.documentElement.style.setProperty('--step-font-scale', `${currentFontScale.toFixed(2)}rem`);
  }

  // --- CONDIVISIONE ---
  async function shareCurrentRecipe() {
    const currentId = window.location.hash.replace('#', '');
    const recipe = recipes.find(r => r.id === currentId);
    if (!recipe) return;

    const shareData = {
      title: `${recipe.title} - Ricette di Fabiola`,
      text: `Guarda la ricetta di "${recipe.title}" dal Ricettario di Fabiola!`,
      url: window.location.href
    };

    if (navigator.share) {
      try {
        await navigator.share(shareData);
      } catch (e) {
        // Ignora se l'utente annulla
      }
    } else {
      // Fallback: copia negli appunti
      try {
        await navigator.clipboard.writeText(window.location.href);
        showToast('Link ricetta copiato negli appunti! 📋');
      } catch (err) {
        showToast('Condivisione non supportata');
      }
    }
  }

  // --- RANDOM RECIPE (Sorprendimi!) ---
  function openRandomRecipe() {
    const pool = getFilteredRecipes();
    if (pool.length === 0) {
      showToast('Nessuna ricetta disponibile per questa selezione');
      return;
    }
    const randomIndex = Math.floor(Math.random() * pool.length);
    const chosen = pool[randomIndex];
    window.location.hash = `#${chosen.id}`;
    showToast(`Oggi prepariamo: ${chosen.title}! 🎲`);
  }

  // --- EVENT LISTENERS ---
  function setupEventListeners() {
    // Ricerca live
    elements.searchInput.addEventListener('input', (e) => {
      searchQuery = e.target.value;
      if (searchQuery.trim().length > 0) {
        elements.searchClearBtn.classList.add('visible');
      } else {
        elements.searchClearBtn.classList.remove('visible');
      }
      renderRecipes();
    });

    elements.searchClearBtn.addEventListener('click', () => {
      elements.searchInput.value = '';
      searchQuery = '';
      elements.searchClearBtn.classList.remove('visible');
      renderRecipes();
      elements.searchInput.focus();
    });

    // Pulsante filtro Preferiti in Header
    elements.btnFilterFav.addEventListener('click', () => {
      onlyFavorites = !onlyFavorites;
      updateFavoriteButtons();
      renderRecipes();
      if (onlyFavorites) {
        showToast('Mostro solo le tue ricette preferite ❤️');
      }
    });

    // Pulsante Sorprendimi
    elements.btnRandom.addEventListener('click', openRandomRecipe);

    // Pulsante Indietro Top
    elements.btnBackTop.addEventListener('click', () => {
      window.location.hash = '';
    });

    // Pulsante Cuore nella vista ricetta
    elements.btnDetailFav.addEventListener('click', (e) => {
      const currentId = window.location.hash.replace('#', '');
      toggleFavorite(currentId, e);
    });

    // Pulsante Condividi
    elements.btnDetailShare.addEventListener('click', shareCurrentRecipe);

    // Pulsante Wake Lock (Schermo attivo)
    elements.btnWakeLock.addEventListener('click', toggleWakeLock);

    // Pulsanti Font Dec / Inc nella top bar
    if (elements.btnFontDec) elements.btnFontDec.addEventListener('click', () => adjustFontSize(-0.1));
    if (elements.btnFontInc) elements.btnFontInc.addEventListener('click', () => adjustFontSize(0.1));
  }

  // --- TOAST NOTIFICATIONS ---
  let toastTimer = null;
  function showToast(message) {
    if (!elements.toast) return;
    elements.toast.textContent = message;
    elements.toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      elements.toast.classList.remove('show');
    }, 2400);
  }

  // --- ICONE & HELPERS SVG ---
  function getHeartIcon(filled) {
    if (filled) {
      return `<svg width="20" height="20" viewBox="0 0 24 24" fill="#C86D51" stroke="#C86D51" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>`;
    }
    return `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>`;
  }

  function getCategoryIcon(cat) {
    // Icone semantiche in SVG pulito
    if (cat.includes('Primi')) {
      return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 11h16a1 1 0 0 1 1 1v1a7 7 0 0 1-7 7H10a7 7 0 0 1-7-7v-1a1 1 0 0 1 1-1z"></path><line x1="8" y1="5" x2="8" y2="8"></line><line x1="12" y1="4" x2="12" y2="8"></line><line x1="16" y1="5" x2="16" y2="8"></line></svg>`;
    } else if (cat.includes('Dolci') || cat.includes('Biscotti')) {
      return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 21v-8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8"></path><path d="M4 16s.5-1 2-1 2.5 2 4 2 2.5-2 4-2 2.5 2 4 2 2-1 2-1"></path><path d="M2 21h20"></path><line x1="12" y1="7" x2="12" y2="11"></line><circle cx="12" cy="5" r="1"></circle></svg>`;
    } else if (cat.includes('Pane') || cat.includes('Pizza')) {
      return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 1 9 9"></path><circle cx="9" cy="9" r="1.5"></circle><circle cx="14" cy="14" r="1.5"></circle><circle cx="14" cy="9" r="1"></circle></svg>`;
    } else if (cat.includes('Secondi')) {
      return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"></circle><circle cx="12" cy="12" r="5"></circle><line x1="3" y1="12" x2="7" y2="12"></line><line x1="17" y1="12" x2="21" y2="12"></line></svg>`;
    } else if (cat.includes('Liquori')) {
      return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 22h8"></path><path d="M12 11v11"></path><path d="M19 3H5l7 8 7-8z"></path></svg>`;
    }
    // Default (Antipasti/Altro)
    return `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 2v20M18 2v20M10 2v6a2 2 0 0 0 2 2 2 2 0 0 0 2-2V2"></path></svg>`;
  }

  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  // Avvio al caricamento del DOM
  document.addEventListener('DOMContentLoaded', init);
})();
