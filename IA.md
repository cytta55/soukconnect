# Journal IA

Règle d'or : je dois pouvoir expliquer chaque ligne que je commite.
Une entrée par usage en zone orange (et par usage notable en zone verte).

| Date | TP | Outil | Prompt (résumé) | Gardé | Modifié ou rejeté, et pourquoi | Vérifié par |
|---|---|---|---|---|---|---|
| 2026-09-15 | TP1 | Assistant de l'établissement | « Explique la différence entre git add et git commit » | L'explication des zones | Rien : confirmée par le chapitre 2 de Pro Git | Lecture de la doc |
# Audit d'une hiérarchie générée par l'IA (TP2, zone orange)

## Déclaration d'usage de l'IA

- Assistant utilisé : Claude (Anthropic), dans une session vierge qui ne connaît ni mon projet ni le cours, pour que la réponse ne soit pas influencée par mon code.
- Zone : orange. Le code généré n'est pas intégré à SoukConnect. Il sert uniquement d'objet d'audit (fichier `ia_generee.py`, réponse non modifiée).
- L'audit a été relu et vérifié par exécution (`verif_defauts.py`). Chaque défaut cité ci-dessous a été reproduit.

## Prompt

> Modélise les produits et les paiements de SoukConnect en Python orienté objet.

Le prompt a été envoyé tel quel, sans contexte supplémentaire.

## Ce que l'IA a produit

Environ 330 lignes dans un seul fichier : une classe `Money`, une hiérarchie `Product` (`PhysicalProduct`, `DigitalProduct`), une hiérarchie `Payment` (carte, paiement à la livraison, virement, portefeuille mobile), et des classes `OrderLine` et `Order` pour les relier.

## Défauts fréquents de la liste : verdict

| Défaut recherché | Présent ? | Constat |
|---|---|---|
| Héritage sur quatre niveaux | Non | Deux hiérarchies de deux niveaux seulement (`Product` → `PhysicalProduct`, `Payment` → `CardPayment`…). |
| Getters et setters pour tout | Non, mais le problème inverse existe | Pas de `get_x()`/`set_x()`. Mais presque tous les attributs sont publics et modifiables (voir défaut 1). |
| Classe `GestionnaireBoutique` fourre-tout | Non | Pas de classe de ce type. `Order.pay()` cumule cependant trop de rôles (défaut 3). |
| `if isinstance(...)` au lieu du polymorphisme | Non | Les paiements utilisent bien le polymorphisme (`pay()`). Mais l'interface est incomplète (défaut 4). |
| Noms vagues (`data`, `manager`) | Non | Les noms sont précis. Seul `**kwargs` masque des paramètres. |
| Prix en `float` | Non pour les prix, avec une réserve | Les prix sont des `Decimal` dans `Money`. Mais `Money` accepte un `float` sans erreur (défaut 5). |

Je n'ai donc pas trouvé les six défauts classiques : sur cette réponse, ils sont absents ou atténués. L'audit porte sur les défauts réels que j'ai trouvés à la place.

## Défauts réellement trouvés (reproduits dans `verif_defauts.py`)

1. **Invariants non protégés par l'encapsulation.**
   `stock`, `price`, `status` sont des attributs publics. J'ai pu écrire `p.stock = -10` (stock négatif), `p.price = 12.5` (un `float` en prix, qui contourne le contrôle de `Money`) et `carte.status = COMPLETED` (qui contourne la machine à états du paiement, pourtant bien conçue).
   *Je ferais* : attributs privés (`_stock`, `_status`), lecture par `@property` sans setter, modification uniquement par `reserver()`, `liberer()` et `_changer_statut()`, comme dans mon `Produit`.

2. **Bugs de stock dans `Order`.**
   - `cancel()` sur une commande jamais payée remet quand même le stock : avec un stock de 5 et 2 articles dans la commande, on obtient 7 (le stock a augmenté sans que rien n'ait été pris).
   - Appeler `pay()` deux fois réserve le stock deux fois : on obtient 1 au lieu de 3.
   - Si le paiement est refusé à la livraison (`refuse_delivery()`), la commande n'est pas prévenue et le stock reste bloqué : on obtient 3 au lieu de 5.
   *Je ferais* : un statut de commande (comme `StatutCommande` et la table de transitions du TP) pour interdire un second `pay()` et un `cancel()` hors cycle, et ne libérer le stock que pour une commande qui l'a réservé.

3. **`Order.pay()` fait trop de choses.**
   Elle valide le montant, réserve le stock, annule en cas d'erreur, exécute le paiement et libère le stock en cas d'échec. Une seule méthode, plusieurs responsabilités : c'est le « fourre-tout » dans une version miniature.
   *Je ferais* : séparer la réservation du stock (`depuis_panier`, tout ou rien) et l'exécution du paiement, avec une transition de statut entre les deux.

4. **Interface de paiement incomplète : le polymorphisme est incomplet.**
   `pay()` est commun, mais `confirm_delivery()`, `refuse_delivery()` et `confirm_received()` n'existent que dans certaines sous-classes. Pour confirmer un paiement en attente, le code appelant doit savoir quel type de paiement il a, donc tester le type avec `isinstance`, ce qu'on voulait justement éviter.
   *Je ferais* : une méthode commune `confirmer()` dans `Payment`, que chaque sous-classe redéfinit.

5. **`Money` laisse passer un `float`.**
   `Money(0.1 + 0.2)` est accepté et arrondi en silence (0.30 MAD), alors que l'intérêt de `Decimal` est de refuser ce piège. Le `Produit` du TP lève une `TypeError` dans ce cas.
   *Je ferais* : refuser tout ce qui n'est pas un `Decimal` (ou une chaîne) dans `Money`, avec un message clair.

6. **`release()` ne valide pas la quantité.**
   `release(-100)` fait passer le stock à -95. Dans le TP, `reserver`, `liberer` et `reapprovisionner` passent toutes par `verifier_quantite`. De plus, `reserve(0)` lève « stock insuffisant », un message trompeur.
   *Je ferais* : un `verifier_quantite` commun, avec une exception `QuantiteInvalide`.

## Autres remarques (non reproduites par un test)

- **Primitifs au lieu d'objets métier.** `seller` et `customer` sont de simples `str`, alors que le TP a des classes `Cooperative` et `Client`. Le modèle ne dit pas qui possède quel produit.
- **Identité du produit.** Le SKU est un identifiant aléatoire si on n'en donne pas, il n'est pas validé, et il n'y a ni `__eq__` ni `__hash__` : deux produits identiques ne sont pas reconnus comme tels.
- **Vocabulaire.** Les noms sont en anglais (`Product`, `Order`) alors que le domaine du TP est en français (`Produit`, `Commande`). Il vaut mieux un seul vocabulaire métier partagé entre le code, le diagramme et l'équipe.
- **Tout dans un seul fichier.** Produits, paiements, commandes et exceptions sont réunis, avec une démo. Je préférerais un module par classe, comme dans le TP, chacun avec ses tests.
- **Aucun test fourni.** Les défauts 2, 4, 5 et 6 se seraient vus avec quelques tests, ce qui confirme l'intérêt d'écrire les tests en même temps que le code.

## Ce qui est bien fait (à retenir)

- `Money` est un objet valeur immuable basé sur `Decimal`.
- Les paiements ont une machine à états (table de transitions), comme les commandes du TP.
- Le numéro de carte est masqué et vérifié par l'algorithme de Luhn.
- Les classes abstraites imposent un contrat clair.

## Conclusion

L'IA a évité les défauts de la liste, mais le code reste fragile : les règles métier (stock jamais négatif, un paiement ne change pas de statut n'importe comment) sont écrites mais pas protégées. Un code qui a l'air propre ne dispense pas de relire les invariants et d'écrire des tests.

Couverture au début du TP6 : 92,81 %
 Couverture a la fin du tp6 : 92.63%
- **TP7 — Étape 6 (Revue US-33)** : relecture du diff de `feature/us-33-recherche` avec l'IA comme 3e relecteur (zone verte) ; remarques consolidées dans `docs/revue-de-code.md`. Validation humaine maintenue par l'enseignant.
