# Liste de contrôle de démarrage Hermod

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [Portail documentaire](https://hermod-engine.github.io/.github/)

> Préversion : `dsh-hermod@0.1.0` et ses sept plugins sont sur npm ; la dernière préversion peut aussi s'installer depuis des archives locales.

Utilisez cette liste pour votre premier essai. Cochez chaque point pour confirmer le parcours complet sur votre machine : installation → canevas → de l'exigence aux artefacts réels → contrôles → sélection et fabrication → débogage → diagnostic. En cas d'échec, joignez le paquet de diagnostic au [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml).

## A. Environnement et installation

- [ ] Node.js 24 LTS ou plus récent (minimum 24.9.0)
- [ ] `pnpm --version` est 9.x et `dsh --version` est `0.2.2-rc.5`
- [ ] `kicad-cli --version` fonctionne (KiCad 10.0.8), ou `KICAD_CLI_PATH` pointe dessus
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` affiche 2.8
- [ ] `PLATFORMIO_PATH --version` fonctionne (facultatif, requis seulement pour compiler)
- [ ] `doctor.mjs` n'affiche aucun `FAIL`, et chaque `WARN` a une correction claire ou est ignoré volontairement
- [ ] Hermod est installé depuis npm (`dsh plugin add -w dsh-hermod@0.1.0`) ou depuis sept archives locales via `install-beta.mjs`
- [ ] `dsh --profile hermod` démarre et Hermod apparaît dans la barre latérale

## B. Espace de travail et proposition

- [ ] Créer un canevas : le nœud produit apparaît dans l'espace de dessin technique
- [ ] Remplir nom, usage, contraintes et taille du boîtier ; l'écriture du contrat augmente la révision
- [ ] Générer l'arbre d'ingénierie suggéré (produit → domaines → cartes fonctionnelles → livrables)
- [ ] Recharger la page : canevas, arbre et contrat sont restaurés
- [ ] Le sélecteur de canevas affiche un titre significatif et liste vos canevas
- [ ] La recherche `⌘K` / `Ctrl+K` / `/` trouve cartes, sélections et actions suivantes ; `Échap` l'efface

## C. De l'exigence aux artefacts réels

- [ ] L'onglet de conception produit affiche blocs fonctionnels, rails d'alimentation, interfaces, micrologiciel et lacunes explicites
- [ ] « Générer le schéma » écrit un vrai `.kicad_sch` et lance ERC ; le résultat donne composants et nets
- [ ] « Générer le PCB » produit une carte adaptée à l'enveloppe et lance DRC ; les métriques de placement (HPWL, longueur de pistes, voies de bus) apparaissent
- [ ] « Générer le STEP » exporte le modèle de carte et enregistre chemin et taille
- [ ] « Générer le boîtier » construit un boîtier ouvert autour de la carte, ajoute les ouvertures de connecteurs et donne la cavité intérieure
- [ ] « Générer le micrologiciel » crée un projet PlatformIO avec `platformio.ini`, source, `hermod.firmware.json` et `include/hermod_board.h`
- [ ] Le contrôle micrologiciel affiche le contrat de broches (par exemple `U2 : 4/4 correspondent`) face au schéma généré
- [ ] Un échec de génération renvoie un code structuré et ne change pas la révision
- [ ] Une enveloppe trop petite renvoie `CANVAS_BOARD_ENVELOPE_TOO_SMALL` (ou l'équivalent boîtier) avec la taille requise

## D. Contrôles et preuves

- [ ] Les six points de contrôle (proposition, sélection, électronique, mécanique, inter-domaines, débogage) se lancent depuis le canevas
- [ ] La porte électronique lance ERC et DRC réels ; les cartes de preuve montrent PASS/FAIL, `library_version` et codes d'erreur
- [ ] La porte mécanique lance un vrai contrôle B-rep de contenance entre STEP carte et cavité du boîtier
- [ ] La porte de débogage lance une vraie compilation PlatformIO et note la taille de l'artefact
- [ ] Une carte en court-circuit échoue DRC avec `DRC_ERROR` et localise les pastilles et références concernées
- [ ] Les vues 3D / dessus PCB rendent le maillage STEP réel et surlignent interférences ou points DRC
- [ ] « Localiser » une preuve saute à la broche du schéma, à l'annotation géométrique ou au point PCB
- [ ] Le contrôle inter-domaines détecte tension (`INTERFACE_VOLTAGE_MISMATCH`), protocole (`INTERFACE_PROTOCOL_MISMATCH`), sens/type et dépassement de budget (`POWER_BUDGET_EXCEEDED`), avec cartes de décision et points critiques
- [ ] Un échec FEA/thermique facultatif crée un point Warning ; un échec requis bloque et crée un point Critical
- [ ] Si des données d'alimentation continue ou une tolérance mécanique existent, leurs contrôles s'exécutent et bloquent en cas d'échec ; sinon ils sont ignorés

## E. Décisions, sélection et nomenclature

- [ ] Les champs requis manquants deviennent des cartes de décision avec options, recommandation (si connaissance disponible) et saisie libre
- [ ] Répondre à une décision l'écrit dans le contrat et remet le canevas en `Draft`
- [ ] Le bassin de candidats couvre les types de sélection intégrés (MCU, capteur de température, USB, boîtier, micrologiciel, etc.)
- [ ] Lier une sélection principale met à jour les quantités ; les contraintes dures désactivent les candidats inéligibles
- [ ] Une sélection principale verrouillée ne peut pas être remplacée avant déverrouillage
- [ ] Ajouter une alternative puis la promouvoir revérifie les contraintes et remet l'ancienne en alternative
- [ ] « Exporter CSV » produit une nomenclature avec MPN, quantité, références, alternatives, devis, verrou, risque et problèmes de contrainte
- [ ] Les scénarios de devis simulés (normal, pénurie, hausse, long délai, sans offre) mettent à jour stocks et risques de délai

## F. Fabrication et commande simulée

- [ ] « Générer le paquet de fabrication » produit Gerber, perçage et position, état READY
- [ ] Supprimer un fichier et revérifier renvoie `MANUFACTURING_FILE_MISSING` et BLOCKED
- [ ] Le DFM montre fermeture du contour, panélisation/utilisation facultative et impédance facultative ; un problème de spécification bloque
- [ ] « Générer le manifeste de remise » liste les SHA-256 avec `transport=local` et ne téléverse rien
- [ ] Le devis d'usine simulée varie selon scénario et quantité ; la commande simulée renvoie un reçu `SIM-…` persistant
- [ ] Demander un devis ou commander avant readiness renvoie `CANVAS_MANUFACTURING_NOT_READY`

## G. Débogage, améliorations et connaissances

- [ ] Soumettre un symptôme affecte les cartes candidates
- [ ] Chaque suggestion exige une mesure avant de passer
- [ ] Confirmer une session de débogage écrit localement une trace de niveau B
- [ ] Les propositions d'amélioration créent des cartes de décision ; `apply` ajoute améliorations/acceptation, `defer` crée un point Warning
- [ ] Une carte avec sélection principale recevant une amélioration liée affiche une revue de sélection conserver / changer / différer
- [ ] La recherche de connaissances marque les traces B `promotionRequired` ; le niveau P n'entre jamais dans les recommandations
- [ ] Le panneau « volant de connaissances » affiche des métriques d'adoption en lecture seule

## H. Données, sauvegarde et retour

- [ ] Le bouton « paquet de diagnostic » télécharge un JSON local avec instantané, workspace, métriques et traces
- [ ] `$DSH_HOME` contient votre stockage de canevas (`.json` ou `.sqlite`), traces et conceptions générées
- [ ] Après une deuxième écriture, la copie `.bak` existe (backend JSON)
- [ ] Les scripts de migration/sauvegarde SQLite fonctionnent si ce backend est activé
- [ ] Vous avez lu [État et limites](status.fr.md) et savez quelles données sont simulées
- [ ] En cas d'échec, joignez `doctor --json`, le paquet de diagnostic expurgé, l'étape, le code d'erreur et les étapes de reproduction
