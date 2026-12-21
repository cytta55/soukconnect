"""Exceptions métier de SoukConnect.

Une exception métier porte un nom qui parle au métier
plutôt qu'une erreur technique générique.
"""


class SoukConnectError(Exception):
    """Racine de toutes les erreurs métier du projet."""


class StockInsuffisantError(SoukConnectError):
    """La quantité demandée dépasse le stock disponible."""

    def __init__(self, sku: str, demande: int, disponible: int):
        super().__init__(
            f"Stock insuffisant pour {sku} : {demande} demandé(s), {disponible} disponible(s)"
        )
        self.sku = sku
        self.demande = demande
        self.disponible = disponible


class QuantiteInvalideError(SoukConnectError):
    """Une quantité doit être un entier strictement positif."""


class PanierVideError(SoukConnectError):
    """On ne peut pas commander un panier vide."""


class TransitionInterditeError(SoukConnectError):
    """Le statut actuel de la commande n'autorise pas cette transition."""


class PaiementRefuseError(SoukConnectError):
    """Le moyen de paiement a refusé l'opération."""


class CodePromoInvalide(SoukConnectError):  # noqa: N818 (nom imposé par le sujet)
    """Le code est expiré ou son montant minimum n'est pas atteint."""


# Alias pour conserver les noms français utilisés dans certains TP/tests.
ErreurSoukConnect = SoukConnectError
StockInsuffisant = StockInsuffisantError
QuantiteInvalide = QuantiteInvalideError
PanierVide = PanierVideError
TransitionInterdite = TransitionInterditeError
PaiementRefuse = PaiementRefuseError
