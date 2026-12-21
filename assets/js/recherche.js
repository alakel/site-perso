// Search in the titles: every word typed must appear, accents and case aside. The parts filter by
// section, the rail by research line; the address keeps the words.
(async () => {
  'use strict';

  const zone = document.querySelector('[data-recherche]');
  if (!zone) return;
  const un = (nom, dans = document) => dans.querySelector(`[data-${nom}]`);
  const champ = un('recherche-champ');
  const liste = un('recherche-liste');
  const filtres = [...document.querySelectorAll('[data-filtre]')];
  const axes = [...document.querySelectorAll('[data-axe-filtre]')];
  const simple = (texte) => texte.normalize('NFD').replace(/\p{M}/gu, '').replace(/’/g, "'").toLowerCase()
    .replace(/œ/g, 'oe').replace(/æ/g, 'ae');
  const deux = (n) => String(n).padStart(2, '0');

  let pages;
  let section = '';
  let axe = 0;

  const ligne = (page, i) => {
    const li = document.createElement('li');
    const lien = document.createElement('a');
    lien.className = 'ligne';
    lien.href = page.u;
    const libelleAxes = page.a.length ? `${page.a.length > 1 ? liste.dataset.axes : liste.dataset.axe} ${page.a.join(', ')}` : '';
    const morceaux = [
      ['ligne-code label', deux(i + 1)],
      ['ligne-titre', page.t],
      ['ligne-type label', [page.n, libelleAxes].filter(Boolean).join(' · ')],
    ];
    for (const [classe, texte] of morceaux) {
      const span = document.createElement('span');
      span.className = classe;
      span.textContent = texte;
      lien.append(span);
    }
    li.append(lien);
    return li;
  };

  const chercher = () => {
    if (!pages) return;
    const mots = simple(champ.value).split(/\s+/).filter(Boolean);
    const trouvees = pages.filter((page) => (!section || page.s === section)
      && (!axe || page.a.includes(axe)) && mots.every((mot) => page.cle.includes(mot)));
    liste.replaceChildren(...trouvees.map(ligne));
    un('recherche-nombre').textContent = trouvees.length ? '' : liste.dataset.rien;
    un('rail-compteur').textContent = `${deux(trouvees.length)} / ${deux(pages.length)}`;
    const adresse = new URL(window.location.href);
    if (champ.value.trim()) adresse.searchParams.set('q', champ.value.trim());
    else adresse.searchParams.delete('q');
    history.replaceState(null, '', adresse);
  };

  const enTete = () => {
    liste.closest('.panneau').scrollTop = 0;
    if (window.matchMedia('(max-width: 900px)').matches) window.scrollTo(0, 0);
  };

  champ.addEventListener('input', chercher);
  for (const filtre of filtres) {
    filtre.addEventListener('click', () => {
      section = filtre.dataset.filtre;
      filtres.forEach((f) => f.setAttribute('aria-pressed', String(f === filtre)));
      un('rail-folio').textContent = filtre.dataset.folio;
      un('rail-nom').textContent = filtre.dataset.libelle;
      chercher();
      enTete();
    });
  }
  axes.forEach((bouton, i) => bouton.addEventListener('click', () => {
    axe = Number(bouton.dataset.axeFiltre);
    axes.forEach((b) => b.setAttribute('aria-pressed', String(b === bouton)));
    un('rail-piste').style.setProperty('--pos', i);
    chercher();
    enTete();
  }));

  const q = new URLSearchParams(window.location.search).get('q');
  if (q && !champ.value) champ.value = q;
  champ.focus({ preventScroll: true });

  // Words typed and filters chosen while the index loads apply to the first list.
  try {
    const reponse = await fetch(zone.dataset.recherche);
    if (!reponse.ok) throw new Error(`HTTP ${reponse.status}`);
    pages = await reponse.json();
  } catch (erreur) {
    console.error(erreur);
    un('recherche-nombre').textContent = liste.dataset.echec;
    return;
  }
  for (const page of pages) page.cle = simple(`${page.t} ${page.n}`);
  chercher();
})();
