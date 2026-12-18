![alt text](image.png)
## Interprétation

### 1. Facteur de multiplication lorsque n est multiplié par 10
* **`rechercher_lineaire` ($O(n)$) :** le temps est multiplié par **environ 10** lorsque $n$ passe de $1\,000$ à $10\,000$, puis de $10\,000$ à $100\,000$. C'est conforme à une complexité linéaire : dans le pire cas, on parcourt tout le catalogue.
* **`trouver` ($O(1)$ en moyenne) :** le temps reste **quasi constant** (facteur proche de **1**, aux légères variations de mesure près). C'est conforme à une recherche dans un dictionnaire (table de hachage), indépendante de la taille $n$.
* **`vider_liste` ($O(n^2)$ cumulé) :** le temps est multiplié par **environ 100**. C'est conforme à une complexité quadratique : si $n$ est multiplié par $10$, $n^2$ est multiplié par $10^2 = 100$.
* **`vider_deque` ($O(n)$ cumulé) :** le temps est multiplié par **environ 10**. C'est conforme à une complexité linéaire, car chaque `popleft()` est en $O(1)$.

**Conformité avec les prédictions :** oui, les ordres de grandeur observés confirment les prédictions théoriques. De petits écarts autour de $n = 1\,000$ sont normaux à cause du coût fixe d'appel Python et de l'effet cache du processeur.

### 2. Pourquoi vider une liste avec `pop(0)` est si lent alors qu'un seul `pop(0)` paraît instantané ?
Une `list` Python est un tableau dynamique stocké de façon contiguë en mémoire. Un seul `liste.pop(0)` doit décaler d'une case vers la gauche tous les éléments restants (coût $O(n)$). Sur un appel isolé, ce décalage ne prend qu'une fraction de milliseconde et paraît donc instantané.

En revanche, vider entièrement une liste de taille $n$ avec une boucle répète cette opération $n$ fois sur des tailles décroissantes ($n - 1$, puis $n - 2$, …, jusqu'à $0$). Le nombre total de décalages mémoire est :

$$\sum_{k=0}^{n-1} k = \frac{n(n-1)}{2} \in O(n^2)$$

Le travail total explose donc de façon quadratique quand $n$ grandit. À l'inverse, `deque` est implémentée par blocs chaînés : retirer en tête avec `popleft()` ne décale aucun élément et coûte $O(1)$, donc vider toute la file reste en $O(n)$.
