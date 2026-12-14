<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Normes d'organisation Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

Ce dépôt conserve les normes d'ingénierie inter-dépôts, les modèles d'Issue/PR, les modèles de CI, l'outillage documentaire et le portail de bêta à démarrage à froid.

## Architecture en un coup d’œil

[![Boucle de conception Hermod](docs/diagrams/global-loop.fr.svg)](docs/diagrams/global-loop.fr.svg)

*Six portes déterministes transforment une proposition en électronique, mécanique et micrologiciel testés, avec des preuves locales auditables.*

[![Architecture d’exécution Hermod](docs/diagrams/runtime-architecture.fr.svg)](docs/diagrams/runtime-architecture.fr.svg)

*Canevas, Heimdall, exécuteurs Python et volant de connaissances local, reliés par JSON-RPC authentifié.*

## Portail de bêta à démarrage à froid

- [Page d'accueil de l'organisation](profile/README.fr.md) (profil GitHub Organization)
- [Portail (MkDocs)](docs/index.fr.md) : visite de l'interface M26 et ancien enregistrement en six étapes, boucle fermée, carte des dépôts, boîte à outils de démarrage à froid, état et limitations — publié sur <https://hermod-engine.github.io/.github/>
- [Guide d'installation locale](docs/onboarding-local.fr.md) : ancrages de version, tarballs, `install-beta`, doctor, projet d'exemple
- [Liste de contrôle de démarrage à froid](docs/cold-start-checklist.fr.md) : validation point par point installation → canevas → portes de validation → plans → débogage → diagnostic
- [État et limitations connues](docs/status.fr.md) : jalons, nombre de tests, validation DSH réelle et limites
- [Modèle de retour de bêta](ISSUE_TEMPLATE/beta-feedback.yml) : exige le JSON de doctor, le paquet de diagnostic et les étapes de reproduction
- `.github/workflows/pages.yml` : après activation de GitHub Pages sur le dépôt, construit le site MkDocs à partir de `mkdocs.yml` et le publie comme portail de l'organisation

## Carte des dépôts

| Dépôt | Responsabilité | État actuel |
|---|---|---|
| `dsh-hermod` | Entrée du Bundle produit ; scripts de démarrage à froid doctor / install-beta / sample / acceptance et projet d'exemple | M23 terminé |
| `dsh-hermod-heimdall` | Orchestration, portes de validation, machine à états du canevas CCS, cohérence inter-domaines, BOM/alternatives, revue de sélection après mise à niveau, portes micrologiciel, paquet de diagnostic, persistance SQLite et synchronisation temps réel | M23 terminé |
| `dsh-hermod-thor` | Exécuteur électronique (schéma/PCB/BOM/netlist, STEP, ERC/DRC, paquet de fabrication/DFM, analyse DC, service `hermodElectrical`) | M21 terminé |
| `dsh-hermod-magni` | Exécuteur mécanique (AABB, BRep, maillage STEP, FEA/thermique, tolérance, plans, service `hermodMechanical`) | M21 terminé |
| `dsh-hermod-brokkr` | Exécuteur micrologiciel (sonde PlatformIO et preuves de compilation `pio run`, service `hermodFirmware`) | M22 terminé |
| `dsh-hermod-mimir` | Classement des connaissances, recherche structurée, recommandations S/A, promotion B→P→A, métriques de recommandation, devis fournisseurs simulés, vivier de candidats de 20 types de sélection | M22 terminé |
| `dsh-hermod-kvasir` | Reflux d'événements, traces de niveau B, traces de clarification de canevas/débogage/micrologiciel | M22 terminé |
| `dsh-hermod-canvas` | Canevas de plans d'ingénierie Web DSH (localisation preuve↔géométrie, sélection/BOM/devis, décisions inter-domaines, plans, débogage, revue de sélection, paquet de diagnostic, panneau de connaissances) | M23 terminé |

## Discipline de l'espace de travail

1. Le répertoire racine (espace de travail multi-dépôts) ne doit pas contenir de `package.json` ni de `node_modules`.
2. Toutes les commandes `pnpm install` / build / test s'exécutent dans le répertoire du sous-dépôt.
3. Les sous-dépôts communiquent uniquement via les dépendances `package.json` ou les événements Cordis ; aucun import de source entre dépôts.
4. Les paquets de la plateforme DSH utilisent des versions strictement appariées au `dsh` cible ; les paquets propres à Hermod utilisent des plages de versions explicites, avec interdiction de `latest`.

## Contrat d'événements inter-plugins

Les charges utiles d'événements sont du JSON pur ; l'éditeur et le consommateur déclarent chacun leur structure et ne partagent pas de source :

| Événement | Éditeur | Consommateur | Champs clés |
|---|---|---|---|
| `hermod/canvas-event` | Heimdall | Kvasir | `action`, `summary`, `canvas` |
| `hermod/executor-result` | Thor / Magni | Kvasir | `executor`, `tool`, `passed`, `errors`, `evidence` |

Contrat de services :

| Service | Fournisseur | Consommateur | Méthodes |
|---|---|---|---|
| `hermodKnowledge` | Mimir | Heimdall | `recommend({stage, field, options})` |
| `hermodCanvas` | Heimdall | même processus / Web UI | `list` / `get` / `workspace` / `diagnostics` / `open` / `revise` / `answer` / `gate` / `mesh` / `schematic` / `drawings.*` / `selection.*` / `bom.*` / `debug.*` / `firmware.check` (route authentifiée `/hermod`) |
| `hermodElectrical` | Thor | Heimdall | `runErc` / `runDrc` / `exportStep` / `exportBom` / `exportNetlist` / `lintBom` |
| `hermodMechanical` | Magni | Heimdall | `geometryCheck` / `interferenceCheck` / `feaCheck` / `thermalCheck` / `exportMesh` |

Mimir n'utilise pour ses recommandations que les connaissances S/A curatées et les entrées de promotion **approuvées par un humain comme A** ; les traces de niveau B de Kvasir servent uniquement à la recherche en lecture seule et au balayage de promotion, et les résultats doivent être marqués `promotionRequired=true`. La recherche prend en charge un filtrage déterministe par `stage` / `field` / `code` / `executor` / `tool`. B → P est décidé par des seuils déterministes (nombre d'occurrences + nombre de jours distincts) et produit une force de preuve low/medium/high ; P → A/Rejected exige une revue humaine ; **le niveau P ne peut jamais être recommandé**.

Preuves unifiées des exécuteurs :

```json
{
  "passed": false,
  "tool": "thor_lint_bom",
  "library_version": "hermod-thor-bom-lint@0.1.0",
  "evidence": [{ "kind": "ruleset", "detail": "..." }],
  "errors": [{ "code": "MISSING_MPN", "message": "...", "refDes": "R1" }],
  "details": {}
}
```

## Convention des messages de commit

- Utiliser les Conventional Commits en anglais : `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`.
- La ligne de sujet ne dépasse pas 72 caractères, au mode impératif.
- Le corps explique la motivation, les changements de contrat et la méthode de validation.
- Lorsque plusieurs dépôts sont concernés, committer chaque dépôt séparément, sans mélanger des changements sans rapport.
- Sauf demande explicite de l'utilisateur, ne pas exécuter automatiquement `git commit` / `git push`.

Exemple :

```text
feat(heimdall): add stage gate and CCS canvas state machine

Add the hermod_advance_stage tool with DSH-native schemas, canvas
lifecycle transitions, decision nodes, and risk hotspots.

Refs: Milestone 1
```

## Synchronisation de la documentation

Avant la fin de chaque jalon, synchroniser :

- le `README.md` des dépôts concernés ;
- les descriptions de contrat obsolètes ou en conflit avec les faits de la plateforme dans le `CLAUDE.md` de l'espace de travail ;
- la liste descendante des changements de contrat inter-dépôts (Thor/Magni/Mimir/Kvasir).

Les SVG d'architecture sont reproductibles : `scripts/diagrams/generate.py` régénère les
30 diagrammes et `scripts/check-docs.py` valide la structure trilingue et les liens
relatifs depuis la racine de l'espace de travail. Voir `scripts/README.md`.

## Portes de validation et vérification

- La conclusion en langage naturel d'un LLM ne constitue pas une preuve de réussite.
- Les exécuteurs doivent renvoyer `{ passed, evidence, library_version, errors }`.
- Chaque nouvel outil ou nœud de décision doit être accompagné d'un test minimal exécutable.
- Chaque jalon nécessite au moins une validation de démarrage DSH réelle prouvant que le plugin peut être chargé par le Harness officiel ; M3 exige en plus une validation de chaîne d'événements inter-plugins.

## Limites des données au démarrage à froid

- Tous les canevas, contrats, enregistrements de débogage, métriques et fichiers de connaissances sont conservés sur la machine locale du testeur sous `$DSH_HOME`.
- Les métriques sont écrites dans `hermod-metrics.jsonl` (rotation à 5 MB) ; le canevas rafraîchit `.bak` avant chaque persistance.
- Le paquet de diagnostic est généré localement par le navigateur ; Hermod ne le téléverse pas. Avant de le partager, le testeur doit le vérifier et le désensibiliser lui-même.
- Le vivier de candidats est constitué de données de départ locales ; les stocks/prix ne sont pas synchronisés avec l'API fournisseur en temps réel, une vérification manuelle est nécessaire avant la liaison.

## Empaquetage et CI

Chaque dépôt de code réutilise le même ensemble de portes dans `.github/workflows/ci.yml` :

| Type de dépôt | Étapes |
|---|---|
| Dépôts de plugins (Heimdall / Thor / Magni / Mimir / Kvasir) | `pnpm install --frozen-lockfile` → `typecheck` → `test` → `build` → `npm pack` → téléverser le `.tgz` |
| Dépôt Bundle (`dsh-hermod`) | `npm run validate` → `npm pack` → téléverser le `.tgz` |

- Environnement : Ubuntu + Node.js 24 (≥24.9) + pnpm 9 ; les tests liés à KiCad / CadQuery sont ignorés automatiquement lorsque la chaîne d'outils est absente, tandis que les tests unitaires déterministes s'exécutent normalement.
- Chaque workflow exécute d'abord une vérification déterministe des artefacts : la présence de `.DS_Store` ou `node_modules/` dans `git ls-files` fait échouer l'exécution, préservant la discipline de l'espace de travail.
- La porte de publication n'accepte que des règles déterministes : le `validate-bundle.mjs` du Bundle vérifie les montages de patch, les plages de versions des dépendances et le contenu de `files[]`, et interdit `latest` / `*` / `workspace:`.
- Le `prepack` de chaque plugin exécute d'abord `pnpm build`, de sorte que les artefacts empaquetés contiennent toujours le dernier `lib/` ; les `scripts/` de Thor/Magni et le `knowledge/` de Mimir sont publiés avec le paquet.
- Modèles réutilisables au niveau de l'organisation : `workflow-templates/dsh-plugin-ci.yml` et `workflow-templates/dsh-bundle-ci.yml` (avec les `.properties.json` correspondants).
- Avant publication, une validation en état installé est obligatoire : `npm pack` → `dsh plugin add` dans un profil neuf → démarrer avec le `cordis.patch.yml` du Bundle et exécuter ERC/DRC, BOM, netlist et géométrie STEP ; la CI ne couvre que l'empaquetage, la résolution du registre doit être confirmée séparément dans le processus de publication.
