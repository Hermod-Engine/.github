# Codes d'erreur et traitement

[English](errors.md) · [中文](errors.zh.md) · [Français](errors.fr.md) · [Portail documentaire](https://hermod-engine.github.io/.github/)

Hermod renvoie toujours un code d'erreur structuré au lieu de réussir ou échouer silencieusement. Utilisez ce catalogue pour comprendre un code et savoir quoi faire. Les codes apparaissent dans les cartes de preuve, cartes de décision, points de risque, sorties de scripts et paquet de diagnostic.

## Chaîne d'outils et environnement

| Code | Signification | Que faire |
| --- | --- | --- |
| `KICAD_MISSING` | `kicad-cli` est introuvable. | Installer KiCad 10.0.8 ou définir `KICAD_CLI_PATH` ; vérifier avec `kicad-cli --version` et `doctor`. |
| `CADQUERY_MISSING` | L'interpréteur Python n'importe pas CadQuery. | Installer `cadquery==2.8.0` dans un venv et pointer `HERMOD_PYTHON` dessus. |
| `PIO_MISSING` | PlatformIO (`pio`) est introuvable. | Installer PlatformIO Core et définir `PLATFORMIO_PATH` ; la génération de projet fonctionne sans lui. |
| `CANVAS_DESIGN_UNAVAILABLE` | Un service exécuteur de génération n'est pas monté. | Vérifier que le plugin Hermod concerné est installé et que le profil charge le bundle. |
| `CANVAS_DESIGN_GENERATION_FAILED` | L'artefact demandé n'a pas pu être généré. | Lire les détails/erreurs du résultat, corriger l'entrée ou l'outil, puis réessayer. |
| `CANVAS_STORE_INVALID` | Le fichier de stockage des canevas est corrompu. | Ne pas l'écraser ; restaurer la copie `.bak` ou une sauvegarde vérifiée (`restore-profile`). |

## État du canevas, décisions et révisions

| Code | Signification | Que faire |
| --- | --- | --- |
| `CANVAS_NOT_FOUND` | L'identifiant de canevas n'existe pas. | Recharger la liste des canevas et en choisir un existant. |
| `CANVAS_REVISION_CONFLICT` | Une autre session a modifié le canevas en premier. | L'interface recharge la dernière révision ; vérifier l'état puis réessayer. |
| `CANVAS_INVALID_TRANSITION` / `CANVAS_INVALID_STATE` | Le changement d'état demandé n'est pas autorisé. | Actualiser le canevas ; un canevas accepté/rejeté repasse en `Draft` s'il est modifié. |
| `CANVAS_DECISION_NOT_FOUND` / `CANVAS_DECISION_INVALID` | Carte de décision absente ou réponse incomplète. | Choisir une option ou saisir un texte libre ; recharger si une autre session l'a résolue. |
| `CANVAS_INVALID_INPUT` | Valeur de champ invalide (par exemple scénario inconnu). | Utiliser une valeur proposée dans l'interface ou la documentation. |
| `CANVAS_TREE_INVALID` | Arbre de conception ou carte référencée invalide. | Régénérer l'arbre suggéré ou recharger l'instantané du canevas. |

## Génération de conception

| Code | Signification | Que faire |
| --- | --- | --- |
| `DESIGN_REQUIREMENT_MISSING` | Aucune exigence produit à compiler. | Remplir d'abord l'exigence produit. |
| `CANVAS_DESIGN_INCOMPLETE` | Des lacunes requises subsistent dans la spécification. | Traiter les lacunes listées (les capacités non prises en charge sont signalées, pas devinées). |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` / `BOARD_ENVELOPE_TOO_SMALL` | La carte ne tient pas dans l'enveloppe du boîtier. | Agrandir l'enveloppe ; l'erreur indique la largeur/profondeur minimale. |
| `CANVAS_STEP_GENERATION_FAILED` | L'export STEP de la carte a échoué. | Vérifier que `boardPath` existe et que `kicad-cli` fonctionne, puis réessayer. |
| `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` / `ENCLOSURE_ENVELOPE_TOO_SMALL` | Le boîtier dépasse l'enveloppe. | Agrandir l'enveloppe ; l'erreur indique la taille requise. |
| `CANVAS_FIRMWARE_GENERATION_FAILED` / `FIRMWARE_TARGET_UNSUPPORTED` / `FIRMWARE_LANGUAGE_UNSUPPORTED` | Génération du projet micrologiciel échouée ou cible/langage non pris en charge. | Utiliser une combinaison prise en charge ou lire le message renvoyé. |
| `FIRMWARE_SCHEMATIC_MISSING` | Le manifeste déclare des broches mais le contrat n'a pas de schéma. | Générer ou joindre un schéma avant de générer/vérifier le micrologiciel. |
| `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING` / `FIRMWARE_PIN_DUPLICATE` | Le contrat de broches contredit le schéma. | Régénérer le micrologiciel depuis le schéma ou corriger `hermod.firmware.json`. |

## Contrôles électronique, mécanique et inter-domaines

| Code | Signification | Que faire |
| --- | --- | --- |
| `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED` | KiCad signale des erreurs ERC/DRC ou des éléments non connectés. | Ouvrir la carte de preuve, localiser la broche/pastille surlignée, corriger puis relancer la porte. |
| `MISSING_MPN` / findings de nomenclature | Une ligne de nomenclature manque d'un champ requis ou est en double. | Compléter la sélection ou corriger la ligne. |
| `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` | L'analyse continue trouve un rail surdimensionné ou une charge hors fenêtre. | Ajuster capacité d'alimentation, courant de charge ou tension, puis réexécuter. |
| `INTERFACE_DIRECTION_MISMATCH` / `INTERFACE_KIND_MISMATCH` / `INTERFACE_PROTOCOL_MISMATCH` | Les ports connectés diffèrent en direction, type ou protocole. | Répondre à la décision inter-domaines ou modifier port/sélection. |
| `INTERFACE_VOLTAGE_MISMATCH` / `POWER_BUDGET_EXCEEDED` | Tension d'alimentation différente de la cible ou courant crête au-delà de la capacité. | Ajuster amont/aval, ajouter un adaptateur ou répondre à la carte de décision. |
| `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP` / `INVALID_GEOMETRY` | Carte/composants ne tiennent pas ou se chevauchent dans le boîtier. | Régénérer le boîtier autour de la carte actuelle ou ajuster pièces/enveloppe. |
| `ENCLOSURE_OPENING_OVERLAP` / `ENCLOSURE_CONNECTOR_OUTSIDE_BOARD` / `ENCLOSURE_OPENING_OUT_OF_BOUNDS` | Ouvertures de connecteurs en conflit ou hors paroi. | Régénérer la carte avec connecteurs sur le bord, puis régénérer le boîtier. |
| `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` | La pile de tolérances au pire cas viole l'exigence. | Resserrer dimensions/tolérances ou assouplir l'exigence ; RSS est indicatif. |

## Sélection, devis, fabrication et usine

| Code | Signification | Que faire |
| --- | --- | --- |
| `CANVAS_SELECTION_INVALID` | Candidat inconnu ou violant les contraintes dures de la carte. | Choisir un candidat éligible ou ajuster `selectionConstraints`. |
| `BOM_CONSTRAINT_VIOLATION` | La sélection liée ne satisfait plus les contraintes actuelles. | Relier un composant conforme ou mettre à jour les contraintes. |
| `CANVAS_QUOTES_UNAVAILABLE` / `NO_OFFER` | Exécution du devis échouée ou fournisseur simulé sans offre. | Réessayer ; `NO_OFFER` est un scénario simulé valide — changer scénario/fournisseur ou pièce. |
| `MANUFACTURING_FILE_MISSING` | Un fichier du paquet de fabrication a disparu. | Régénérer le paquet et revérifier la readiness. |
| `CANVAS_MANUFACTURING_SOURCE_MISSING` / `CANVAS_MANUFACTURING_MISSING` | Contrat sans `boardPath` ou paquet non généré. | Définir/générer `boardPath` d'abord, puis générer le paquet. |
| `EDGE_CUTS_MISSING` / `EDGE_CUTS_OPEN` | Contour de carte absent ou non fermé. | Fermer le contour Edge.Cuts sur le PCB puis régénérer. |
| `PANEL_FIT_FAILED` / `PANEL_TOO_FEW` / `EDGE_RAIL_TOO_SMALL` | Les réglages de panélisation ne tiennent pas. | Ajuster les dimensions `manufacturingPanel` ou la quantité. |
| `STACKUP_MISSING` / `IMPEDANCE_OUT_OF_TOLERANCE` | Empilement absent ou impédance calculée hors tolérance. | Fournir `manufacturingImpedance.stackup`/règles ou ajuster géométrie/cible. |
| `CANVAS_MANUFACTURING_NOT_READY` | Remise/commande demandée avant READY. | Corriger les erreurs de readiness (fichiers, DFM) puis revérifier. |
| `CANVAS_BOARD_HOUSE_UNAVAILABLE` | Adaptateur d'usine en échec ou absent. | Réessayer ou utiliser l'adaptateur simulé ; les adaptateurs réels se configurent. |

## Compilation micrologiciel

| Code | Signification | Que faire |
| --- | --- | --- |
| `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` | Projet PlatformIO, `platformio.ini` ou `[env:*]` absent. | Générer le projet ou choisir un environnement existant. |
| `INVALID_BUILD_INPUT` | Entrée de compilation malformée ou chemin dangereux. | Vérifier `projectDir`, environnement et arguments. |
| `FIRMWARE_BUILD_FAILED` | `pio run` a renvoyé un code non nul. | Lire lignes d'erreur/fin de sortie, corriger code ou chaîne d'outils, recompiler. |
| `BUILD_TIMEOUT` | La compilation a dépassé son délai. | Augmenter le délai lors du premier téléchargement ou corriger la compilation bloquée. |

## Traces, connaissances, sauvegardes et scripts

| Code | Signification | Que faire |
| --- | --- | --- |
| `CANVAS_KNOWLEDGE_UNAVAILABLE` | Service de connaissances Mimir non monté ou en échec. | Vérifier que Mimir est installé et actif dans le profil DSH. |
| `BACKUP_TARGET_NOT_EMPTY` | Le répertoire de sauvegarde contient déjà des fichiers. | Utiliser un nouveau répertoire vide ou passer `--force` sciemment. |
| `BACKUP_INTEGRITY_FAILED` / `BACKUP_MANIFEST_INVALID` / `BACKUP_PATH_UNSAFE` | Sauvegarde incomplète, hashes erronés ou manifeste/chemin invalide. | Ne pas restaurer cette sauvegarde ; recréer depuis la machine source. |
| `RESTORE_TARGET_EXISTS` | La restauration écraserait des fichiers locaux existants. | Consulter le plan dry-run ; passer `--force` seulement si vous voulez les remplacer. |
| `FIRMWARE_MANIFEST_MISSING` / findings `FIRMWARE_PATH_SAFE` d'`acceptance` | Manifeste absent ou chemin dangereux détecté par le script d'acceptation. | Corriger `hermod.firmware.json` et relancer l'acceptation. |

Pour un code non listé, utilisez le message et `details`/`errors` du résultat, ou joignez le paquet de diagnostic au [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml). Voir [Installation locale](onboarding-local.fr.md), la [liste de démarrage](cold-start-checklist.fr.md) et [État et limites](status.fr.md).
