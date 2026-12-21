"""Figures de la séance B-02 (faire le point sur ce que l'on sait)."""
from charte import *
from matplotlib.patches import Circle as Cercle
import moments


def profil():
    L, H = 600, 280
    fig, ax = nouvelle(L, H)
    echelles = ["légitimité", "méthode", "pertinence"]
    sources = [("article rigoureux hors sujet", (3, 3, 0), ("exclu", "pertinence nulle")),
               ("rapport d’expert ciblé", (2, 2, 3), ("retenu", "limites signalées")),
               ("témoignage très pertinent", (1, 1, 3), ("pré-enquête", "aucune conclusion"))]
    x0, pas, gap = 200, 16, 30
    def xe(j):
        return x0 + j * (3 * pas + gap)
    for j, e in enumerate(echelles):
        texte(ax, xe(j) + 1.5 * pas, 22, e, gras=True, taille=T_PETIT, ha="center")
        for v in range(4):
            texte(ax, xe(j) + v * pas, 44, str(v), taille=T_PETIT, ha="center", couleur=SLATE)
    texte(ax, 438, 22, "décision", gras=True, taille=T_PETIT)
    for i, (nom, notes, dec) in enumerate(sources):
        y = 84 + i * 58
        ligne(ax, [20, 580], [y - 26, y - 26], lw=REPERE, couleur=RULE)
        texte(ax, 20, y, nom, taille=T_PETIT)
        for j, n in enumerate(notes):
            ligne(ax, [xe(j), xe(j) + 3 * pas], [y, y], lw=REPERE, couleur=FOLIO)
            for v in range(4):
                point(ax, xe(j) + v * pas, y, r=2.5, plein=False, couleur=FOLIO)
            point(ax, xe(j) + n * pas, y, r=6)
        texte(ax, 438, y - 9, dec[0], taille=T_PETIT, gras=True)
        texte(ax, 438, y + 9, dec[1], taille=T_PETIT, couleur=SLATE)
    ligne(ax, [20, 580], [84 + 3 * 58 - 26, 84 + 3 * 58 - 26], lw=REPERE, couleur=RULE)
    texte(ax, 20, 254, "aucun total : 3 + 3 + 0 ferait 6, plus que 1 + 1 + 3, pour une source inutile", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b02-un-profil-pas-un-total")


def dix_reprises():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    boite(ax, 210, 118, 180, 60, "", fond="ink")
    texte(ax, 300, 138, "étude originale", gras=True, ha="center", couleur=PAPER)
    texte(ax, 300, 158, "source primaire", ha="center", taille=T_PETIT, couleur=PAPER)
    boite(ax, 210, 16, 180, 56, "", fond="mist")
    texte(ax, 300, 36, "méta-analyse", gras=True, ha="center")
    texte(ax, 300, 55, "source secondaire", ha="center", taille=T_PETIT, couleur=SLATE)
    fleche(ax, (300, 116), (300, 74))
    for k_, y in enumerate([20, 56]):
        boite(ax, 100, y, 52, 22, "", fond="ink")
        fleche(ax, (154, y + 11), (206, 30 + k_ * 16), lw=REPERE)
    texte(ax, 20, 98, "autres études primaires", taille=T_PETIT, couleur=SLATE)
    for k_ in range(10):
        x = 34 + k_ * 56
        boite(ax, x, 236, 44, 26, "", bord=FOLIO)
        ligne(ax, [x + 6, x + 38], [245, 245], lw=REPERE, couleur=FOLIO)
        ligne(ax, [x + 6, x + 30], [253, 253], lw=REPERE, couleur=FOLIO)
        fleche(ax, (x + 22, 234), (300 + (x + 22 - 300) * 0.25, 180), lw=REPERE, couleur=FOLIO)
    texte(ax, 20, 282, "dix reprises de seconde main (presse, billets) : une seule observation, pas dix", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b02-dix-reprises-une-etude")


def booleens():
    L, H = 600, 210
    fig, ax = nouvelle(L, H)
    cas = [("ET", "jeunes AND TikTok", "les deux à la fois"),
           ("OU", "jeunes OR adolescents", "l’un ou l’autre"),
           ("SAUF", "TikTok NOT Facebook", "le premier sans le second")]
    for i, (op, req, sens) in enumerate(cas):
        cx = 100 + i * 200
        a, b = (cx - 22, 82), (cx + 22, 82)
        r = 40
        from matplotlib.patches import Wedge
        import numpy as np
        if op == "OU":
            for c in (a, b):
                ax.add_patch(Cercle(c, r, facecolor=MIST, edgecolor="none", zorder=1))
        elif op == "ET":
            t = np.linspace(0, 2 * np.pi, 200)
            pts = [(a[0] + r * np.cos(u), a[1] + r * np.sin(u)) for u in t if (a[0] + r * np.cos(u) - b[0]) ** 2 + (a[1] + r * np.sin(u) - b[1]) ** 2 <= r * r]
            pts2 = [(b[0] + r * np.cos(u), b[1] + r * np.sin(u)) for u in t if (b[0] + r * np.cos(u) - a[0]) ** 2 + (b[1] + r * np.sin(u) - a[1]) ** 2 <= r * r]
            lens = sorted(pts + pts2, key=lambda p: np.arctan2(p[1] - 82, p[0] - cx))
            ax.add_patch(Polygon(lens, closed=True, facecolor=INK, edgecolor="none", zorder=1))
        else:
            ax.add_patch(Cercle(a, r, facecolor=MIST, edgecolor="none", zorder=1))
            ax.add_patch(Cercle(b, r, facecolor=PAPER, edgecolor="none", zorder=1.5))
        for c in (a, b):
            ax.add_patch(Cercle(c, r, facecolor="none", edgecolor=INK, lw=TRAIT2, zorder=2))
        texte(ax, cx, 18, op, gras=True, ha="center")
        texte(ax, cx, 148, req, ha="center", taille=T_PETIT)
        texte(ax, cx, 168, sens, ha="center", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 198, "en gris ou en noir : les documents que la requête retient", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b02-operateurs-booleens")


def flux():
    L, H = 600, 440
    fig, ax = nouvelle(L, H)
    etapes = [("requêtes dans quatre bases (journal de recherche)", "420 références identifiées", None),
              ("dédoublonnage", "312 références", ["108 doublons"]),
              ("passe 1 : titre, résumé, conclusion", "74 textes", ["238 écartés"]),
              ("passe 2 : introduction, méthode, notes", "31 textes", ["43 écartés :", "hors sujet, sans méthode"]),
              ("passe 3 : lecture complète", "15 textes au cœur de l’état de l’art", ["16 gardés en appui"])]
    for i, (quoi, combien, ecart) in enumerate(etapes):
        y = 20 + i * 84
        boite(ax, 20, y, 372, 56, "", fond="ink" if i == 4 else ("mist" if i == 0 else None))
        col = PAPER if i == 4 else INK
        texte(ax, 32, y + 18, combien, gras=True, couleur=col, taille=T_PETIT)
        texte(ax, 32, y + 38, quoi, taille=T_PETIT, couleur=PAPER if i == 4 else SLATE)
        if i < 4:
            fleche(ax, (200, y + 58), (200, y + 82), lw=TRAIT2)
        if ecart:
            yc = y - 14
            fleche(ax, (200, yc), (414, yc), lw=REPERE, couleur=FOLIO)
            h = 18 * len(ecart) + 10
            boite(ax, 416, yc - h / 2, 164, h, "", bord=FOLIO)
            for j, t in enumerate(ecart):
                texte(ax, 424, yc + (j - (len(ecart) - 1) / 2) * 18, t, taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 428, "effectifs d’un exemple fictif ; forme inspirée du diagramme PRISMA 2020", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b02-flux-de-tri")


def matrice():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    facteurs = ["âge", "diplôme", "ancienneté", "usage du\nnumérique"]
    sources = [("enquête nationale", ["+", "+", "", "+"]),
               ("étude qualitative", ["", "", "+", "m"]),
               ("baromètre annuel", ["+", "0", "", "+"]),
               ("thèse récente", ["−", "", "+", ""]),
               ("rapport d’institut", ["+", "+", "0", ""])]
    x0, c, y0, r = 170, 100, 50, 40
    for j, f in enumerate(facteurs):
        texte(ax, x0 + j * c + c / 2, 28, f, gras=True, taille=T_PETIT, ha="center")
    for i, (s_, cases) in enumerate(sources):
        y = y0 + i * r
        texte(ax, 20, y + r / 2, s_, taille=T_PETIT)
        for j, v in enumerate(cases):
            x = x0 + j * c
            ax.add_patch(Rectangle((x, y), c, r, facecolor=MIST if v == "" else PAPER, edgecolor=RULE, lw=REPERE))
            if v == "m":
                texte(ax, x + c / 2, y + r / 2, "mécanisme", ha="center", taille=T_PETIT)
            elif v:
                texte(ax, x + c / 2, y + r / 2, v, ha="center", gras=True, taille=T_TITRE)
    texte(ax, 20, y0 + 5 * r + 22, "+ : relation positive   − : négative   0 : résultat nul   gris : facteur non traité", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, y0 + 5 * r + 42, "on ne compte pas les signes : un 0 n’est pas une case vide", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b02-matrice-de-synthese")


if __name__ == "__main__":
    moments.miniature("b02-vous-etes-ici", {2}, "Vous êtes ici : moment 2 de la carte d’une étude")
    profil()
    dix_reprises()
    booleens()
    flux()
    matrice()
