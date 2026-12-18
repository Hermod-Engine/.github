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

## Codes étendus d'outillage, de génération et d'acceptation

### Chaîne d'outils et exécuteurs
| Code | Signification | À faire |
| --- | --- | --- |
| `EXECUTOR_UNAVAILABLE` | Le service exécuteur requis n'est pas monté ou n'a pas démarré. | Vérifier que le plugin et le bundle sont chargés et que la chaîne d'outils est installée, puis relancer le point de contrôle. |
| `KICAD_EXPORT_FAILED` / `SCHEMATIC_EXPORT_FAILED` / `PCB_EXPORT_FAILED` / `NETLIST_EXPORT_FAILED` / `SCHEMATIC_PARSE_FAILED` / `PCB_PARSE_FAILED` / `NETLIST_PARSE_FAILED` | Une étape d'export ou d'analyse KiCad a échoué. | Ouvrir la carte/le schéma dans KiCad, vérifier `kicad-cli --version`, puis réessayer. |
| `ERC_FAILED` / `DRC_FAILED` / `DRC_SCHEMATIC_PARITY` | Le vérificateur KiCad a échoué ou le schéma et le PCB diffèrent. | Relancer ERC/DRC, synchroniser schéma et carte, puis revérifier. |
| `SCHEMATIC_TOO_LARGE` / `SCHEMATIC_WRITE_FAILED` / `BOARD_TOO_LARGE` / `BOARD_WRITE_FAILED` | La sortie générée dépasse les limites ou ne peut pas être écrite. | Vérifier l'espace disque et les chemins de sortie, réduire la conception ou régénérer. |
| `INVALID_INPUT` / `INVALID_DESIGN_SPEC` / `INVALID_DRAWING` / `INVALID_FIRMWARE_SPEC` / `INVALID_ENCLOSURE_INPUT` / `INVALID_POWER_DC` / `INVALID_TOLERANCE` / `INVALID_PROBE_INPUT` | L'entrée de l'outil ou du script est mal formée ou hors plage. | Corriger selon le schéma de paramètres et les plages, puis réessayer. |

### Génération de conception et erreurs de canevas
| Code | Signification | À faire |
| --- | --- | --- |
| `CANVAS_BOARD_GENERATION_FAILED` / `CANVAS_ENCLOSURE_GENERATION_FAILED` | La génération d'artefact a échoué après validation. | Lire `errors` dans le résultat, corriger la source ou l'outil signalé et réessayer. |
| `CANVAS_FIRMWARE_UNAVAILABLE` / `CANVAS_SCHEMATIC_UNAVAILABLE` / `CANVAS_MESH_UNAVAILABLE` / `CANVAS_SELECTION_UNAVAILABLE` / `CANVAS_GATE_UNAVAILABLE` | Un service exécuteur requis manque ou un artefact ne peut pas être lu pour l'aperçu. | Vérifier que tous les plugins Hermod sont installés, générer d'abord l'artefact et recharger le canevas. |
| `CANVAS_INTERNAL` / `CANVAS_UNKNOWN_ENDPOINT` / `CANVAS_SLOT_NOT_FOUND` / `CANVAS_DEBUG_NOT_FOUND` | Erreur interne inattendue ou emplacement/session de débogage manquant. | Recharger le canevas et mettre à jour le bundle si cela persiste ; rafraîchir l'instantané. |
| `DRAWING_SOURCE_MISSING` / `DRAWING_EXECUTOR_UNAVAILABLE` / `DRAWING_GENERATION_FAILED` / `DRAWING_EXPORT_FAILED` / `DRAWING_PREVIEW_UNAVAILABLE` | Source de plan manquante, exécuteur indisponible/en échec ou aperçu indisponible. | Générer d'abord schéma/carte/STEP, vérifier Thor/Magni, puis réessayer. |

### Mécanique, FEA et sélection
| Code | Signification | À faire |
| --- | --- | --- |
| `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS` | Les fentes de ventilation chevauchent des ouvertures ou ne tiennent pas sur la paroi. | Choisir une autre paroi, réduire le nombre/la taille des fentes ou agrandir le boîtier. |
| `ENCLOSURE_SOURCE_MISSING` / `ENCLOSURE_EXPORT_FAILED` / `ENCLOSURE_LID_EXPORT_FAILED` / `ENCLOSURE_OVERLAP` | STEP de carte manquant, export du boîtier ou du couvercle en échec, ou ouvertures qui se chevauchent. | Réexporter le STEP, ajuster les connecteurs/ouvertures, vérifier l’espace disque du couvercle, puis réessayer. |
| `STEP_IMPORT_FAILED` / `MESH_FILE_NOT_FOUND` / `TESSELLATION_FAILED` / `GEOMETRY_CHECK_FAILED` | Échec d'import STEP, de maillage ou de contrôle géométrique. | Réexporter le STEP, vérifier CadQuery/OCP et le chemin STEP, puis réessayer. |
| `FEA_INVALID_INPUT` / `THERMAL_INVALID_INPUT` / `FEA_SOLVE_FAILED` / `DEFLECTION_LIMIT_EXCEEDED` / `STRESS_LIMIT_EXCEEDED` / `THERMAL_LIMIT_EXCEEDED` / `CLEARANCE_VIOLATION` | Entrée, résolution ou limite FEA/thermique consultative dépassée, ou violation de jeu. | Ajuster géométrie/matériau/charge ou espacement ; ces contrôles sont consultatifs sauf exigence du contrat. |
| `SELECTION_MISSING` / `MISSING_REF` / `INPUT_NOT_FOUND` | Sélection, repère ou fichier d'entrée requis manquant. | Lier la sélection de la carte, corriger les repères et vérifier les chemins. |
| `BOM_BELOW_MOQ` / `BOM_INSUFFICIENT_STOCK` / `BOM_LONG_LEAD_TIME` / `BOM_NO_OFFER` / `BOM_EXPORT_FAILED` / `BOM_PARSE_FAILED` | Risque BOM/devis ou échec d'export/analyse BOM. | Ajuster quantité, scénario ou pièce ; réexporter la BOM ou corriger la source. |

### Fabrication, DFM et stockage
| Code | Signification | À faire |
| --- | --- | --- |
| `MANUFACTURING_EMPTY` / `MANUFACTURING_FILE_EMPTY` / `MANUFACTURING_BOARD_MISSING` / `MANUFACTURING_GERBER_MISSING` / `MANUFACTURING_DRILL_MISSING` / `MANUFACTURING_POSITION_EMPTY` / `MANUFACTURING_EDGE_CUTS_MISSING` / `MANUFACTURING_BOM_INCOMPLETE` / `MANUFACTURING_DRC_FAILED` / `MANUFACTURING_DFM_UNAVAILABLE` | Paquet de fabrication incomplet ou contrôles DFM/DRC/BOM en échec. | Régénérer le paquet, corriger contour/DRC/BOM, puis revérifier l'état prêt. |
| `GERBER_EXPORT_FAILED` / `DRILL_EXPORT_FAILED` / `POSITION_EXPORT_FAILED` / `PCB_NOT_FOUND` | Export de fabrication en échec ou fichier de carte manquant. | Vérifier `boardPath` et `kicad-cli`, puis régénérer. |
| `CANVAS_MANUFACTURING_FAILED` / `CANVAS_MANUFACTURING_UNAVAILABLE` | Génération de fabrication en échec ou service Thor de fabrication indisponible. | Vérifier que Thor est monté et que la carte existe, lire les erreurs structurées et réessayer. |
| `PANEL_SPEC_INVALID` / `STACKUP_INVALID` / `IMPEDANCE_SPEC_INVALID` | Spécification DFM de panélisation ou d'impédance mal formée. | Corriger panélisation/stackup/impédance dans le contrat et revérifier. |
| `PANEL_LOW_UTILIZATION` | Utilisation de la panélisation sous le seuil recommandé. | Agrandir le panneau ou ajuster nombre/dimensions si l'efficacité matière compte. |
| `BOARD_HOUSE_INVALID` | L'adaptateur d'usine a renvoyé une réponse invalide. | Réessayer ou utiliser l'adaptateur simulé intégré. |
| `STORE_SOURCE_MISSING` / `STORE_SOURCE_INVALID` / `STORE_TARGET_NOT_EMPTY` / `STORE_MIGRATION_FAILED` / `STORE_DATABASE_MISSING` / `STORE_DATABASE_INVALID` / `STORE_BACKUP_FAILED` / `STORE_BACKUP_SAME_PATH` / `BACKUP_INVALID_ARGS` / `BACKUP_FAILED` / `RESTORE_FAILED` | Problème d'entrée ou de cible de migration, sauvegarde ou restauration. | Vérifier chemins source/cible, utiliser une cible vide ou `--force`, restaurer uniquement une sauvegarde vérifiée. |

### Vérifications micrologiciel et acceptation
| Code | Signification | À faire |
| --- | --- | --- |
| `FIRMWARE_ENTRY_MISSING` / `FIRMWARE_SOURCE_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_UNSAFE_PATH` / `FIRMWARE_PATH_MISSING` / `FIRMWARE_OUTPUT_FAILED` | Fichiers/manifeste micrologiciel manquants, dangereux, mal formés ou non inscriptibles. | Corriger `hermod.firmware.json`, les sources ou le répertoire de sortie et régénérer. |
| `FIRMWARE_SCHEMATIC_UNAVAILABLE` | La vérification des broches a besoin du schéma mais Thor/export est indisponible. | Vérifier que Thor est monté et que `schematicPath` existe, puis relancer le contrôle. |
| `BUILD_RESULT_INVALID` / `FIRMWARE_MANIFEST_SHAPE` / `FIRMWARE_SOURCES_PRESENT` / `FIRMWARE_ARTIFACTS_PRESENT` / `FIRMWARE_ARTIFACT_INVALID` / `FIRMWARE_ARTIFACT_MISSING` / `FIRMWARE_ARTIFACT_PRESENT` / `FIRMWARE_BUILD_PASSED` / `FIRMWARE_CHECK_PASSED` / `FIRMWARE_PINS_MATCH` / `FIRMWARE_MCU_MISMATCH` / `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID` / `FIRMWARE_OUTPUT_MISSING` | Résultat d'acceptation sur un résultat, un artefact, des broches ou une sortie de trames mal formé. | Corriger le projet micrologiciel ou la sortie capturée et relancer `acceptance.mjs`. |

Pour un code non listé, utilisez le message et `details`/`errors` du résultat, ou joignez le paquet de diagnostic au [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml). Voir [Installation locale](onboarding-local.fr.md), la [liste de démarrage](cold-start-checklist.fr.md) et [État et limites](status.fr.md).
