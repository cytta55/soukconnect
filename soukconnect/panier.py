"""Le panier : ce que le client s'apprête à commander."""

from __future__ import annotations

from decimal import Decimal

from soukconnect.client import Client
from soukconnect.produit import ProduitEnStock, verifier_quantite


class LignePanier:
    """Un produit et sa quantité dans le panier."""

    def __init__(self, produit: ProduitEnStock, quantite: int):
        verifier_quantite(quantite)
        self.produit = produit
        self.quantite = quantite

    def sous_total(self) -> Decimal:
        return self.produit.prix * self.quantite

    def __repr__(self) -> str:
        return f"LignePanier({self.produit.sku!r}, quantite={self.quantite})"


class Panier:
    """Le panier d'un client.

    Le panier vérifie la disponibilité mais ne réserve pas le stock :
    la réservation a lieu quand la commande est passée.
    """

    def __init__(self, client: Client):
        self._client = client
        self._lignes: dict[str, LignePanier] = {}  # clé : SKU du produit

    @property
    def client(self) -> Client:
        return self._client

    @property
    def lignes(self) -> tuple[LignePanier, ...]:
        return tuple(self._lignes.values())

    def quantite_de(self, produit: ProduitEnStock) -> int:
        """Quantité de ce produit dans le panier (0 s'il n'y est pas)."""
        ligne = self._lignes.get(produit.sku)
        return ligne.quantite if ligne else 0

    def ajouter(self, produit: ProduitEnStock, quantite: int = 1) -> None:
        """Ajoute ou cumule ; lève StockInsuffisant si le total dépasse le stock."""
        verifier_quantite(quantite)
        total = self.quantite_de(produit) + quantite
        produit.verifier_disponibilite(total)  # on vérifie le TOTAL, avant de modifier
        ligne = self._lignes.get(produit.sku)
        if ligne is None:
            self._lignes[produit.sku] = LignePanier(produit, quantite)
        else:
            ligne.quantite = total

    def retirer(self, produit: ProduitEnStock, quantite: int | None = None) -> None:
        """Retire une quantité, ou toute la ligne si quantite vaut None ; KeyError si absent."""
        if quantite is not None:
            verifier_quantite(quantite)
        ligne = self._lignes[produit.sku]  # KeyError si le produit n'est pas dans le panier
        if quantite is None or quantite >= ligne.quantite:
            del self._lignes[produit.sku]
        else:
            ligne.quantite -= quantite

    def changer_quantite(self, produit: ProduitEnStock, quantite: int) -> None:
        verifier_quantite(quantite)
        ligne = self._lignes[produit.sku]  # KeyError si absent
        produit.verifier_disponibilite(quantite)
        ligne.quantite = quantite

    def nombre_articles(self) -> int:
        return sum(ligne.quantite for ligne in self._lignes.values())

    def sous_total(self) -> Decimal:
        return sum((ligne.sous_total() for ligne in self._lignes.values()), Decimal("0"))

    def est_vide(self) -> bool:
        return not self._lignes

    def vider(self) -> None:
        self._lignes.clear()
