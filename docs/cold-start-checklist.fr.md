# Liste de contrôle de démarrage à froid Hermod

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

Pour la première semaine de la bêta : cochez chaque élément pour confirmer que « installation → canevas → portes de validation → plans → débogage → diagnostic » est entièrement reproductible. Si une étape échoue, merci de la signaler avec le paquet de diagnostic.

## A. Environnement et installation

- [ ] Node.js ≥ 24.9 (24 LTS recommandé)
- [ ] `pnpm --version` est 9.x
- [ ] `dsh --version` est `0.2.2-rc.5`
- [ ] KiCad 10.0.8 est disponible : `kicad-cli --version`, ou installé dans le répertoire par défaut de la plateforme (bundle d'application macOS / Linux `/usr/bin` / Windows `%ProgramFiles%\KiCad`) ; définissez `KICAD_CLI_PATH` si nécessaire
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` renvoie 2.8
- [ ] Windows utilise `python` et `.venv\Scripts\python.exe` ; macOS/Linux utilisent `python3` et `.venv/bin/python` (`HERMOD_PYTHON` remplace la valeur par défaut)
- [ ] Les huit archives sont présentes (Bundle + sept plugins, dont `dsh-hermod-brokkr`)
- [ ] `install-beta.mjs --dry-run --json` affiche 7 dépendances `file:` et le bundle `dsh-hermod`
- [ ] Après une installation réelle, `node_modules/dsh-hermod/package.json` existe
- [ ] `doctor.mjs` ne signale aucun `FAIL` ; tous les `WARN` connus ont un correctif consigné

## B. Canevas et proposition

- [ ] `dsh --profile hermod` démarre et Hermod apparaît dans la barre latérale gauche
- [ ] La création d'un canevas réussit et le nœud produit est visible
- [ ] Renseignez nom/usage/contraintes ; la révision augmente après réécriture du contrat
- [ ] Générez l'arbre de suggestions d'ingénierie (environ 17 cartes de fonction)
- [ ] Après actualisation de la page, le canevas, l'arbre et le contrat sont restaurés
- [ ] La liste déroulante des canevas affiche un titre déterministe (nom de l'exigence ou titre de la carte racine)

## C. Sélection de composants et CCS

- [ ] Lorsque des champs de porte manquent, un nœud de décision est généré au lieu d'une erreur bloquante
- [ ] La carte de décision affiche une recommandation Mimir (S/A) ou « aucune base pour l'instant »
- [ ] Après un complément manuel, la réponse à la décision est réécrite dans le contrat et le canevas revient à `Draft`
- [ ] Les candidats de sélection couvrent : `compute.mcu`, `sense.temperature.i2c`, `interface.usb`, `mechanical.enclosure`, `firmware.application`
- [ ] Après liaison de la sélection principale, la quantité agrégée du BOM est correcte
- [ ] Après définition de contraintes strictes, les candidats non conformes sont désactivés
- [ ] Après verrouillage, la sélection principale ne peut plus être remplacée ; après déverrouillage, elle le peut
- [ ] Après ajout d'un alternatif, la colonne « Alternatif » est visible dans le détail du BOM
- [ ] La promotion d'un alternatif au rang de sélection principale réussit ; l'ancienne sélection principale redevient un alternatif et les contraintes strictes sont revérifiées
- [ ] Le BOM téléchargé via « Exporter CSV » inclut les colonnes alternatif et problèmes de contraintes
- [ ] Après « Actualiser les devis » avec le scénario « pénurie », le BOM affiche un stock insuffisant/un délai long ; le retour à « normal » efface le risque (données simulées)

## D. Preuves électroniques et mécaniques

- [ ] La porte électronique exécute l'ERC ; la carte de preuve affiche PASS/FAIL, `library_version`, les codes d'erreur
- [ ] La porte électronique exécute le DRC ; le montage de court-circuit renvoie `DRC_ERROR` et localise le pad
- [ ] La porte mécanique exécute la vérification géométrique STEP
- [ ] La vue géométrique affiche un maillage triangulaire réel (WebGL ou rastérisation logicielle)
- [ ] « Localiser dans le schéma / Localiser dans la géométrie » de la carte de preuve permet de cibler l'emplacement de la violation
- [ ] Un échec de vérification optionnelle FEA/thermique inter-domaines ne génère qu'un point de risque `Warning`
- [ ] Après liaison d'une alimentation 5 V à un MCU 3,3 V, l'exécution de la porte `cross_domain` renvoie un nœud de décision `INTERFACE_VOLTAGE_MISMATCH` et un point de risque Critical
- [ ] Une incompatibilité de protocole (par exemple une source UART reliée à une cible I2C) renvoie `INTERFACE_PROTOCOL_MISMATCH`
- [ ] Lorsque le courant de crête du contrat dépasse la capacité de l'alimentation liée, `POWER_BUDGET_EXCEEDED` est renvoyé

## E. Plans et micrologiciel

- [ ] Générer un SVG de schéma et le prévisualiser en ligne
- [ ] Générer un SVG de plan PCB
- [ ] Générer le BOM / la netlist et renvoyer le nombre de lignes
- [ ] Exporter le STEP ; `stepPath` est réécrit dans le contrat
- [ ] Générer un SVG de plan mécanique
- [ ] La vérification du manifeste micrologiciel réussit (PASS) ; si le manifeste manque, `FIRMWARE_MANIFEST_MISSING` est renvoyé
- [ ] Après déclaration de `mcuRef` et `pins[]`, PASS lorsque les broches correspondent aux nets du schéma ; `pinCheck` affiche le nombre de correspondances
- [ ] Une erreur de net attendue renvoie `FIRMWARE_PIN_NET_MISMATCH` ; une broche manquante renvoie `FIRMWARE_PIN_MISSING`
- [ ] Déclarer `pins[]` alors que le contrat n'a pas de `schematicPath` renvoie `FIRMWARE_SCHEMATIC_MISSING`
- [ ] Une génération de plan en échec n'avance pas la révision et ne fabrique pas de chemins
- [ ] Après définition de `boardPath`, « Générer le paquet de fabrication » produit les fichiers Gerber/perçage/position et affiche READY
- [ ] Après suppression d'un fichier du paquet, « Revérifier » renvoie `MANUFACTURING_FILE_MISSING` et affiche BLOCKED
- [ ] Si le contrat n'a pas de `boardPath`, `CANVAS_MANUFACTURING_SOURCE_MISSING` est renvoyé et la révision reste inchangée
- [ ] Après configuration de `manufacturingPanel`, le DFM affiche le nombre de panneaux et l'utilisation ; une bordure de panneau trop petite renvoie `EDGE_RAIL_TOO_SMALL`
- [ ] Après configuration de `manufacturingImpedance`, le DFM affiche l'impédance calculée ; en cas d'écart à la cible, `IMPEDANCE_OUT_OF_TOLERANCE` bloque l'état prêt
- [ ] Une fois prêt, « Générer le manifeste de livraison » renvoie une liste de fichiers SHA-256, `transport=local`, sans aucun téléversement
- [ ] Lorsque l'état n'est pas prêt, `manufacturing.handoff` renvoie `CANVAS_MANUFACTURING_NOT_READY`

## F. Débogage et reflux de connaissances

- [ ] Après soumission des symptômes, des cartes de fonction candidates sont localisées
- [ ] Chaque suggestion doit porter une preuve pour être validée
- [ ] Une fois toutes validées, la session passe à `confirmed` et Kvasir écrit `debug-confirmed`
- [ ] Les propositions d'amélioration peuvent générer des nœuds de décision `upgrade.<cardId>`
- [ ] apply écrit `upgrades/acceptance` dans la carte ; defer écrit `deferredUpgrades` + un point de risque Warning
- [ ] La recherche Mimir dans les traces de niveau B marque `promotionRequired`
- [ ] Les enregistrements de promotion de niveau P n'apparaissent jamais dans les recommandations

## G. Outils de démarrage à froid

- [ ] `sample.mjs` génère `~/hermod-sample/contract.json` avec tous les chemins absolus
- [ ] Le contrat d'exemple peut accomplir une exécution de porte Proposal → Mechanical
- [ ] Le « Paquet de diagnostic » du canevas se télécharge ; le JSON contient canvas/workspace/metrics/kvasirTraces
- [ ] `$DSH_HOME/hermod-canvases.json.bak` existe après la deuxième écriture
- [ ] `$DSH_HOME/hermod-metrics.jsonl` contient `gate.run` ou `canvas.event`
- [ ] Après suppression/corruption du fichier de canevas principal, DSH refuse d'écraser silencieusement (sauvegardez avant de tester)

## H. Retour d'information

- [ ] Soumettre le [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [ ] Joindre `doctor --json` et le paquet de diagnostic (chemins sensibles vérifiés)
- [ ] Préciser l'étape en échec, le nom de la vérification, le code d'erreur et les étapes de reproduction
