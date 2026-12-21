"""Les codes promo : un pourcentage de remise, avec expiration et montant minimum."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.exceptions import CodePromoInvalide
from soukconnect.outils import arrondir

MOTIF_CODE = re.compile(r"^[A-Z0-9]{4,20}$")
POURCENTAGE_MIN = 1
POURCENTAGE_MAX = 50


@dataclass(frozen=True)
class CodePromo:
    """Un pourcentage de remise sur le sous-total, éventuellement limité dans le temps."""

    code: str
    pourcentage: int
    expire_le: date | None = None
    montant_minimum: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        # Dataclass figée : on corrige la saisie avec object.__setattr__.
        object.__setattr__(self, "code", self.code.strip().upper())
        if not MOTIF_CODE.match(self.code):
            raise ValueError(
                f"Code promo invalide : {self.code!r} (4 à 20 lettres majuscules ou chiffres)"
            )
        if not POURCENTAGE_MIN <= self.pourcentage <= POURCENTAGE_MAX:
            raise ValueError(
                f"Pourcentage invalide : {self.pourcentage} "
                f"(entre {POURCENTAGE_MIN} et {POURCENTAGE_MAX})"
            )

    def verifier(self, sous_total: Decimal, aujourd_hui: date) -> None:
        """Lève CodePromoInvalide si le code ne peut pas s'appliquer."""
        if self.expire_le is not None and aujourd_hui > self.expire_le:
            raise CodePromoInvalide(f"Le code {self.code} est expiré depuis le {self.expire_le}")
        if sous_total < self.montant_minimum:
            raise CodePromoInvalide(
                f"Le code {self.code} exige un montant minimum de {self.montant_minimum} DH"
            )

    def remise(self, sous_total: Decimal, aujourd_hui: date) -> Decimal:
        """Montant de la remise, arrondi au centime."""
        self.verifier(sous_total, aujourd_hui)
        return arrondir(sous_total * self.pourcentage / 100)


class RemiseCodePromo:
    """Adaptateur : un code promo qui respecte le contrat PolitiqueRemise (Strategy)."""

    def __init__(self, code: CodePromo, aujourd_hui: date):
        self._code = code
        self._aujourd_hui = aujourd_hui

    def appliquer(self, montant: Decimal) -> Decimal:
        """Renvoie le montant après remise."""
        return montant - self._code.remise(montant, self._aujourd_hui)
