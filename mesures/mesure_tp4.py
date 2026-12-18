"""TP4 : comparer recherche linéaire et index, list.pop(0) et deque.popleft().

Lancer depuis la racine du dépôt : python -m mesures.mesure_tp4
"""

from collections import deque
from decimal import Decimal

from soukconnect.catalogue import Catalogue

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.produit import ProduitEnStock

TAILLES = [1_000, 10_000, 100_000]


def construire_catalogue(n: int) -> Catalogue:
    catalogue = Catalogue()
    for i in range(n):
        catalogue.ajouter(ProduitEnStock(sku_numero(i), f"Article {i}", Decimal("10"), 1))
    return catalogue


def vider_liste(n: int) -> None:
    liste = list(range(n))
    while liste:
        liste.pop(0)  # décale tous les éléments restants : O(n) à chaque appel


def vider_deque(n: int) -> None:
    file = deque(range(n))
    while file:
        file.popleft()  # O(1) à chaque appel


def main() -> None:
    entete = ["n", "linéaire (ms)", "index (ms)", "pop(0) (ms)", "popleft (ms)"]
    print(" | ".join(f"{titre:>13}" for titre in entete))
    for n in TAILLES:
        catalogue = construire_catalogue(n)
        dernier = sku_numero(n - 1)  # pire cas pour la recherche linéaire
        valeurs = [
            mediane_ms(catalogue.rechercher_lineaire, dernier, nombre=20),
            mediane_ms(catalogue.trouver, dernier, nombre=20),
            mediane_ms(vider_liste, n),
            mediane_ms(vider_deque, n),
        ]
        print(f"{n:>13} | " + " | ".join(f"{v:>13.5f}" for v in valeurs))


if __name__ == "__main__":
    main()
