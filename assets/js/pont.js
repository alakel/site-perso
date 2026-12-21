// Deck pages (home and sections): one panel and one step at a time.
// On the home page the column of parts holds links to the sections, the one whose panel is open
// marked as current; the rail and its arrows move through the panels and their steps.
// On a section the column holds its children, plain links that open the page in one click; the
// windows beyond the first are views opened from it;
// the rail holds the siblings and only links. The script only sets classes, ARIA states, scroll
// positions and two custom
// properties on the rail; every movement lives in the style sheets. Without it, panels stay stacked
// and all links work.
(() => {
  'use strict';

  const root = document.documentElement;
  const pont = document.querySelector('[data-pont]');
  const rail = document.querySelector('[data-rail]');
  if (!pont || !rail) return;

  const panneaux = [...pont.querySelectorAll('[data-partie]')];
  const liste = pont.querySelector('[data-parties]');
  const cellules = [...pont.querySelectorAll('[data-cellule-partie]')];
  const groupes = [...rail.querySelectorAll('[data-rail-groupe]')];
  // Home page: one group of steps per panel on the rail. Elsewhere the steps of a panel, if any
  // (layers of the portrait), are buttons inside it.
  const avecRail = groupes.length > 0;
  const etapes = avecRail
    ? groupes.map((groupe) => [...groupe.querySelectorAll('[data-etape]')])
    : panneaux.map((panneau) => [...panneau.querySelectorAll('[data-etape]')]);
  const piste = rail.querySelector('[data-rail-piste]');
  const folio = rail.querySelector('[data-rail-folio]');
  const nom = rail.querySelector('[data-rail-nom]');
  const compteur = rail.querySelector('[data-rail-compteur]');
  if (!panneaux.length) return;
  if (avecRail && (panneaux.length !== cellules.length || panneaux.length !== groupes.length)) return;
  const rangDe = (cellule) => Number(cellule.dataset.cellulePartie);
  const celluleDe = (p) => cellules.find((cellule) => rangDe(cellule) === p);

  const etroit = window.matchMedia('(max-width: 900px)');
  const calme = window.matchMedia('(prefers-reduced-motion: reduce)');
  const doux = () => (calme.matches ? 'auto' : 'smooth');
  const deux = (n) => String(n).padStart(2, '0');
  // A part without pages still counts as one step on the rail.
  const taille = (p) => Math.max(1, etapes[p].length);
  const total = etapes.reduce((somme, _, p) => somme + taille(p), 0);

  const lignes = panneaux.map((panneau) => [...panneau.querySelectorAll('[data-ligne]')]);

  const calques = panneaux.map((panneau) => [...panneau.querySelectorAll('[data-calque]')]);

  let partie = 0;
  let etape = 0;
  let verrou = 0;
  // Cell of the open panel, if any.
  let choisie = null;

  // Bring a child into its scrolling box without moving the page itself. A group taller than the
  // box shows its head.
  const montrer = (enfant, boite) => {
    if (!enfant || !boite || boite.scrollHeight <= boite.clientHeight) return;
    const e = enfant.getBoundingClientRect();
    const b = boite.getBoundingClientRect();
    if (e.top < b.top || e.height > b.height / 2) boite.scrollBy({ top: e.top - b.top - 24, behavior: doux() });
    else if (e.bottom > b.bottom) boite.scrollBy({ top: e.bottom - b.bottom + 24, behavior: doux() });
  };

  const rendre = (premier) => {
    panneaux.forEach((panneau, i) => {
      panneau.classList.toggle('est-actif', i === partie);
      panneau.inert = i !== partie;
    });
    // A cell is a link: it is marked as the current one of its set, not pressed.
    cellules.forEach((cellule) => {
      if (cellule === choisie) cellule.setAttribute('aria-current', 'true');
      else cellule.removeAttribute('aria-current');
    });

    // The home page goes from light to dark and back, part after part; the switch inverts it.
    if (pont.hasAttribute('data-alterne')) {
      const sombre = (partie % 2 === 1) !== (root.dataset.inverse === '1');
      root.dataset.theme = sombre ? 'dark' : 'light';
    }

    groupes.forEach((groupe, i) => {
      groupe.classList.toggle('est-actif', i === partie);
      groupe.inert = i !== partie;
    });
    etapes.forEach((boutons, i) => boutons.forEach((bouton, j) => {
      const courante = i === partie && j === etape;
      if (!avecRail) bouton.setAttribute('aria-pressed', String(courante));
      else if (courante) bouton.setAttribute('aria-current', 'step');
      else bouton.removeAttribute('aria-current');
    }));

    // The rail shows one page of steps at a time, so that the locomotive stays above the current one.
    if (avecRail) {
      const groupe = groupes[partie];
      const colonnes = Number(groupe.dataset.cols);
      piste.style.setProperty('--cols', colonnes);
      piste.style.setProperty('--pos', etape % colonnes);
      const cran = etapes[partie][etape];
      if (cran) {
        const gauche = etroit.matches
          ? cran.offsetLeft - groupe.offsetLeft
          : Math.floor(etape / colonnes) * groupe.clientWidth;
        groupe.scrollTo({ left: gauche, behavior: premier ? 'auto' : doux() });
      }
    }

    // Layers of the portrait: earlier ones wait above, later ones below; the photo is back in place
    // as soon as the portrait is left.
    calques.forEach((liste, i) => liste.forEach((calque, j) => {
      const actif = i === partie ? etape : 0;
      calque.classList.toggle('est-actif', j === actif);
      calque.classList.toggle('est-avant', j < actif);
      calque.inert = j !== actif;
    }));

    const courantes = lignes[partie].filter((ligne) => Number(ligne.dataset.ligne) === etape);
    lignes[partie].forEach((ligne) => ligne.classList.toggle('est-courant', courantes.includes(ligne)));
    if (!premier && !etroit.matches) montrer(courantes[0], panneaux[partie]);
    if (!premier && !etroit.matches) montrer(choisie, liste);

    if (avecRail) {
      const avant = etapes.slice(0, partie).reduce((somme, _, p) => somme + taille(p), 0);
      folio.textContent = cellules[partie].dataset.folio;
      nom.textContent = cellules[partie].dataset.libelle;
      compteur.textContent = `${deux(avant + etape + 1)} / ${deux(total)}`;
    }
  };

  const aller = (p, e = 0) => {
    const change = p !== partie;
    choisie = celluleDe((p + panneaux.length) % panneaux.length) || null;
    verrou = performance.now() + 1200;
    partie = (p + panneaux.length) % panneaux.length;
    etape = Math.min(Math.max(e, 0), taille(partie) - 1);
    if (change) {
      panneaux.forEach((panneau, i) => panneau.classList.toggle('est-entrant', i === partie));
      panneaux[partie].scrollTop = 0;
    }
    rendre(false);
    // On phones the page itself scrolls: go back up to a part that has just opened, or down to the
    // entry the step points at.
    if (etroit.matches) {
      const cible = panneaux[partie].querySelector('.est-courant, .calque.est-actif');
      if (cible && (!change || etape > 0)) cible.scrollIntoView({ block: cible.matches('[data-ligne]') ? 'start' : 'nearest', behavior: doux() });
      else if (change) window.scrollTo({ top: 0, behavior: doux() });
    }
    // The address keeps the open panel, for reloading and sharing; no history entry.
    // The fragment names no element, so the browser never scrolls to it.
    const ancre = partie ? `#fenetre-${partie + 1}` : window.location.pathname + window.location.search;
    history.replaceState(null, '', ancre);
  };

  // The entrances run to their end even if a part is opened meanwhile; then the class goes, so that
  // they can be replayed.
  let tour = 0;
  const finirEntrees = () => {
    tour += 1;
    const numero = tour;
    const encours = document.getAnimations().filter((animation) => animation.animationName);
    Promise.allSettled(encours.map((animation) => animation.finished)).then(() => {
      if (numero === tour) root.classList.remove('entrees');
    });
  };

  etapes.forEach((boutons, p) => boutons.forEach((bouton, j) => bouton.addEventListener('click', () => aller(p, j))));

  for (const lien of pont.querySelectorAll('[data-vers-partie]')) {
    lien.addEventListener('click', (event) => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      aller(Number(lien.dataset.versPartie));
      // The link has just become inert: the focus goes to the cell of the part it opened, or to
      // the part itself when it has none.
      const cible = celluleDe(partie) || panneaux[partie];
      if (cible === panneaux[partie]) cible.tabIndex = -1;
      cible.focus({ preventScroll: true });
    });
  }

  rail.querySelector('[data-rail-prec]')?.addEventListener('click', () => {
    if (etape > 0) aller(partie, etape - 1);
    else {
      const precedente = (partie + panneaux.length - 1) % panneaux.length;
      aller(precedente, taille(precedente) - 1);
    }
  });

  rail.querySelector('[data-rail-suiv]')?.addEventListener('click', () => {
    if (etape < taille(partie) - 1) aller(partie, etape + 1);
    else aller((partie + 1) % panneaux.length);
  });

  // The name and "Accueil" on the home page go back to the first part and replay the entrances.
  for (const lien of document.querySelectorAll('[data-debut]')) {
    lien.addEventListener('click', (event) => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      aller(0);
      if (etroit.matches) window.scrollTo({ top: 0, behavior: doux() });
      root.classList.remove('entrees');
      void root.offsetWidth;
      root.classList.add('entrees');
      finirEntrees();
    });
  }

  // A list scrolled by hand takes the rail along: the current step is the last one above the first
  // third of the panel, or of the screen on phones. Moves started by a step are left alone while
  // they run. Entries set side by side share one height: they say nothing of the step.
  const suivre = (seuil) => {
    const passees = lignes[partie].filter((ligne) => ligne.getBoundingClientRect().top < seuil);
    const nouvelle = passees.length ? Number(passees.pop().dataset.ligne) : 0;
    if (nouvelle === etape) return;
    etape = nouvelle;
    rendre(true);
  };
  const libre = () => performance.now() >= verrou && lignes[partie].length;

  panneaux.forEach((panneau, p) => panneau.addEventListener('scroll', () => {
    if (p !== partie || etroit.matches || !libre() || panneau.classList.contains('panneau--colonnes')) return;
    const b = panneau.getBoundingClientRect();
    const fin = panneau.scrollTop + panneau.clientHeight >= panneau.scrollHeight - 2;
    suivre(fin ? b.bottom : b.top + b.height / 3);
  }, { passive: true }));

  window.addEventListener('scroll', () => {
    if (!etroit.matches || !libre()) return;
    const fin = window.scrollY > 0 && window.scrollY + window.innerHeight >= root.scrollHeight - 2;
    suivre(fin ? window.innerHeight : window.innerHeight / 3);
  }, { passive: true });

  // The page of steps depends on the width of the rail.
  window.addEventListener('resize', () => rendre(true));

  const fenetre = /^#(?:fenetre|partie)-(\d+)$/.exec(window.location.hash);
  if (fenetre) partie = Math.min(Math.max(Number(fenetre[1]) - 1, 0), panneaux.length - 1);
  choisie = celluleDe(partie) || null;
  rendre(true);
  if (!etroit.matches) montrer(celluleDe(partie), liste);
  finirEntrees();
})();
