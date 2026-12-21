"""Recherche par mots-clés avec index inversé (US-33)."""

from collections import defaultdict

from soukconnect.outils import mots_normalises
from soukconnect.produit import ProduitEnStock

MOTS_VIDES = frozenset({"de", "la", "le", "les", "du", "des", "un", "une", "et", "en", "a"})


class IndexTexte:
    """Index inversé mot -> ensemble de SKU pour la recherche multi-mots."""

    def __init__(self) -> None:
        self._produits: dict[str, ProduitEnStock] = {}
        self._index: dict[str, set[str]] = defaultdict(set)

    def indexer(self, produit: ProduitEnStock) -> None:
        self._produits[produit.sku] = produit
        tokens = {token for token in mots_normalises(produit.nom) if token not in MOTS_VIDES}
        for token in tokens:
            self._index[token].add(produit.sku)

    def rechercher(self, requete: str) -> list[ProduitEnStock]:
        termes = [token for token in mots_normalises(requete) if token not in MOTS_VIDES]
        if not termes:
            return []

        candidats: set[str] | None = None
        for terme in termes:
            skus = self._index.get(terme, set())
            candidats = set(skus) if candidats is None else candidats & skus
            if not candidats:
                return []

        resultats = [self._produits[sku] for sku in candidats]
        return sorted(resultats, key=lambda p: p.nom)
