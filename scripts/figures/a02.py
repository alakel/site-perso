"""Figures de la séance A-02 (situer les sciences humaines parmi les sciences)."""
import csv
import numpy as np
from charte import *
from fig_trois_couches import REGIMES, courbe, surajustement, k, K

ICI = Path(__file__).resolve().parent
NB = "\u00a0"


def deux_chaines():
    L, H = 600, 380
    fig, ax = nouvelle(L, H)
    colonnes = [(40, "la vue institutionnelle", ["discipline", "laboratoire", "équipe"],
                 "qui l’emploie, avec quels moyens"),
                (340, "la vue épistémique", ["paradigme", "école", "réseau"],
                 "comment il pense : théories, méthodes, objets")]
    for x, titre, maillons, note in colonnes:
        texte(ax, x + 110, 20, titre, gras=True, ha="center")
        texte(ax, x + 110, 42, note, ha="center", taille=T_PETIT, couleur=SLATE)
        for i, m in enumerate(maillons):
            y = 66 + i * 70
            boite(ax, x, y, 220, 42, m, fond="mist" if x > 100 else None)
            if i < 2:
                fleche(ax, (x + 110, y + 42), (x + 110, y + 68), lw=TRAIT2)
    boite(ax, 190, 318, 220, 46, "le chercheur", fond="ink", gras=True)
    fleche(ax, (150, 248), (250, 316), lw=TRAIT2)
    fleche(ax, (450, 248), (350, 316), lw=TRAIT2)
    return enregistrer(fig, "a02-deux-chaines")


def trois_couches_schema():
    L, H = 600, 446
    fig, ax = nouvelle(L, H)
    couches = [("objets de représentation", "un modèle du monde partagé", "l’interprétation", "un discours, une image, un récit"),
               ("objets autodéterminés", "le milieu et un état interne", "la statistique, les probabilités", "un organisme, une conduite, un achat"),
               ("objets déterminés", "le milieu seul", "la loi, l’expérience reproduite", "un verre sur une table, une réaction chimique")]
    x0, l, h = 52, 352, 96
    for i, (nom, decide, predire, ex) in enumerate(couches):
        y = 40 + i * (h + 8)
        boite(ax, x0, y, l, h, "", fond="mist" if i == 0 else None)
        texte(ax, x0 + 14, y + 20, nom, gras=True)
        texte(ax, x0 + 14, y + 44, f"ce qui décide : {decide}", taille=T_PETIT)
        texte(ax, x0 + 14, y + 63, f"manière de prédire : {predire}", taille=T_PETIT)
        texte(ax, x0 + 14, y + 82, f"exemples : {ex}", taille=T_PETIT, couleur=SLATE)
    # incertitude croissante
    fleche(ax, (34, 340), (34, 44), lw=TRAIT2)
    texte(ax, 18, 192, "incertitude propre à l’objet", rot=90, ha="center", taille=T_PETIT, couleur=SLATE)
    # l'humain traverse les trois couches
    xh = 416
    ax.add_patch(Rectangle((xh, 40), 40, 3 * h + 16, facecolor=INK, edgecolor="none", zorder=2))
    texte(ax, xh + 20, 40 + (3 * h + 16) / 2, "l’humain", gras=True, rot=90, ha="center", couleur=PAPER)
    for i, mot in enumerate(["représentations", "organisme, conduites", "matière"]):
        texte(ax, xh + 50, 40 + i * (h + 8) + h / 2, mot, taille=T_PETIT)
    # sciences appliquées : bande hachurée transversale
    yb = 40 + 3 * (h + 8) + 6
    ax.add_patch(Rectangle((x0, yb), 528, 40, facecolor=PAPER, edgecolor=INK, lw=TRAIT2, hatch="////", zorder=1))
    boite(ax, x0 + 80, yb + 8, 370, 24, "sciences appliquées : médecine, ingénierie, SIC", taille=T_PETIT, bord=None, z=3)
    texte(ax, x0, yb + 58, "elles puisent dans les trois couches pour traiter une situation", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a02-trois-couches")


def simulation():
    L, H = 600, 340
    fig = plt.figure(figsize=(L / 72, H / 72), dpi=72)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.11, 0.17, 0.62, 0.76])
    styles = {"Loi": "-", "Statistique": (0, (5, 3)), "Interprétation": (0, (1, 2.2))}
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    fb = POLICE[600].copy(); fb.set_size(T_PETIT)
    for nom, w, pl, _, _ in REGIMES:
        acc = courbe(w, pl)
        m90 = int(k[np.argmax(acc >= 0.5 + 0.9 * (pl - 0.5))])
        ax.plot(k, acc * 100, color=INK, ls=styles[nom], lw=TRAIT)
        ax.plot([m90], [acc[m90 - 1] * 100], "o", ms=5, color=INK, zorder=3)
        ax.annotate(str(m90), (m90, acc[m90 - 1] * 100), xytext=(5, -13), textcoords="offset points", fontproperties=fp, color=INK)
        ax.text(K * 1.25, acc[-1] * 100, f"{nom.lower()} ({acc[-1] * 100:.0f}{NB}%)", va="center", fontproperties=fp, color=INK, clip_on=False)
    ax.axhline(50, color=FOLIO, lw=REPERE, zorder=0)
    ax.text(1.05, 51, "hasard", va="bottom", fontproperties=fp, color=SLATE)
    ax.set_xscale("log")
    ax.set_xlim(0.85, K * 1.05)
    ax.set_ylim(48, 97)
    ax.set_xticks([1, 10, 100, 1000])
    ax.set_xticklabels(["1", "10", "100", "1000"])
    ax.minorticks_off()
    ax.set_yticks([50, 60, 70, 80, 90])
    ax.set_yticklabels([f"{v}{NB}%" for v in (50, 60, 70, 80, 90)])
    style_graphique(ax)
    libelles_axes(ax, "nombre de facteurs connus (échelle logarithmique)", "prédictions justes")
    return enregistrer(fig, "a02-trois-couches-simulation")


def surajustement_courbes():
    cache = ICI / "donnees" / "surajustement.csv"
    if not cache.exists():
        r = surajustement(p_liste=(5, 10, 20, 30, 50, 75, 100, 150, 200, 250, 280, 300, 320, 350, 400, 450))
        with open(cache, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["facteurs", "cas_connus", "cas_nouveaux"])
            for p, (a, t) in r.items():
                w.writerow([p, f"{a:.4f}", f"{t:.4f}"])
    d = list(csv.DictReader(open(cache)))
    p = np.array([int(x["facteurs"]) for x in d]); a = np.array([float(x["cas_connus"]) for x in d]) * 100
    t = np.array([float(x["cas_nouveaux"]) for x in d]) * 100
    L, H = 600, 340
    fig = plt.figure(figsize=(L / 72, H / 72), dpi=72)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.11, 0.17, 0.62, 0.76])
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    ax.plot(p, a, color=INK, lw=TRAIT, marker="o", ms=4)
    ax.plot(p, t, color=INK, lw=TRAIT, ls=(0, (5, 3)), marker="o", ms=4, mfc=PAPER)
    ax.text(470, a[-1], "cas connus\n(ajustement)", va="center", fontproperties=fp, color=INK, clip_on=False)
    ax.text(470, t[-1], "cas nouveaux\n(prédiction)", va="center", fontproperties=fp, color=INK, clip_on=False)
    ax.axhline(50, color=FOLIO, lw=REPERE, zorder=0)
    ax.text(8, 51, "hasard", va="bottom", fontproperties=fp, color=SLATE)
    ax.axvline(300, color=FOLIO, lw=REPERE, ls=(0, (2, 2)))
    ax.text(292, 77, "300 facteurs\n= 300 cas", ha="right", va="center", fontproperties=fp, color=SLATE)
    i20 = list(p).index(20)
    ax.annotate(f"20 facteurs : {t[i20]:.0f}{NB}%", (20, t[i20]), xytext=(18, 62), fontproperties=fp, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=REPERE))
    ax.set_xscale("log")
    ax.set_xlim(4, 460)
    ax.set_ylim(48, 102)
    ax.set_xticks([5, 10, 20, 50, 100, 200, 450])
    ax.set_xticklabels(["5", "10", "20", "50", "100", "200", "450"])
    ax.minorticks_off()
    ax.set_yticks([50, 60, 70, 80, 90, 100])
    ax.set_yticklabels([f"{v}{NB}%" for v in (50, 60, 70, 80, 90, 100)])
    style_graphique(ax)
    libelles_axes(ax, "nombre de facteurs dans le modèle (échelle logarithmique)", "prédictions justes")
    return enregistrer(fig, "a02-surajustement")


def deux_chemins():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    boite(ax, 20, 105, 90, 90, "réalité", fond="ink", gras=True)
    haut = ["données", "information", "raison"]
    bas = ["émotions", "désirs", "imaginaire"]
    for i, m in enumerate(haut):
        x = 140 + i * 110
        boite(ax, x, 40, 96, 40, m)
        if i:
            fleche(ax, (x - 14, 60), (x - 2, 60))
    for i, m in enumerate(bas):
        x = 140 + i * 110
        boite(ax, x, 220, 96, 40, m, fond="mist", bord=FOLIO)
        if i:
            fleche(ax, (x - 14, 240), (x - 2, 240), couleur=FOLIO)
    fleche(ax, (110, 130), (138, 62))
    fleche(ax, (110, 170), (138, 238), couleur=FOLIO)
    boite(ax, 480, 40, 100, 40, "théories", gras=True)
    fleche(ax, (458, 60), (478, 60))
    boite(ax, 480, 220, 100, 40, "croyances", fond="mist", bord=FOLIO)
    fleche(ax, (458, 240), (478, 240), couleur=FOLIO)
    fleche(ax, (408, 218), (408, 82), tiret=True, couleur=SLATE)
    texte(ax, 418, 128, "l’imaginaire", taille=T_PETIT, couleur=SLATE)
    texte(ax, 418, 145, "propose", taille=T_PETIT, couleur=SLATE)
    texte(ax, 418, 162, "des hypothèses", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (188, 218), (188, 82), tiret=True, couleur=SLATE)
    texte(ax, 198, 136, "les émotions orientent", taille=T_PETIT, couleur=SLATE)
    texte(ax, 198, 153, "le choix des questions", taille=T_PETIT, couleur=SLATE)
    texte(ax, 140, 22, "le chemin de la méthode", gras=True, taille=T_PETIT)
    texte(ax, 140, 282, "le chemin des désirs et des craintes", gras=True, taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a02-deux-chemins")


if __name__ == "__main__":
    deux_chaines()
    trois_couches_schema()
    simulation()
    surajustement_courbes()
    deux_chemins()
