# Guide : paquet de fabrication, DFM et remise locale

[English](manufacturing-handoff.md) · [中文](manufacturing-handoff.zh.md) · [Français](manufacturing-handoff.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Ce guide couvre le parcours de la carte générée au paquet de fabrication, aux contrôles DFM, au manifeste de remise local uniquement et au flux d’usine simulé. Rien ici ne téléverse de fichiers ni ne passe de vraie commande.

## Prérequis

- Une carte générée (`boardPath`) qui passe le DRC.
- Thor monté pour l’export Gerber/perçage/position et le DFM.
- Champs de contrat optionnels pour panélisation et impédance (`manufacturingPanel`, `manufacturingImpedance`). N’utilisez que les vraies règles de votre fabricant ; sans eux, le DFM marque ces contrôles comme non vérifiés.

## Étape 1 — Générer et vérifier le paquet de fabrication

Ouvrez l’onglet paquet de fabrication dans l’inspecteur ou appelez l’endpoint `manufacturing.generate`. Hermod lance `kicad-cli` pour Gerber, perçage Excellon et CSV de position, normalise le paquet puis exécute le DFM :

- présence et fermeture du contour (tolérance 0,02 mm) ;
- panélisation optionnelle : colonnes/lignes, nombre de panneaux, utilisation et rails ;
- impédance microstrip IPC-2141 optionnelle selon le stackup/les règles déclarés.

La génération écrit `contract.manufacturing` et renvoie le canevas à `Draft`. Le contrôle de disponibilité vérifie chaque fichier avec `statSync`, le contour, les lignes de perçage/position, et consigne les lacunes BOM ou le dernier échec DRC comme avertissements. Source ou exécuteur manquant renvoie des codes structurés (`CANVAS_MANUFACTURING_SOURCE_MISSING`, `CANVAS_MANUFACTURING_UNAVAILABLE`) sans changer la révision.

## Étape 2 — Générer le manifeste de remise local

Quand le paquet est READY, cliquez **Générer le manifeste de remise** ou appelez `manufacturing.handoff`. Hermod calcule le SHA-256 de la carte, des Gerbers, du perçage et de la position et écrit `contract.manufacturingHandoff` avec `transport: "local"` et la quantité (5 par défaut). **Aucune requête réseau, téléversement ou commande réelle.** Si le paquet n’est pas READY, l’appel échoue avec `CANVAS_MANUFACTURING_NOT_READY`.

## Étape 3 — Devis et commande simulés d’usine

L’inspecteur du paquet inclut une section d’usine simulée :

1. Choisissez un scénario (`normal`, `express`, `economy`), une quantité et des couches optionnelles.
2. Demandez un devis — prix et délai déterministes dérivés du contour, des couches et de la quantité ; enregistré dans `contract.manufacturingQuote`.
3. Passez une commande simulée — exige paquet READY, devis enregistré et manifeste de remise ; l’empreinte du paquet est un hash des hashes du manifeste et le reçu est marqué `simulated` (`SIM-…`).

Tout le flux est déterministe et hors ligne. Un vrai adaptateur d’usine n’a qu’à implémenter la même interface une fois les identifiants et l’autorisation explicite configurés.

## Limites

- Les exports perçage/position viennent de la carte générée ; vérifiez-les dans le visualiseur de votre fabricant avant production.
- Le DFM est une pré-vérification ciblée (contour, panélisation, impédance), pas un jeu complet de règles d’usine.
- Le manifeste de remise est local uniquement ; l’envoi de fichiers à un fabricant est volontairement hors périmètre.

Voir [Codes d’erreur](../errors.fr.md) pour la fabrication/DFM et [État et limites](../status.fr.md) pour ce qui est simulé.
