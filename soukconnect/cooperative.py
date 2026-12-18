"""La coopérative : le « locataire » de la plateforme SaaS."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # évite un import circulaire : produit.py importe cooperative.py
    from soukconnect.produit import Produit, ProduitEnStock


class Cooperative:
    """Une coopérative d'artisans qui publie ses produits sur SoukConnect."""

    def __init__(self, nom: str, ville: str):
        if not nom.strip():
            raise ValueError("Le nom de la coopérative est obligatoire")
        self._nom = nom.strip()
        self._ville = ville.strip()
        self._produits: list[Produit] = []
        self._skus: set[str] = set()  # TP4 : ensemble = table de hachage, test en O(1)

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def ville(self) -> str:
        return self._ville

    @property
    def produits(self) -> tuple[ProduitEnStock, ...]:
        """Les produits publiés, en lecture seule (un tuple ne se modifie pas)."""
        return tuple(self._produits)

    def publier(self, produit: Produit) -> None:
        """Ajoute un produit au catalogue de la coopérative."""
        if produit.cooperative is not self:
            raise ValueError("Ce produit appartient à une autre coopérative")
        if produit.sku in self._skus:  # O(1) en moyenne, au lieu d'un parcours en O(n)
            raise ValueError(f"Le SKU {produit.sku} est déjà publié")
        self._produits.append(produit)
        self._skus.add(produit.sku)

    def valeur_stock(self) -> Decimal:
        """Valeur totale du stock de la coopérative, au prix de vente."""
        return sum((p.valeur_stock() for p in self._produits), Decimal("0"))

    def __repr__(self) -> str:
        return f"Cooperative(nom={self._nom!r}, ville={self._ville!r})"
