// Light/dark switch on every page; the rail of siblings brought to the current page; on reading
// pages, notes in the margin and the current section.
// Pages are complete without this script: notes stay at the end, the contents and the rail are links.
(() => {
  'use strict';

  const root = document.documentElement;
  const garder = (cle, valeur) => {
    try {
      localStorage.setItem(cle, valeur);
    } catch (error) {
      // Storage refused (private mode): the choice holds for this page only.
    }
  };

  // Decks alternate light and dark by themselves: the switch inverts them. Reading pages are fixed.
  const bascule = document.querySelector('[data-bascule]');
  if (bascule) {
    bascule.hidden = false;
    bascule.addEventListener('click', () => {
      const systeme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
      const theme = (root.dataset.theme || systeme) === 'dark' ? 'light' : 'dark';
      root.dataset.theme = theme;
      if (root.dataset.page === 'pont') {
        root.dataset.inverse = root.dataset.inverse === '1' ? '0' : '1';
        garder('inverse', root.dataset.inverse);
      } else garder('theme', theme);
    });
  }

  // Phones: the root menu scrolls sideways, its current entry comes into view.
  const entree = document.querySelector('.menu-racine [aria-current]');
  if (entree) {
    const menu = entree.closest('.menu-racine');
    menu.scrollLeft = entree.offsetLeft - menu.offsetLeft - (menu.clientWidth - entree.offsetWidth) / 2;
  }

  // Phones: the rail of siblings is a strip that scrolls, the current step brought to its middle;
  // the path is one line that scrolls, brought to its end, the parent. On larger screens the
  // style sheet shows the right page of steps by itself.
  const freres = document.querySelector('[data-rail-freres]');
  const chemin = document.querySelector('.arbre ol');
  const etroit = window.matchMedia('(max-width: 900px)');
  const placer = () => {
    if (chemin) chemin.scrollLeft = etroit.matches ? chemin.scrollWidth : 0;
    const courant = freres && freres.querySelector('[aria-current]');
    if (!courant) return;
    if (!etroit.matches) {
      freres.scrollLeft = 0;
      return;
    }
    const ecart = courant.getBoundingClientRect().left - freres.getBoundingClientRect().left;
    freres.scrollLeft += ecart - (freres.clientWidth - courant.offsetWidth) / 2;
  };
  placer();
  window.addEventListener('resize', placer);

  const texte = document.querySelector('[data-texte]');
  if (!texte) return;

  // Margin notes: the notes called by a block are copied right after it, in the margin columns (or
  // under the paragraph on phones), and the calls lead to these copies, the endnotes being hidden.
  const refs = texte.querySelectorAll('a.footnote-ref');
  const marges = new Map();
  for (const [rang, ref] of refs.entries()) {
    const source = document.getElementById(decodeURIComponent(ref.hash.slice(1)));
    const bloc = ref.closest('[data-texte] > *');
    if (!source || !bloc) continue;
    if (!marges.has(bloc)) {
      const marge = document.createElement('div');
      marge.className = 'notes-marge';
      marges.set(bloc, marge);
      bloc.after(marge);
    }
    const note = document.createElement('div');
    const numero = document.createElement('b');
    const appel = ref.textContent.trim();
    note.id = `note-marge-${rang + 1}`;
    note.setAttribute('role', 'note');
    note.setAttribute('aria-label', `Note ${appel}`);
    numero.textContent = `${appel}. `;
    const copie = source.cloneNode(true);
    for (const retour of copie.querySelectorAll('.footnote-backref')) retour.remove();
    note.append(numero, ...copie.childNodes);
    marges.get(bloc).append(note);
    ref.hash = note.id;
  }
  if (marges.size) texte.classList.add('avec-marges');

  // Current section: its cell in the column of children, and the headings below it.
  const titres = [...texte.querySelectorAll('.tete-section h2')];
  const cellules = [...document.querySelectorAll('[data-cellule-section]')];
  if (!titres.length || titres.length !== cellules.length) return;

  const crans = cellules.map((cellule) => {
    const suite = cellule.nextElementSibling;
    return suite && suite.matches('.cote-sous') ? [...suite.querySelectorAll('a')] : [];
  });
  const sous = crans.map((liste) => liste.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1)))));

  // Rank of the last heading above the reading line, at a third of the window. At the very end of
  // the page the line drops to the bottom: a short last section would never reach it.
  const dernier = (liste) => {
    const page = document.documentElement;
    const fin = window.scrollY > 0 && window.scrollY + window.innerHeight >= page.scrollHeight - 2;
    const seuil = fin ? window.innerHeight : window.innerHeight / 3;
    return Math.max(0, liste.filter((h) => h && h.getBoundingClientRect().top < seuil).length - 1);
  };

  let section = -1;
  let cran = -1;
  const mesurer = () => {
    const s = dernier(titres);
    const c = dernier(sous[s]);
    if (s === section && c === cran) return;
    if (s !== section) {
      cellules.forEach((cellule, i) => {
        if (i === s) cellule.setAttribute('aria-current', 'location');
        else cellule.removeAttribute('aria-current');
      });
      // Long contents scroll in their column: bring the current cell back when it is out of sight.
      const cote = cellules[s].closest('.lecture-cote');
      const haut = cellules[s].offsetTop;
      if (haut < cote.scrollTop || haut + cellules[s].offsetHeight > cote.scrollTop + cote.clientHeight) {
        cote.scrollTop = haut - cote.clientHeight / 3;
      }
      document.dispatchEvent(new CustomEvent('section', { detail: titres[s].closest('.tete-section') }));
    }
    crans.forEach((liste, i) => liste.forEach((lien, j) => {
      if (i === s && j === c) lien.setAttribute('aria-current', 'location');
      else lien.removeAttribute('aria-current');
    }));
    section = s;
    cran = c;
  };
  // Browsers dispatch scroll at most once per frame, so no extra throttling is needed.
  window.addEventListener('scroll', mesurer, { passive: true });
  window.addEventListener('resize', mesurer);
  mesurer();
})();
