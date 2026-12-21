"""Figures de la séance B-03 (rendre une idée mesurable et en tirer des hypothèses testables)."""
import random
import numpy as np
from charte import *
import moments


def lazarsfeld():
    L, H = 600, 380
    fig, ax = nouvelle(L, H)
    cols = [(20, "concept"), (150, "dimensions"), (318, "indicateurs"), (470, "données brutes")]
    for x, t in cols:
        texte(ax, x, 20, t, gras=True, taille=T_PETIT, couleur=SLATE)
    boite(ax, 20, 150, 112, 72, "", fond="ink")
    for j, t in enumerate(["risque de", "décrochage", "scolaire"]):
        texte(ax, 30, 168 + j * 18, t, gras=True, taille=T_PETIT, couleur=PAPER)
    dims = [("difficultés", "scolaires", [("moyenne en", "mathématiques"), ("moyenne", "en français")], ["notes des devoirs à la", "maison et surveillés"]),
            ("absentéisme", "", [("demi-journées", "d’absence")], ["date, durée, absence", "justifiée ou non"]),
            ("troubles du", "comportement", [("incidents entre", "élèves"), ("incidents avec", "l’autorité")], ["type d’incident,", "présence de violence"])]
    y = 44
    for d1, d2, inds, brut in dims:
        n = len(inds)
        hb = n * 50 - 8
        yc = y + hb / 2
        boite(ax, 150, yc - 24, 138, 48, "", fond="mist")
        texte(ax, 160, yc - 8 if d2 else yc, d1, taille=T_PETIT)
        if d2:
            texte(ax, 160, yc + 9, d2, taille=T_PETIT)
        ligne(ax, [132, 141, 141, 150], [186, 186, yc, yc], lw=REPERE)
        for k_, (i1, i2) in enumerate(inds):
            yi = y + k_ * 50
            boite(ax, 318, yi, 128, 42, "")
            texte(ax, 328, yi + 13, i1, taille=T_PETIT)
            texte(ax, 328, yi + 29, i2, taille=T_PETIT)
            ligne(ax, [288, 303, 303, 318], [yc, yc, yi + 21, yi + 21], lw=REPERE)
            if k_ == 0:
                for j, t in enumerate(brut):
                    texte(ax, 470, yi + 13 + j * 16, t, taille=T_PETIT, couleur=SLATE)
            fleche(ax, (446, yi + 21), (462, yi + 21), lw=REPERE, couleur=FOLIO)
        y += n * 50 + 14
    texte(ax, 20, 356, "on descend du concept aux données ; on remonte en combinant les indicateurs en un indice", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b03-du-concept-aux-donnees")


def cibles():
    L, H = 600, 250
    fig, ax = nouvelle(L, H)
    rnd = random.Random(5)
    cas = [("fidèle et valide", (0, 0), 6), ("fidèle, mais non valide", (26, -18), 6), ("ni fidèle, ni valide", (0, 0), 34)]
    for i, (titre, (dx, dy), sd) in enumerate(cas):
        cx, cy = 100 + i * 200, 106
        for rr, f in [(70, PAPER), (48, PAPER), (26, PAPER)]:
            ax.add_patch(Circle((cx, cy), rr, facecolor=f, edgecolor=FOLIO, lw=REPERE, zorder=1))
        point(ax, cx, cy, r=2.5, couleur=FOLIO, z=2)
        for _ in range(9):
            point(ax, cx + dx + rnd.gauss(0, sd if sd > 6 else 4), cy + dy + rnd.gauss(0, sd if sd > 6 else 4), r=4, z=5)
        texte(ax, cx, 200, titre, gras=True, ha="center", taille=T_PETIT)
    texte(ax, 300, 222, "centre : ce que l’on veut mesurer   points : des mesures répétées", ha="center", taille=T_PETIT, couleur=SLATE)
    texte(ax, 300, 240, "la balance qui ajoute toujours cinq kilos est fidèle, et fausse", ha="center", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b03-fidelite-et-validite")


def relations():
    L, H = 600, 410
    fig, ax = nouvelle(L, H)
    rnd = random.Random(9)
    cases = [("sens positif", "+"), ("sens négatif", "-"), ("non linéaire", "n"),
             ("différence entre groupes", "g"), ("relation conditionnelle", "c"), ("médiation", "m")]
    for i, (titre, k_) in enumerate(cases):
        col, rang = i % 3, i // 3
        x, y = 20 + col * 196, 20 + rang * 178
        ax.add_patch(Rectangle((x, y), 176, 130, facecolor=PAPER, edgecolor=RULE, lw=REPERE))
        texte(ax, x, y + 150, titre, gras=True, taille=T_PETIT)
        if k_ in "+-n":
            ligne(ax, [x + 14, x + 14, x + 164], [y + 12, y + 118, y + 118], lw=REPERE)
            for j in range(14):
                u = j / 13
                v = {"+": u, "-": 1 - u, "n": 1 - 4 * (u - 0.5) ** 2}[k_]
                point(ax, x + 24 + u * 132, y + 110 - v * 86 + rnd.uniform(-7, 7), r=3)
        elif k_ == "g":
            for g, xx in enumerate([x + 54, x + 122]):
                hb = 40 if g == 0 else 80
                ax.add_patch(Rectangle((xx - 18, y + 118 - hb), 36, hb, facecolor=INK if g else MIST, edgecolor=INK, lw=REPERE))
            ligne(ax, [x + 14, x + 164], [y + 118, y + 118], lw=REPERE)
            texte(ax, x + 54, y + 126, "", taille=T_PETIT)
        elif k_ == "c":
            ligne(ax, [x + 14, x + 14, x + 164], [y + 12, y + 118, y + 118], lw=REPERE)
            ligne(ax, [x + 24, x + 140], [y + 104, y + 36], lw=TRAIT)
            ligne(ax, [x + 24, x + 140], [y + 96, y + 92], lw=TRAIT, tiret=True)
            texte(ax, x + 146, y + 36, "A", taille=T_PETIT, gras=True)
            texte(ax, x + 146, y + 92, "B", taille=T_PETIT, gras=True)
        else:
            boite(ax, x + 8, y + 84, 52, 30, "F", taille=T_PETIT, gras=True)
            boite(ax, x + 62, y + 16, 52, 30, "M", taille=T_PETIT, gras=True, fond="mist")
            boite(ax, x + 116, y + 84, 52, 30, "C", taille=T_PETIT, gras=True)
            fleche(ax, (x + 40, y + 82), (x + 78, y + 48), lw=TRAIT2)
            fleche(ax, (x + 98, y + 48), (x + 136, y + 82), lw=TRAIT2)
            fleche(ax, (x + 62, y + 99), (x + 114, y + 99), lw=REPERE, tiret=True, couleur=FOLIO)
    texte(ax, 20, 376, "A : arrivés depuis moins de cinq ans   B : installés depuis plus longtemps", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 394, "F : ancienneté de résidence   M : participation associative   C : suivi de l’information", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b03-formes-de-la-relation")


def niveaux():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    marches = [("nominale", "= ≠", "catégories sans ordre", "canal d’information", "moyenne : non"),
               ("ordinale", "< >", "catégories ordonnées", "degré d’accord", "moyenne : sous hypothèse"),
               ("quantitative", "+ − (× ÷)", "un nombre", "années de résidence", "moyenne : oui")]
    base, lb = 236, 184
    for i, (nom, ops, quoi, ex, moy) in enumerate(marches):
        x = 20 + i * (lb + 6)
        h = 120 + i * 50
        y = base - h
        boite(ax, x, y, lb, h, "", fond="ink" if i == 2 else "mist")
        col = PAPER if i == 2 else INK
        sec = PAPER if i == 2 else SLATE
        texte(ax, x + 12, y + 20, nom, gras=True, couleur=col)
        if "≠" in ops:
            texte(ax, x + 12, y + 44, "=", gras=True, taille=T_TITRE, couleur=col)
            ax.text(x + 28, y + 44, "≠", fontsize=T_TITRE, color=col, va="center", family="DejaVu Sans")
        else:
            texte(ax, x + 12, y + 44, ops, gras=True, taille=T_TITRE, couleur=col)
        texte(ax, x + 12, y + 68, quoi, taille=T_PETIT, couleur=sec)
        texte(ax, x + 12, y + 86, "ex. : " + ex, taille=T_PETIT, couleur=sec)
        texte(ax, x + 12, base - 14, moy, taille=T_PETIT, gras=True, couleur=col)
    texte(ax, 20, 258, "binaire (abonné ou non) : un cas de variable nominale", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 278, "indice : variable calculée à partir d’autres variables (score de 0 à 4)", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b03-niveaux-de-mesure")


def decision():
    L, H = 600, 280
    fig, ax = nouvelle(L, H)
    x0, y0, c, r = 170, 56, 205, 84
    texte(ax, x0 + c / 2, 22, "en réalité : pas de relation", gras=True, ha="center", taille=T_PETIT)
    texte(ax, x0 + c / 2, 40, "(l’hypothèse nulle est vraie)", ha="center", taille=T_PETIT, couleur=SLATE)
    texte(ax, x0 + c * 1.5, 22, "en réalité : une relation existe", gras=True, ha="center", taille=T_PETIT)
    texte(ax, x0 - 12, y0 + r / 2 - 9, "on rejette", gras=True, ha="right", taille=T_PETIT)
    texte(ax, x0 - 12, y0 + r / 2 + 9, "l’hypothèse nulle", ha="right", taille=T_PETIT, couleur=SLATE)
    texte(ax, x0 - 12, y0 + r * 1.5 - 9, "on ne la rejette", gras=True, ha="right", taille=T_PETIT)
    texte(ax, x0 - 12, y0 + r * 1.5 + 9, "pas", gras=True, ha="right", taille=T_PETIT)
    cases = [(0, 0, "erreur de première espèce", ["risque fixé à l’avance,", "souvent 5 %"], "ink"),
             (1, 0, "décision juste", ["on rapporte aussi", "l’ampleur de l’effet"], None),
             (0, 1, "décision juste", ["", ""], None),
             (1, 1, "erreur de seconde espèce", ["elle diminue quand", "l’échantillon grandit"], "mist")]
    for i, j, t, l2, f in cases:
        x, y = x0 + i * c, y0 + j * r
        boite(ax, x, y, c - 6, r - 6, "", fond=f)
        col = PAPER if f == "ink" else INK
        texte(ax, x + 12, y + 22, t, gras=True, taille=T_PETIT, couleur=col)
        for k_, tt in enumerate(l2):
            texte(ax, x + 12, y + 44 + k_ * 17, tt, taille=T_PETIT, couleur=PAPER if f == "ink" else SLATE)
    texte(ax, 20, 246, "la valeur p n’est pas la probabilité que l’hypothèse soit vraie,", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 264, "ni celle que le hasard seul ait produit les données", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b03-decider-avec-un-test")


if __name__ == "__main__":
    moments.miniature("b03-vous-etes-ici", {4, 5}, "Vous êtes ici : moments 4 et 5 de la carte d’une étude")
    lazarsfeld()
    cibles()
    relations()
    niveaux()
    decision()
