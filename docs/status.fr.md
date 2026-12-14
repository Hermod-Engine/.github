# État de Hermod

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

Mis à jour le **2026-12-14**. L'état s'appuie sur les tests déterministes et la vérification DSH réelle, non sur les déclarations du LLM.

La documentation est disponible en **anglais / chinois / français** ; le portail, les normes d'organisation et le README de chaque dépôt suivent la même répartition. Le portail est construit avec MkDocs Material depuis `mkdocs.yml` (pages trilingues à suffixe, `hooks/i18n_links.py`) et déployé par `.github/workflows/pages.yml` ; une étape post-build copie `sitemap.xml` dans chaque répertoire de page afin que l'aperçu linguistique de Material résolve les sitemaps localisés au lieu de journaliser des 404. Dix schémas d'architecture détaillés sont intégrés aux README, avec un jeu SVG par langue. Ils sont générés par `.github/scripts/diagrams/generate.py`, et `.github/scripts/check-docs.py` valide la répartition trilingue et les liens relatifs.

## Jalons actuels

**M33 — Modèles de micrologiciel, en-tête de broches généré et contrat de broches du schéma (terminée)**

- Brokkr `brokkr_generate_firmware` écrit désormais `include/hermod_board.h` (`HERMOD_TARGET`, `HERMOD_PIN_COUNT`, `HERMOD_HAS_I2C`, table `HERMOD_PINS`) et des entrées modèles par cible : native imprime la table des broches et trois ticks, ESP-IDF `app_main` utilise des délais FreeRTOS, Arduino écrit sur Serial et initialise `Wire` lorsqu'une broche déclare une fonction `i2c.*`. `details` ajoute `template`, `header`, `mcuRef` et `features{i2c}` ; le projet compte cinq fichiers.
- La spécification de Heimdall porte un contrat de broches de micrologiciel d'échafaudage (`mcuRef: "U2"` ; broche 1 rail logique `+3V3`/`VIN` `power.vdd`, broche 2 `GND`, broches 3/4 `SDA`/`SCL` si I2C/capteur/écran présent). `generateFirmware` ne transmet `mcuRef`/`pins` à Brokkr que lorsque `schematicPath` est présent, afin que la vérification des broches s'exécute contre le netlist réel du schéma ; `contract.design.firmware` enregistre `mcuRef`, `template` et `header`. `thor_export_schematic` de Thor normalise les préfixes `/` des étiquettes locales de la feuille racine (`/GND` → `GND`) pour aligner les étiquettes du schéma et les contrats de broches du micrologiciel.
- Le canevas affiche dans la spécification `固件 native · c · 4 引脚 · U2` ; le résultat du micrologiciel affiche `模板 / 头文件 native-main · include/hermod_board.h` et `引脚校验 U2: 4/4 匹配`. Tests : Thor 42, Brokkr 18, Heimdall 245, Canvas 44, total des huit dépôts 422.
- Vérification en état installé : une exigence native + I2C a généré un schéma et un projet de micrologiciel (5 fichiers, 2 086 B) ; `firmware.check` a apparié 4/4 broches U2, `firmware.build` réel a produit `.pio/build/native/program` 33 496 B en 497 ms, et son exécution a imprimé la cible, les correspondances de broches et les ticks 0–2 ; l'interface Playwright a affiché le fait micrologiciel de la spécification, l'en-tête du modèle et la vérification des broches sans erreur console.

**M32 — Placement PCB conscient de la connectivité, découplage et métriques de routage (terminée)**

- Le modèle de circuit schéma/carte de Thor ajoute des condensateurs de découplage : `C1` (100 nF sur le rail logique) et, avec un régulateur, `C2` (1 uF sur le rail d’entrée), tous deux avec un symbole `hermod:C` intégré et une connexion à GND ; l’ERC réel reste propre.
- Le placement en grille avec enveloppe de `thor_generate_board` est désormais conscient de la connectivité : poids par paires issus du netlist avec réseaux à fort fanout réduits (`1 / (fanout - 1)`), connecteur ancré dans la première cellule, chaque composant suivant placé gloutonnement dans la cellule libre minimisant la distance de Manhattan pondérée, `C1` épinglé près du MCU et `C2` près du régulateur ; les voies de bus B.Cu sont ordonnées par nombre de pastilles décroissant. `details` ajoute `partPlacements`, `laneOrder`, `routingMetrics{hpwlMm,riserLengthMm,busLengthMm,totalTrackLengthMm}` et une ligne de preuve `layout` ; la disposition sur une ligne sans enveloppe garde sa structure.
- Heimdall enregistre `routingMetrics` et `laneOrder` dans `contract.design.board` (`null` s’ils sont absents), et le panneau Design du canevas affiche `布局布线 HPWL 220.16 mm · 走线 597.06 mm · 通道 +3V3 → GND → VIN → SCL → SDA`. Tests : Thor 42 (ERC/DRC KiCad réels et assertions de placement), Heimdall 243, Canvas 44 ; total des huit dépôts 419 (comptes inchangés).
- Vérification en état installé : une exigence de 120 × 80 × 30 mm a généré une carte 4 × 2 de 67,84 × 58,16 mm avec 8 composants / 5 réseaux / 27 pistes / 22 vias, J1 sur le bord avant à -24,65, C1 adjacent à U2 et C2 adjacent à U1, HPWL 220,16 mm et 597,06 mm de longueur totale de pistes (1333,28 mm pour la disposition sur une ligne), DRC réel 0 erreur / 0 non connecté / 8 avertissements de bibliothèque, STEP 42 367 B, boîtier 60 755 B avec l’ouverture avant J1, et porte mécanique réussie (`Proposed`, révision 8) ; l’interface Playwright a affiché les métriques de placement sans erreur console.

**M31 — Ouvertures et dégagements de connecteurs pour les boîtiers générés (terminée)**

- Thor `thor_generate_board` rapporte désormais le placement des connecteurs (`details.connectors` : `id`, `reference`, `kind`, `edge`, `positionMm`, `widthMm`, `depthMm`, `heightMm`, `centerMm`), le contour final (`details.bounds`) et une ligne de preuve `connectors`. Les corps de connecteurs sont des enveloppes nominales d'échafaudage (J1 entrée d'alimentation : empreinte 10 × 10 mm, 6 mm au-dessus de la carte) ; les bords correspondent à `left=-X`, `right=+X`, `front=-Y`, `back=+Y` dans les coordonnées carte/STEP.
- Magni `magni_generate_enclosure` accepte `connectors[]` et `openingMarginMm` (1.0 par défaut) : il découpe des ouvertures rectangulaires dans les parois depuis le dessus de la carte jusqu'à la hauteur du connecteur + marge (à travers le haut ouvert si plus haut) et rapporte `openingCount`/`openings[]` avec les boîtes d'ouverture et une preuve. Il rejette les ouvertures qui se chevauchent (`ENCLOSURE_OPENING_OVERLAP`), les connecteurs hors du contour de carte (`ENCLOSURE_CONNECTOR_OUTSIDE_BOARD`) et les ouvertures hors paroi (`ENCLOSURE_OPENING_OUT_OF_BOUNDS`) sans écrire de fichier ; sans connecteurs, la coque reste inchangée.
- Heimdall normalise les connecteurs de carte dans `contract.design.board.connectors`, les transmet à `generateEnclosure` et écrit `contract.enclosure.openings` / `openingCount` ainsi que `contract.design.enclosure.openings`. Les échecs passent par `CANVAS_ENCLOSURE_GENERATION_FAILED` sans déplacer la révision. Le panneau Design du canevas affiche `连接器开孔 J1 · front 12×4 mm`. Tests : Thor 42, Magni 19, Heimdall 243, Canvas 44, total des huit dépôts 419.
- Vérification DSH réelle : une exigence neuve 120 × 80 × 30 mm avec `mounting` a généré une carte enregistrant `J1` (`power-input`, `front`, -16.65), un boîtier de 60 760 B avec l'ouverture `J1 front 12 × 4 mm` à x [-22.65, -10.65], z [1.52, 5.52], et une porte mécanique réussie (contenance BRep réelle, `Proposed`, révision 8) ; le clic sur 「生成外壳」 dans l'interface en direct a affiché 「连接器开孔 J1 · front 12×4 mm」 sans erreur console.

**M30 — Diffusion en temps réel par Server-Sent Events (terminée)**

- Heimdall ajoute des abonnements persistants (`CanvasService.subscribe`) et un point de terminaison SSE authentifié `GET /hermod/events?canvasId=<id>&since=<revision>` sur la route `/hermod` existante : les événements `revision` portent la même charge utile que `canvas.watch`, les flux inactifs reçoivent un commentaire `: ping` toutes les 15 secondes, et la déconnexion du client ou le déchargement du plugin ferment le flux et libèrent l'abonnement. `canvas.watch` reste disponible comme point de terminaison de compatibilité.
- Le client canevas consomme le flux SSE via le streaming `fetch`, adopte les révisions poussées via `canvas.get`, et retombe sur le long polling `canvas.watch` lorsque le point de terminaison répond 404/405/415/501 (Heimdall plus ancien). Tests : Heimdall 243 (abonnement + route SSE/auth/heartbeat/watch hérité), Canvas 44 (sync SSE + repli long polling), total des huit dépôts 418.
- Vérification DSH réelle : la page a ouvert un seul `GET /hermod/events` (`text/event-stream`) avec 0 appel `canvas.watch` ; une autre session a révisé r19→r20 via le pont authentifié et la page s'est actualisée et a affiché « 检测到其他会话更新，已同步到 r20。 » en 29 ms, sans erreur console.

**M29 — Automatisation de npm Trusted Publishing (terminée)**

- Chacun des huit dépôts de paquets contient désormais `.github/workflows/release.yml` : déclenchement sur les tags `v*` (plus un essai `workflow_dispatch` avec `publish=false` par défaut), `permissions: id-token: write` sur `ubuntu-latest`, npm 11.7.0 épinglé, vérification que le tag correspond à `package.json`, exécution de typecheck/test/build (ou test/validate pour le Bundle), puis `npm publish --access public` sans `registry-url` ni jeton npm. La provenance est produite par l'échange OIDC de npm.
- Les modèles d'organisation `dsh-plugin-release.yml` / `dsh-bundle-release.yml` reprennent ces workflows ; `scripts/check-release-workflows.mjs` vérifie les huit dépôts (`OK: 8 release workflows use tag-triggered npm Trusted Publishing`) ; le manuel trilingue (`docs/releasing.md`, `.zh.md`, `.fr.md`) documente l'enregistrement unique du Trusted Publisher npm (Hermod-Engine, dépôt, workflow `release.yml`, 2FA) et la procédure de tags dans l'ordre des dépendances.
- Vérifié le 2026-12-14 : les huit trusted publishers sont enregistrés. L'essai `workflow_dispatch` (`publish=false`) a réussi sur `dsh-hermod-thor`, et `publish=true` sur les huit dépôts a exécuté typecheck/test/build puis obtenu l'autorisation via l'échange OIDC, en s'arrêtant uniquement sur le conflit attendu `You cannot publish over the previously published versions: 0.1.0`. Le prochain tag `v<version>` publie donc sans jeton npm ni jeton bypass-2FA.

**M28 — Régression du profil installé depuis npm (terminée)**

- Un profil neuf créé depuis le modèle `web` fourni a installé `dsh-hermod@0.1.0` publié via `dsh plugin add -w` (sans surcharge `file:`). L'installation a résolu les huit paquets depuis le registre public et ajouté `dsh-hermod` à la liste des bundles.
- Avec `HERMOD_PYTHON` pointant vers le venv CadQuery et `PLATFORMIO_PATH` vers PlatformIO, le `doctor` du paquet installé a renvoyé `ready:true` (9 pass, 0 warn) et `validate-bundle` n'a signalé aucune erreur.
- Via le vrai pont HTTP authentifié `/hermod/*`, le profil a généré schéma, carte, STEP, boîtier et firmware natif (5 artefacts), franchi les six portes (ERC/DRC réels, géométrie BRep, build Brokkr) et atteint la révision 19 `Proposed` avec 6 rapports de porte, 0 décision et 0 hotspot. Le navigateur a chargé le canevas sans erreur console ; après redémarrage, le canevas restauré est en révision 19 avec 17 cartes d'arbre.

**M27 — Publication npm 0.1.0 (terminée)**

- Huit paquets ont été publiés sur le registre npm public avec le tag `latest` : `dsh-hermod-thor`, `dsh-hermod-magni`, `dsh-hermod-mimir`, `dsh-hermod-kvasir`, `dsh-hermod-brokkr`, `dsh-hermod-canvas`, `dsh-hermod-heimdall` et `dsh-hermod`.
- Les métadonnées du registre confirment `latest=0.1.0` pour les huit paquets et chaque shasum publié correspond au journal de publication local. Un `npm install dsh-hermod@0.1.0` propre dans un répertoire vide a installé 28 paquets, dont les huit paquets Hermod en 0.1.0.
- La publication a utilisé un jeton granulaire avec bypass 2FA ; npm a créé un placeholder temporaire `0.0.0-stage` puis a promu `0.1.0` en `latest` après traitement.

**M26 — Interface de poste de précision (terminée)**

- Le canevas adopte la marque de l'organisation GitHub comme ancrage : l'en-tête applicatif, l'entrée du panneau latéral et l'état vide utilisent le même logo, intégré au bundle client en data URI (aucune requête réseau au runtime).
- Une nouvelle couche de jetons dérive surfaces, texte et filets de `Canvas` / `CanvasText`, ce qui garde les thèmes clair et sombre de DSH lisibles, et réserve un unique orange signal au focus, aux lentilles actives et aux blocages. La coque devient marque + sélecteur de canevas/outils + lentille numérotée en six étapes + bandeau de télémétrie ; le navigateur, les onglets de l'Inspector, les nœuds en cartouche, le dock de plans, la recherche et les tiroirs de métriques partagent la même échelle typographique et une géométrie de 2 px.
- Le graphe s'ouvre à 70 % lisible sur ordinateur (50 % sur téléphone), tandis que 「适配」 cadre toujours le graphe entier ; la mini-carte, le pan et le zoom restent inchangés. Les contrôles en 1440 / 900 / 390 px, en thème sombre, et un flux réel installé (génération de schéma r2→r3, aperçu de plan r3→r4) n'ont produit aucune erreur console.
- Captures : [espace de travail](portal/assets/ui/workspace.png) · [sélection](portal/assets/ui/selection.png) · [aperçu de plan](portal/assets/ui/drawing.png) · [thème sombre](portal/assets/ui/dark.png) · [téléphone](portal/assets/ui/mobile.png). Le GIF du portail est réenregistré depuis l'interface M26 (six étapes légendées, 474 Ko) ; l'ancienne exécution des six portes est conservée sous [hermod-flow-m25.gif](portal/assets/hermod-flow-m25.gif).
- Tests : Canvas 43, huit dépôts total 411 (aucun changement de backend ni de contrat).

**M25-H — Régression de bout en bout et préparation de publication (terminé)**

- Régression en état installé sur un canevas vierge : l'exigence est compilée en spécification, puis les paquets installés génèrent un schéma réel, un PCB 4 × 2, un STEP de 42 325 B, un boîtier ouvert de 45 592 B et un projet micrologiciel PlatformIO native.
- Les six portes passent dans l'ordre : proposition, approvisionnement, électronique (ERC + DRC réels), mécanique (contenance BRep réelle face à la cavité générée), inter-domaines, et débogage (build PlatformIO réel dans la porte). Le canevas atteint la révision 18 `Proposed`, avec 6 rapports de porte persistés, 0 décision et 0 point chaud.
- Vérifications de publication : les huit dépôts passent le typecheck ; 411 tests déterministes au vert ; `validate-bundle` sans erreur ; `doctor` en `READY` (Node 25.4, DSH 0.2.2-rc.5, KiCad 10.0.8, CadQuery 2.8.0, PlatformIO 6.2.0) ; chaque paquet passe `npm pack --dry-run` sans `client 2.js` ni `__pycache__` ; noms/versions/licences/engines/repository cohérents (0.1.0, Apache-2.0, Node ≥24.9.0).
- Rien n'a été commité ni publié sur npm dans ce jalon.
- Tests : Heimdall 237, Thor 42, Magni 18, Canvas 43, Brokkr 17, total des huit dépôts 411.

**M25-G — Micrologiciel généré (terminé)**

- Brokkr ajoute `brokkr_generate_firmware` (`scripts/generate_firmware.py`) : il transforme le bloc micrologiciel de la spécification en projet PlatformIO déterministe (`platformio.ini`, source d'entrée, `hermod.firmware.json`, README). Les cibles C native et ESP32/ESP32-S3 utilisent native/ESP-IDF ; les autres cibles embarquées passent en Arduino C++ avec `languageAdjusted`. Il n'exécute pas PlatformIO ; les cibles/langages non pris en charge renvoient des erreurs structurées.
- Heimdall ajoute `hermod_generate_firmware` et `design.generate` avec `artifact: "firmware"`. Il exige une spécification complète, génère sous `$DSH_HOME/hermod-designs/<canvas>/firmware`, exécute immédiatement `firmware.check`, et seul un rapport réussi écrit `firmwarePath`, `firmwareCheck`, `firmwareBuild{projectDir,environment}`, `design.firmware` et un `firmwareBuildResult` effacé, en rouvrant `Draft` via CAS. Les échecs donnent `CANVAS_FIRMWARE_UNAVAILABLE` / `CANVAS_FIRMWARE_GENERATION_FAILED` sans changer la révision. La spécification reconnaît désormais les cibles `native` / `host build` / `simulator`.
- L'artefact firmware du workspace devient `ready` depuis la vérification du manifeste ; avant génération, une action `generate-firmware` apparaît dès qu'un design existe, puis l'action de build Brokkr existante est prête. L'onglet design de l'Inspector ajoute 「生成固件」 et affiche le chemin, la cible/l'environnement, l'entrée et le résultat du manifeste.
- Vérification en état installé : une exigence native a généré un projet de 579 B (4 fichiers), la vérification du manifeste a passé, un vrai `pio run` a produit `.pio/build/native/program` 33 432 B en 474 ms, l'artefact firmware du workspace était `ready`, et le canevas est revenu à `Draft` en révision 2.
- Tests : Heimdall 237, Thor 42, Magni 18, Canvas 43, Brokkr 17, total des huit dépôts 411.

**M25-F — Boîtier généré (terminé)**

- Magni ajoute `magni_generate_enclosure` (`scripts/generate_enclosure.py`) : il importe le STEP réel de la carte, construit une coque rectangulaire ouverte autour de sa boîte englobante BRep (parois 2 mm, fond 2 mm, dégagement 4 mm, quatre supports 4 mm) et découpe la cavité à travers la face supérieure. La coque doit tenir dans l'enveloppe requise ; sinon il renvoie `ENCLOSURE_ENVELOPE_TOO_SMALL` avec les dimensions requises et n'écrit aucun fichier.
- Heimdall ajoute `hermod_generate_enclosure` et `design.generate` avec `artifact: "enclosure"`. Il exige `contract.stepPath` et une enveloppe compilée, écrit `contract.enclosure{path,interior,outer,envelope,wallThicknessMm,clearanceMm,floorThicknessMm,supportCount,supports,fitsEnvelope,bytes,...}` et `contract.design.enclosure`, puis rouvre `Draft` via CAS. Les échecs donnent `CANVAS_ENCLOSURE_GENERATION_FAILED`, `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL`, `CANVAS_DESIGN_INCOMPLETE` ou `CANVAS_DESIGN_UNAVAILABLE` sans changer la révision.
- L'`interior` généré est écrit dans `contract.enclosure`, donc la porte mécanique existante (`magni_geometry_check`) le consomme sans modification. Le workspace ajoute un artefact fixe `enclosure` et une action `generate-enclosure` ; l'Inspector expose 「生成外壳」 dès que le STEP existe.
- Vérification en état installé : un STEP de 70,32 × 58,16 × 1,52 mm dans une enveloppe 120 × 80 × 30 mm a généré une coque de 45 592 B avec une cavité 78,32 × 66,16 × 8,52 mm ; la contenance CadQuery 2.8.0 a passé à la révision 2 `Draft` ; une enveloppe 30 × 20 × 10 mm a renvoyé `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` avec les 82,32 × 70,16 × 10,52 mm requis.
- Tests : Heimdall 230, Thor 42, Magni 18, Canvas 43, total des huit dépôts 402.

**M25-E — Placement PCB selon l'enveloppe (terminé)**

- Thor `thor_generate_board` lit désormais `spec.mechanical.envelope` et dispose le circuit sur une grille déterministe qui tient dans l'enveloppe avec 4 mm de dégagement et 8 mm de marge de carte, en choisissant la plus petite combinaison lignes/colonnes et en centrant la carte à l'origine. Sans enveloppe, la sortie sur une ligne précédente reste identique octet pour octet.
- `design.board` enregistre `placement`, `columns`, `rows`, `fitsEnvelope` et l'`envelope` normalisée ; l'Inspector affiche `PASS · grid` pour l'adaptation à l'enveloppe.
- Une enveloppe trop petite renvoie `BOARD_ENVELOPE_TOO_SMALL` côté Thor et `CANVAS_BOARD_ENVELOPE_TOO_SMALL` côté Heimdall avec la largeur/profondeur requises, sans écrire de fichier ni modifier la révision.
- Vérification en état installé : l'exigence 120 × 80 × 30 mm génère une grille 4 × 2 sur une carte de 70,32 × 58,16 mm avec 0 erreur DRC / 0 non connecté ; la boîte englobante STEP est de 70,32 × 58,16 × 1,52 mm et la porte mécanique passe la contenance CadQuery 2.8.0 face à l'enveloppe de l'exigence, faisant passer le canevas à `Proposed`.
- Tests : Heimdall 223, Thor 42, Canvas 43, total des huit dépôts 393.

**M25-D — Matérialisation du STEP (terminé)**

- Heimdall ajoute `hermod_generate_step` et `design.generate` avec `artifact: "step"`. Il exige `contract.boardPath`, appelle Thor `exportStep`, écrit un `stepPath` absolu et `contract.design.step{path,generatedAt,tool,library_version,bytes}`, puis rouvre `Draft` via CAS. Une carte absente (`CANVAS_DESIGN_INCOMPLETE`), Thor absent (`CANVAS_DESIGN_UNAVAILABLE`) ou un échec d'export (`CANVAS_STEP_GENERATION_FAILED`) laisse la révision intacte.
- Thor `thor_export_step` renvoie désormais un `resolvedOutputPath` absolu et `bytes`. La porte mécanique existante consomme le modèle via Magni `magni_geometry_check` ; le workspace marque l'artefact STEP `ready` à partir de `design.step`.
- L'Inspector du canevas ajoute « 生成 STEP », désactivé tant que le contrat ne porte pas `boardPath`, et affiche le chemin STEP, l'outil et le nombre d'octets après génération.
- Vérification en état installé : un STEP de 42 634 B, de boîte englobante BRep 230,54 × 72,16 × 1,52 mm, a passé le contrôle de contenance CadQuery 2.8.0 dans un boîtier de test l'englobant à la révision 4 en `Draft`. Face à l'enveloppe 120 × 80 × 30 mm de l'exigence, la carte échafaudage rapporte `OUT_OF_ENCLOSURE`.
- Tests : Heimdall 222, Thor 39, Canvas 43, total des huit dépôts 389.

**M25-C — Matérialisation du PCB (terminé)**

- Thor ajoute `thor_generate_board` (`scripts/generate_board.py`) : il traduit le même vocabulaire de spécification en `.kicad_pcb` bicouche déterministe — placement sur une ligne, pastilles traversantes, pistes verticales F.Cu, bus B.Cu par réseau, vias et rectangle Edge.Cuts — puis exécute un `kicad-cli pcb drc` réel ; les violations de niveau error ou les éléments non connectés font échouer l'enveloppe, les avertissements restent des preuves, et KiCad absent renvoie `KICAD_MISSING`.
- Heimdall ajoute `hermod_generate_board` et `design.generate` avec `artifact: "board"`. Il n'écrit `boardPath` et les métadonnées `contract.design.board` qu'après un DRC réussi, rouvre `Draft` via CAS et conserve des horodatages distincts pour le schéma et le PCB. Les échecs (`CANVAS_BOARD_GENERATION_FAILED`, spécification incomplète, Thor absent) laissent la révision intacte ; le workspace marque l'artefact PCB `ready` à partir de `design.board.drc.passed`.
- L'Inspector produit du canevas ajoute « 生成 PCB » à côté de la génération de schéma, avec le chemin de la carte, l'outil, les comptes composants/réseaux et les avertissements DRC. Le placement et le routage sont un échafaudage déterministe, pas une disposition de production.
- Tests : Heimdall 215, Thor 39, Canvas 43, total des huit dépôts 382.
- Vérification en état installé : le même profil DSH a généré une carte de 13 456 B avec 7 composants / 5 réseaux / 27 pistes / 22 vias ; le DRC réel a rapporté 0 erreur / 0 non connecté / 7 avertissements de bibliothèque de empreintes, la révision est passée de 2→3 en `Draft`, et le workspace a affiché le schéma et le PCB comme ready.

**M25-B — Matérialisation du schéma (terminé)**

- Thor ajoute `thor_generate_schematic` (`scripts/generate_schematic.py`) : il traduit le vocabulaire pris en charge de la spécification (entrée d'alimentation, LDO 3,3 V facultatif, un MCU, capteurs/écran I2C, deux résistances de tirage, drapeau de masse) en un `.kicad_sch` à symboles intégrés et UUID déterministes, puis exécute un vrai `kicad-cli sch erc` ; les violations de niveau error font échouer l'enveloppe, les avertissements sont des preuves, et l'absence de KiCad renvoie `KICAD_MISSING`.
- Heimdall ajoute `hermod_generate_design` et le RPC authentifié `design.generate` : il compile le contrat avec `buildDesignSpec`, refuse les lacunes obligatoires avant d'appeler Thor, n'écrit `schematicPath` et les métadonnées `contract.design` qu'après un ERC réussi, puis replace le canevas en `Draft` via CAS. Les échecs (`CANVAS_DESIGN_INCOMPLETE` / `CANVAS_DESIGN_UNAVAILABLE` / `CANVAS_DESIGN_GENERATION_FAILED`) laissent la révision intacte.
- L'Inspector produit du canevas gagne un onglet 「设计生成」 : charger la spécification en lecture seule, inspecter blocs/lacunes, générer le schéma, puis afficher chemin, outil et nombre d'avertissements après le rechargement.
- Tests : Heimdall 208, Thor 36, Canvas 43, total des huit dépôts 372.
- Vérification en état installé : un profil DSH réel a généré un schéma de 20 490 B (9 blocs, 0 lacune obligatoire), `kicad-cli sch erc` a rapporté 0 erreur / 8 avertissements de bibliothèque, `design.generate` a fait passer la révision 1→2 en `Draft`, `canvas.schematic` a chargé 7 composants / 5 réseaux / 23 fils, et le canevas a été restauré après redémarrage de DSH.

**M25-A — Compilateur exigence → spécification de conception (terminé)**

- Heimdall ajoute `buildDesignSpec`, un compilateur pur et déterministe (`src/design-spec.ts`) qui transforme une exigence structurée en blocs fonctionnels, types de sélection, arbre d'alimentation, interfaces, enveloppe mécanique, cible firmware, plan d'artefacts et lacunes explicites.
- L'outil `hermod_generate_design_spec` et le RPC authentifié `design.spec` exposent la spécification en lecture seule. Il ne fabrique ni fichiers KiCad/STEP/firmware ni révision de canevas. Les fonctions non prises en charge (caméra, moteur, LoRa, cellulaire, Ethernet, bus industriels, audio) deviennent des lacunes obligatoires au lieu d'être devinées.
- Tests : Heimdall 201, total des huit dépôts 361. C'était le front-end du compilateur ; M25-B matérialise désormais le schéma.

**M24-D — Correctif de régression de persistance pour les preuves Brokkr (terminé)**

- Le test de redémarrage en état installé a révélé un défaut latent : `parseSnapshot` n'acceptait que les vérifications `thor`/`magni`, donc tout canevas ayant exécuté la porte de débogage (exécuteur `brokkr`) était silencieusement ignoré au rechargement avec un avertissement. Les deux canevas sans porte se chargeaient, mais tous les canevas avec arbre de conception ou rapport de porte de débogage disparaissaient après un redémarrage.
- `isGateCheck` valide désormais contre le vocabulaire partagé `EXECUTORS` (`thor`/`magni`/`brokkr`) ; les exécuteurs inconnus restent rejetés. Deux tests de régression couvrent l'acceptation de Brokkr et le rejet d'un exécuteur inconnu.
- Vérifié en état installé : les cinq canevas (dont la démo r19 en six étapes) sont rechargés après un redémarrage de DSH, et le canevas de démo se rouvre en `Proposed` avec 0 décision et 0 vérification en échec. Tests : Heimdall 193, total des huit dépôts 353.

**M24-C — Démo de bout en bout en six étapes et médias du portail (terminé)**

- Exécution complète enregistrée dans un profil `hermod` neuf (DSH 0.2.2-rc.5 installé depuis npm, huit archives locales via `install-beta`) : proposition → sélection → électronique → mécanique → inter-domaines → débogage, avec KiCad 10.0.8 et CadQuery 2.8 réels.
- La porte de sélection a d'abord bloqué et créé deux nœuds de décision CCS ; les réponses ont réécrit `components` et `powerBudget` dans le contrat. ERC/DRC, géométrie BRep, inter-domaines et firmware ont ensuite tous passé ; le canevas termine en r19 `Proposed`, zéro décision ouverte et zéro vérification en échec.
- Le parcours a produit un GIF de 14 images légendées et six PNG clés, intégrés au portail trilingue et aux README du Bundle. L'enregistrement est conservé sous `docs/portal/assets/hermod-flow-m25.gif` (1,1 Mo) après le remplacement du visuel du portail par la visite M26.

**M24-B — Corrections de l'exemple de démarrage à froid (terminé)**

- `examples/hello-hermod` : ajout du fil inférieur manquant, reliant la broche 2 de R1/R2 ; ERC passe désormais avec KiCad 10.0.8 réel (auparavant erreurs `pin_not_connected`).
- `contract.template.json` : `enclosure.interior` utilise maintenant la forme `{min,max}` attendue par l'exécuteur au lieu de `{x,y,z}` ; `magni_geometry_check` passe au lieu de renvoyer `INVALID_GEOMETRY`.
- Les 20 tests du Bundle et `validate-bundle` passent après les corrections.

**M24-A — Portail trilingue MkDocs (terminé)**

- Remplacement du portail HTML écrit à la main par MkDocs Material (`mkdocs.yml`, structure suffixe `mkdocs-static-i18n`, `hooks/i18n_links.py`) et des pages d'accueil trilingues (`docs/index.md` / `.zh.md` / `.fr.md`) ; les anciennes pages `docs/portal/index*.html` sont retirées.
- Le workflow Pages est déplacé vers le chemin reconnu `.github/workflows/pages.yml` (il se trouvait auparavant dans `workflows/pages.yml` et ne s'exécutait jamais) ; l'ancienne copie à la racine a été supprimée. Il installe `requirements-docs.txt`, construit avec MkDocs et déploie l'artefact.
- `scripts/check-docs.py` valide désormais la configuration MkDocs, les pages d'accueil trilingues, les médias de démo, le workflow et les liens relatifs. Le site se construit proprement et le changement de langue fonctionne entre pages imbriquées.

**M23-E — Diffusion des changements en temps réel (terminé)**

- Heimdall ajoute une interrogation longue en lecture seule `canvas.watch({canvasId, since, timeoutMs?})` : les écritures locales réveillent immédiatement les attentes via `#emit` ; les révisions externes sont détectées par le serveur toutes les 1 seconde via `syncFromPersistence` ; un changement de révision renvoie `{changed:true, revision, state, stage, updatedAt}`, un dépassement de délai renvoie `changed:false`. Aucune révision n'est écrite, aucun événement n'est émis ; au déchargement du plugin, `dispose()` efface les minuteries et réveille les attentes.
- Le client du canevas remplace l'interrogation toutes les 5 secondes par `canvas.watch` : après réception d'un changement, il récupère `canvas.get`, rafraîchit l'espace de travail et la liste des canevas ; après une déconnexion, il réessaie au bout de 2 secondes, et le démontage annule la requête.
- Vérification en état installé : le navigateur restait sur r6, une autre session a exécuté `revise` vers r7, la page s'est mise à jour en 111 ms et a affiché « Synchronisé vers r7 », sans erreur console.
- Limite : l'interrogation longue repose sur des requêtes HTTP et non sur WebSocket ; M30 ajoute un flux SSE authentifié que l'interface canevas privilégie tout en conservant ce point de terminaison comme repli ; les changements multi-processus sur un seul serveur dépendent toujours d'une détection à 1 seconde. Tests : Heimdall 191, total des huit dépôts 351.

**M23-D — CAS par ligne et coordination des écritures multi-processus (terminé)**

- L'enregistrement SQLite passe au CAS par ligne : seuls les canevas dont la révision a changé sont écrits, avec `UPDATE ... WHERE id = ? AND revision = ?` ; les nouvelles lignes sont insérées (INSERT), et tout conflit annule l'ensemble du lot en lançant `CanvasCasConflictError`. `CanvasStore` l'intercepte, recharge l'instantané de référence et renvoie `CANVAS_REVISION_CONFLICT` ; les modifications locales du perdant n'écrasent jamais le gagnant.
- Chaque RPC de canevas appelle `syncFromPersistence()` avant la distribution dans `dispatchCanvas` : les révisions supérieures des autres processus sont adoptées par révision, les lignes supprimées en externe sont écartées ; une erreur transitoire de synchronisation conserve l'état en mémoire.
- Deux processus DSH réels partageant le même SQLite : B a écrit r5, puis le `get` de A a vu r5 ; l'écriture de A avec r4 a été refusée (`CANVAS_REVISION_CONFLICT`), une nouvelle tentative avec r5 a réussi jusqu'à r6 ; un canevas créé par A était visible par B.
- Limite : le backend fichier JSON reste mono-processus ; SQLite détecte désormais les conflits d'écriture entre processus, mais sans notification poussée, les clients s'appuient encore sur une interrogation toutes les 5 secondes. Tests : Heimdall 190, total des huit dépôts 350.

**M23-C — Migration du stockage, sauvegarde et évaluation multi-processus (terminé)**

- `dsh-hermod-heimdall/scripts/migrate-store.mjs` : importe le JSON `hermod-canvases@1` dans SQLite ; `--dry-run` se contente de rapporter, une cible non vide exige `--force`, les entrées invalides sont ignorées et listées, et après écriture chaque canevas est comparé (révision/contrat/historique), le JSON source restant inchangé.
- `backup-store.mjs` : sauvegarde cohérente par `VACUUM INTO` avec vérification par relecture ; une cible existante exige `--force` ; aucun accès réseau, aucun envoi.
- Le `save` SQLite ne fait plus que des upserts et ne supprime pas les canevas non vus (évitant que plusieurs processus effacent mutuellement leurs lignes) ; `replaceAll` est réservé à la migration.
- L'ADR 0001 complète l'évaluation multi-processus : actuellement, pour un même canevas entre processus, le dernier écrivain gagne ; les options candidates sont le CAS par ligne, l'abonnement aux jeux de changements et une base de données externe, M23-D privilégiant le CAS par ligne.
- Vérification : migration de 2 canevas JSON avec `verified=true` ; une nouvelle migration a renvoyé `STORE_TARGET_NOT_EMPTY` ; sauvegarde d'une base SQLite en service conservant 1 canevas/16,384 B et relue à l'identique. Tests : Heimdall 186, total des huit dépôts 346.

**M23-B — Partage à identité unique et synchronisation multi-client (terminé)**

- Fait de plateforme : dans DSH 0.2.2-rc.5, le `Principal` ne possède que `owner`, sans distinction des membres ; sur décision du responsable, le partage à identité unique est traité d'abord : tous les navigateurs détenant un jeton DSH partagent les mêmes canevas SQLite, l'acteur et les permissions des membres étant reportés.
- Le canevas interroge en lecture seule `canvas.list` toutes les 5 secondes (en pause quand la page est masquée) ; lorsqu'il constate un changement de révision du canevas courant, il récupère `canvas.get` et recharge automatiquement ; l'espace de travail se rafraîchit automatiquement avec la révision du canevas et affiche « Mise à jour détectée depuis une autre session, synchronisée vers rN ».
- L'interrogation est au mieux : une requête échouée conserve l'instantané local ; la révision après une écriture locale est synchronisée via une ref, pour ne pas prendre ses propres mises à jour pour celles d'une autre session.
- Vérification en état installé : le navigateur restait sur r2, une autre session a exécuté `revise` vers r3, la page s'est mise à jour automatiquement vers r3 en 7 secondes et un avis de synchronisation est apparu, sans erreur console.
- Tests : Canvas 42 (nouveaux cas de synchronisation par interrogation), total des huit dépôts 338.

**M23-A — Squelette de stockage partagé des canevas (SQLite, terminé)**

- La décision est consignée dans `docs/adr/0001-shared-canvas-sqlite.fr.md` : SQLite + `node:sqlite`, hypothèse d'un seul processus serveur, CAS de révision conservé en mémoire, coordination des écritures multi-processus listée comme travail ultérieur.
- Heimdall ajoute une interface enfichable `CanvasPersistence` ; le CAS/la machine à états de `CanvasStore` restent inchangés, et le backend fichier JSON conserve l'écriture atomique et `.bak`.
- `SqliteCanvasPersistence` : `canvases(id, revision, state, stage, updated_at, snapshot)`, WAL, `synchronous=NORMAL`, `busy_timeout=5000`, une transaction `BEGIN IMMEDIATE` par changement ; les lignes invalides sont ignorées avec un avertissement, une base corrompue lève `CANVAS_STORE_INVALID` et le plugin bascule en mode mémoire.
- Configuration `canvasBackend: file | sqlite` (par défaut `file`) et `canvasDatabasePath` (par défaut `$DSH_HOME/hermod-canvases.sqlite`) ; `runtime.storePath` du paquet de diagnostic reflète le backend courant.
- Vérification en état installé : un profil SQLite a créé un canevas et exécuté `revise` (r1→r2), avec 1 ligne dans la table ; après redémarrage de DSH, le canevas, la `note` et 3 entrées d'historique ont été restaurés. Tests : Heimdall 178 (6 nouveaux cas SQLite), total des huit dépôts 337.

**M22-C — Script d'acceptation du firmware (terminé)**

- Le Bundle ajoute `scripts/acceptance.mjs` (`npm run acceptance`) : valide les champs language/target/entry/sources de `hermod.firmware.json`, la sûreté des chemins relatifs et l'existence des fichiers source ; lit en option le résultat de build Brokkr (`passed`, artefacts non vides, chemins existants, octets déclarés concordants, avec sortie SHA-256) et le rapport `firmware.check` de Heimdall (`pinCheck` sans mismatched/missing, `mcuRef` concordant).
- Produit un JSON déterministe (`hermod-acceptance@0.1.0`, `generatedAt` injectable) et des lignes PASS/FAIL lisibles ; un échec renvoie le code de sortie 1, une entrée absente ne produit qu'un avertissement. `validate-bundle` intègre l'acceptation au contrôle de packaging des scripts.
- Vérification : l'exemple de démarrage à froid produit 3 éléments PASS et un avertissement « résultat de build non fourni » ; l'acceptation passe pour un vrai résultat de build Brokkr sur `/tmp/brokkr-native` (`program` 33,432 B) et produit son SHA-256 ; les tests unitaires couvrent manifeste absent, chemin hors limites, fichier source absent, échec de build, artefact manquant/octets non concordants, broches incohérentes et conflit mcuRef.
- Tests : Bundle 20, total des huit dépôts 331.

**M21-F — Visualisation des métriques du volant de connaissances (terminé)**

- Heimdall ajoute le point de terminaison en lecture seule `knowledge.metrics` : il appelle `recommendationStats` de Mimir (`hermod-recommendation-stats@0.1.0`), renvoie les statistiques total/niveau/cible/divergence/périmé/désaccord avec normalisation JSON ; si Mimir est absent ou si la mesure échoue, il renvoie `CANVAS_KNOWLEDGE_UNAVAILABLE`. N'écrit aucune révision, n'émet aucun événement et ne lit pas le canevas.
- Le haut du canevas ajoute un bouton « Volant de connaissances » et un panneau en lecture seule : taux d'adoption, nombres adoptés/divergents, cibles périmées et divergentes, statistiques par niveau S/A, statistiques par cible (dont `ageDays`/`stale`/`divergent`) et liste des divergences récentes ; mention explicite « lecture seule, n'intervient pas dans les recommandations ». Actualiser recharge, replier masque.
- DSH réel en état installé : `knowledge.metrics` a renvoyé 1 recommandation / 1 adoption (niveau S 1/1, `sourcing · components`), et la révision est restée 1→1 avant et après l'appel ; l'interface affichait un taux d'adoption de `100%` et le détail par cible, sans erreur console.
- Tests : Heimdall 172, Canvas 41, total des huit dépôts 326.

**M22-B — Intégration de la porte firmware (terminé)**

- L'étape `debug` de Heimdall ajoute les règles de preuve `brokkr`/`firmware` : lorsque le contrat fournit `firmwarePath`, la vérification est obligatoire (`requiredWhenPresent`) ; après réussite des contrôles de manifeste/broches, Brokkr compile selon le `firmwareBuild` optionnel (`projectDir`/`environment`/`clean`/`timeoutSeconds`/`pioPath`) ; PlatformIO absent renvoie `PIO_MISSING`, et sans configuration de build `buildSkipped` en indique la raison.
- Nouveau point de terminaison `firmware.build` : lit le `firmwarePath` du contrat et la configuration de build fusionnée, exécute `brokkr_firmware_build` via `hermodFirmware`, et réécrit `firmwareCheck`, `firmwareBuildResult` et la configuration de build dans le contrat en un seul CAS (retour à Draft + événement `revised`) ; un service absent renvoie `CANVAS_FIRMWARE_UNAVAILABLE`, sans laisser passer silencieusement.
- Le statut de l'artefact firmware de l'espace de travail est dérivé des résultats de contrôle et de build : échec du contrôle ou du build = `failed`, contrôle réussi sans enregistrement de build = `ready`, build réussi = `ready` ; les nouvelles actions suivantes sont « Exécuter la vérification du firmware / Exécuter le build du firmware / Corriger et reconstruire le firmware ».
- Le panneau firmware du canevas ajoute l'environnement de build, `clean` et « Exécuter le build du firmware », et affiche `BUILD PASS`/`BUILD FAIL`, l'heure d'achèvement, `library_version`, les artefacts et les codes d'erreur.
- DSH réel : le projet `native` compile (`program` 33,432 B), la preuve `brokkr` de la porte debug passe et progresse vers `Proposed`, l'artefact firmware de l'espace de travail est `ready` ; un environnement non déclaré renvoie `ENVIRONMENT_NOT_FOUND`, la porte bloque et génère un point de risque Critical.
- Tests : Heimdall 170, Canvas 40, autres dépôts inchangés, total des huit dépôts 323.

**M22-A — Exécuteur firmware Brokkr et PlatformIO (terminé)**

- Un neuvième dépôt, `dsh-hermod-brokkr` (exécuteur firmware), est ajouté : Node ne gère que le cycle de vie du plugin, la validation des paramètres et les E/S de sous-processus, l'invocation de PlatformIO et l'analyse des preuves vivant dans `scripts/*.py` ; clé de service `hermodFirmware`, les résultats remontent vers Kvasir via `hermod/executor-result` (`executor: "brokkr"`).
- `brokkr_platformio_probe` : localise PlatformIO dans l'ordre `pioPath` explicite → configuration du plugin `platformIoPath` → `PLATFORMIO_PATH` → `.venv` du dépôt → `~/.platformio/penv` → PATH ; si un chemin explicite n'existe pas, renvoie directement `PIO_MISSING`, sans repli.
- `brokkr_firmware_build` : après validation de `projectDir`/`platformio.ini`/`[env:*]` et du délai d'attente, exécute `pio run` sous forme de liste d'arguments (avec éventuellement `-t clean` d'abord), désactive les barres de progression et la télémétrie, et termine tout le groupe de processus en cas de délai dépassé ; renvoie le code de sortie, la durée, les lignes d'erreur, la fin de sortie et les artefacts firmware de `.pio/build/<env>` (`firmware.bin/elf/hex`, `program`). Codes d'erreur `PIO_MISSING` / `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` / `INVALID_BUILD_INPUT` / `FIRMWARE_BUILD_FAILED` / `BUILD_TIMEOUT`.
- En local, PlatformIO Core 6.2.0 (Python 3.14.7) a été installé dans le `.venv` du dépôt ; le projet minimal `native` a réussi `pio run -e native` en 13.0 s, avec l'artefact `program` de 33,432 B. En état installé (tarball de profil), la sonde et le build réussissent à nouveau, avec des artefacts identiques.
- Le `cordis.patch.yml` du Bundle monte `hermod-brokkr`, avec la dépendance `^0.1.0` ; la liste de paquets d'`install-beta` et doctor ajoutent la détection de PlatformIO (absence = simple avertissement, avec commandes de correction par plateforme) ; la CI utilise une matrice à trois plateformes, et les vrais builds dépendant de PlatformIO sont ignorés par défaut.
- Tests : Brokkr 15, Bundle 15 ; Kvasir ajoute des contre-mesures déterministes pour `PIO_MISSING`/`FIRMWARE_BUILD_FAILED` et autres.

**M21-E — Métriques du volant de connaissances (terminé)**

- Les traces `decision-resolved` de Kvasir écrivent désormais `recommendedOptionId` et `recommendationTier` lorsque le nœud de décision porte une recommandation ; le reste de la structure des traces est inchangé.
- Mimir ajoute la fonction pure `computeRecommendationStats` et l'outil `mimir_recommendation_stats` : il ne compte que les traces de décision enregistrant à la fois la recommandation et le choix réel, et renvoie le total adoptions/divergences et les taux, le taux d'adoption par niveau (S/A) et par cible (stage/field/code), `divergent` (plusieurs choix pour la même cible), `ageDays`/`stale` (30 jours par défaut, `now` injectable) ainsi que la liste des divergences récentes. Version `hermod-recommendation-stats@0.1.0`, en lecture seule et déterministe.
- Le paquet de diagnostic de Heimdall ajoute `extras.recommendationStats` : la même mesure est intégrée lorsque Mimir est disponible, `null` sinon, sans affecter l'export du diagnostic.
- DSH réel : la porte sourcing génère une recommandation `manual_supply` pour `components` (niveau S) ; après réponse conforme à la recommandation, Kvasir enregistre une trace contenant `refs.recommendedOptionId`/`recommendationTier` ; en état installé, Mimir calcule 1/1 adoption (`adoptionRate=1`), et les extras de `canvas.diagnostics` contiennent la même mesure.
- Tests : Kvasir 12, Mimir 22, Heimdall 165.

**M21-C/D — Tolérances mécaniques et analyse DC de l'alimentation (terminé)**

- Magni ajoute `magni_tolerance_check` (`scripts/tolerance_check.py`) : l'intervalle au pire cas de la chaîne de cotes linéaire sert de condition d'acceptation, l'intervalle RSS de référence ; il produit la part et la marge de chaque cote. Codes d'échec `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` / `INVALID_TOLERANCE`, confiance high, sans CAD.
- Thor ajoute `thor_dc_analysis` (`scripts/dc_analysis.py`) : analyse DC localisée par rail d'alimentation avec résistance série et charges parallèles, vérifiant la chute de tension, les fenêtres de tension par charge et le budget de courant ; codes d'erreur `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` / `INVALID_POWER_DC`, avec mention explicite qu'il ne couvre ni les transitoires, ni l'AC, ni SPICE.
- Les règles de preuve de Heimdall ajoutent `requiredWhenPresent` : lorsque le contrat fournit `mechanicalTolerance` / `powerDc`, un échec de contrôle bloque (`executor_failed` + point de risque `Critical`), et en l'absence de fourniture la vérification est ignorée ; `EVIDENCE_CHECKS` ajoute `tolerance` et `dc`, les workers étant mappés aux méthodes de service correspondantes. L'espace de travail rattache la preuve `dc` au domaine « Alimentation et énergie » (repli sur la racine produit si ce domaine est absent), et `tolerance` est affichée avec l'artefact STEP et les cartes mécaniques.
- DSH réel : la pile hors tolérance bloque (pire cas [4.1,5.1] vs exigence [4.5,4.9]), puis passe après correction et progresse vers `Proposed` ; le DC passe (5 V, 0.3 A, 15 mΩ → 4.985 V), et abaisser `maxCurrent` à 0.2 A bloque avec `RAIL_OVERCURRENT` et génère un point de risque `Critical`. La carte de preuve STEP du canevas affiche les deux contrôles, la carte de preuve du domaine alimentation affiche `thor_dc_analysis` FAIL, sans erreur console.
- Correction également : après compilation, la Promise de la branche `dcAnalysis` n'était pas `await`ée, causant `invalid evidence envelope` (passage à un if/else explicite).
- Tests : Heimdall 165, Thor 33, Magni 16, total des sept dépôts 299 ; aucune migration de schéma de persistance (les champs de contrat et le vocabulaire de preuve sont incrémentaux).

**M19-J — Régression réelle Windows et préparation de la publication npm (préparation terminée ; non exécuté / non publié)**

- Nouveau script multiplateforme `scripts/toolchain-smoke.mjs` : détecte Node / Python / `kicad-cli` / CadQuery, appelle Thor `export_step.py`, `export_bom.py` et Magni `step_geometry.py` pour un vrai test de fumée KiCad/CadQuery, puis exécute `doctor --json` ; le résultat peut être écrit dans un artefact JSON. Réussi sur une machine macOS réelle : KiCad 10.0.8, CadQuery 2.8.0, STEP 8894 B, BOM 2 lignes, chargement BRep réussi, doctor sans FAIL.
- Nouveau `dsh-hermod/.github/workflows/windows-real-toolchain.yml` : uniquement `workflow_dispatch`, extrait sept dépôts, installe Chocolatey KiCad, Python 3.12 + CadQuery 2.8 et le CLI DSH sur `windows-latest`, et exécute toutes les suites des dépôts plus le même script de fumée. Cette fois, il n'a été **ni commité, ni poussé, ni déclenché** ; les résultats Windows réels restent en attente d'autorisation.
- Les sept paquets (Bundle + six plugins) ajoutent la `LICENSE` Apache-2.0 et le champ `license` de `package.json` ; `npm pack` inclut automatiquement `LICENSE`.
- Contrôles avant publication npm : les 7 noms de paquets sont disponibles sur npmjs (HTTP 404) ; `npm publish --dry-run --access public` passe pour les sept dépôts (`latest`, public), avec l'ordre de dépendances `thor → magni → mimir → kvasir → canvas → heimdall → bundle`. Les contrôles ont révélé et corrigé des problèmes d'hygiène de packaging : le tarball Thor embarquait 11 fichiers locaux `scripts/__pycache__/*.pyc` (les `files[]` de Thor/Magni incluent désormais précisément `scripts/*.py`, car les répertoires sous une liste blanche `files` ne sont pas filtrés par `.npmignore`), et le script de fumée lit désormais la carte d'exemple sur une copie temporaire, évitant que `kicad-cli` ne génère un `.kicad_prl` qui entrerait dans l'artefact Bundle. Cette machine n'est pas connectée à npm, donc **aucune publication réelle**.
- Tests : Bundle 15, Heimdall 163, Canvas 40, total des sept dépôts 295 ; `npm run validate` sans erreur.

**M20-D — Rejeu des sélections entre canevas (terminé)**

- Heimdall ajoute `selection.reviews.replay.plan` en lecture seule : aligne les canevas source/cible par `titre + type de sélection`, et renvoie par carte `copy` / `skip` et la raison — sélection principale de la cible verrouillée, type de sélection différent, instantané des attributs/ports de la sélection source ne satisfaisant pas les `selectionConstraints` de la cible, déjà identique au canevas source, carte absente de la cible. Le plan est en lecture seule et n'écrit aucune révision.
- Nouveau `selection.reviews.replay.apply` : sous le CAS du canevas cible, copie en une fois les sélections principales de toutes les cartes rejouables (en conservant l'état de verrouillage de la source, en rafraîchissant `boundAt` et la note de provenance) et leurs alternatifs, et ajoute une trace `selectionReviews` avec `choice:'sync'` (`decisionId=sync:<sourceCanvasId>:<sourceCardId>`) ; si tout est ignoré, aucune révision n'est écrite et l'historique source n'est pas copié.
- Le « Comparaison des revues » du canevas ajoute « Prévisualiser le rejeu » : affiche le plan par carte et les raisons d'ignorance, permet « Rejouer vers cette carte » et « Tout rejouer », et rafraîchit automatiquement la comparaison après application.
- DSH réel : unité de contrôle principale cible RP2040 → source ESP32-S3 (révision 4→5, RP2040 en alternatif, trace `sync`, visible dans l'espace de travail) ; une nouvelle prévisualisation indique « déjà identique au canevas source » et n'écrit aucune révision ; le verrouillage et la contrainte `package=QFN-56` renvoient respectivement leur raison d'ignorance ; l'interface affiche « Sélections rejouées pour 1 carte depuis le canevas de comparaison », sans erreur console.
- Tests : Heimdall 163, Canvas 40, total des sept dépôts 295 ; aucune migration de schéma de persistance.

**M20-C — Annulation par lot et comparaison des revues entre canevas (terminé)**

- Heimdall ajoute `selection.review.undo.batch` : avec des `cardIds` explicites, il valide d'abord l'ensemble, et rejette tout le lot si une carte est verrouillée, si sa sélection principale a changé ou si l'ancienne sélection principale n'est plus un alternatif ; sans identifiants explicites, il ne traite que les cartes encore annulables et renvoie les raisons d'ignorance dans `skipped[]`.
- Nouveau `selection.reviews.compare` en lecture seule : aligne plusieurs canevas par `titre + type de sélection` et renvoie trois types de différences, `selection` / `history` / `missing` ; n'écrit aucune révision, n'émet aucun événement.
- Le Dock du canevas ajoute « Basculements annulables / Tout annuler », et la barre d'espace de travail supérieure ajoute un panneau « Comparaison des revues » (choisir un autre canevas, afficher le MPN et la dernière revue de chaque canevas).
- DSH réel : après bascule de deux cartes, l'annulation par lot renvoie `undone=2`, `skipped=[]`, restaure les deux en ESP32-S3 et ajoute des entrées undo ; la comparaison renvoie deux différences, `selection` pour l'unité de contrôle principale et `missing` pour l'interface de communication ; l'interface fonctionne normalement, sans erreur console.
- Tests : Heimdall 160, Canvas 39, total des sept dépôts 291 ; aucune migration de schéma de persistance.

**M20-B — Lots de revues, annulation et historique (terminé)**

- Heimdall ajoute `selection.reviews` (historique par carte, nœuds en attente, basculements annulables), `selection.review.batch` (keep/defer uniquement, switch traité carte par carte) et `selection.review.undo` (n'annule que le dernier basculement correspondant encore à la sélection principale actuelle, exige l'état déverrouillé et réutilise la revérification des contraintes dures de la promotion d'alternatif).
- L'annulation écrit `choice:'undo'` et `undoesDecisionId` ; `keep`/`switch`/`undo` effacent le point de risque Warning de report/choix libre de la carte lorsqu'il n'y a plus de revue en attente. Les nœuds de l'espace de travail ajoutent `selectionReviews[]` en lecture seule, le panneau de sélection du canevas affiche l'historique et l'annulation, et le Dock propose « Tout conserver / Tout reporter ».
- DSH réel : après mise en attente par lot de deux revues, `pendingCount=0`, 2 entrées defer, 2 points de risque Warning ; après une bascule, l'annulation dans l'interface restaure ESP32-S3, remet RP2040 dans les alternatifs et ajoute un enregistrement undo, sans erreur console.
- Tests : Heimdall 158, Canvas 37, total des sept dépôts 287 ; aucune migration de schéma de persistance.

**M20-A — Boucle de revue de sélection après mise à niveau (terminé)**

- Après application d'une mise à niveau, si la carte possède déjà une sélection principale et des alternatifs, Heimdall génère automatiquement un nœud de décision `selection-review.<cardId>` : `keep`, `switch:<mpn>` (non proposé si la sélection principale est verrouillée), `defer`.
- La bascule réutilise la récupération de candidats Mimir et la validation des contraintes dures de carte de `selection.alternate.promote` ; si les contraintes ne sont pas satisfaites, la demande est rejetée avant la réponse, sans laisser de décision « répondue mais non basculée ».
- Le résultat est écrit dans `selectionReviews[]` du contrat de carte ; `defer` ou un choix libre génère un point de risque Warning `selection-review.<cardId>`. L'espace de travail rattache le nœud de revue à sa carte et le traite comme l'action de décision de plus haute priorité ; l'outil de modèle et le RPC canevas partagent le même chemin de service.
- DSH réel : bascule ESP32-S3→RP2040 à la révision 13, l'ancienne sélection principale revenant aux alternatifs ; cliquer sur reporter dans l'interface d'un autre canevas écrit `defer` dans `selectionReviews` et ajoute 1 point de risque Warning, sans erreur console.
- Tests : Heimdall 155, Canvas 35, total des sept dépôts 282 ; aucune migration de schéma de persistance (les revues utilisent des nœuds de décision ordinaires et un contrat de carte libre, avec la nouvelle raison d'historique `selection-reviewed`).

**M19-I — Régression Linux en état installé et plancher de runtime Node (terminé ; Windows sur machine réelle en attente)**

- Constat et correction : `dsh@0.2.2-rc.5` exige **Node ≥ 24.9.0**, alors que doctor/CI/documentation ciblaient encore Node 20/22. Le minimum de doctor passe à 24.9, les sept `package.json` ajoutent `engines.node: ">=24.9.0"`, et la CI et la documentation sont unifiées sur Node 24.
- Environnement Ubuntu 24.04 arm64 neuf : Node 24.23.0, pnpm 9.15.9, DSH 0.2.2-rc.5, KiCad 10.0.8, CadQuery 2.8.0 ; les sept tarballs sont installés dans un profil neuf via `install-beta`, `--dump-config` développe les six plugins Hermod, et `doctor` indique `ready:true`.
- RPC réels en état installé : ERC + DRC passent ; Magni geometry passe et renvoie `cadquery=2.8.0` ; paquet de fabrication 4 Gerbers, panélisation DFM 16 pièces, impédance 53.5191 Ω, 3591 B ; manifeste de livraison 7 fichiers/4557 B ; devis simulé 20 pièces ¥3084.8/4 jours ; commande simulée `SIM-…` ; plan d'ingénierie 24 nœuds/51 arêtes/12 actions suivantes.
- Tests : le Bundle ajoute des cas de seuil Node 24.9, 272 tests au total (Bundle 15).
- Windows réel reste reporté, couvert par les tests unitaires et la matrice CI.

**M19-H — Régression Linux sur machine réelle (terminé ; Windows sur machine réelle en attente)**

- Installation de Node 22.23.5, pnpm 9.15.9, Python 3.12.3, KiCad 10.0.8 (PPA officiel) et CadQuery 2.8.0 (OCP 7.9.3.1) dans un conteneur Ubuntu 24.04 arm64, tous en installation locale réelle.
- La régression Linux en état installé a constaté que `dsh@0.2.2-rc.5` exige **Node ≥ 24.9.0** ; le plancher de version dans doctor, la CI et la documentation a été corrigé de Node 20/22 à 24.9, et `engines.node` a été ajouté aux sept `package.json`.
- Les sept dépôts passent `install → typecheck → test → build` : Heimdall 146, Thor 32, Magni 15, Mimir 19, Kvasir 11, Canvas 34, Bundle 14, 271 tests au total ; `validate` passe.
- Test de fumée de la vraie chaîne d'outils : export STEP 8926 B, BOM 1 ligne, géométrie BRep Magni charge 2 fichiers STEP et détecte 1 interférence ; la géométrie d'une pièce unique passe. `doctor` donne PASS pour KiCad/CadQuery/Bundle.
- Correction en chemin : le test Magni utilisait encore un chemin de venv non défini alors que `MAGNI_TEST_PYTHON` était défini.
- Sur décision de l'utilisateur, la régression réelle Windows est reportée cette fois : la branche Windows est couverte par les tests unitaires (candidats doctor, chemins de venv, `pnpm.cmd`, normalisation `file:`, `windowsHide`) et la matrice CI, la vérification réelle KiCad/CadQuery sur Windows étant inscrite à l'étape suivante.

**M19-F — Adaptation multiplateforme (terminé)**

- Thor ajoute le script partagé `scripts/toolchain.py` : `KICAD_CLI_PATH` → `PATH` → répertoire d'installation de la plateforme (bundle d'application macOS, Linux `/usr/bin`/`/snap/bin`, Windows `%ProgramFiles%\KiCad`).
- Les interpréteurs par défaut de Thor/Magni sont choisis par plateforme (Windows `python`, autres `python3`), remplaçables par `HERMOD_PYTHON` ; le patch Bundle ne code plus `python3` en dur.
- `doctor` détecte KiCad et les venv multiplateformes (POSIX `.venv/bin/python`, Windows `.venv\Scripts\python.exe`) et fournit des commandes de correction par plateforme.
- `install-beta` utilise `pnpm.cmd` sous Windows ; les workflows CI passent à une matrice à trois plateformes ubuntu/macOS/windows, les artefacts étant nommés par plateforme.
- La vérification réelle macOS a été étendue à un conteneur Linux réel par M19-H ; Windows reste couvert par la matrice CI, la régression réelle restant à faire.

**M19-E — Devis et commande simulés auprès d'un fabricant de cartes (terminé)**

- Heimdall `src/board-house.ts` : un `BoardHouseAdapter` remplaçable, avec par défaut `SimulatedBoardHouse` qui génère de façon déterministe prix et délai à partir du contour de carte, du nombre de couches, de la quantité et du scénario `normal/express/economy`.
- `manufacturing.quote` lit le contour de carte DFM et écrit `contract.manufacturingQuote` ; `manufacturing.order` exige un paquet prêt + manifeste de livraison + devis, et génère un reçu `simulated` à partir d'une empreinte combinée SHA-256 des fichiers, écrit dans `contract.manufacturingOrderReceipt`.
- Aucun accès réseau, aucun envoi, aucune commande réelle ; l'interface est conservée, un adaptateur de fabricant réel nécessitant des identifiants et une autorisation explicite.
- L'Inspector du paquet de fabrication du canevas ajoute une section fabricant simulé (scénario/quantité/devis/commande/reçu).

**M19-D — DFM et manifeste de livraison local (terminé)**

- Thor `thor_check_dfm` : fermeture/dimensions Edge.Cuts, disposition de panélisation et bords de process, impédance microstrip IPC-2141 ; lecture de fichiers locaux uniquement.
- Heimdall écrit les résultats DFM dans l'enregistrement du paquet de fabrication lors de la génération/revérification, et un échec DFM bloque la disponibilité.
- `manufacturing.handoff` génère un manifeste de livraison SHA-256 (carte + Gerbers + perçage + position), `transport:'local'`, sans envoi au fabricant.
- L'Inspector du paquet de fabrication du canevas affiche la section DFM et « Générer le manifeste de livraison ».

**M19-C — Paquet de fabrication et porte de disponibilité (terminé)**

- Thor `thor_export_manufacturing` : KiCad `pcb export gerbers/drill/pos`, renvoyant la liste des fichiers Gerber/perçage/position et les dimensions.
- Heimdall `manufacturing.generate`/`manufacturing.check` : génère depuis `boardPath` et écrit `contract.manufacturing`, décidant READY/BLOCKED selon les fichiers disque, Edge.Cuts, le perçage et le nombre de lignes de position.
- Le canevas ajoute l'artefact « Paquet de fabrication » et l'onglet Inspector ; les manques de BOM et échecs DRC ne sont que des avertissements.
- Source absente/exécuteur absent/échec d'export renvoient tous une erreur structurée sans changer la révision.

**M19-B1 — Devis fournisseur simulés (terminé)**

- Mimir `quoteComponent` fournit des devis structurés cohérents avec un fournisseur réel ; c'est actuellement un simulateur déterministe à cinq scénarios : normal/pénurie/hausse de prix/délai long/aucune offre.
- Heimdall `quotes.refresh` écrit les devis dans la sélection principale et recalcule les risques stock/MOQ/délai avec les règles BOM existantes ; un adaptateur absent ou en échec renvoie `CANVAS_QUOTES_UNAVAILABLE`.
- Le détail BOM du canevas ajoute une liste déroulante de scénario « Devis simulé » et « Rafraîchir les devis » ; des rafraîchissements successifs adoptent la révision de l'instantané renvoyé.
- L'adaptateur de l'API LCSC en temps réel attend encore la configuration des identifiants ; l'interface reste inchangée.

**M19-A2 — Cohérence des broches du firmware (terminé)**

- `hermod.firmware.json` prend en charge `mcuRef` et `pins[]{pin,net,function?}` en option.
- `firmware.check` compare les réseaux des broches du MCU via l'export de schéma de Thor et renvoie `pinCheck`.
- Codes d'erreur : MCU absent, broche absente, réseau incohérent, schéma absent/indisponible, broche en double.
- Comparaison déterministe uniquement, aucune commande de build exécutée.

**M19-A — Porte de cohérence inter-domaines (terminé)**

- L'étape `cross_domain` vérifie la direction, le type, la tension et le protocole des connexions de l'arbre de conception.
- Le courant de crête `powerBudget` du contrat est comparé à la capacité de l'alimentation liée.
- Les conflits génèrent des nœuds de décision CCS et des points de risque `Critical` ; un outil `hermod_check_cross_domain` en lecture seule est ajouté.
- Aucune inférence en langage naturel ; lorsque l'instantané de sélection ou les ports manquent, « non vérifié » est consigné.

**M18-A — Boucle d'approvisionnement (terminé)**

- Les lignes de BOM agrègent les alternatifs, `bom.export` produit un CSV déterministe.
- `selection.alternate.promote` promeut un alternatif après revérification des contraintes dures, l'ancienne sélection principale revenant aux alternatifs.
- Le BOM du canevas ajoute une colonne « Alternatif » et « Exporter CSV », le panneau de sélection ajoute « Définir comme principal ».

**M17 — Éléments d'ingénierie de démarrage à froid et portail de l'organisation (terminé)**

- M17-A Boucle d'exécution des décisions de mise à niveau : ✅
- M17-B Contraintes dures de sélection et verrouillage : ✅
- M17-C Artefacts firmware et contrôle du manifeste : ✅
- M17-D Éléments d'ingénierie de démarrage à froid : doctor, couverture du vivier de candidats, graines S/A, paquet de diagnostic, projet d'exemple, métriques locales, sauvegarde du canevas, installateur : ✅
- M17-E Portail de l'organisation : cette page plus `.github/profile`, `docs/portal` : ✅

## Tests déterministes

| Dépôt | Commande | Tests | État |
|---|---|---|---|
| Heimdall | `pnpm test` | 237 | ✅ |
| Canvas | `pnpm test` | 43 | ✅ |
| Thor | `pnpm test` | 42 | ✅ |
| Magni | `pnpm test` | 18 | ✅ |
| Mimir | `pnpm test` | 22 | ✅ |
| Kvasir | `pnpm test` | 12 | ✅ |
| Brokkr | `pnpm test` | 17 | ✅ |
| Bundle | `pnpm test` | 20 | ✅ |
| **Total** | | **411** | ✅ |
| Porte de publication du Bundle | `pnpm validate` | Contrôles structurels | ✅ |

## Capacités de démarrage à froid

| Capacité | Emplacement | État |
|---|---|---|
| Précontrôle local | `dsh-hermod/scripts/doctor.mjs` | ✅ Node/DSH/KiCad/CadQuery/DSH_HOME/stockage/disque |
| Installation en une commande | `dsh-hermod/scripts/install-beta.mjs` | ✅ Fusionne profil + overrides pnpm + dry-run |
| Projet d'exemple | `dsh-hermod/examples/hello-hermod` + `sample.mjs` | ✅ KiCad/STEP/firmware/contrat |
| Paquet de diagnostic | Canevas « Paquet de diagnostic » + `canvas.diagnostics` | ✅ JSON local, avec métriques et traces de niveau B |
| Métriques locales | `$DSH_HOME/hermod-metrics.jsonl` | ✅ JSONL, rotation à 5 MB, aucun envoi |
| Sauvegarde du canevas | `$DSH_HOME/hermod-canvases.json.bak` | ✅ Rafraîchie avant chaque persistance |
| Couverture du vivier de candidats | `dsh-hermod-mimir/knowledge/candidates.json` | ✅ 20/20 types de sélection intégrés |
| Connaissances S/A de départ | `dsh-hermod-mimir/knowledge/seed.json` | ✅ 11 entrées (S 2 / A 9) |
| Export BOM d'approvisionnement | `canvas.bom.export` + canevas « Exporter CSV » | ✅ Inclut alternatifs et raisons de contrainte |
| Promotion d'alternatif | `canvas.selection.alternate.promote` | ✅ Revérifie les contraintes, ancienne sélection principale repliée |
| Cohérence inter-domaines | `hermod_check_cross_domain` + porte `cross_domain` | ✅ Direction/type/tension/protocole/budget de puissance |
| Cohérence des broches firmware | `firmware.check` + `mcuRef`/`pins[]` | ✅ Comparaison avec broches/réseaux du schéma Thor |
| Devis fournisseur simulé | `canvas.quotes.refresh` + canevas « Rafraîchir les devis » | ✅ Cinq scénarios, risque BOM recalculé en direct |
| Paquet de fabrication | `thor_export_manufacturing` + `canvas.manufacturing.*` | ✅ Gerbers/perçage/position et vérification de disponibilité au niveau fichier |
| DFM / manifeste de livraison | `thor_check_dfm` + `canvas.manufacturing.handoff` | ✅ Contour/panélisation/impédance, manifeste local SHA-256 |
| Fabricant de cartes simulé | `canvas.manufacturing.quote/order` + canevas « Fabricant de cartes simulé » | ✅ Devis déterministes et reçus simulés, sans réseau |

## Vérification DSH réelle

- M16-D / M17-A/B/C : le changement de canevas, la recherche, l'historique, la mise en page imbriquée des cartes, l'application/le report des mises à niveau, les contraintes de sélection et la vérification du firmware ont tous été validés dans de vrais processus DSH.
- État installé M17-D : installation de sept tarballs dans un DSH_HOME/profil neuf, `--dump-config` développe correctement les six couches de plugins de `dsh-hermod`, le service Web démarre normalement ; `doctor` identifie le profil, 31 canevas et la sauvegarde `.bak`.
- Paquet de diagnostic M17-D : dans le vrai DSH, `canvas.diagnostics` renvoie `hermod-diagnostics@1` (23 nœuds du plan d'ingénierie, 200 traces Kvasir, métriques), et la révision vaut 14 avant et après lecture ; le bouton « Paquet de diagnostic » du canevas télécharge le JSON avec succès, indique « Enregistré localement uniquement », sans erreur console.
- Métriques/sauvegarde M17-D : après la porte Proposal, `gate.run` écrit `hermod-metrics.jsonl` ; `hermod-canvases.json.bak` existe après persistance et conserve l'instantané précédent.
- M18-A : dans le vrai DSH, déverrouillage de « Unité de contrôle principale » → ajout de l'alternatif RP2040 → promotion (rev 29→32), la sélection principale devient RP2040 et ESP32 revient automatiquement aux alternatifs ; BOM 2 lignes, CSV 409 B contenant `ESP32-S3-WROOM-1-N8R8 (Espressif) [主控单元]` ; « Exporter CSV » du canevas télécharge réellement, sans erreur console.
- M19-A : dans le vrai DSH, génération du modèle à 17 cartes, `电源分配` lié à TPS22918 (5.5 V / 2 A), `主控单元` lié à ESP32-S3 (3.0–3.6 V), exécution de la porte `cross_domain` : 7 connexions vérifiées, 17/18 éléments réussis, `5v-out → power-in` signale `INTERFACE_VOLTAGE_MISMATCH`, le canevas reste `Draft`, génération de 1 nœud de décision `interfaces.<edgeId>` (4 options) et de 1 point de risque `Critical`, sans erreur console.
- M19-A2 : dans le vrai DSH, exécution de `firmware.check` sur `hermod-connected.kicad_sch` — avec `mcuRef=R1`, `pin 1 → Net-(R1-Pad1)` passe (`pinCheck` 1/1 correspondantes, 1 broche non déclarée) ; après passage à un manifeste attendant `WRONG_NET`, renvoie `FIRMWARE_PIN_NET_MISMATCH` (0/1 correspondantes, 1 réseau incohérent), sans erreur console.
- M19-B1 : dans le vrai DSH, rafraîchissements successifs des devis simulés pour ESP32-S3 (quantité 1000) — pénurie : stock 500 / délai 45 jours / ¥22.12 (stock insuffisant + délai trop long), normal : stock 2484 / délai 6 jours / ¥18.43 (risques effacés), hausse de prix ¥55.29, aucune offre signale `NO_OFFER` ; le détail BOM du canevas change plusieurs fois sans conflit de révision, sans erreur console.
- M19-C : dans le vrai DSH, la carte de test exporte 4 Gerbers (dont Edge.Cuts)/1 perçage/1 ligne de position (3353 B), disponibilité READY ; après suppression d'un Gerber, la revérification renvoie `MANUFACTURING_FILE_MISSING` et conserve l'avertissement BOM ; l'Inspector « Paquet de fabrication » du canevas affiche READY/la liste des fichiers, sans erreur console.
- M19-F : dans le vrai DSH (patch Bundle en état installé), l'ERC/DRC de Thor et la géométrie CadQuery de Magni s'exécutent normalement via le `toolchain.py` partagé : DRC passe, geometry passe et renvoie `cadquery=2.8.0` ; ERC renvoie un `ERC_ERROR` structuré pour une carte de test contenant volontairement des avertissements (exécution réussie, pas de plantage du script). `doctor` sous macOS localise automatiquement `/Applications/KiCad/.../kicad-cli` et CadQuery 2.8 dans le `.venv` de Magni.
- M19-E : dans le vrai DSH, le devis du paquet de fabrication prêt pour 100 pièces en express donne ¥225.15/pièce, total ¥22569, délai 2 jours, panélisation 16 pièces, écrit dans `contract.manufacturingQuote` ; la commande simulée renvoie `SIM-700A6966`, l'empreinte de paquet `62509511…` et l'écrit dans le reçu (`simulated`) ; le scénario économique donne ¥101.4/pièce, 11 jours. Un devis sur canevas vide et une commande sans devis renvoient tous deux `CANVAS_MANUFACTURING_NOT_READY` ; le canevas devis 5 pièces économiques à ¥661.6 et commande `SIM-4485C0D7`, sans erreur console.
- M23-E : le navigateur restant sur r6, une autre session exécute `revise` vers r7, `canvas.watch` renvoie le changement en 111 ms, le résumé de page et l'avis se mettent à jour en synchronisation, sans erreur console.
- M23-D : deux processus DSH partageant SQLite — après l'écriture r5 par B, A voit r5 en synchronisation ; l'écriture de A avec r4 renvoie `CANVAS_REVISION_CONFLICT`, une nouvelle tentative avec r5 réussit jusqu'à r6 ; un canevas créé par A est visible par B.
- M23-C : migration de 2 canevas du stockage JSON vers SQLite (`verified=true`), une nouvelle migration étant refusée par `STORE_TARGET_NOT_EMPTY` ; sauvegarde `VACUUM INTO` de la base partagée en service : 1 canevas/16,384 B, vérification par relecture réussie, sauvegarde interrogeable indépendamment.
- M23-B : le navigateur restant sur r2, une autre session exécute `revise` vers r3, et l'interrogation met la page à jour vers r3 en 7 secondes, avec « Mise à jour détectée depuis une autre session, synchronisée vers r3. », sans erreur console.
- M23-A : en état installé, le backend SQLite crée un canevas et exécute `revise` (révision 1→2), la base WAL contient 1 ligne (snapshot 496 B) ; après redémarrage de DSH, le canevas, la `note` et 3 entrées d'historique sont restaurés, et `runtime.storePath` de `canvas.diagnostics` pointe vers le fichier SQLite.
- M22-C : `node scripts/acceptance.mjs --project /tmp/brokkr-native --build-result m22c-build.json` renvoie tout PASS pour un vrai résultat `brokkr_firmware_build` (native, `program` 33,432 B) et produit le SHA-256 ; le projet d'exemple donne un avertissement lorsque le résultat de build manque, et les chemins d'échec sont couverts par les tests unitaires.
- M21-F : en état installé, `knowledge.metrics` renvoie `100%` d'adoption (niveau S 1/1, `sourcing · components`), 0 périmé/divergent, la révision restant 1→1 avant et après l'appel ; le panneau « Volant de connaissances » du canevas affiche taux d'adoption, niveaux et cibles ; actualiser et replier fonctionnent normalement, sans erreur console.
- M22-B : dans le vrai DSH avec `firmwarePath=/tmp/brokkr-native` et `firmwareBuild{environment:'native',pioPath}`, `firmware.build` renvoie BUILD PASS (`program` 33,432 B), les preuves `brokkr`/`firmware` de la porte debug passent et le canevas progresse vers `Proposed`, l'artefact firmware de l'espace de travail est `ready` ; après passage à `missing-env`, renvoie `ENVIRONMENT_NOT_FOUND`, la porte bloque et génère un point de risque Critical ; l'interface « Exécuter le build du firmware » en état installé affiche BUILD PASS et l'artefact, sans erreur console.
- M19-D : dans le vrai DSH, un contour de carte 20×20 mm fermé, 4×4=16 pièces/64 %, et 53.52 Ω (cible 50±5) passent ; le manifeste de livraison compte 7 fichiers/4319 B/SHA-256 ; après changement de la cible à 75 Ω, `IMPEDANCE_OUT_OF_TOLERANCE`, le nœud est BLOCKED, et le manifeste de livraison renvoie `CANVAS_MANUFACTURING_NOT_READY`, sans erreur console.

## Limitations connues

1. **Les paquets de fabrication ne sont pas envoyés ; les commandes sont simulées** : le devis/la commande de M19-E proviennent d'un simulateur déterministe (`SIMULATED_BOARD_HOUSE`) et n'accèdent jamais au réseau ; une commande/un envoi réel exige des identifiants de fabricant et une autorisation explicite.
2. **Le vivier de candidats et les devis sont des données locales/simulées** : les attributs des candidats proviennent du cache de graines local ; « Rafraîchir les devis » et le « Fabricant de cartes simulé » du paquet de fabrication appellent tous deux des simulateurs déterministes, et les prix/stocks/délais des cinq scénarios sont générés par hachage et ne représentent pas de vrais fournisseurs ; vérifiez manuellement avant liaison et approvisionnement.
3. **Le build du firmware nécessite PlatformIO local** : `firmware.build` et les preuves firmware de l'étape `debug` exécutent un vrai `pio run` après réussite des contrôles de manifeste/broches ; PlatformIO absent renvoie `PIO_MISSING` et ne fabrique jamais de résultats de build ; le flash/débogage reste non exposé et exige du matériel réel et une autorisation explicite.
4. **Le changement de composant après mise à niveau exige une sélection manuelle** : M20-A génère automatiquement une revue de sélection (keep/switch/defer) après application, mais ne remplace jamais silencieusement la sélection principale ; la bascule est choisie par l'ingénieur dans la revue et revérifie les contraintes dures de la carte.
5. **FEA/thermique sont des contraintes souples** : les résultats portent un niveau de confiance (statique linéaire medium, thermique low) et ne peuvent servir seuls de porte de validation dure.
6. **Les métriques du volant de connaissances ne couvrent que les décisions attribuables** : `knowledge.metrics` ne compte que les traces `decision-resolved` enregistrant à la fois la recommandation Mimir et le choix réel ; les décisions en texte libre ou sans recommandation ne sont pas comptées dans le taux d'adoption et ne participent pas aux recommandations.
7. **Le stockage partagé reste mono-identité** : le backend SQLite prend en charge la synchronisation multi-client et le CAS par ligne entre processus, mais DSH ne fournit actuellement que le principal `owner`, sans permissions de membres ni attribution utilisateur ; le backend fichier JSON reste mono-processus et le backend par défaut demeure le JSON local.
8. **Les paquets sont publiés sur le registre npm** : les huit paquets 0.1.0 sont publiés sur npm (`latest`) ; la bêta peut toujours s'installer via des tarballs locaux + `pnpm.overrides`.
9. **Vérification de plateforme** : macOS et Linux (conteneur Ubuntu 24.04 arm64) ont tous deux terminé la régression complète avec de vrais KiCad 10.0.8 + CadQuery 2.8 ; Windows est intégré à la matrice CI à trois plateformes et à la localisation multiplateforme de la chaîne d'outils, mais n'a pas encore été régressé sur une vraie machine Windows.
10. **Interaction du canevas** : le glisser-déposer utilise HTML5 dataTransfer ; les gestes tactiles et le glisser-déposer par coordonnées de pointeur ne sont pas encore pris en charge.
11. **Limites de la vérification inter-domaines** : seuls les ports explicites et les instantanés de sélection sont utilisés, sans analyse du langage naturel ; les zones interdites des trous de montage/connecteurs mécaniques ne sont pas encore intégrées ; une carte n'a qu'une seule sélection principale, les tensions spécifiques des différents ports de sortie d'une même carte d'alimentation ne peuvent donc pas être déduites. Les broches firmware sont mises en correspondance exacte par numéro/nom de broche du symbole de schéma, sans table d'alias.
12. **Le schéma, le PCB et le STEP générés sont des échafaudages déterministes** : M25-B/C/D matérialisent un schéma propre à l'ERC, une carte bicouche propre au DRC et un STEP de carte réel, mais pas encore conformes aux fiches techniques ni à la production : les MPN et brochages concrets viennent toujours de la sélection, le placement et le routage n'optimisent ni la surface, ni l'impédance, ni le thermique (M25-E adapte la carte à l'enveloppe de l'exigence mais n'optimise pas la densité). M25-F génère un boîtier ouvert déterministe autour de la carte, mais il reste une coque échafaudage (sans couvercle, découpes de connecteurs ni conception thermique) ; le micrologiciel est désormais généré et se construit hors ligne pour les cibles native, mais les cibles embarquées dépendent encore des paquets de plateforme PlatformIO et le programme généré est un échafaudage. Les paquets 0.1.0 sont publiés sur npm.

## Prochaine étape (suggestions)

1. Édition hors ligne au-dessus de la diffusion SSE M30 (transport WebSocket si des flux bidirectionnels deviennent nécessaires) ; les jetons/permissions des membres attendent la capacité multi-principal de DSH.
2. M19-B2 : devis et synchronisation de stock LCSC/Mouser en temps réel (nécessite des identifiants et une stratégie d'invalidation du cache ; l'adaptateur simulé M19-B1 a fixé l'interface).
3. M19-G : adaptateur de fabricant de cartes réel (identifiants, autorisation d'envoi, reçus de commande réels) et davantage de règles de process (coupons d'essai d'impédance, V-cut de panélisation) ; l'interface `BoardHouseAdapter` de M19-E reste inchangée.
4. M19-J : régression d'installation sur machine Windows réelle (vrais KiCad/CadQuery) ; publication et signature du registre.
