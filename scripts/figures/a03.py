"""Figures de la séance A-03 (la carte d'une étude)."""
import csv
import numpy as np
from charte import *
import moments

ICI = Path(__file__).resolve().parent


def deux_vitesses():
    """Schéma : même parcours, durées relatives non mesurées (illustration)."""
    L, H = 600, 230
    fig, ax = nouvelle(L, H)
    x0, xmax = 110, 580
    parts = {"chercheur": [("A", .32), ("B", .22), ("C", .20), ("D", .26)],
             "expert": [("A", .05), ("B", .04), ("C", .17), ("D", .14)]}
    for i, (qui, seg) in enumerate(parts.items()):
        y = 60 + i * 80
        texte(ax, 20, y + 14, qui, gras=True)
        x = x0
        for lettre, frac in seg:
            l = frac * (xmax - x0)
            boite(ax, x, y, l, 28, lettre if l > 18 else "", fond="mist" if lettre in "AB" else None, taille=T_PETIT)
            if l <= 18:
                texte(ax, x + l / 2, y + 42, lettre, ha="center", taille=T_PETIT, couleur=SLATE)
            x += l
        texte(ax, x + 8, y + 14, "", taille=T_PETIT)
    ligne(ax, [x0, x0], [44, 190], lw=REPERE, couleur=FOLIO)
    texte(ax, x0, 30, "début de l’étude", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (x0, 210), (xmax, 210), lw=REPERE, couleur=SLATE)
    texte(ax, xmax, 196, "temps", taille=T_PETIT, couleur=SLATE, ha="right")
    texte(ax, 318, 146, "en gris : problématiser et concevoir", taille=T_PETIT, couleur=SLATE)
    texte(ax, 318, 164, "(moments 1 à 7)", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a03-deux-vitesses")


def plusieurs_analystes():
    r = list(csv.DictReader(open(ICI / "donnees" / "silberzahn2018_tableau3.csv")))
    r.sort(key=lambda d: float(d["or"]))
    L, H = 600, 470
    fig = plt.figure(figsize=(L / 72, H / 72), dpi=72)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.06, 0.13, 0.90, 0.80])
    lo, hi = 0.45, 4.5
    for i, d in enumerate(r):
        o, a, b = float(d["or"]), float(d["ic_bas"]), float(d["ic_haut"])
        sig = a > 1 or b < 1
        ax.plot([max(a, lo), min(b, hi)], [i, i], color=INK, lw=TRAIT2, solid_capstyle="butt")
        if b > hi:
            ax.annotate("", xy=(hi, i), xytext=(hi * 0.93, i), arrowprops=dict(arrowstyle="-|>", color=INK, lw=TRAIT2, mutation_scale=8))
        if a < lo:
            ax.annotate("", xy=(lo, i), xytext=(lo * 1.07, i), arrowprops=dict(arrowstyle="-|>", color=INK, lw=TRAIT2, mutation_scale=8))
        ax.plot([o], [i], "o", ms=6, mfc=INK if sig else PAPER, mec=INK, mew=TRAIT2, zorder=4)
    ax.axvline(1, color=INK, lw=TRAIT2)
    ax.axvline(1.31, color=SLATE, lw=REPERE, ls=(0, (4, 3)))
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(-1, len(r) + 1.6)
    ax.set_xticks([0.5, 1, 1.31, 2, 4])
    ax.set_xticklabels(["0,5", "1", "1,31", "2", "4"])
    ax.minorticks_off()
    ax.set_yticks([])
    style_graphique(ax)
    ax.spines["left"].set_visible(False)
    libelles_axes(ax, "rapport de cotes estimé par chaque équipe (échelle logarithmique)", "")
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    fb = POLICE[600].copy(); fb.set_size(T_PETIT)
    ax.text(0.98, len(r) + 0.7, "absence d’effet", ha="right", va="center", fontproperties=fp, color=INK)
    ax.text(1.34, len(r) + 0.7, "médiane", ha="left", va="center", fontproperties=fp, color=SLATE)
    ax.plot([2.25], [6], "o", ms=6, mfc=INK, mec=INK)
    ax.text(2.4, 6, "effet significatif (20 équipes)", va="center", fontproperties=fp, color=INK)
    ax.plot([2.25], [4.5], "o", ms=6, mfc=PAPER, mec=INK, mew=TRAIT2)
    ax.text(2.4, 4.5, "non significatif (9 équipes)", va="center", fontproperties=fp, color=INK)
    ax.text(2.25, 2.6, "flèche : intervalle tronqué", va="center", fontproperties=fp, color=SLATE)
    return enregistrer(fig, "a03-plusieurs-analystes")


def deux_inferences():
    L, H = 600, 330
    fig, ax = nouvelle(L, H)
    # coin bas gauche : ce que l'étude a observé
    boite(ax, 20, 220, 210, 80, "", fond="ink")
    texte(ax, 125, 246, "ce que l’étude a observé", gras=True, ha="center", couleur=PAPER)
    texte(ax, 125, 272, "un échantillon, des indicateurs", ha="center", couleur=PAPER, taille=T_PETIT)
    boite(ax, 370, 220, 210, 80, "")
    texte(ax, 475, 246, "la population", gras=True, ha="center")
    texte(ax, 475, 272, "que l’on veut connaître", ha="center", taille=T_PETIT, couleur=SLATE)
    boite(ax, 20, 30, 210, 80, "")
    texte(ax, 125, 56, "les concepts", gras=True, ha="center")
    texte(ax, 125, 82, "que l’on veut mesurer", ha="center", taille=T_PETIT, couleur=SLATE)
    boite(ax, 370, 30, 210, 80, "", fond="mist")
    texte(ax, 475, 56, "l’interprétation", gras=True, ha="center")
    texte(ax, 475, 82, "ce que l’on conclut de la réalité", ha="center", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (232, 260), (368, 260), lw=TRAIT)
    texte(ax, 300, 240, "validité externe", gras=True, ha="center", taille=T_PETIT)
    texte(ax, 300, 284, "la statistique aide", ha="center", taille=T_PETIT, couleur=SLATE)
    texte(ax, 300, 302, "à la mesurer", ha="center", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (125, 218), (125, 112), lw=TRAIT)
    texte(ax, 136, 150, "validité de construit", gras=True, taille=T_PETIT)
    texte(ax, 136, 168, "seule la théorie", taille=T_PETIT, couleur=SLATE)
    texte(ax, 136, 184, "permet d’en discuter", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (475, 218), (475, 112), tiret=True, lw=TRAIT2, couleur=SLATE)
    fleche(ax, (232, 70), (368, 70), tiret=True, lw=TRAIT2, couleur=SLATE)
    return enregistrer(fig, "a03-deux-inferences")


if __name__ == "__main__":
    moments.carte()
    deux_vitesses()
    plusieurs_analystes()
    deux_inferences()
