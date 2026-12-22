"""US-31 : avis clients."""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import SoukConnectError
from soukconnect.produit import Produit

NOTE_MIN, NOTE_MAX = 1, 5
LONGUEUR_MAX = 500
SEUIL_MASQUAGE = 3


class AvisRefuse(SoukConnectError):  # noqa: N818
    """L'avis enfreint une règle métier."""


@dataclass
class Avis:
    client: Client
    produit: Produit
    note: int
    commentaire: str
    signalements: set[str] = field(default_factory=set)

    @property
    def visible(self) -> bool:
        return len(self.signalements) < SEUIL_MASQUAGE


class ServiceAvis:
    def __init__(self) -> None:
        self._avis: list[Avis] = []

    def publier(
        self,
        client: Client,
        produit: Produit,
        note: int,
        commentaire: str,
        commandes: list[Commande],
    ) -> Avis:
        if not any(self._a_recu(commande, client, produit) for commande in commandes):
            raise AvisRefuse("Seul un client qui a reçu ce produit peut le noter")

        if not NOTE_MIN <= note <= NOTE_MAX:
            raise AvisRefuse(f"La note doit être comprise entre {NOTE_MIN} et {NOTE_MAX}")

        if len(commentaire) > LONGUEUR_MAX:
            raise AvisRefuse(f"Commentaire limité à {LONGUEUR_MAX} caractères")

        if any(avis.client == client and avis.produit == produit for avis in self._avis):
            raise AvisRefuse("Un seul avis par client et par produit")

        avis = Avis(client, produit, note, commentaire)
        self._avis.append(avis)
        return avis

    def signaler(self, avis: Avis, client: Client) -> None:
        avis.signalements.add(client.email)

    def avis_visibles(self, produit: Produit) -> list[Avis]:
        return [avis for avis in self._avis if avis.produit == produit and avis.visible]

    def note_moyenne(self, produit: Produit) -> Decimal | None:
        notes = [avis.note for avis in self.avis_visibles(produit)]

        if not notes:
            return None

        moyenne = Decimal(sum(notes)) / len(notes)
        return moyenne.quantize(
            Decimal("0.1"),
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def _a_recu(
        commande: Commande,
        client: Client,
        produit: Produit,
    ) -> bool:
        return (
            commande.client == client
            and commande.statut == StatutCommande.LIVREE
            and any(ligne.produit == produit for ligne in commande.lignes)
        )
