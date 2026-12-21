"""Figures de la séance A-01 (penser en chercheur face à l'expert, au témoin et à l'opinion)."""
from charte import *
import random


def echelle():
    L, H = 600, 340
    fig, ax = nouvelle(L, H)
    marches = [("l’opinion", ["aucune vérité", "sur un fait"]),
               ("le témoin", ["vaut s’il est prudent,", "collectif", "et débattu"]),
               ("l’expert", ["fiable quand", "le domaine", "est balisé"]),
               ("le chercheur", ["ouvre des champs", "de connaissance", "nouveaux"])]
    base, l = 260, 136
    for i, (nom, lignes) in enumerate(marches):
        x = 20 + i * (l + 6)
        h = 70 + i * 46
        boite(ax, x, base - h, l, h, "", fond="mist" if i < 3 else "ink")
        col = PAPER if i == 3 else INK
        texte(ax, x + 10, base - h + 20, nom, gras=True, couleur=col)
        for j, t in enumerate(lignes):
            texte(ax, x + 10, base - h + 44 + j * 17, t, taille=T_PETIT, couleur=PAPER if i == 3 else SLATE)
    fleche(ax, (20, 286), (580, 286), lw=TRAIT2)
    texte(ax, 20, 306, "des régimes de production des énoncés, du moins au plus contrôlé", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 326, "on circule d’une marche à l’autre ; l’échelle ne classe pas des personnes", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a01-echelle-des-regimes")


def quatre_objectifs():
    L, H = 600, 210
    fig, ax = nouvelle(L, H)
    rnd = random.Random(3)
    titres = [("décrire", "dresser le portrait", "d’une population"),
              ("comparer", "mesurer ce qui", "sépare des groupes"),
              ("expliquer", "relier un phénomène", "à des facteurs"),
              ("suivre", "observer les mêmes", "au fil du temps")]
    for i, (t, s1, s2) in enumerate(titres):
        x = 10 + i * 148
        ax.add_patch(Rectangle((x, 10), 136, 120, facecolor=PAPER, edgecolor=RULE, lw=REPERE))
        cx, cy = x + 68, 70
        if i == 0:
            for _ in range(14):
                point(ax, cx + rnd.uniform(-40, 40), cy + rnd.uniform(-34, 34), r=4)
        elif i == 1:
            for _ in range(7):
                point(ax, cx - 30 + rnd.uniform(-18, 18), cy + rnd.uniform(-34, 34), r=4)
                point(ax, cx + 30 + rnd.uniform(-18, 18), cy + rnd.uniform(-34, 34), r=4, plein=False)
            ligne(ax, [cx, cx], [cy - 40, cy + 40], lw=REPERE, couleur=FOLIO, tiret=True)
        elif i == 2:
            for j in range(10):
                xx = cx - 45 + j * 10
                point(ax, xx, cy + 30 - j * 6 + rnd.uniform(-8, 8), r=4)
            fleche(ax, (cx - 50, cy + 44), (cx + 54, cy - 36), lw=REPERE, couleur=SLATE)
        else:
            pts = [(rnd.uniform(-14, 14), rnd.uniform(-34, 34)) for _ in range(6)]
            for dx, dy in pts:
                point(ax, cx - 34 + dx, cy + dy, r=4)
                point(ax, cx + 34 + dx, cy + dy + rnd.uniform(-8, 8), r=4, plein=False)
                ligne(ax, [cx - 34 + dx, cx + 34 + dx], [cy + dy, cy + dy], lw=REPERE, couleur=FOLIO)
            texte(ax, cx - 34, 22, "t1", ha="center", taille=T_PETIT, couleur=SLATE)
            texte(ax, cx + 34, 22, "t2", ha="center", taille=T_PETIT, couleur=SLATE)
        texte(ax, x, 150, t, gras=True)
        texte(ax, x, 172, s1, taille=T_PETIT, couleur=SLATE)
        texte(ax, x, 190, s2, taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a01-quatre-objectifs")


def reproduire_repliquer():
    L, H = 600, 340
    fig, ax = nouvelle(L, H)
    x0, y0, c, r = 140, 60, 222, 116
    texte(ax, x0 + c / 2, 30, "mêmes données", gras=True, ha="center")
    texte(ax, x0 + c * 1.5, 30, "nouvelles données", gras=True, ha="center")
    texte(ax, x0 - 14, y0 + r / 2, "même analyse", gras=True, ha="right")
    texte(ax, x0 - 14, y0 + r * 1.5, "autre analyse", gras=True, ha="right")
    cases = [(0, 0, "reproductibilité", ["retrouver les mêmes", "résultats en refaisant", "l’analyse"], "ink"),
             (1, 0, "réplicabilité", ["retrouver des résultats", "cohérents avec de", "nouvelles données"], "ink"),
             (0, 1, "robustesse", ["la conclusion résiste", "à d’autres choix", "d’analyse"], None),
             (1, 1, "généralisabilité", ["la conclusion vaut", "au-delà de l’étude", "et de ses choix"], None)]
    for i, j, nom, lignes, fond in cases:
        x, y = x0 + i * c, y0 + j * r
        boite(ax, x, y, c - 6, r - 6, "", fond="mist" if fond else None, bord=INK if fond else FOLIO)
        texte(ax, x + 12, y + 26, nom, gras=True, couleur=INK if fond else SLATE)
        for k_, t in enumerate(lignes):
            texte(ax, x + 12, y + 52 + k_ * 18, t, taille=T_PETIT, couleur=INK if fond else SLATE)
    texte(ax, x0, y0 + 2 * r + 16, "en gris : les deux exigences définies dans la séance", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a01-reproduire-repliquer")


def quatre_etapes():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    etapes = [("1", "construire la problématique", 40, 40), ("2", "collecter les données", 340, 40),
              ("3", "analyser les résultats", 340, 200), ("4", "interpréter", 40, 200)]
    for n, t, x, y in etapes:
        boite(ax, x, y, 220, 56, "", fond="mist")
        texte(ax, x + 14, y + 28, n, gras=True, taille=T_TITRE)
        texte(ax, x + 40, y + 28, t)
    fleche(ax, (262, 68), (338, 68), lw=TRAIT)
    fleche(ax, (450, 98), (450, 198), lw=TRAIT)
    fleche(ax, (338, 228), (262, 228), lw=TRAIT)
    fleche(ax, (150, 198), (150, 98), lw=TRAIT)
    fleche(ax, (338, 210), (262, 92), tiret=True, couleur=SLATE)
    texte(ax, 40, 282, "en tirets : les allers-retours des démarches inductives (ordre logique, pas toujours chronologique)", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a01-quatre-etapes")


if __name__ == "__main__":
    echelle()
    quatre_objectifs()
    reproduire_repliquer()
    quatre_etapes()
