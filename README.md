# SoukConnect

Plateforme SaaS de vente en ligne pour les coopératives d'artisans marocains.
Projet fil rouge du module M114 · Développement web et génie logiciel (INNIA, Settat).

## Auteur

| Nom | Compte GitHub |
|---|---|
| Cigena Steve | @cytta55 |

Travail individuel (pas de binôme) : relectures assurées par l'IA (voir `IA.md`) et par l'enseignant.

## Choix de la pile pour le TP8 (mini-ADR)

- **Décision** : API en FastAPI, dans la continuité du domaine écrit en Python aux TP2 à TP7.
- **Raisons** : validation et documentation OpenAPI intégrées (`/docs`) ; écosystème Python pour le volet IA ; aucun code métier à réécrire.
- **Conséquence** : le contrat d'API (montants en centimes, codes HTTP) est le même que celui de l'atelier A5 en NestJS.

## Fonctionnalités

- Catalogue : liste, filtres (mots-clés, catégorie, prix) et détail des produits
- Panier et commandes : paiement par carte, virement, livraison ou mobile ; expédition et annulation
- US-31 · Avis clients : note de 1 à 5, un avis par client et par produit, masqué après 3 signalements
- US-32 · Alerte de stock bas : alerte émise quand le stock passe sous le seuil (Observer)
- US-33 · Recherche par mots-clés, sans accents ni majuscules
- Assistant client : réponses issues de la FAQ de la boutique, avec leur source

## Installer

```bash
git clone https://github.com/cytta55/soukconnect.git
cd soukconnect
python -m venv .venv
# Windows (PowerShell) : .venv\Scripts\Activate.ps1   ·   Linux / macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Lancer

| Pour… | Commande | Puis ouvrir |
|---|---|---|
| les tests et la couverture | `python -m pytest --cov --cov-report=html` | `htmlcov/index.html` |
| l'application | `uvicorn soukconnect.api:app --reload` | http://127.0.0.1:8000/ |
| la documentation de l'API | (application lancée) | http://127.0.0.1:8000/docs |
| l'évaluation de l'assistant | `python -m mesures.evaluer_assistant` | |
| les mesures du TP5 | `python -m mesures.bench_tp5` | `docs/mesures/` |

## API REST (`/api/v1`)

| Méthode | Ressource | Action | Succès | Erreurs |
|---|---|---|---|---|
| GET | `/produits?q=&categorie=&prixMin=&prixMax=` | Lister et filtrer (prix en centimes) | 200 | 422 |
| GET | `/produits/{sku}` | Détail d'un produit | 200 | 404 |
| GET | `/categories` | Arbre des catégories | 200 | |
| POST | `/paniers` | Créer un panier | 201 | |
| POST | `/paniers/{id}/lignes` | Ajouter un produit | 200 | 404, 409 stock, 422 |
| DELETE | `/paniers/{id}/lignes/{sku}` | Retirer un produit | 200 | 404 |
| POST | `/commandes` | Commander et payer | 201 | 400, 402 refus, 409 |
| GET | `/commandes/{numero}` | Détail (en-tête `X-Client-Email`) | 200 | 403, 404 |
| POST | `/commandes/{numero}/expedition` | Expédier (back-office) | 200 | 409 |
| DELETE | `/commandes/{numero}` | Annuler | 204 | 409 déjà expédiée |
| POST | `/assistant/questions` | Question à l'assistant | 200 | 422 |

## Architecture

```mermaid
flowchart LR
  web[web/ · HTML, CSS, JS] -->|fetch JSON| api[api.py · routes, DTO]
  api --> services[service_commande · service_catalogue]
  services --> domaine[Domaine : Produit, Panier, Commande, Paiement…]
  services --> depots[depots.py · en mémoire]
  api --> assistant[assistant.py · RAG]
  assistant --> faq[(donnees/faq/*.md)]
```

Patterns utilisés : Strategy (remises, livraison, générateur de l'assistant), Factory (moyens de paiement), Facade (`ServiceCommande`), Observer (alerte de stock), Command (annulation du panier), Composite (catégories), Repository et DTO.

## Assistant client

Recherche des passages par TF-IDF dans `donnees/faq/`, puis réponse extractive citant sa source ; refus poli sous un seuil de pertinence ; passages contenant des instructions filtrés (injection de prompt).
Évaluation sur 14 questions de référence : hit@1 = 86 %, hit@3 = 100 % (seuils vérifiés par `tests/test_assistant.py`).

## Qualité

- Tests : 193 tests, couverture 92 % (`python -m pytest --cov`, seuil de 80 %)
- Lint : `ruff check .` et `ruff format --check .`
- CI GitHub Actions et Quality Gate SonarQube vertes avant chaque fusion

## Contribuer

- Une branche par user story (`feature/us-XX-...`), une pull request par branche.
- `main` est protégée : tout passe par une PR avec CI verte et Quality Gate réussie.
- Tests d'abord (rouge), puis code (vert), en petits commits (`test(...)`, `feat(...)`).
- Revue de code avec la grille `docs/revue-de-code.md`.

## Limites connues

- Données en mémoire : tout est perdu au redémarrage (une base PostgreSQL viendrait derrière les dépôts).
- Pas d'authentification réelle : l'en-tête `X-Client-Email` simule l'identité.
- Accès concurrents au stock non protégés (une base ferait la réservation dans une transaction).

## Structure

```
soukconnect/   code de l'application (domaine, services, API, assistant)
tests/         tests automatisés (pytest)
web/           interface du TP8 et pages des ateliers
donnees/       documents de la boutique, jeu d'évaluation, produits.json
mesures/       scripts de mesure (TP4, TP5) et d'évaluation (TP8)
docs/          conception, mesures, revues, sprint
IA.md          journal d'utilisation de l'IA
```
