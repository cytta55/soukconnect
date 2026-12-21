# Sprint du TP7

## Objectif du sprint

Permettre aux clients livrés de donner leur avis sur un produit, et alerter les coopératives quand leur stock passe sous le seuil.

## Backlog du sprint

| US | Titre | Points | Développeur | Relecteur binôme | Relecteur croisé | Branche | PR | État |
|---|---|---|---|---|---|---|---|---|
| US-31 | Avis clients | 3 | Cigena Steve | IA (Claude) | Mouhsine Lakhdissi | feature/us-31-avis | #… | À faire |
| US-32 | Alerte de stock bas | 2 | Cigena | IA (Claude) |Mouhsine Lakhdissi | feature/us-32-alerte-stock | #… | À faire |

Note : travail individuel, sans binôme. La relecture « binôme » est faite par l'IA (zone verte) et la revue croisée par l'enseignant, avec son accord.

## Definition of Done

Tests verts (un par scénario) · lint propre · CI verte · Quality Gate réussie · revue approuvée par deux relecteurs · IA.md à jour.

## Daily (5 minutes, à mi-séance)

| Membre | Hier / depuis le début | Aujourd'hui / d'ici la fin | Blocage |
|---|---|---|---|
| Cigena Steve | | | |

## Rétrospective

| Commencer | Arrêter | Continuer |
|---|---|---|
| | | |

Indicateur DORA du sprint : nombre de fusions sur `main` pendant la séance = …


## Daily / Blocages

- **Ce que j'ai fait** :
  - Préparation et fusion de `chore/sprint` (gabarits PR, `Evenements`, `outils.py`, tests de couverture pour passer la Quality Gate SonarCloud).
  - Mise en place de la protection sur `main`.
  - Démarrage de `feature/us-33-recherche` : tests d'acceptation (`tests/test_us33_recherche.py`) et implémentation de `IndexTexte` dans `soukconnect/recherche.py`.
- **Ce que je vais faire d'ici la fin** :
  - Vérifier `pytest`, `ruff check .` et `ruff format --check .`, pousser la branche et ouvrir la PR `US-33`.
  - Réaliser la revue de code (grille `docs/revue-de-code.md` + relecture IA) et mettre à jour `IA.md`.
  - Résoudre le conflit sur `README.md`, compléter la rétrospective et poser le tag `tp7`.
- **Blocages** :

## Revue de sprint
- **US-33 (Recherche par mots-clés)** : démontrée depuis `main` avec `python -m pytest -v tests/test_us33_recherche.py` (tous les scénarios Gherkin passent : un mot, multi-mots, insensible aux accents/majuscules, aucun résultat / mots vides).
- **Gestion de conflit** : conflit volontaire sur `README.md` entre `US-33` et `US-34` résolu proprement en conservant les deux lignes.

## Rétrospective

| Commencer | Arrêter | Continuer |
|---|---|---|
| Ajouter systématiquement des tests unitaires dès la création des modules utilitaires pour passer la Quality Gate SonarCloud du premier coup. | Ouvrir une PR en *Draft* trop longtemps ou oublier de nettoyer les anciens tokens lors d'une réindexation. | Travailler par petites branches (`feature/...`), écrire les tests d'acceptation en premier (TDD), vérifier `ruff` + `pytest` avant chaque push et documenter les décisions dans `docs/`. |

## Indicateur DORA
- **Nombre de fusions (merges) sur `main` pendant la séance** : *(indique le nombre exact affiché par `git log main --merges --oneline`, ex. 3 : `chore/sprint`, `feature/us-33-recherche`, `docs/conflit-us33` / `docs/conflit-us34`)*.
- **Constat** : la protection de `main`, la CI (`pytest` + `ruff`) et la Quality Gate SonarCloud permettent de fusionner fréquemment sans casser la branche principale.
  
