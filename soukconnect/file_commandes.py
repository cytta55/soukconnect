"""Files (FIFO) : premier arrivé, premier servi."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterator

from soukconnect.commande import Commande, StatutCommande


class FileVideError(Exception):
    """On a demandé le premier élément d'une file vide."""


class _Noeud[T]:
    __slots__ = ("suivant", "valeur")

    def __init__(self, valeur: T):
        self.valeur = valeur
        self.suivant: _Noeud[T] | None = None


class FileChainee[T]:
    """File écrite à la main avec une liste chaînée : enfiler et défiler en O(1)."""

    def __init__(self) -> None:
        self._tete: _Noeud[T] | None = None  # on défile ici
        self._queue: _Noeud[T] | None = None  # on enfile ici
        self._taille = 0

    def enfiler(self, valeur: T) -> None:
        noeud = _Noeud(valeur)
        if self._queue is None:  # file vide : le nœud est à la fois tête et queue
            self._tete = noeud
        else:
            self._queue.suivant = noeud
        self._queue = noeud
        self._taille += 1

    def defiler(self) -> T:
        if self._tete is None:
            raise FileVideError("La file est vide")
        noeud = self._tete
        self._tete = noeud.suivant
        if self._tete is None:  # on vient de retirer le dernier élément
            self._queue = None
        self._taille -= 1
        return noeud.valeur

    def tete(self) -> T:
        if self._tete is None:
            raise FileVideError("La file est vide")
        return self._tete.valeur

    def est_vide(self) -> bool:
        return self._taille == 0

    def __len__(self) -> int:
        return self._taille

    def __iter__(self) -> Iterator[T]:
        noeud = self._tete
        while noeud is not None:
            yield noeud.valeur
            noeud = noeud.suivant


class FileCommandes:
    """Les commandes payées, à préparer dans leur ordre d'arrivée."""

    def __init__(self) -> None:
        self._file: deque[Commande] = deque()  # la bibliothèque standard fait le travail

    def ajouter(self, commande: Commande) -> None:
        """Refuse (ValueError) une commande qui n'est pas au statut PAYEE."""
        if commande.statut is not StatutCommande.PAYEE:
            raise ValueError(
                f"Seules les commandes PAYEE peuvent entrer en file (reçu : {commande.statut.name})"
            )
        self._file.append(commande)

    def prochaine(self) -> Commande:
        """Retire et renvoie la commande arrivée la première ; FileVide si la file est vide."""
        if not self._file:
            raise FileVideError("La file de commandes est vide")
        return self._file.popleft()

    def consulter(self) -> Commande | None:
        """La prochaine commande, sans la retirer (None si la file est vide)."""
        if not self._file:
            return None
        return self._file[0]

    def position(self, numero: str) -> int:
        """Rang de la commande (1 = la prochaine) ; KeyError si elle n'est pas dans la file."""
        for rang, commande in enumerate(self._file, start=1):
            if commande.numero == numero:
                return rang
        raise KeyError(f"Commande introuvable dans la file : {numero}")

    def __len__(self) -> int:
        return len(self._file)
