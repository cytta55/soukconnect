"""US-32 : alerte de stock bas (pattern Observer)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Alerte:
    cooperative: str
    sku: str
    stock_restant: int


class AlerteStock:
    def __init__(self, seuil: int = 5) -> None:
        self.seuil = seuil
        self.alertes: list[Alerte] = []

    def sur_commande_payee(self, commande) -> None:
        for ligne in commande.lignes:
            produit = ligne.produit
            restant = produit.stock

            if restant < self.seuil:
                if produit.cooperative is None:
                    raise ValueError(
                        "Le produit doit appartenir à une coopérative"
                    )

                self.alertes.append(
                    Alerte(
                        produit.cooperative.nom,
                        produit.sku,
                        restant,
                    )
                )
