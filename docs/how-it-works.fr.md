# Comment Hermod fonctionne

[English](how-it-works.md) · [中文](how-it-works.zh.md) · [Français](how-it-works.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod transforme un besoin produit en un ensemble d'**artefacts vérifiés** — schéma, carte PCB, STEP, boîtier et micrologiciel — en exécutant de vrais outils d'EDA, de CAO et de compilation à chaque étape. Cette page explique les mécanismes derrière tout cela, et pourquoi un modèle qui dit « c'est terminé » ne suffit jamais.

## Le principe central : des preuves, pas des affirmations

Un modèle de langage peut décrire une conception plausible. Le rôle d'Hermod est de la **vérifier** avant que quoi que ce soit ne quitte votre machine. Chaque étape exécutable — un run ERC KiCad, un contrôle de confinement B-rep CadQuery, une compilation PlatformIO — renvoie une **enveloppe de preuve** structurée :

```json
{
  "passed": true,
  "tool": "thor_run_erc",
  "library_version": "hermod-thor-erc@0.2.0",
  "evidence": [{ "kind": "report", "detail": "0 errors, 8 warnings" }],
  "errors": []
}
```

`passed` est calculé par du code déterministe, jamais par un modèle. Quand un contrôle échoue, `errors` porte un code lisible par machine (par exemple `DRC_ERROR`, `OUT_OF_ENCLOSURE`, `FIRMWARE_PIN_NET_MISMATCH`) et l'artefact n'est pas marqué prêt. Une information manquante ou conflictuelle n'échoue jamais en silence — elle devient une carte de décision.

## La boucle de conception

```
besoin ──▶ spécification ──▶ artefacts ──▶ preuve de porte ──▶ décision / avancement
  ▲                                                                        │
  └────────────────────────── volant de connaissances ◀───────────────────┘
```

1. **Compiler** un besoin en langage naturel en une spécification de conception structurée.
2. **Générer** de vrais artefacts à partir de cette même spécification.
3. **Contrôler** chaque artefact avec sa vraie chaîne d'outils et collecter les preuves.
4. **Franchir** les six points de contrôle sur ces preuves — ou ouvrir une décision quand il manque quelque chose.
5. **Réinjecter** les décisions résolues et les échecs observés dans une base de connaissances qui garde les recommandations honnêtes.

## Du besoin à la spécification

Le besoin est compilé par un compilateur déterministe (`buildDesignSpec`) en une spécification structurée :

- des **blocs fonctionnels** avec types de sélection (alimentation, calcul, capteurs, interfaces) ;
- des **rails d'alimentation et charges** (entrée, rail logique régulé, budget par charge) ;
- des **interfaces typées** (I2C, données USB, direction et tension d'alimentation) ;
- une **enveloppe mécanique** et le matériau ;
- une **cible et un langage de micrologiciel** ;
- un **plan d'artefacts** (`schematic`, `board`, `step`, `firmware`, `bom`), chacun initialement `planned`.

Chaque valeur par défaut et chaque inférence est écrite dans `assumptions` afin que vous voyiez exactement ce qui a été décidé pour vous. Les capacités non prises en charge — une caméra, un moteur, LoRa, Ethernet, un bus industriel — deviennent des lacunes `required` explicites au lieu de suppositions. La spécification est en lecture seule : elle ne fabrique jamais de fichier.

## Générer de vrais artefacts

Chaque artefact est produit à partir de la même spécification et validé par son vrai outil avant d'être écrit :

| Artefact | Générateur | Contrôle immédiat |
| --- | --- | --- |
| Schéma | `.kicad_sch` KiCad avec symboles embarqués | vrai `kicad-cli sch erc` |
| PCB | `.kicad_pcb` deux couches adapté à l'enveloppe, avec découplage et métriques de routage | vrai `kicad-cli pcb drc` |
| STEP | carte exportée depuis KiCad | chargement B-rep, boîte englobante |
| Boîtier | coque ouverte CadQuery avec ouvertures de connecteur, ventilation et couvercle optionnel | confinement B-rep contre la cavité générée |
| Micrologiciel | projet PlatformIO avec en-tête de broches, descripteur USB et table de périphériques I2C | manifeste + contrat de broches, puis un vrai `pio run` |

La génération n'écrit `schematicPath`, `boardPath`, `stepPath`, `enclosure` ou `firmwarePath` dans le contrat qu'**après** le passage du contrôle. Une génération échouée renvoie un code d'erreur structuré et laisse la révision intacte.

## Six points de contrôle, chacun soumis à preuve

La couche d'orchestration (Heimdall) fait avancer un canevas à travers six points de contrôle, chacun défini par les preuves qui doivent passer :

| # | Point de contrôle | Soumis à |
| --- | --- | --- |
| 01 | Proposition | champs requis, arbre structuré, décisions ouvertes |
| 02 | Sélection | éligibilité, verrous, complétude BOM, risque d'approvisionnement simulé |
| 03 | Électrique | vrai ERC/DRC KiCad, cohérence BOM et netlist |
| 04 | Mécanique | confinement et interférence B-rep, cumul de tolérances, estimations FEA/thermiques |
| 05 | Inter-domaine | direction/type de port, tension, protocole et budget de puissance |
| 06 | Débogage | manifeste du micrologiciel et correspondance de broches, vraie compilation PlatformIO |

Les contrôles doux — FEA statique linéaire, thermique 1-D — sont étiquetés d'un niveau de confiance (`medium`, `low`) et n'agissent jamais comme une porte dure autonome. Les portes dures ne passent que sur des preuves déterministes.

## Des décisions, pas des échecs bloquants

Quand un point de contrôle trouve un champ de contrat manquant ou conflictuel, il n'interrompt pas. Il ouvre un **nœud de décision** sur le canevas avec :

- un **résumé des preuves** expliquant pourquoi une décision est nécessaire ;
- **2 à 4 options structurées**, chacune avec coût, risque et impact aval ;
- une **recommandation** optionnelle tirée de connaissances curatées et relues par un humain (niveau S/A), jamais de traces non approuvées ;
- une **échappatoire en texte libre** pour écraser n'importe quel préréglage.

Répondre à une décision réécrit le contrat et fait avancer le canevas. Chaque décision est enregistrée, de sorte que le raisonnement reste attaché à la conception.

## Un canevas à révision sûre

Le canevas est la source unique de vérité, et chaque changement incrémente une **révision**. Les écritures portent un `expectedRevision` ; si une autre session a modifié le canevas entre-temps, l'écriture est rejetée avec `CANVAS_REVISION_CONFLICT` plutôt que d'être écrasée en silence. Modifier une proposition `Accepted` ou `Rejected` la ramène à `Draft`, pour que les décisions restent toujours synchronisées avec la conception. Les clients en ligne restent synchronisés via un flux SSE ; un repli en long-polling demeure pour les anciens points d'accès.

## Le volant de connaissances

Les décisions résolues et les échecs d'exécuteur observés sont compressés en traces locales (niveau B). La promotion est déterministe et explicable :

- **B → P** par seuils fixes (nombre d'occurrences + jours distincts), rapportés avec une force de preuve low/medium/high ;
- **P → A / rejet** par **revue humaine** — une trace P non approuvée n'est jamais utilisée pour recommander.

Les recommandations ne proviennent que de connaissances S/A curatées et de promotions approuvées par un humain. Hermod mesure l'adoption des recommandations (acceptées vs divergées, par niveau et par cible) afin que la précision du volant soit elle-même observable.

## Ce qui reste local

Les canevas, traces, métriques et archives de diagnostic vivent sous votre répertoire DSH home. Les devis fournisseur, devis d'atelier et commandes sont des simulations locales déterministes, clairement indiquées — Hermod n'effectue **aucune requête réseau, aucun téléversement de fichier et aucune commande réelle**. Une archive de diagnostic est assemblée localement et n'est jamais téléversée automatiquement.

## Où aller ensuite

- [Démarrage rapide — du besoin à la conception vérifiée en 10 minutes](guides/quickstart-10-minutes.fr.md)
- [Installation locale](onboarding-local.fr.md)
- [État et limites](status.fr.md) pour ce qui est vérifié et ce qui est simulé par conception
- [Glossaire](glossary.fr.md) pour la terminologie partagée
