// Media at the head of a reading page: video behind a still image, podcast controls, slides.
// Nothing is requested from a third party before the reader asks for it.
(() => {
  'use strict';

  const media = document.querySelector('[data-media]');
  if (!media) return;
  const un = (selecteur) => media.querySelector(selecteur);
  const deux = (n) => String(n).padStart(2, '0');
  const heure = (s) => [s / 3600, (s / 60) % 60, s % 60].map((n) => deux(Math.floor(n))).join(':');
  const reperes = document.querySelectorAll('.repere');
  // Buttons that need the script are hidden or disabled in the page.
  const activer = (bouton) => {
    bouton.hidden = false;
    bouton.disabled = false;
  };

  const video = () => {
    const ecran = un('[data-ecran]');
    const lire = un('[data-lire]');
    if (!lire) return;
    const source = lire.href;
    const plein = un('[data-plein-ecran]');
    const sousTitres = un('[data-sous-titres]');
    const temps = un('[data-temps]');
    const ouvrir = (secondes) => {
      const adresse = new URL(source);
      adresse.searchParams.set('autoplay', '1');
      if (sousTitres && sousTitres.getAttribute('aria-pressed') === 'true') adresse.searchParams.set('cc_load_policy', '1');
      if (secondes) adresse.searchParams.set('start', String(secondes));
      const cadre = document.createElement('iframe');
      cadre.src = adresse.href;
      cadre.title = ecran.dataset.titre;
      cadre.allow = 'autoplay; fullscreen; picture-in-picture';
      cadre.allowFullscreen = true;
      ecran.classList.add('est-ouvert');
      ecran.replaceChildren(cadre);
      // From then on, the player has its own captions button.
      if (sousTitres) sousTitres.hidden = true;
      // The host's player does not share its position: the display gives the starting point,
      // in the format of the length.
      if (temps) temps.textContent = heure(secondes).slice(-temps.textContent.length);
    };
    lire.addEventListener('click', (event) => {
      event.preventDefault();
      ouvrir(0);
      // The link has just been replaced: the focus goes to the player.
      un('iframe').focus({ preventScroll: true });
    });
    plein.hidden = !ecran.requestFullscreen;
    plein.addEventListener('click', () => {
      if (!ecran.classList.contains('est-ouvert')) ouvrir(0);
      ecran.requestFullscreen();
    });
    if (sousTitres) {
      sousTitres.hidden = false;
      sousTitres.addEventListener('click', () => {
        sousTitres.setAttribute('aria-pressed', String(sousTitres.getAttribute('aria-pressed') !== 'true'));
      });
    }
    for (const repere of document.querySelectorAll('[data-tc]')) {
      activer(repere);
      repere.addEventListener('click', () => {
        ouvrir(Number(repere.dataset.tc));
        ecran.scrollIntoView({ block: 'center' });
      });
    }
  };

  const audio = () => {
    const son = un('[data-audio]');
    const lire = un('[data-lire]');
    const temps = un('[data-temps]');
    const position = un('[data-position]');
    const vitesse = un('[data-vitesse]');
    const chapitres = [...media.querySelectorAll('[data-chapitre]')];
    const repliques = [...document.querySelectorAll('[data-replique]')];
    const vitesses = [1, 1.25, 1.5, 2];
    const nombre = new Intl.NumberFormat(document.documentElement.lang, { minimumFractionDigits: 1 });

    son.controls = false;
    un('[data-commandes]').hidden = false;
    position.disabled = false;

    // The last item whose time has passed, among chapters or lines of speech.
    const courant = (liste, cle) => liste.filter((e) => Number(e.dataset[cle]) <= son.currentTime).pop();
    const afficher = () => {
      temps.textContent = heure(son.currentTime);
      position.value = String(son.currentTime);
      position.setAttribute('aria-valuetext', heure(son.currentTime));
      const chapitre = courant(chapitres, 'tc');
      chapitres.forEach((c) => (c === chapitre ? c.setAttribute('aria-current', 'true') : c.removeAttribute('aria-current')));
      const replique = courant(repliques, 'replique');
      repliques.forEach((r) => r.classList.toggle('est-entendue', r === replique));
    };
    const etat = () => {
      lire.querySelector('span').textContent = son.paused ? lire.dataset.lecture : lire.dataset.pause;
    };

    son.addEventListener('loadedmetadata', () => {
      if (Number.isFinite(son.duration)) position.max = String(Math.floor(son.duration));
    });
    son.addEventListener('timeupdate', afficher);
    son.addEventListener('play', etat);
    son.addEventListener('pause', etat);
    lire.addEventListener('click', () => (son.paused ? son.play() : son.pause()));
    position.addEventListener('input', () => {
      son.currentTime = Number(position.value);
      // Before the first play, moving the position fires no timeupdate.
      afficher();
    });
    for (const bouton of media.querySelectorAll('[data-saut]')) {
      bouton.addEventListener('click', () => {
        son.currentTime = Math.max(0, son.currentTime + Number(bouton.dataset.saut));
        afficher();
      });
    }
    vitesse.addEventListener('click', () => {
      son.playbackRate = vitesses[(vitesses.indexOf(son.playbackRate) + 1) % vitesses.length];
      vitesse.textContent = `${vitesse.dataset.prefixe} ${nombre.format(son.playbackRate)}×`;
    });
    for (const repere of document.querySelectorAll('[data-tc]')) {
      activer(repere);
      repere.addEventListener('click', () => {
        son.currentTime = Number(repere.dataset.tc);
        son.play();
      });
    }
    afficher();
  };

  const diaporama = () => {
    const images = [...media.querySelectorAll('img[data-diapo]')];
    const boutons = [...media.querySelectorAll('[data-aller-diapo]')];
    if (!images.length) return;
    const suivre = un('[data-suivre]');
    const compteur = un('[data-diapo-compteur]');
    const progres = un('[data-progres]');
    let diapo = 1;
    let duTexte = 0;

    const montrer = (n) => {
      diapo = Math.min(Math.max(n, 1), images.length);
      images.forEach((image, i) => { image.hidden = i + 1 !== diapo; });
      boutons.forEach((b, i) => (i + 1 === diapo ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
      compteur.textContent = `${deux(diapo)} / ${deux(images.length)}`;
      progres.style.setProperty('--part', `${(100 * diapo) / images.length}%`);
      const b = boutons[diapo - 1];
      const liste = b.closest('.media-liste');
      const visible = b.offsetTop >= liste.scrollTop && b.offsetTop + b.offsetHeight <= liste.scrollTop + liste.clientHeight;
      if (!visible) liste.scrollTop = b.offsetTop - liste.clientHeight / 2;
    };
    un('[data-commandes]').hidden = false;
    suivre.hidden = false;
    // A slide chosen by hand stays: the text stops driving the slides until the reader asks again.
    const choisir = (n) => {
      suivre.setAttribute('aria-pressed', 'false');
      montrer(n);
    };
    un('[data-diapo-prec]').addEventListener('click', () => choisir(diapo - 1));
    un('[data-diapo-suiv]').addEventListener('click', () => choisir(diapo + 1));
    for (const bouton of boutons) {
      activer(bouton);
      bouton.addEventListener('click', () => choisir(Number(bouton.dataset.allerDiapo)));
    }
    for (const repere of reperes) {
      activer(repere);
      repere.addEventListener('click', () => {
        choisir(Number(repere.dataset.allerDiapo));
        media.scrollIntoView({ block: 'start' });
      });
    }
    const synchroniser = () => {
      if (duTexte && suivre.getAttribute('aria-pressed') === 'true') montrer(duTexte);
    };
    suivre.addEventListener('click', () => {
      suivre.setAttribute('aria-pressed', String(suivre.getAttribute('aria-pressed') !== 'true'));
      synchroniser();
    });
    document.addEventListener('section', (event) => {
      // Forward only: the slides are at the top of the page, so going back up to see them must not
      // rewind them.
      const n = Number(event.detail.dataset.diapo);
      if (n > duTexte) {
        duTexte = n;
        synchroniser();
      }
    });
    // site.js has already announced the section the page opened on.
    const rang = [...document.querySelectorAll('[data-cellule-section]')].findIndex((c) => c.hasAttribute('aria-current'));
    const tete = document.querySelectorAll('[data-texte] .tete-section')[rang];
    duTexte = tete ? Number(tete.dataset.diapo) || 0 : 0;
    montrer(rang > 0 && duTexte ? duTexte : 1);
  };

  ({ video, audio, diaporama })[media.dataset.media]();
})();
