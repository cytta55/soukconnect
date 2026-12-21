"""TP5 : prédire, puis mesurer. Recherche par fourchette de prix : liste ou arbre ?

Lancer depuis la racine du dépôt :
    python -m mesures.bench_tp5           (n = 1 000 à 100 000)
    python -m mesures.bench_tp5 --grand   (ajoute n = 1 000 000, plus long)
"""

import bisect
import csv
import random
import sys
import time
from decimal import Decimal
from pathlib import Path

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.produit import ProduitEnStock

DOSSIER_RESULTATS = Path("docs/mesures")
NB_REQUETES = 20  # fourchettes interrogées à chaque mesure
RESULTATS_ATTENDUS = 10  # largeur de fourchette choisie pour obtenir ~10 produits


def generer_produits(n: int, hasard: random.Random) -> list[ProduitEnStock]:
    produits = []
    for i in range(n):
        centimes = hasard.randint(1_000, 90_000)  # de 10,00 à 900,00 DH
        prix = Decimal(centimes) / 100
        produits.append(ProduitEnStock(sku_numero(i), f"Article {i}", prix, 1))
    return produits


def generer_fourchettes(n: int, hasard: random.Random) -> list[tuple[Decimal, Decimal]]:
    largeur = Decimal(890 * RESULTATS_ATTENDUS) / n  # en DH : ~10 résultats attendus
    fourchettes = []
    for _ in range(NB_REQUETES):
        bas = Decimal(hasard.randint(1_000, 80_000)) / 100
        fourchettes.append((bas, bas + largeur))
    return fourchettes


def requetes_lineaires(produits, fourchettes) -> None:
    for bas, haut in fourchettes:
        filtrer_lineaire(produits, bas, haut)


def requetes_arbre(arbre, fourchettes) -> None:
    for bas, haut in fourchettes:
        arbre.rechercher_intervalle(bas, haut)


def requetes_dichotomie(tries, prix_tries, fourchettes) -> None:
    """Liste triée par prix + bisect : O(log n + k) par requête."""
    for bas, haut in fourchettes:
        debut = bisect.bisect_left(prix_tries, bas)
        fin = bisect.bisect_right(prix_tries, haut)
        tries[debut:fin]


def construire_arbre(produits) -> ArbrePrix:
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    return arbre


def par_requete(duree_ms: float) -> float:
    return round(duree_ms / NB_REQUETES, 5)


def mesurer_taille(n: int) -> dict:
    hasard = random.Random(n)  # graine fixe : mesures reproductibles
    produits = generer_produits(n, hasard)
    fourchettes = generer_fourchettes(n, hasard)

    debut = time.perf_counter()
    arbre = construire_arbre(produits)
    construction_ms = (time.perf_counter() - debut) * 1000

    tries = sorted(produits, key=lambda p: p.prix)
    prix_tries = [p.prix for p in tries]
    return {
        "n": n,
        "hauteur_arbre": arbre.hauteur(),
        "construction_arbre_ms": round(construction_ms, 1),
        "lineaire_ms": par_requete(mediane_ms(requetes_lineaires, produits, fourchettes)),
        "arbre_ms": par_requete(mediane_ms(requetes_arbre, arbre, fourchettes)),
        "dichotomie_ms": par_requete(
            mediane_ms(requetes_dichotomie, tries, prix_tries, fourchettes)
        ),
    }


def mesurer_arbre_degenere() -> list[tuple[int, int, float]]:
    """Insérer des prix déjà triés : chaque insertion parcourt toute la branche."""
    lignes = []
    for n in [1_000, 2_000, 4_000]:
        produits = [ProduitEnStock(sku_numero(i), "A", Decimal(i + 1), 1) for i in range(n)]
        debut = time.perf_counter()
        arbre = construire_arbre(produits)
        lignes.append((n, arbre.hauteur(), (time.perf_counter() - debut) * 1000))
    return lignes


def tracer(resultats: list[dict], fichier: Path) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")  # pas de fenêtre : on écrit directement un PNG
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib absent : courbe non tracée (pip install matplotlib)")
        return
    tailles = [r["n"] for r in resultats]
    figure, axe = plt.subplots(figsize=(7, 4.5))
    for cle, etiquette in [
        ("lineaire_ms", "Filtre linéaire O(n)"),
        ("arbre_ms", "Arbre binaire O(h + k)"),
        ("dichotomie_ms", "Liste triée + bisect O(log n + k)"),
    ]:
        axe.plot(tailles, [r[cle] for r in resultats], marker="o", label=etiquette)
    axe.set_xscale("log")
    axe.set_yscale("log")
    axe.set_xlabel("Nombre de produits n (échelle log)")
    axe.set_ylabel("Temps par requête, en ms (échelle log)")
    axe.set_title("Recherche des produits dans une fourchette de prix")
    axe.grid(True, which="both", alpha=0.3)
    axe.legend()
    figure.tight_layout()
    figure.savefig(fichier, dpi=150)
    print(f"Courbe enregistrée : {fichier}")


def main() -> None:
    tailles = [1_000, 10_000, 100_000]
    if "--grand" in sys.argv:
        tailles.append(1_000_000)
    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

    resultats = []
    print(f"{'n':>9} | {'h':>4} | {'linéaire':>10} | {'arbre':>9} | {'bisect':>9}   (ms/requête)")
    for n in tailles:
        r = mesurer_taille(n)
        resultats.append(r)
        print(
            f"{n:>9} | {r['hauteur_arbre']:>4} | {r['lineaire_ms']:>10.4f} | "
            f"{r['arbre_ms']:>9.4f} | {r['dichotomie_ms']:>9.4f}"
        )

    with open(DOSSIER_RESULTATS / "resultats_tp5.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=list(resultats[0]))
        ecrivain.writeheader()
        ecrivain.writerows(resultats)

    print("\nArbre dégénéré (prix insérés dans l'ordre croissant) :")
    for n, hauteur, duree in mesurer_arbre_degenere():
        print(f"  n = {n:>5} : hauteur {hauteur:>5}, construction en {duree:8.1f} ms")

    tracer(resultats, DOSSIER_RESULTATS / "courbe_tp5.png")


if __name__ == "__main__":
    main()
