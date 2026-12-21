
"""Outils communs aux scripts de mesure."""

import statistics
import timeit
from collections.abc import Callable
from functools import partial

REPETITIONS = 5


def sku_numero(i: int) -> str:
    """Fabrique un SKU valide et unique pour l'article n° i : 0 → AAA-0000, 10 000 → AAB-0000."""
    bloc, numero = divmod(i, 10_000)
    lettres = "".join(chr(ord("A") + (bloc // 26**k) % 26) for k in (2, 1, 0))
    return f"{lettres}-{numero:04d}"


def mediane_ms(fonction: Callable, *arguments, nombre: int = 1) -> float:
    """Exécute fonction(*arguments) `nombre` fois, REPETITIONS séries ; médiane en ms par appel."""
    appel = partial(fonction, *arguments)
    durees = timeit.repeat(appel, number=nombre, repeat=REPETITIONS)
    return statistics.median(durees) / nombre * 1000
