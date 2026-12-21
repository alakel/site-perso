"""La carte des douze moments (séance A-03) et sa version miniature pour les séances B."""
from charte import *

ETAPES = [("A", "Problématiser l’étude", [1, 2, 3, 4]),
          ("B", "Concevoir la méthodologie", [5, 6, 7]),
          ("C", "Conduire l’étude", [8, 9]),
          ("D", "Analyser, interpréter, discuter", [10, 11, 12])]
MOMENTS = {1: "Définir les objectifs", 2: "Lire l’état de l’art", 3: "Mobiliser l’expérience",
           4: "Définir les hypothèses", 5: "Constituer les variables", 6: "Constituer l’échantillon",
           7: "Organiser le plan de collecte", 8: "Recueillir les données", 9: "Nettoyer et recoder",
           10: "Analyser les données", 11: "Interpréter les analyses", 12: "Discuter et communiquer"}


def carte(nom="a03-carte-des-douze-moments"):
    L, H = 600, 526
    fig, ax = nouvelle(L, H)
    xl = 214                      # la ligne
    y, ys, pas, saut = 44, {}, 34, 18
    for _, _, ms in ETAPES:
        for m in ms:
            ys[m] = y
            y += pas
        y += saut
    # zones
    haut_rev, bas_rev = ys[1] - 22, ys[7] + 20
    ax.add_patch(Rectangle((190, haut_rev), 396, bas_rev - haut_rev, facecolor=MIST, edgecolor="none", zorder=0))
    texte(ax, 576, haut_rev + 16, "espace de révision", gras=True, ha="right", taille=T_PETIT)
    texte(ax, 576, haut_rev + 34, "on peut tout reprendre", ha="right", taille=T_PETIT, couleur=SLATE)
    haut_exp = ys[9] - 20
    ax.add_patch(Rectangle((190, haut_exp), 396, ys[12] + 22 - haut_exp, facecolor=PAPER, edgecolor=RULE, lw=REPERE, zorder=0))
    texte(ax, 576, haut_exp + 16, "espace d’exploitation", gras=True, ha="right", taille=T_PETIT)
    texte(ax, 576, haut_exp + 34, "on travaille avec les données", ha="right", taille=T_PETIT, couleur=SLATE)
    texte(ax, 576, haut_exp + 52, "recueillies", ha="right", taille=T_PETIT, couleur=SLATE)
    # la ligne
    ligne(ax, [xl, xl], [ys[1], ys[12]], lw=3)
    # allers-retours dans l'espace de révision
    for a, b in [(4, 2), (7, 5)]:
        fleche(ax, (560, ys[a]), (560, ys[b]), courbe=0.6, lw=REPERE, couleur=SLATE)
    texte(ax, 576, (ys[4] + ys[5]) / 2, "allers-retours", ha="right", taille=T_PETIT, couleur=SLATE)
    # étapes
    for lettre, titre, ms in ETAPES:
        y0, y1 = ys[ms[0]], ys[ms[-1]]
        ligne(ax, [176, 176], [y0 - 8, y1 + 8], lw=TRAIT2)
        texte(ax, 20, y0 - 2, f"Étape {lettre}", gras=True, taille=T_PETIT)
        mots = titre.split(" ")
        l1, l2 = " ".join(mots[:2]), " ".join(mots[2:])
        texte(ax, 20, y0 + 17, l1, taille=T_PETIT, couleur=SLATE)
        if l2:
            texte(ax, 20, y0 + 34, l2, taille=T_PETIT, couleur=SLATE)
    # stations
    for m, yy in ys.items():
        if m == 8:
            ax.add_patch(Rectangle((xl - 26, yy - 4), 372, 8, facecolor=INK, edgecolor="none", zorder=4))
            texte(ax, xl + 22, yy - 15, f"{m}  {MOMENTS[m]}", gras=True)
            texte(ax, 576, yy - 15, "point de non-retour", gras=True, ha="right", taille=T_PETIT)
            continue
        point(ax, xl, yy, r=6, plein=False, z=6)
        texte(ax, xl + 22, yy, f"{m}  {MOMENTS[m]}")
    return enregistrer(fig, nom)


def miniature(nom, actifs, legende):
    """Ligne horizontale des douze moments ; les moments traités sont en noir."""
    L, H = 600, 92
    fig, ax = nouvelle(L, H)
    x0, pas, saut, y = 24, 40, 22, 40
    xs, x = {}, x0
    for _, _, ms in ETAPES:
        for m in ms:
            xs[m] = x
            x += pas
        x += saut
    ligne(ax, [xs[1], xs[12]], [y, y], lw=2, couleur=FOLIO)
    for lettre, _, ms in ETAPES:
        texte(ax, (xs[ms[0]] + xs[ms[-1]]) / 2, 12, lettre, gras=True, ha="center", taille=T_PETIT, couleur=SLATE)
    for m, xx in xs.items():
        if m == 8:
            ax.add_patch(Rectangle((xx - 2.5, y - 12), 5, 24, facecolor=INK if m in actifs else FOLIO, edgecolor="none", zorder=5))
        else:
            point(ax, xx, y, r=7 if m in actifs else 5, plein=m in actifs, z=6, couleur=INK if m in actifs else FOLIO)
        texte(ax, xx, y + 22, str(m), ha="center", taille=T_PETIT, gras=m in actifs, couleur=INK if m in actifs else FOLIO)
    texte(ax, x0 - 6, y + 44, legende, taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, nom)


if __name__ == "__main__":
    carte()
    miniature("b01-vous-etes-ici", {1, 3}, "Vous êtes ici : moments 1 et 3 de la carte d’une étude")
    miniature("b02-vous-etes-ici", {2}, "Vous êtes ici : moment 2 de la carte d’une étude")
    miniature("b03-vous-etes-ici", {4, 5}, "Vous êtes ici : moments 4 et 5 de la carte d’une étude")
