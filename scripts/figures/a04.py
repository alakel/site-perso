"""Figures de la séance A-04 (choisir sa manière d'observer)."""
import random
from charte import *


def notation():
    L, H = 600, 400
    fig, ax = nouvelle(L, H)
    plans = [("transversal", [["O"]], ["un état, à un moment"]),
             ("avant-après", [["O", "X", "O"]], ["une évolution,", "sans cause établie"]),
             ("série temporelle\ninterrompue", [["O", "O", "O", "X", "O", "O", "O"]], ["une rupture", "dans une tendance"]),
             ("quasi expérimental", [["O", "X", "O"], ["O", " ", "O"]], ["groupes peut-être", "différents au départ"]),
             ("expérimental", [["R", "O", "X", "O"], ["R", "O", " ", "O"]], ["le plus probant", "pour établir une cause"])]
    xn, pas, xd = 172, 24, 400
    texte(ax, 20, 20, "plan", gras=True, taille=T_PETIT, couleur=SLATE)
    texte(ax, xn - 8, 20, "notation", gras=True, taille=T_PETIT, couleur=SLATE)
    fleche(ax, (xn + 58, 20), (xn + 150, 20), lw=REPERE, couleur=SLATE)
    texte(ax, xn + 156, 20, "temps", taille=T_PETIT, couleur=SLATE)
    texte(ax, xd, 20, "ce que l’on peut dire", gras=True, taille=T_PETIT, couleur=SLATE)
    y = 40
    for nom, rangs, dire in plans:
        n = len(rangs)
        h = 30 * n + 20
        c = y + h / 2
        ligne(ax, [20, 580], [y, y], lw=REPERE, couleur=RULE)
        texte(ax, 20, c, nom, gras=True, taille=T_PETIT)
        for j, rang in enumerate(rangs):
            yy = c + (j - (n - 1) / 2) * 30
            for i, ch in enumerate(rang):
                if ch.strip():
                    texte(ax, xn + i * pas, yy, ch, gras=ch in "XR", ha="center")
        if n == 2 and rangs[0][0] != "R":
            ligne(ax, [xn - 12, xn + 2 * pas + 12], [c, c], lw=REPERE, tiret=True)
        for j, t in enumerate(dire):
            texte(ax, xd, c + (j - (len(dire) - 1) / 2) * 18, t, taille=T_PETIT)
        y += h
    ligne(ax, [20, 580], [y, y], lw=REPERE, couleur=RULE)
    texte(ax, 20, y + 20, "O : une observation    X : l’action étudiée    R : tirage au sort des groupes", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, y + 40, "tirets : deux groupes formés sans tirage au sort", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a04-notation-des-plans")


def tendance_cohorte_panel():
    L, H = 600, 340
    fig, ax = nouvelle(L, H)
    rnd = random.Random(7)
    lignes = [("étude de tendance", ["nouvel échantillon", "à chaque vague"]),
              ("étude de cohorte", ["nouvel échantillon", "de la même cohorte"]),
              ("panel", ["les mêmes individus,", "suivis"])]
    cxs = [300, 420, 540]
    for v, cx in enumerate(cxs):
        texte(ax, cx, 20, f"vague {v + 1}", gras=True, taille=T_PETIT, ha="center", couleur=SLATE)
    for r, (nom, note) in enumerate(lignes):
        y = 76 + r * 94
        texte(ax, 20, y - 18, nom, gras=True, taille=T_PETIT)
        for j, t in enumerate(note):
            texte(ax, 20, y + 2 + j * 18, t, taille=T_PETIT, couleur=SLATE)
        if r == 1:
            ax.add_patch(Rectangle((cxs[0] - 50, y - 36), cxs[-1] - cxs[0] + 100, 72, facecolor=MIST, edgecolor="none", zorder=0))
        for v, cx in enumerate(cxs):
            if r < 2:
                for _ in range(6):
                    point(ax, cx + rnd.uniform(-36, 36), y + rnd.uniform(-26, 26), r=4, plein=False)
            else:
                for k_ in range(6):
                    yy = y - 25 + k_ * 10
                    if v == 2 and k_ == 4:
                        ax.add_patch(Circle((cx, yy), 4, facecolor=PAPER, edgecolor=FOLIO, lw=REPERE, linestyle=(0, (2, 2)), zorder=4))
                    else:
                        point(ax, cx, yy, r=4)
                    if v < 2 and not (v == 1 and k_ == 4):
                        ligne(ax, [cx + 6, cxs[v + 1] - 6], [yy, yy], lw=REPERE, couleur=FOLIO)
    texte(ax, 20, 316, "gris : la cohorte (une promotion, une génération)    pointillé : un individu perdu (attrition)", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a04-tendance-cohorte-panel")


def lexis():
    L, H = 600, 420
    fig = plt.figure(figsize=(L / 72, H / 72), dpi=72)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.10, 0.12, 0.86, 0.84])
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    fb = POLICE[600].copy(); fb.set_size(T_PETIT)
    for naiss in range(1970, 2011, 5):
        ax.plot([naiss, naiss + 45], [0, 45], color=RULE if naiss % 10 else FOLIO, lw=REPERE, zorder=0)
    for annee, nom in [(2010, "en 2010"), (2025, "en 2025")]:
        ax.add_patch(Rectangle((annee - 0.5, 18), 1, 7, facecolor=INK, edgecolor="none", zorder=3))
        ax.text(annee + 1.2, 25.8, f"les 18-25 ans\n{nom}", va="bottom", fontproperties=fp, color=INK,
                bbox=dict(facecolor=PAPER, edgecolor="none", pad=1.5), zorder=5)
    for naiss in (1985, 1992, 2000, 2007):
        ax.plot([naiss, naiss + 40], [0, 40], color=INK, lw=TRAIT2, ls=(0, (4, 3)), zorder=2)
    fond = dict(facecolor=PAPER, edgecolor="none", pad=1.5)
    ax.text(2011.2, 15.6, "nés de 1985\nà 1992", fontproperties=fp, color=SLATE, va="top", bbox=fond, zorder=5)
    ax.text(2026.2, 15.6, "nés de 2000\nà 2007", fontproperties=fp, color=SLATE, va="top", bbox=fond, zorder=5)
    ax.set_xlim(1980, 2036)
    ax.set_ylim(0, 40)
    ax.set_aspect("auto")
    ax.set_xticks([1980, 1990, 2000, 2010, 2020, 2030])
    ax.set_yticks([0, 10, 18, 25, 30, 40])
    style_graphique(ax)
    libelles_axes(ax, "année de l’enquête (période)", "âge")
    ax.text(1981, 37.5, "année de l’enquête = année de naissance + âge", fontproperties=fb, color=INK)
    ax.text(1981, 35.2, "les diagonales sont des générations : à âge égal, on change", fontproperties=fp, color=SLATE)
    ax.text(1981, 33.2, "à la fois de génération et de période", fontproperties=fp, color=SLATE)
    return enregistrer(fig, "a04-diagramme-de-lexis")


def cinq_questions():
    L, H = 600, 430
    fig, ax = nouvelle(L, H)
    qs = [("1", "Quelle décision éclairer ?", ["à prendre : décrire, expliquer, tester", "déjà prise : évaluer ses effets"]),
          ("2", "Que cherche-t-on, que sait-on ?", ["processus, sens, inconnu : ouvert", "fréquences, facteurs connus : fermé"]),
          ("3", "Quelle intention ?", ["décrire, comparer, expliquer, suivre :", "elle désigne la famille de plans"]),
          ("4", "Peut-on intervenir ?", ["oui, au hasard : plan expérimental", "non : quasi-expérience, groupes existants"]),
          ("5", "Quel temps, quel accès ?", ["quelques semaines : transversal", "des mois, un accès durable : panel"])]
    for i, (n, q, rep) in enumerate(qs):
        y = 20 + i * 78
        boite(ax, 20, y, 252, 58, "", fond="mist")
        texte(ax, 34, y + 29, n, gras=True, taille=T_TITRE)
        texte(ax, 60, y + 29, q, gras=True, taille=T_PETIT)
        for j, r in enumerate(rep):
            fleche(ax, (274, y + 29), (292, y + 14 + j * 30), lw=REPERE)
            texte(ax, 298, y + 14 + j * 30, r, taille=T_PETIT)
        if i < 4:
            fleche(ax, (130, y + 58), (130, y + 76), lw=TRAIT2)
    return enregistrer(fig, "a04-cinq-questions")


def methodes_mixtes():
    L, H = 600, 300
    fig, ax = nouvelle(L, H)
    rangs = [("exploratoire", [("ouvert", "mist"), ("fermé", None)], ["l’ouvert prépare", "le questionnaire"]),
             ("explicatif", [("fermé", None), ("ouvert", "mist")], ["l’ouvert éclaire un", "résultat inattendu"])]
    for r, (nom, etapes, note) in enumerate(rangs):
        y = 30 + r * 80
        texte(ax, 20, y + 22, nom, gras=True)
        boite(ax, 140, y, 104, 44, etapes[0][0], fond=etapes[0][1])
        fleche(ax, (246, y + 22), (276, y + 22), lw=TRAIT)
        boite(ax, 278, y, 104, 44, etapes[1][0], fond=etapes[1][1])
        for j, t in enumerate(note):
            texte(ax, 398, y + 13 + j * 18, t, taille=T_PETIT, couleur=SLATE)
    y = 190
    texte(ax, 20, y + 42, "convergent", gras=True)
    boite(ax, 140, y, 104, 36, "ouvert", fond="mist")
    boite(ax, 140, y + 48, 104, 36, "fermé")
    fleche(ax, (246, y + 18), (276, y + 38), lw=TRAIT)
    fleche(ax, (246, y + 66), (276, y + 46), lw=TRAIT)
    boite(ax, 278, y + 20, 104, 44, "confronter", fond="ink", gras=True)
    texte(ax, 398, y + 33, "deux recueils menés", taille=T_PETIT, couleur=SLATE)
    texte(ax, 398, y + 51, "en même temps", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a04-methodes-mixtes")


def sens_du_temps():
    L, H = 600, 250
    fig, ax = nouvelle(L, H)
    fleche(ax, (30, 200), (580, 200), lw=TRAIT2)
    for x, t in [(60, "passé"), (300, "présent"), (540, "futur")]:
        ligne(ax, [x, x], [194, 206], lw=TRAIT2)
        texte(ax, x, 222, t, ha="center", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 36, "étude de cohorte", gras=True)
    boite(ax, 240, 56, 120, 36, "exposition", fond="mist")
    fleche(ax, (362, 74), (478, 74), lw=TRAIT)
    boite(ax, 480, 56, 100, 36, "issue")
    texte(ax, 368, 102, "on suit vers l’avant", taille=T_PETIT, couleur=SLATE)
    texte(ax, 20, 126, "étude cas-témoins", gras=True)
    boite(ax, 260, 140, 100, 36, "issue", fond="ink", gras=True)
    fleche(ax, (258, 158), (142, 158), lw=TRAIT)
    boite(ax, 20, 140, 120, 36, "exposition", fond="mist")
    texte(ax, 146, 186, "on remonte le temps : souvenirs, archives", taille=T_PETIT, couleur=SLATE)
    return enregistrer(fig, "a04-sens-du-temps")


if __name__ == "__main__":
    notation()
    tendance_cohorte_panel()
    lexis()
    cinq_questions()
    methodes_mixtes()
    sens_du_temps()
