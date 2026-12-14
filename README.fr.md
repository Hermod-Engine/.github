<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod — de l'idée produit à une conception vérifiée

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Portail documentaire](https://hermod-engine.github.io/.github/)

> Préversion : `dsh-hermod@0.1.0` et ses sept plugins sont sur npm ; la dernière préversion peut aussi s'installer depuis des archives locales.

Hermod est un copilote de conception de produits mécatroniques qui fonctionne dans DeepSeek Harness (DSH). Décrivez un produit : Hermod transforme l'idée en spécification de conception, en schémas et cartes KiCad réels, en modèles STEP et boîtiers, et en micrologiciel PlatformIO — en vérifiant chaque étape avec des outils déterministes et en expliquant ce qui reste à décider.

## Ce que vous pouvez faire

- **Transformer une exigence en artefacts réels.** Saisissez le besoin produit ; Hermod compile une spécification de conception puis génère schéma, PCB, STEP, boîtier et micrologiciel dans un espace local.
- **Détecter les problèmes avant le prototype.** ERC/DRC réels, contrôles B-rep d'interférence et d'enveloppe, budget de puissance, chute continue, tolérance, thermique et FEA renvoient des preuves structurées avec chemins et codes d'erreur.
- **Voir toute la conception d'un coup d'œil.** Un espace de travail de dessin technique unique présente produit, domaines, cartes fonctionnelles et livrables sur un même canevas, avec décisions, risques, preuves et actions suivantes attachés aux nœuds concernés.
- **Laisser la conception demander l'information manquante.** Les champs absents ou en conflit deviennent des cartes de décision avec options, recommandation et saisie libre ; chaque décision est consignée au fil de l'eau.
- **Aller vers la fabrication.** Agrégation et complétude de nomenclature, contraintes composants, alternatives, devis fournisseurs simulés, paquets Gerber/perçage/position, précontrôles DFM et flux de commande chez une usine simulée.
- **Déboguer et améliorer.** Enregistrez un symptôme, isolez les cartes concernées, collectez des mesures et transformez les constats confirmés en propositions d'amélioration et revues de sélection — localement, avec une porte de promotion avant toute réutilisation.

## Architecture en un coup d'œil

[![Cycle fermé Hermod](docs/diagrams/global-loop.fr.svg)](docs/diagrams/global-loop.fr.svg)

*Six points de contrôle déterministes mènent une proposition vers l'électronique, la mécanique, le micrologiciel et le contrôle inter-domaines, avec des preuves locales et auditables.*

[![Architecture d'exécution Hermod](docs/diagrams/runtime-architecture.fr.svg)](docs/diagrams/runtime-architecture.fr.svg)

*Canevas, orchestration, exécuteurs Python et volant de connaissances local, reliés par JSON-RPC authentifié et mises à jour en direct du canevas.*

## Commencer ici

- [Portail documentaire](docs/index.fr.md) — visite de l'interface, captures, démonstration vidéo et présentation produit
- [Guide d'installation locale](docs/onboarding-local.fr.md) — prérequis, installation npm ou archives, première conception, dépannage
- [Liste de démarrage](docs/cold-start-checklist.fr.md) — parcours d'acceptation concret de l'installation au diagnostic
- [État et limites](docs/status.fr.md) — ce qui est vérifié, ce qui est simulé, ce qui reste hors périmètre
- [Retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) — joindre `doctor --json` et le paquet de diagnostic
- [Profil de l'organisation](profile/README.fr.md) — présentation publique concise d'Hermod

## Dépôts

| Dépôt | Ce qu'il fournit |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Le bundle installable, plus précontrôle (`doctor`), installateur, projet d'exemple et scripts d'acceptation |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Orchestration du parcours de conception, points de contrôle, cartes de décision, projection du workspace, persistance et synchronisation en direct |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Exécuteur électronique : génération schéma/PCB, ERC/DRC, nomenclature, netlist, STEP, fabrication et analyse continue |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Exécuteur mécanique : géométrie et interférences B-rep, génération de boîtier, maillages, FEA, thermique, tolérance et plans |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Exécuteur micrologiciel : génération de projet PlatformIO, contrôles manifeste/broches et compilations réelles |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Base de connaissances : bassin de candidats, recommandations, recherche de traces, revue de promotion et devis fournisseurs simulés |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Traces locales pour décisions, points de contrôle, débogage et résultats d'exécuteurs |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Canevas web : espace de dessin technique, sélection et nomenclature, preuves, plans, débogage et panneaux de connaissances |

## Fiable par construction

Hermod ne considère jamais l'affirmation d'un modèle qu'un travail est terminé comme une preuve. Chaque contrôle passe par une porte déterministe qui appelle un vrai outil et renvoie des preuves structurées : `passed`, `evidence`, `library_version` et `errors`. Si un outil requis manque, le résultat le dit (`KICAD_MISSING`, `CADQUERY_MISSING`, `PIO_MISSING`) au lieu de simuler une réussite.

Le calcul lourd vit dans des scripts Python qui appellent KiCad, CadQuery et PlatformIO ; Node gère le cycle de vie des plugins DSH, l'état et les E/S. Chaque écriture de canevas passe par une vérification de révision, afin que deux sessions ne s'écrasent pas silencieusement.

## Vos données restent locales

Canevas, contrats, traces, métriques, conceptions générées et diagnostics restent sous `$DSH_HOME` sur votre machine ; Hermod ne les téléverse pas. Devis fournisseurs, commandes d'usine et données composants sont clairement marqués comme simulés ou manuels tant qu'un adaptateur réel n'est pas configuré. Relisez et masquez le paquet de diagnostic avant de le partager.

## Contribuer et maintenir

- Le [guide d'installation locale](docs/onboarding-local.fr.md) et le [guide de publication](docs/releasing.fr.md) couvrent le développement et la mise en ligne.
- Les schémas d'architecture se régénèrent depuis la racine du workspace avec `python3 .github/scripts/diagrams/generate.py` et se vérifient avec les documents trilingues via `python3 .github/scripts/check-docs.py`. Voir [scripts/README.md](scripts/README.md).
- Les modèles CI pour plugins et bundle se trouvent dans [workflow-templates/](workflow-templates/) ; [docs/status.fr.md](docs/status.fr.md) résume comportements vérifiés et limites.
