"""Figures de la séance B-01 (cadrer une étude et explorer le terrain)."""
import random
import numpy as np
from charte import *
import moments


def transformations():
    L, H = 600, 280
    fig, ax = nouvelle(L, H)
    etapes = [("délimitation", ["définir", "l’objet"]), ("sélection", ["poser des", "questions"]),
              ("tri", ["coder les", "réponses"]), ("lecture", ["analyser", "une partie"])]
    texte(ax, 20, 125, "le monde", gras=True)
    hs = [150, 118, 90, 66, 46]
    for i in range(5):
        x = 100 + i * 96
        h = hs[i]
        if i < 4:
            ax.add_patch(Polygon([(x, 125 - h / 2), (x + 96, 125 - hs[i + 1] / 2), (x + 96, 125 + hs[i + 1] / 2), (x, 125 + h / 2)],
                                 closed=True, facecolor=MIST if i % 2 == 0 else PAPER, edgecolor=INK, lw=TRAIT2, zorder=1))
            nom, verbe = etapes[i]
            texte(ax, x + 48, 125, nom, gras=True, ha="center", taille=T_PETIT)
            for j, t in enumerate(verbe):
                texte(ax, x + 48, 218 + j * 17, t, ha="center", taille=T_PETIT, couleur=SLATE)
    boite(ax, 484, 102, 96, 46, "résultats", fond="ink", gras=True, taille=T_PETIT)
    texte(ax, 20, 266, "chaque transformation est un choix : on l’écrit, on le justifie, on le soumet au contrôle", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b01-quatre-transformations")


def demande_question():
    L, H = 600, 430
    fig, ax = nouvelle(L, H)
    rdv = [("1er rendez-vous", "la demande", "« une enquête sur les jeunes et les réseaux sociaux »", None),
           ("", "la reformulation", "« comment toucher les 15-25 ans avec l’information municipale ? »", "mist")]
    texte(ax, 20, 24, "1er rendez-vous", gras=True, taille=T_PETIT, couleur=SLATE)
    boite(ax, 150, 10, 430, 56, "")
    texte(ax, 164, 28, "la demande", gras=True, taille=T_PETIT)
    texte(ax, 164, 48, "« une enquête sur les jeunes et les réseaux sociaux »", taille=T_PETIT)
    fleche(ax, (365, 68), (365, 86))
    boite(ax, 150, 88, 430, 56, "", fond="mist")
    texte(ax, 164, 106, "la reformulation", gras=True, taille=T_PETIT)
    texte(ax, 164, 126, "« comment toucher les 15-25 ans avec l’information municipale ? »", taille=T_PETIT)
    texte(ax, 20, 184, "2e rendez-vous", gras=True, taille=T_PETIT, couleur=SLATE)
    fleche(ax, (260, 146), (260, 168)); fleche(ax, (470, 146), (470, 168))
    boite(ax, 150, 170, 206, 96, "")
    texte(ax, 162, 188, "question d’action", gras=True, taille=T_PETIT)
    texte(ax, 162, 206, "elle appartient à la mairie", taille=T_PETIT, couleur=SLATE)
    for j, t in enumerate(["recruter un service civique,", "ou réorienter le budget ?"]):
        texte(ax, 162, 230 + j * 18, t, taille=T_PETIT)
    boite(ax, 370, 170, 210, 96, "", fond="ink")
    texte(ax, 382, 188, "question de départ", gras=True, taille=T_PETIT, couleur=PAPER)
    texte(ax, 382, 206, "elle appartient à l’étude", taille=T_PETIT, couleur=PAPER)
    for j, t in enumerate(["par quels canaux les jeunes", "s’informent-ils de la vie locale ?"]):
        texte(ax, 382, 230 + j * 18, t, taille=T_PETIT, couleur=PAPER)
    texte(ax, 20, 320, "3e rendez-vous", gras=True, taille=T_PETIT, couleur=SLATE)
    fleche(ax, (475, 268), (475, 296))
    boite(ax, 150, 298, 430, 74, "")
    texte(ax, 164, 316, "le périmètre", gras=True, taille=T_PETIT)
    texte(ax, 164, 336, "les lycéens et les jeunes suivis par la mission locale,", taille=T_PETIT)
    texte(ax, 164, 354, "résultats livrés avant le vote du budget", taille=T_PETIT)
    texte(ax, 20, 404, "l’étude éclaire la décision ; elle ne la prend pas", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b01-de-la-demande-a-la-question")


FORMES = ["o", "s", "^", "D"]


def _forme(ax, x, y, f, r=5):
    if f == "o":
        point(ax, x, y, r=r)
    elif f == "s":
        ax.add_patch(Rectangle((x - r, y - r), 2 * r, 2 * r, facecolor=INK, edgecolor=INK, zorder=4))
    elif f == "^":
        ax.add_patch(Polygon([(x, y - r * 1.2), (x - r * 1.1, y + r * 0.8), (x + r * 1.1, y + r * 0.8)], closed=True, facecolor=PAPER, edgecolor=INK, lw=TRAIT2, zorder=4))
    else:
        ax.add_patch(Polygon([(x, y - r * 1.3), (x + r * 1.1, y), (x, y + r * 1.3), (x - r * 1.1, y)], closed=True, facecolor=PAPER, edgecolor=INK, lw=TRAIT2, zorder=4))


def diversite():
    L, H = 600, 330
    fig, ax = nouvelle(L, H)
    rnd = random.Random(11)
    pop = ["o"] * 24 + ["s"] * 8 + ["^"] * 5 + ["D"] * 3
    rnd.shuffle(pop)
    texte(ax, 300, 18, "la population : quatre situations, de fréquences inégales", gras=True, taille=T_PETIT, ha="center")
    for i, f in enumerate(pop):
        _forme(ax, 110 + (i % 20) * 20, 46 + (i // 20) * 24, f)
    fleche(ax, (220, 100), (150, 140)); fleche(ax, (380, 100), (450, 140))
    texte(ax, 150, 160, "enquête par questionnaire", gras=True, taille=T_PETIT, ha="center")
    texte(ax, 150, 178, "reproduire les proportions", taille=T_PETIT, ha="center", couleur=SLATE)
    ech = ["o"] * 6 + ["s"] * 2 + ["^"] + ["D"]
    for i, f in enumerate(ech):
        _forme(ax, 70 + (i % 5) * 40, 212 + (i // 5) * 30, f)
    texte(ax, 450, 160, "pré-enquête", gras=True, taille=T_PETIT, ha="center")
    texte(ax, 450, 178, "couvrir chaque situation", taille=T_PETIT, ha="center", couleur=SLATE)
    pre = ["o", "o", "s", "s", "^", "^", "D", "D"]
    for i, f in enumerate(pre):
        _forme(ax, 390 + (i % 4) * 40, 212 + (i // 4) * 30, f)
    ligne(ax, [300, 300], [150, 280], lw=REPERE, couleur=RULE)
    texte(ax, 20, 308, "rond : lycéen   carré : apprenti   triangle : jeune actif   losange : étudiant (exemple fictif)", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "b01-diversite-et-representativite")


def saturation():
    L, H = 600, 320
    fig = plt.figure(figsize=(L / 72, H / 72), dpi=72)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.10, 0.17, 0.66, 0.76])
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    n = np.arange(0, 31)
    homo = 30 * (1 - np.exp(-n / 3.6))
    vari = 46 * (1 - np.exp(-n / 9.0))
    ax.plot(n, homo, color=INK, lw=TRAIT)
    ax.plot(n, vari, color=INK, lw=TRAIT, ls=(0, (5, 3)))
    ax.text(31, homo[-1], "population\nhomogène", va="center", fontproperties=fp, color=INK, clip_on=False)
    ax.text(31, vari[-1], "population\nvariée", va="center", fontproperties=fp, color=INK, clip_on=False)
    ax.axvspan(10, 14, color=MIST, zorder=0)
    ax.text(12, 3, "vers 12\nentretiens", ha="center", fontproperties=fp, color=SLATE)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 50)
    ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    style_graphique(ax)
    libelles_axes(ax, "nombre d’entretiens", "thèmes distincts recueillis")
    return enregistrer(fig, "b01-saturation")


if __name__ == "__main__":
    moments.miniature("b01-vous-etes-ici", {1, 3}, "Vous êtes ici : moments 1 et 3 de la carte d’une étude")
    transformations()
    demande_question()
    diversite()
    saturation()
