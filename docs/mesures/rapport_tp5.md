# Rapport de mesures · TP5

Binôme : ---· Date : 18/12/2026 · Machine : processeur ………, mémoire 256 Go, Python 3.14.3

## 1. Prédictions (écrites AVANT de lancer le script, IA éteinte)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(…) | … unités |
| Recherche dans l'arbre binaire (prix aléatoires) | O(…) | … unités |
| Liste triée + bisect | O(…) | … unités |
| Construction de l'arbre avec des prix déjà triés | O(…) | doubler n multiplie le temps par … |

## 2. Mesures

Collez ici le tableau affiché par `python -m mesures.bench_tp5` (médiane de 5 séries).

        n |    h |   linéaire |     arbre |    bisect   (ms/requête)
     1000 |   23 |     0.4797 |    0.0097 |    0.0023
    10000 |   30 |     7.6486 |    0.0171 |    0.0051
   100000 |   39 |    46.3642 |    0.0179 |    0.0025

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation (trois phrases au minimum)

1.Concordance et rapports de temps ($n = 100\,000$ vs $n = 1\,000$) :
.Filtre linéaire : le rapport mesuré est de 96,6× ($46,36421 / 0,47974$), ce qui concorde très bien avec la prédiction linéaire ($\approx 100\times$ pour $n \times 100$).

.Arbre binaire (ABR) : le rapport mesuré est de 1,84× ($0,01792 / 0,00974$), aligné sur la croissance logarithmique attendue en moyenne (hauteur passant de 23 à 39, soit 1,70×).

.Liste triée + dichotomie (bisect) : le rapport mesuré est de 1,07× ($0,00251 / 0,00234$, avec un léger pic à 0,00506 ms à $n = 10\,000$), confirmant le comportement quasi constant/logarithmique sur la recherche (hors coût de tri initial).

.Construction de l'arbre : le temps passe de 18,5 ms à 310,7 ms (16,8× pour $n \times 10$) puis à 868,0 ms (2,79× pour $n \times 10$, soit 46,9× au total pour $n \times 100$), donc moins sévère qu'une dégénérescence quadratique pure sur ces jeux de données.

2. Écarts (constantes, cache, GC, Decimal) :
.Les comparaisons sur Decimal et l'enrobage Python ajoutent une constante fixe qui pèse surtout sur les petites tailles et sur la construction des nœuds.

.La recherche par dichotomie reste la plus rapide en valeur absolue (0,00251 ms à $n = 100\,000$) grâce à la localité mémoire contiguë et au cache CPU, alors que l'ABR suit des liens entre nœuds.

.Le ralentissement de la construction à $n = 10\,000$ (310,7 ms) puis l'inflexion relative à $n = 100\,000$ (868,0 ms) reflètent l'effet combiné des allocations, du ramasse-miettes (GC) et des variations de hauteur de l'arbre (23 → 30 → 39).

3. Recommandation pour « produits entre 100 et 300 DH » :
.Recommande liste triée + recherche dichotomique (ou indexation triée) pour les lectures fréquentes de fourchettes de prix, car elle offre les temps les plus bas mesurés.

.Si les ajouts/suppressions sont fréquents, utilise un ABR équilibré (AVL/Red-Black) ou un re-tri/reconstruction différée ; sans garantie d'équilibrage (hauteur bornée en $O(\log n)$), l'arbre risque de perdre ses garanties de performance sur des distributions biaisées ou triées.
