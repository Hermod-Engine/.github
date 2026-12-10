[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**Transformer la conception mécatronique en une boucle fermée vérifiable.**

De la proposition et la sélection de composants à la conception électronique et mécanique, puis à la validation inter-domaines et au reflux de débogage — chaque étape est gardée par des portes déterministes. Un LLM qui affirme « c'est fait » ne compte pas : ERC, DRC, la géométrie STEP, le manifeste firmware et le brochage doivent tous fournir des preuves structurées.

[Guide d'installation locale](onboarding-local.fr.md){ .md-button .md-button--primary }
[Liste de démarrage](cold-start-checklist.fr.md){ .md-button }
[État et limites](status.fr.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24,9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>Données <strong>locales uniquement</strong></span>
<span>Pré-version <strong>0.1.0</strong></span>
</div>

## Interface actuelle (M26)

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.png"><img src="portal/assets/ui/workspace.png" alt="Espace de travail Hermod M26 : en-tête de marque, lentille numérotée, graphe d'ingénierie, navigateur et Inspector"></a>
</figure>

*L'espace de travail « instrument de précision » M26 : la marque GitHub ancre l'en-tête, la lentille en six étapes est numérotée, et chaque carte, artefact, décision et risque partage un même graphe.*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.png"><img src="portal/assets/ui/selection.png" alt="Contraintes de sélection et tiroir de candidats"></a>
  <figcaption>Contraintes de sélection et tiroir de candidats</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.png"><img src="portal/assets/ui/drawing.png" alt="Génération de plan et aperçu du schéma"></a>
  <figcaption>Génération de plan et aperçu du schéma</figcaption>
</figure>
</div>

[Thème sombre](portal/assets/ui/dark.png) · [Mise en page téléphone 390 px](portal/assets/ui/mobile.png)

## Démo : une boucle fermée, six portes (enregistrement M25)

<figure class="hermod-demo" markdown>
  <img src="portal/assets/hermod-flow.gif" alt="Démo Hermod en six étapes enregistrée dans un profil DSH local">
</figure>

*Cet enregistrement précède M26 et montre l'interface précédente ; les captures ci-dessus reflètent l'interface actuelle.*

*Enregistré sur un profil DSH 0.2.2-rc.5 local avec KiCad 10.0.8 et CadQuery 2.8 réels : proposition → sélection → électronique → mécanique → validation inter-domaines → débogage.*

1. **Proposition** — remplir le formulaire d'exigences ; un arbre fonctionnel déterministe de 17 cartes / 10 liens est généré.
2. **Sélection** — une porte bloquée crée des nœuds de décision CCS ; la réponse réécrit `components` et `powerBudget` dans le contrat.
3. **Électronique** — `thor_run_erc` et `thor_run_drc` passent sur le projet KiCad d'exemple ; les cartes de preuve exposent les versions des exécuteurs.
4. **Mécanique** — `magni_geometry_check` valide le confinement BRep ; la vue 3D affiche le maillage STEP réel.
5. **Inter-domaines** — les vérifications de direction, type, tension, protocole et budget de puissance passent ; chaque porte validée fait passer le canevas en Proposed.
6. **Débogage** — le manifeste firmware et le brochage passent ; zéro décision ouverte et zéro vérification en échec.

Images clés : [formulaire d'exigences](portal/assets/demo/01-requirement-form.png) · [nœuds de décision](portal/assets/demo/03-sourcing-gate-blocked.png) · [violations du schéma](portal/assets/demo/09-schematic-view.png) · [vue STEP 3D](portal/assets/demo/11-geometry-view.png) · [espace de travail final](portal/assets/demo/07-gate-debug.png).

## Une boucle fermée, six portes

| Étape | Porte | Preuves exigées |
| --- | --- | --- |
| 01 Proposition | Porte de proposition | `title`, `useCase`, `constraints` ; arbre fonctionnel déterministe |
| 02 Sélection | Sélection / BOM | `components`, `powerBudget`, éligibilité aux contraintes, sélection principale verrouillée |
| 03 Électronique | Thor ERC / DRC | rapports ERC et DRC, BOM, netlist, package de fabrication, pré-contrôle DFM |
| 04 Mécanique | Géométrie Magni | confinement BRep, interférences, tolérance, confiance FEA / thermique |
| 05 Inter-domaines | Interface / puissance | cohérence direction, type, tension, protocole et budget de puissance |
| 06 Débogage | Brokkr / Kvasir | manifeste et brochage firmware, preuves de build, traces de niveau B |

Le canevas est l'unique source de vérité. Chaque écriture porte un CAS de révision ; toute modification renvoie le canevas en `Draft` et relance la porte. Une information manquante ne provoque jamais un échec brutal : Heimdall crée un nœud de décision CCS avec preuves, options, impact aval et une recommandation Mimir optionnelle.

## Démarrage rapide

```sh
# 1. Pré-contrôle de la machine (Node, DSH, KiCad, CadQuery, PlatformIO, stockage)
node node_modules/dsh-hermod/scripts/doctor.mjs

# 2. Générer le projet d'exemple
node node_modules/dsh-hermod/scripts/sample.mjs

# 3. Lancer le profil beta
dsh --profile hermod
```

Chaque testeur utilise un profil local personnel ; canevas, traces de débogage et métriques restent sur la machine et ne sont jamais téléversés. Voir le [guide d'installation locale](onboarding-local.fr.md) pour les versions de référence et la [liste de démarrage](cold-start-checklist.fr.md) pour le premier parcours.

## Carte des dépôts de l'organisation

| Dépôt | Rôle |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Entrée Bundle : `cordis.patch.yml`, scripts doctor / sample / install-beta / acceptance |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Machine à états, portes de contrat, décisions CCS, service canevas et persistance |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Schéma / PCB KiCad, ERC / DRC, BOM, netlist, STEP et plans |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Géométrie CadQuery / OCP, interférences, maillages, FEA / thermique et plans |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Sonde PlatformIO, preuves de build `pio run` et artefacts firmware |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Recommandations S/A, vivier de candidats, portes B → P → A, recherche structurée |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Compresse les événements de débogage en traces de niveau B ; lecture seule, jamais utilisées pour les recommandations |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Canevas de graphe d'ingénierie, liaison preuves ↔ géométrie, sélection, BOM, workflows de plans |
| [.github](https://github.com/Hermod-Engine/.github) | Normes d'organisation, modèles CI, ce portail, guides beta et modèle de retour |

## État et limites

**Vérifié**

- Huit dépôts, 411 tests déterministes au vert (exécutions réelles macOS et Linux) ; `validate-bundle` passe.
- KiCad 10.0.8 et CadQuery 2.8 réels : ERC/DRC, BOM, netlist, géométrie STEP, package de fabrication, DFM, plans et builds firmware.
- Canevas partagé SQLite avec CAS par ligne, synchronisation inter-processus et mises à jour par long polling ; le backend JSON reste le défaut.
- M25-A compile des exigences structurées en spécifications déterministes : blocs, types de sélection, rails d'alimentation, interfaces, enveloppe mécanique, cible firmware, plan d'artefacts et lacunes explicites.
- M25-B matérialise la spécification en schéma KiCad réel via Thor, le valide avec `kicad-cli sch erc` et réécrit `schematicPath` dans le canevas ; l'Inspector produit expose le flux spécification → génération.
- M25-C matérialise la même spécification en PCB KiCad bicouche déterministe (placement échafaudage et routage simplifié), le valide avec `kicad-cli pcb drc` et réécrit `boardPath` ; l'Inspector génère les PCB et le workspace dérive leur préparation.
- M25-D exporte cette carte en STEP via Thor, écrit un `stepPath` absolu, marque l'artefact STEP ready et laisse la porte mécanique existante le consommer via `magni_geometry_check` ; l'Inspector génère le STEP et affiche son chemin et son nombre d'octets.
- M25-E fait respecter au PCB généré l'enveloppe mécanique de la spécification : grille déterministe, 4 mm de dégagement, centrage à l'origine, placement/lignes/colonnes enregistrés dans `design.board`, et `CANVAS_BOARD_ENVELOPE_TOO_SMALL` au lieu d'une carte qui ne rentre pas.
- M25-F génère un vrai boîtier ouvert autour du STEP de carte avec CadQuery, dans l'enveloppe requise (parois 2 mm, fond et quatre supports), écrit la cavité dans `contract.enclosure` pour la porte mécanique existante, et renvoie `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` si la coque ne tient pas.
- M25-G génère un projet PlatformIO déterministe depuis la spécification, valide son manifeste, réécrit `firmwarePath`/`firmwareBuild` dans le canevas et laisse la porte Brokkr produire le micrologiciel réel ; les spécifications native se construisent hors ligne (program de 33 432 B vérifié).
- M25-H ferme la boucle sur un canevas installé : exigence → schéma → PCB → STEP → boîtier → micrologiciel, les six portes passant avec ERC/DRC réels, contenance BRep et build PlatformIO, plus une vérification de publication propre (411 tests, `validate-bundle`, `doctor`, huit `npm pack --dry-run`).
- M26 refond toute l'interface du canevas autour de la marque GitHub et d'un système d'instrument de précision : jetons partagés clair/sombre, lentille numérotée en six étapes, bandeau de télémétrie, nœuds en cartouche, recherche et tiroirs de métriques compacts, avec des mises en page vérifiées en 1440 / 900 / 390 px.

**Limites connues**

- Le schéma généré est un échafaudage déterministe, pas un circuit conforme aux fiches techniques ; les artefacts PCB, STEP et firmware ne sont pas encore générés depuis la spécification, et les MPN/brochages concrets viennent toujours de la sélection.
- Les devis et commandes de fabrication sont des simulations déterministes ; rien n'est téléversé et aucune commande réelle n'est passée.
- Les devis fournisseurs et le vivier de candidats sont des données locales / simulées ; à vérifier manuellement avant achat.
- FEA et thermique sont des contraintes souples avec niveaux de confiance, jamais des portes dures.
- Windows est couvert par les tests unitaires et la matrice CI, mais n'a pas encore été régressé sur une machine réelle.
- Les paquets ne sont pas encore publiés sur npm ; la beta s'installe depuis des tarballs locaux.

Voir la [page d'état](status.fr.md) pour l'historique des jalons et les limites complètes.

## Retour

Le premier lancement bloque ? Envoyez-nous les preuves — le paquet de diagnostic reste local et n'est jamais téléversé.

[Retour beta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
[Installation locale](onboarding-local.fr.md){ .md-button }
