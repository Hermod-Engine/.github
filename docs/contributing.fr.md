# Contribution

[English](contributing.md) · [中文](contributing.zh.md) · [Français](contributing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Ce guide couvre le flux quotidien de contribution à l’espace Hermod : installation locale, règles d’architecture, ajout d’un outil ou champ de contrat, tests, documentation trilingue et conventions de commit/publication. En contribuant, vous acceptez que les changements restent sous licence Apache-2.0.

## Organisation de l’espace de travail

Utilisez un répertoire d’espace de travail avec neuf dépôts côte à côte. Ne créez pas de `package.json` ni `node_modules` à la racine ; chaque installation, compilation et test s’exécute dans le dépôt concerné.

| Dépôt | Rôle | Préfixe services/outils |
| --- | --- | --- |
| `dsh-hermod` | Entrée bundle : déclarations patch, `doctor`, `sample`, `install-beta`, `acceptance`, scripts sauvegarde/restauration | — |
| `dsh-hermod-heimdall` | Orchestration : étapes, contrôles, décisions CCS, service canevas, spécification, pont RPC/SSE | `hermod_*` |
| `dsh-hermod-thor` | Exécuteur électrique : génération KiCad, ERC/DRC, BOM/netlist/STEP/plans, fabrication, DFM, analyse DC | `thor_*` |
| `dsh-hermod-magni` | Exécuteur mécanique : contrôles B-rep, boîtier, maillages, plans, tolérance, FEA/thermique | `magni_*` |
| `dsh-hermod-brokkr` | Exécuteur micrologiciel : sonde PlatformIO, génération et `pio run` | `brokkr_*` |
| `dsh-hermod-mimir` | Connaissances : pool de composants, recommandations, recherche de traces, promotions, statistiques | `mimir_*` |
| `dsh-hermod-kvasir` | Reflux : traces niveau B issues des événements canevas/exécuteurs | `kvasir_*` |
| `dsh-hermod-canvas` | Client de l’espace de conception DSH Web | — |
| `.github` | Documentation/portail, modèles de workflows, scripts de vérification docs/publication | — |

## Développement local

Prérequis : Node.js ≥ 24.9.0, pnpm 9, Python 3.12+ (3.14 local convient), éventuellement KiCad 10.0.8, venv CadQuery 2.8 et PlatformIO 6.x. Le runtime DSH est épinglé à `0.2.2-rc.5` avec `@deepseek-ai/dsh-tools@0.2.2-rc.5`.

```bash
# Dans chaque dépôt de plugin
cd dsh-hermod-heimdall
pnpm install
pnpm typecheck
pnpm test
pnpm build

# Vérifications du bundle
cd ../dsh-hermod
pnpm test
pnpm validate

# Contrôle documentaire (racine de l’espace ou .github)
python3 .github/scripts/check-docs.py --root .
python3 .github/scripts/generate_reference.py --root . --check
```

Variables réelles : `HERMOD_PYTHON` (Python CadQuery), `KICAD_CLI_PATH`, `PLATFORMIO_PATH` ; les tests Magni acceptent `MAGNI_TEST_PYTHON`. Sans KiCad/CadQuery, les tests sautent ou renvoient `KICAD_MISSING`/`CADQUERY_MISSING` ; ne simulez jamais un succès.

## Règles d’architecture

1. **Frontière des langages** — TypeScript gère cycle de vie, schémas, état et I/O ; tout calcul lourd (KiCad, géométrie, FEA, analyses micrologiciel) vit en Python sous `scripts/` de chaque exécuteur.
2. **Cycle de vie des sous-processus** — outils externes via `child_process.spawn` (tableaux argv, pas de shell), gérés par `ctx.effect()` et respectant `exec.signal` ; les scripts Python émettent un objet JSON sur stdout.
3. **Preuve d’abord** — les exécuteurs renvoient `{ passed, evidence, library_version, errors, details }`. Les contrôles Heimdall appellent de vrais outils ; un service manquant renvoie une erreur structurée (`evidence_unavailable`, `CANVAS_*_UNAVAILABLE`), jamais un faux succès.
4. **Schémas natifs DSH** — outils visibles via `defineTool` avec `ParameterSchemaSpec`/`ValueSchemaSpec` ; configuration via Schemastery. Pas de Zod ni de `any`.
5. **Déterminisme** — fichiers, IDs, devis et tests déterministes ; pas d’horodatage réel dans les assertions (injecter `now`).
6. **Local uniquement** — aucun téléversement automatique ni commande réelle ; diagnostics et sauvegardes restent locaux.

## Ajouter un outil de modèle

1. Ajoutez/étendez la définition dans `src/tools.ts` avec `defineTool`, schéma natif, schéma/rendu de sortie et gestion de `exec.signal`.
2. Placez le calcul dans un script Python sous `scripts/` (résolution d’outils via `scripts/toolchain.py` si utile), JSON en entrée/sortie.
3. Reliez le service (`src/service.ts`) et l’enregistrement du plugin en gardant compte d’outils et tests cohérents.
4. Ajoutez un test vitest couvrant succès et échecs structurés (validation de schéma, outil absent, entrée invalide).
5. Mettez à jour le trio README du dépôt, régénérez les pages de référence (`generate_reference.py`), lancez `check-docs.py` et fournissez un message de commit anglais.

## Modifier un contrat ou le schéma du canevas

Si vous changez `CanvasSnapshot`, le contrat ou la spécification :

1. Mettez à jour les types Heimdall, la validation de persistance `parseSnapshot` et la migration/compatibilité.
2. Listez et mettez à jour tous les consommateurs : requêtes Thor/Magni/Brokkr, projection workspace, types/UI Canvas, mappages événements/refs Mimir/Kvasir.
3. Ajoutez des tests de persistance aller-retour, de rejet d’entrées invalides et du nouveau comportement de contrôle.
4. Mettez à jour en trois langues le [glossaire](glossary.fr.md), le [catalogue d’erreurs](errors.fr.md), les guides et les références générées.

## Règles documentaires

- L’anglais est principal (`README.md`, `page.md`) ; le chinois est `*.zh.md`, le français `*.fr.md`. Chaque fichier commence par la barre de langues et le lien portail.
- Gardez titres, blocs de code et identifiants alignés dans le trio ; `check-docs.py` vérifie barres, fichiers frères, liens, syntaxe des blocs JSON, champs des exemples d’exigence, chemins de scripts référencés, couverture de la navigation MkDocs et clés de traduction zh/fr, couverture des codes d’erreur, cohérence des compteurs de tests, isomorphismes guides/dépannage/glossaire/contribution et fraîcheur des références.
- Régénérez diagrammes (`scripts/diagrams/generate.py`) et références (`scripts/generate_reference.py`) ; ne modifiez pas les sorties générées à la main.
- Tout code d’erreur émis par un plugin doit être ajouté à `docs/errors.{md,zh,fr.md}`, sinon le contrôle échoue.

## Conventions de commit

Utilisez Conventional Commits : sujet impératif de 50 caractères max, ligne vide, corps coupé à 72 caractères expliquant quoi et pourquoi ; ajoutez `Co-Authored-By:` si une IA a aidé.

```text
feat(firmware): emit hermod-frame@1 protocol

- Define HERMOD_FRAME_PROTOCOL in hermod_board.h
- Emit one HERMOD_FRAME v1 line per tick in templates

Co-Authored-By: Claude Code <noreply@anthropic.com>
```

Types : `feat`, `fix`, `docs`, `test`, `ci`, `refactor`, `chore`. Ne committez pas de secrets, `.env`, jetons npm ni artefacts locaux `.pio`/`.venv` ; ne forcez pas les branches partagées et ne contournez pas les revues.

## Tests et CI

- Chaque dépôt exécute `install → typecheck → test → build` et produit une archive tarball dans la matrice Ubuntu/macOS/Windows ; le bundle exécute en plus les tests et `validate-bundle`.
- Les workflows chaîne réelle (`real-toolchain.yml`, `windows-real-toolchain.yml`) vérifient KiCad/CadQuery/PlatformIO et l’installation dans un profil neuf ; déclenchement manuel/hebdomadaire avec runners équipés.
- Régression locale complète : commandes par dépôt puis `python3 .github/scripts/check-docs.py --root .`.

## Publication

Les étapes, la configuration Trusted Publisher et l’ordre des tags sont dans [Publication](releasing.fr.md). Mettez à jour la section `Unreleased` du [journal](changelog.fr.md) avant le tag et déplacez les entrées lors de la publication. Les tags `v*` déclenchent la publication OIDC avec provenance ; aucun jeton npm n’est stocké dans les dépôts.

## Questions et retours

Ouvrez un [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) ou une discussion pour les propositions. Sécurité ou vie privée : contactez les mainteneurs en privé plutôt que dans une issue publique.
