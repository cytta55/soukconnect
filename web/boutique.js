// Interface du TP8 : appelle l'API REST avec fetch, sans framework.
// Sécurité : on n'utilise jamais innerHTML avec des données (risque XSS).

const API = "/api/v1";
const CLE_PANIER = "soukconnect.panierId";

const formaterDH = (centimes) =>
  (centimes / 100).toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }) + " DH";

function element(balise, texte = "", classe = "") {
  const noeud = document.createElement(balise);

  if (texte) {
    noeud.textContent = texte;
  }

  if (classe) {
    noeud.className = classe;
  }

  return noeud;
}

async function appeler(chemin, options = {}) {
  const reponse = await fetch(API + chemin, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (reponse.status === 204) {
    return null;
  }

  const donnees = await reponse.json();

  if (!reponse.ok) {
    const detail = Array.isArray(donnees.detail)
      ? "Saisie invalide"
      : donnees.detail;

    throw new Error(detail || `Erreur ${reponse.status}`);
  }

  return donnees;
}

function afficherMessage(id, texte, estErreur = false) {
  const zone = document.getElementById(id);
  zone.textContent = texte;
  zone.classList.toggle("erreur", estErreur);
}

// --- Panier --------------------------------------------------------------

function lirePanierId() {
  try {
    return localStorage.getItem(CLE_PANIER);
  } catch {
    return null;
  }
}

function ecrirePanierId(id) {
  try {
    localStorage.setItem(CLE_PANIER, id);
  } catch {
    // Stockage privé ou indisponible : on continue sans identifier persistant.
  }
}

async function obtenirPanier() {
  const id = lirePanierId();

  if (id) {
    try {
      return await appeler(`/paniers/${id}`);
    } catch {
      // Le panier enregistré n'existe plus : on en crée un nouveau.
    }
  }

  const panier = await appeler("/paniers", { method: "POST" });
  ecrirePanierId(panier.id);
  return panier;
}

function afficherPanier(panier) {
  const liste = document.getElementById("lignes-panier");
  liste.replaceChildren();

  if (panier.lignes.length === 0) {
    liste.append(element("li", "Votre panier est vide."));
  }

  for (const ligne of panier.lignes) {
    const item = element("li");

    item.append(
      element(
        "span",
        `${ligne.quantite} × ${ligne.nom} · ${formaterDH(ligne.sous_total)}`
      )
    );

    const bouton = element("button", "Retirer");
    bouton.type = "button";
    bouton.setAttribute("aria-label", `Retirer ${ligne.nom}`);

    bouton.addEventListener("click", async () => {
      try {
        const panierActualise = await appeler(
          `/paniers/${panier.id}/lignes/${ligne.sku}`,
          { method: "DELETE" }
        );

        afficherPanier(panierActualise);
        afficherMessage("message-catalogue", "");
      } catch (error) {
        afficherMessage("message-catalogue", error.message, true);
      }
    });

    item.append(bouton);
    liste.append(item);
  }

  document.getElementById("sous-total").textContent =
    formaterDH(panier.sous_total);
}

// --- Catalogue -----------------------------------------------------------

function carteProduit(produit) {
  const carte = element("li", "", "carte");

  carte.append(element("h3", produit.nom));
  carte.append(
    element("p", produit.cooperative ?? "", "cooperative")
  );
  carte.append(element("p", formaterDH(produit.prix), "prix"));

  const libelles = {
    en_stock: `En stock : ${produit.stock}`,
    sur_mesure:
      `Sur mesure · ${produit.delai_livraison_jours} jours`,
    numerique: "Accès en ligne",
  };

  carte.append(
    element("span", libelles[produit.type], "badge")
  );

  const bouton = element("button", "Ajouter au panier");
  bouton.type = "button";
  bouton.disabled = !produit.disponible;

  bouton.addEventListener("click", async () => {
    try {
      const panier = await obtenirPanier();
      const corps = JSON.stringify({
        sku: produit.sku,
        quantite: 1,
      });

      const panierActualise = await appeler(
        `/paniers/${panier.id}/lignes`,
        {
          method: "POST",
          body: corps,
        }
      );

      afficherPanier(panierActualise);
      afficherMessage(
        "message-catalogue",
        `${produit.nom} ajouté au panier.`
      );
    } catch (error) {
      afficherMessage("message-catalogue", error.message, true);
    }
  });

  carte.append(bouton);
  return carte;
}

let derniersFiltres = {};

async function chargerProduits(filtres = derniersFiltres) {
  derniersFiltres = filtres;

  const parametres = new URLSearchParams();

  if (filtres.q) {
    parametres.set("q", filtres.q);
  }

  if (filtres.categorie) {
    parametres.set("categorie", filtres.categorie);
  }

  if (filtres.prixMax) {
    parametres.set(
      "prixMax",
      String(Number(filtres.prixMax) * 100)
    );
  }

  afficherMessage("message-catalogue", "Chargement…");

  try {
    const produits = await appeler(`/produits?${parametres}`);

    document
      .getElementById("produits")
      .replaceChildren(...produits.map(carteProduit));

    afficherMessage(
      "message-catalogue",
      produits.length ? "" : "Aucun produit ne correspond."
    );
  } catch (error) {
    afficherMessage("message-catalogue", error.message, true);
  }
}

async function chargerCategories() {
  const racine = await appeler("/categories");
  const select = document.querySelector("select[name=categorie]");

  const parcourir = (noeud, niveau) => {
    for (const enfant of noeud.enfants) {
      const option = element(
        "option",
        `${"— ".repeat(niveau)}${enfant.nom} (${enfant.nombre_produits})`
      );

      option.value = enfant.nom;
      select.append(option);
      parcourir(enfant, niveau + 1);
    }
  };

  parcourir(racine, 0);
}

// --- Commande et assistant ----------------------------------------------

function brancherCommande() {
  const moyen = document.getElementById("moyen");

  moyen.addEventListener("change", () => {
    document.getElementById("champ-carte").hidden =
      moyen.value !== "carte";

    document.getElementById("champ-telephone").hidden =
      moyen.value !== "mobile";
  });

  document
    .getElementById("form-commande")
    .addEventListener("submit", async (evenement) => {
      evenement.preventDefault();

      const formulaire = new FormData(evenement.target);

      try {
        const panier = await obtenirPanier();

        const corps = {
          panier_id: panier.id,
          moyen: formulaire.get("moyen"),
          numero_carte:
            formulaire.get("numero_carte") || null,
          telephone:
            formulaire.get("telephone") || null,
        };

        const commande = await appeler("/commandes", {
          method: "POST",
          body: JSON.stringify(corps),
        });

        afficherMessage(
          "message-commande",
          `Commande ${commande.numero} ${commande.statut} · total ` +
          `${formaterDH(commande.total)} · livraison estimée sous ` +
          `${commande.delai_livraison_jours} jours.`
        );

        const panierActualise = await obtenirPanier();
        afficherPanier(panierActualise);

        await chargerProduits();
      } catch (error) {
        afficherMessage(
          "message-commande",
          error.message,
          true
        );
      }
    });
}

function brancherAssistant() {
  document
    .getElementById("form-assistant")
    .addEventListener("submit", async (evenement) => {
      evenement.preventDefault();

      const zone =
        document.getElementById("reponse-assistant");

      const question =
        new FormData(evenement.target).get("question");

      zone.replaceChildren(
        element(
          "p",
          "Recherche dans les documents de la boutique…"
        )
      );

      try {
        const reponse = await appeler(
          "/assistant/questions",
          {
            method: "POST",
            body: JSON.stringify({ question }),
          }
        );

        const sources = reponse.sources.length
          ? `Sources : ${reponse.sources.join(" ; ")}`
          : "";

        zone.replaceChildren(
          element("p", reponse.reponse),
          element("p", sources, "sources")
        );
      } catch (error) {
        zone.replaceChildren(
          element("p", error.message, "message erreur")
        );
      }
    });
}

// --- Initialisation ------------------------------------------------------

document
  .getElementById("filtres")
  .addEventListener("submit", async (evenement) => {
    evenement.preventDefault();

    await chargerProduits(
      Object.fromEntries(new FormData(evenement.target))
    );
  });

brancherCommande();
brancherAssistant();

try {
  await chargerCategories();
} catch (error) {
  afficherMessage("message-catalogue", error.message, true);
}

await chargerProduits();

try {
  const panier = await obtenirPanier();
  afficherPanier(panier);
} catch {
  // Aucun panier initial n'est obligatoire pour afficher la boutique.
}
