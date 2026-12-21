"""Annuler et rétablir les actions du panier : patterns Command et pile LIFO."""

from __future__ import annotations

from typing import Protocol

from soukconnect.panier import Panier
from soukconnect.pile import Pile
from soukconnect.produit import Produit


class Action(Protocol):
    description: str

    def executer(self) -> None: ...

    def annuler(self) -> None: ...


class AjouterArticle:
    def __init__(self, panier: Panier, produit: Produit, quantite: int = 1):
        self.panier, self.produit, self.quantite = panier, produit, quantite
        self.description = f"Ajout de {quantite} × {produit.nom}"

    def executer(self) -> None:
        self.panier.ajouter(self.produit, self.quantite)

    def annuler(self) -> None:
        self.panier.retirer(self.produit, self.quantite)


class RetirerArticle:
    """Retire toute la ligne ; annuler() la remet avec la même quantité."""

    def __init__(self, panier: Panier, produit: Produit):
        self.panier, self.produit = panier, produit
        self.description = f"Retrait de {produit.nom}"
        self._quantite_retiree = 0

    def executer(self) -> None:
        self._quantite_retiree = self.panier.quantite_de(self.produit)
        if self._quantite_retiree > 0:
            self.panier.retirer(self.produit, self._quantite_retiree)

    def annuler(self) -> None:
        if self._quantite_retiree > 0:
            self.panier.ajouter(self.produit, self._quantite_retiree)


class ChangerQuantite:
    """Change la quantité d'un produit déjà dans le panier ; annuler() remet l'ancienne."""

    def __init__(self, panier: Panier, produit: Produit, nouvelle_quantite: int):
        self.panier, self.produit, self.nouvelle_quantite = (
            panier,
            produit,
            nouvelle_quantite,
        )
        self.description = f"Quantité de {produit.nom} passée à {nouvelle_quantite}"
        self._ancienne = 0

    def executer(self) -> None:
        self._ancienne = self.panier.quantite_de(self.produit)
        self.panier.changer_quantite(self.produit, self.nouvelle_quantite)

    def annuler(self) -> None:
        self.panier.changer_quantite(self.produit, self._ancienne)


class Historique:
    """Deux piles : les actions annulables et les actions rétablissables."""

    def __init__(self) -> None:
        self._annulables: Pile[Action] = Pile()
        self._retablissables: Pile[Action] = Pile()

    def executer(self, action: Action) -> None:
        action.executer()  # si l'action échoue, rien n'est empilé
        self._annulables.empiler(action)
        self._retablissables.vider()  # une nouvelle action efface le « futur »

    def annuler(self) -> str | None:
        if self._annulables.est_vide():
            return None
        action = self._annulables.depiler()
        action.annuler()
        self._retablissables.empiler(action)
        return action.description

    def retablir(self) -> str | None:
        if self._retablissables.est_vide():
            return None
        action = self._retablissables.depiler()
        action.executer()
        self._annulables.empiler(action)
        return action.description

    def peut_annuler(self) -> bool:
        return not self._annulables.est_vide()

    def peut_retablir(self) -> bool:
        return not self._retablissables.est_vide()
