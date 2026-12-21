"""Figure « trois couches » de la séance A-02 (Situer les sciences humaines parmi les sciences).

Simulation d'illustration, non données d'enquête. Une issue binaire dépend de K = 5 000 facteurs
gaussiens indépendants pondérés, plus un bruit irréductible qui fixe le plafond de prédiction.
Connaissant les m premiers facteurs, la part de prédictions justes vaut 1/2 + arcsin(rho_m)/pi,
où rho_m est la corrélation entre le prédicteur partiel et la variable latente (calcul exact).

Poids (choix d'illustration) : 0,3^(k-1) pour la loi, k^-0,85 pour la statistique,
k^-0,6 pour l'interprétation ; plafonds 93 %, 81 % et 75 %
(le plafond baisse d'une couche à l'autre, comme l'incertitude croît).
Repère : premier m couvrant 90 % de l'écart entre le hasard (50 %) et le plafond.

Surajustement : régime statistique tronqué à 1 000 facteurs, 300 cas d'apprentissage,
10 000 cas nouveaux, moindres carrés (norme minimale quand p >= n), 20 tirages, graine 20261221.

Usage : python3 scripts/figures/fig_trois_couches.py  (écrit static/img/fig-trois-couches-facteurs.png)
Résultats attendus : repères 2, 10 et 261 facteurs ; 20 facteurs -> 77 % de cas nouveaux,
450 facteurs -> 100 % des cas connus et 60 % des cas nouveaux.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

SEED, K = 20261221, 5000
k = np.arange(1, K + 1)
REGIMES = [("Loi", 0.3 ** (k - 1), 0.93, "#1f3b73", "-"),
           ("Statistique", k ** -0.85, 0.81, "#b85c00", "--"),
           ("Interprétation", k ** -0.6, 0.75, "#5a7d2a", ":")]


def courbe(w, plafond):
    w2 = w ** 2
    s = w2.sum()
    rho_max = np.sin((plafond - 0.5) * np.pi)
    bruit = s * (1 / rho_max ** 2 - 1)
    return 0.5 + np.arcsin(np.sqrt(np.cumsum(w2) / (s + bruit))) / np.pi


def surajustement(p_liste=(5, 10, 20, 50, 100, 200, 450), n_app=300, n_test=10000, tirages=20):
    rng = np.random.default_rng(SEED)
    ks = 1000
    w = np.arange(1, ks + 1) ** -0.85
    s = (w ** 2).sum()
    sig = np.sqrt(s * (1 / np.sin(0.31 * np.pi) ** 2 - 1))

    def tirage(n):
        x = rng.standard_normal((n, ks))
        return x, np.sign(x @ w + sig * rng.standard_normal(n))

    app = {p: [] for p in p_liste}
    test = {p: [] for p in p_liste}
    for _ in range(tirages):
        xa, ya = tirage(n_app)
        xt, yt = tirage(n_test)
        for p in p_liste:
            a = np.c_[np.ones(n_app), xa[:, :p]]
            b = np.linalg.pinv(a) @ ya
            app[p].append(np.mean(np.sign(a @ b) == ya))
            test[p].append(np.mean(np.sign(np.c_[np.ones(n_test), xt[:, :p]] @ b) == yt))
    return {p: (np.mean(app[p]), np.mean(test[p])) for p in p_liste}


def main():
    racine = Path(__file__).resolve().parents[2]
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.dpi": 400, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    for nom, w, pl, c, ls in REGIMES:
        acc = courbe(w, pl)
        m90 = int(k[np.argmax(acc >= 0.5 + 0.9 * (pl - 0.5))])
        print(f"{nom}: plafond {acc[-1]:.3f}, repère {m90} facteurs")
        ax.plot(k, acc * 100, color=c, ls=ls, lw=1.8)
        ax.plot([m90], [acc[m90 - 1] * 100], "o", color=c, ms=5, zorder=3)
        ax.annotate(str(m90), (m90, acc[m90 - 1] * 100), xytext=(4, -11), textcoords="offset points",
                    color=c, fontsize=8)
        ax.text(K * 1.15, acc[-1] * 100, f"{nom} ({acc[-1] * 100:.0f} %)", color=c, va="center")
    ax.axhline(50, color="#6B6B6B", lw=0.8, zorder=0)
    ax.text(1.05, 51, "hasard", color="#6B6B6B", fontsize=8, va="bottom")
    ax.set_xscale("log")
    ax.set_xlim(0.85, K * 1.05)
    ax.set_ylim(48, 97)
    ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
    ax.xaxis.set_minor_locator(FixedLocator([]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: {1: "1", 10: "10", 100: "100", 1000: "1k"}.get(int(v), "")))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.set_xlabel("Nombre de facteurs connus (échelle logarithmique)")
    ax.set_ylabel("Prédictions justes")
    ax.set_title("Peu de facteurs suffisent à la loi ; l’interprétation en réclame des centaines", loc="left")
    fig.savefig(racine / "static/img/fig-trois-couches-facteurs.png")
    for p, (a, t) in surajustement().items():
        print(f"{p} facteurs : cas connus {a:.3f}, cas nouveaux {t:.3f}")


if __name__ == "__main__":
    main()
