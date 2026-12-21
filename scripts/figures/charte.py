"""Charte graphique des figures des séances (noir et blanc).

Toutes les figures des séances sont produites par des scripts qui importent ce module.
Unités : 1 unité = 1 px dans le SVG produit (figure en points, 72 dpi), axe y vers le bas.
Couleurs : les jetons de assets/css/tokens.css. Police : Inter Tight, celle du site,
lue dans static/fonts et convertie en instances statiques (400 et 600) dans un cache.
Le texte est converti en tracés (rendu identique partout) ; l'accessibilité passe par
le texte alternatif et la légende dans la page.
"""
from pathlib import Path
import os, tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Circle, Polygon

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "static" / "img"

INK, SLATE, FOLIO, MIST, RULE, PAPER = "#000000", "#53585e", "#818181", "#ededed", "#e4e4e4", "#ffffff"
TRAIT, TRAIT2, REPERE = 1.5, 1.0, 0.75
T_TITRE, T_TEXTE, T_PETIT = 15, 14, 13


def _polices():
    cache = Path(tempfile.gettempdir()) / "polices-seances"
    cache.mkdir(exist_ok=True)
    sorties = {400: cache / "InterTight-400.ttf", 600: cache / "InterTight-600.ttf"}
    if not all(p.exists() for p in sorties.values()):
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        src = RACINE / "static" / "fonts" / "InterTight-Variable-Latin.woff2"
        for poids, chemin in sorties.items():
            f = TTFont(src)
            f.flavor = None
            inst = instancer.instantiateVariableFont(f, {"wght": poids})
            inst.save(chemin)
    return {k: font_manager.FontProperties(fname=str(v)) for k, v in sorties.items()}


POLICE = _polices()
plt.rcParams.update({"svg.fonttype": "path", "svg.hashsalt": "seances", "path.simplify": False})


def nouvelle(largeur=600, hauteur=360):
    """Figure blanche de largeur x hauteur px, repère en px, origine en haut à gauche."""
    fig = plt.figure(figsize=(largeur / 72, hauteur / 72), dpi=72)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, largeur)
    ax.set_ylim(hauteur, 0)
    ax.axis("off")
    fig.patch.set_facecolor(PAPER)
    ax.add_patch(Rectangle((0, 0), largeur, hauteur, facecolor=PAPER, edgecolor="none", zorder=-10))
    return fig, ax


def texte(ax, x, y, s, taille=T_TEXTE, gras=False, couleur=INK, ha="left", va="center", rot=0, interligne=1.25, z=5):
    fp = (POLICE[600] if gras else POLICE[400]).copy()
    fp.set_size(taille)
    return ax.text(x, y, s, fontproperties=fp, color=couleur, ha=ha, va=va, rotation=rot,
                   linespacing=interligne, zorder=z)


def boite(ax, x, y, l, h, s="", fond=None, bord=INK, lw=TRAIT2, tiret=False, gras=False, taille=T_TEXTE,
          couleur=INK, ha="center", z=2):
    """Rectangle à coins droits ; fond None, 'mist', 'ink' ou une couleur."""
    fc = {None: PAPER, "mist": MIST, "ink": INK}.get(fond, fond)
    ax.add_patch(Rectangle((x, y), l, h, facecolor=fc, edgecolor=bord if bord else "none", lw=lw,
                           linestyle=(0, (4, 3)) if tiret else "-", zorder=z))
    if s:
        col = PAPER if fond == "ink" else couleur
        tx = x + l / 2 if ha == "center" else x + 10
        texte(ax, tx, y + h / 2, s, taille=taille, gras=gras, couleur=col, ha=ha, z=z + 1)


def fleche(ax, a, b, lw=TRAIT2, couleur=INK, tiret=False, tete=9, courbe=0.0, deux=False, z=3):
    if tiret and not deux and courbe == 0:
        import math
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        c = (b[0] - dx / d * tete, b[1] - dy / d * tete)
        ligne(ax, [a[0], c[0]], [a[1], c[1]], lw=lw, couleur=couleur, tiret=True, z=z)
        return fleche(ax, c, b, lw=lw, couleur=couleur, tete=tete, z=z)
    style = "<|-|>" if deux else "-|>"
    p = FancyArrowPatch(a, b, arrowstyle=f"{style},head_length={tete*0.09},head_width={tete*0.045}",
                        mutation_scale=10, lw=lw, color=couleur, linestyle=(0, (4, 3)) if tiret else "-",
                        connectionstyle=f"arc3,rad={courbe}", shrinkA=0, shrinkB=0, zorder=z, joinstyle="miter",
                        capstyle="butt")
    ax.add_patch(p)
    return p


def ligne(ax, xs, ys, lw=TRAIT2, couleur=INK, tiret=False, pointille=False, z=3):
    ls = (0, (4, 3)) if tiret else ((0, (1, 2.5)) if pointille else "-")
    ax.plot(xs, ys, lw=lw, color=couleur, linestyle=ls, zorder=z, solid_capstyle="butt")


def point(ax, x, y, r=4, plein=True, z=4, couleur=INK):
    ax.add_patch(Circle((x, y), r, facecolor=couleur if plein else PAPER, edgecolor=couleur, lw=TRAIT2, zorder=z))


def trame(ax, x, y, l, h, pas=6, z=1, couleur=FOLIO):
    """Hachures obliques dans un rectangle (variable de grain, sans couleur)."""
    ax.add_patch(Rectangle((x, y), l, h, facecolor="none", edgecolor=couleur, hatch="////", lw=0, zorder=z))


def enregistrer(fig, nom):
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / f"{nom}.svg"
    fig.savefig(chemin, format="svg", metadata={"Date": None, "Creator": None}, facecolor=PAPER)
    apercu = RACINE / "_interne" / "figures" / "apercus"
    if apercu.parent.parent.exists():
        apercu.mkdir(parents=True, exist_ok=True)
        fig.savefig(apercu / f"{nom}.png", format="png", dpi=144, facecolor=PAPER)
    plt.close(fig)
    print("écrit", chemin.relative_to(RACINE))
    return chemin


def style_graphique(ax):
    """Axes de données à la charte : deux axes, traits fins, graduations sobres."""
    for c in ("top", "right"):
        ax.spines[c].set_visible(False)
    for c in ("left", "bottom"):
        ax.spines[c].set_color(INK)
        ax.spines[c].set_linewidth(REPERE)
    ax.tick_params(colors=INK, width=REPERE, length=4, labelsize=T_PETIT)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(POLICE[400])
        lab.set_fontsize(T_PETIT)


def libelles_axes(ax, x, y):
    fp = POLICE[400].copy(); fp.set_size(T_PETIT)
    ax.set_xlabel(x, fontproperties=fp, color=INK)
    ax.set_ylabel(y, fontproperties=fp, color=INK)


def accolade_h(ax, x0, x1, y, h=6, lw=REPERE, couleur=INK):
    """Crochet horizontal ouvert vers le bas, de x0 à x1 (regroupe des éléments)."""
    ligne(ax, [x0, x0, x1, x1], [y + h, y, y, y + h], lw=lw, couleur=couleur)


def axes_donnees(fig, gauche, bas, largeur, hauteur, L, H):
    """Ajoute un repère de données placé en px (gauche, haut) dans une figure L x H."""
    return fig.add_axes([gauche / L, 1 - (bas) / H, largeur / L, hauteur / H])
