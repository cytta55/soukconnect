from soukconnect.evenements import Evenements
from soukconnect.outils import mots_normalises, sans_accents


def test_evenements_abonne_et_publie():
    bus = Evenements()
    recus = []

    bus.abonner("stock.bas", lambda payload: recus.append(payload))
    bus.publier("stock.bas", {"sku": "ARG-250", "reste": 2})
    bus.publier("evenement.sans.abonne", {"ignored": True})

    assert recus == [{"sku": "ARG-250", "reste": 2}]


def test_sans_accents_supprime_les_diacritiques():
    assert sans_accents("Théière en cuivre") == "Theiere en cuivre"


def test_mots_normalises_minuscules_et_sans_accents():
    assert mots_normalises("L'Huile d'Argan") == ["l", "huile", "d", "argan"]
