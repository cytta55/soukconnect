
# Grille de revue de code (TP7)

Règle de bienveillance : on commente le code, jamais la personne. On propose plutôt qu'on impose.

| Critère | Questions à se poser | OK / À revoir | Commentaire |
|---|---|---|---|
| Lisibilité | Noms explicites ? Fonctions courtes ? PEP 8 respecté ? | OK | Code court, clair et conforme à PEP 8. On pourrait ajouter un typage sur `commande` pour faciliter la lecture. |
| Correction | Cas limites traités ? Erreurs gérées par des exceptions métier ? Besoin de la user story couvert ? | À revoir | Vérifier si `produit.stock` est déjà décrémenté au paiement (`produit.stock - ligne.quantite` risquerait de compter deux fois la sortie), ainsi que les cas `restant < 0`, produits sans stock et rejeu d'événement. |
| Conception | Une responsabilité par classe ? Couches respectées (pas de règle métier dans l'API) ? Pas de duplication ? | À revoir | Responsabilité ciblée, mais accumulation en mémoire dans `self.alertes` à surveiller et chaîne d'attributs `ligne.produit.cooperative.nom` assez couplée. |
| Sécurité | Entrées validées ? Aucun secret dans le code ? | À revoir | Aucun secret. À vérifier : validation d'un `seuil` négatif selon la règle métier. |
| Tests | Un test par scénario Gherkin ? Tests lisibles (AAA) ? CI et Quality Gate vertes ? | À vérifier | Couvrir le seuil exact (`== seuil`), sous le seuil, stock déjà décrémenté vs brut et l'idempotence. |

## Relecture par l'IA (3e relecteur)

- Ce que l'IA a signalé et que nous avions vu : risque de double décrémentation sur `produit.stock` et absence de typage sur `commande`.
- Ce que l'IA a signalé et que nous n'avions pas vu : validation d'un `seuil` négatif et accumulation continue en mémoire dans `self.alertes`.
- Ce que nous avons vu et que l'IA a manqué : cohérence avec les conventions d'événements et mocks déjà en place dans `soukconnect`.
- Remarques de l'IA rejetées, et pourquoi : ne pas introduire un bus d'événements ou un `Protocol` complexe tant que le périmètre de US-32 demande uniquement une collecte d'alertes en mémoire.
