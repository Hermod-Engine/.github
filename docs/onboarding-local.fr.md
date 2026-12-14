# Guide d'installation locale de la bêta Hermod

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

Ce guide s'adresse à la bêta en démarrage à froid : **chaque testeur utilise son propre profil DSH**, avec des archives de même version ; les données et les journaux restent uniquement sur la machine locale. Hermod ne téléverse jamais les canevas, les enregistrements de débogage ni les métriques.

Vous voulez d'abord voir l'état cible ? La [page d'accueil du portail](index.fr.md) contient une visite de l'interface M26 et un lien vers l'ancien enregistrement en six étapes réalisé avec KiCad 10.0.8 et CadQuery 2.8 réels.

## 0. Références de version

| Composant | Version cible | Remarques |
|---|---|---|
| Node.js | 24 LTS (≥ 24.9.0) | DSH 0.2.2-rc.5 et le runtime des plugins ; en dessous de 24.9, npm le signale comme non pris en charge |
| pnpm | 9 | Utilisé par l'installateur de profil |
| DSH | `0.2.2-rc.5` | Associé à `@deepseek-ai/dsh-tools@0.2.2-rc.5` |
| KiCad | `10.0.8` | `kicad-cli` doit être dans le PATH |
| CadQuery | `2.8` | Un venv dédié est recommandé, indiqué via `HERMOD_PYTHON` |

```sh
node --version && pnpm --version
npm i -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

## 1. Préparer la chaîne d'outils

### KiCad

Installez KiCad 10.0.8 et vérifiez que `kicad-cli --version` fonctionne. L'ordre de recherche de Hermod est
`KICAD_CLI_PATH` → `PATH` → répertoire d'installation de la plateforme ; il n'est donc généralement pas nécessaire de modifier le PATH :

- **macOS** : `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`
- **Linux** : `/usr/bin/kicad-cli`, `/snap/bin/kicad-cli`
- **Windows** : `%ProgramFiles%\KiCad\10.0\bin\kicad-cli.exe` (détection selon la version réelle)

Pour une installation personnalisée, définissez :

```sh
# macOS / Linux
export KICAD_CLI_PATH="/path/to/kicad-cli"
```
```powershell
# Windows PowerShell
$env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
```

### CadQuery

Les Thor/Magni de Hermod privilégient `HERMOD_PYTHON` ; sinon ils utilisent `python` sous Windows et `python3` sous macOS/Linux. Un venv dédié est recommandé :

```sh
# macOS / Linux
python3 -m venv ~/.hermod-py
~/.hermod-py/bin/pip install "cadquery==2.8.0"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
```
```powershell
# Windows PowerShell
py -3 -m venv $HOME\.hermod-py
$HOME\.hermod-py\Scripts\pip install "cadquery==2.8.0"
$env:HERMOD_PYTHON = "$HOME\.hermod-py\Scripts\python.exe"
```

Vérification :

```sh
"$HERMOD_PYTHON" -I -c "import cadquery; print(cadquery.__version__)"
```
```powershell
& $env:HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"
```

## 2. Obtenir les archives

Les paquets de la bêta sont générés par `npm pack` dans chacun des huit dépôts : le Bundle plus sept plugins (Heimdall, Thor, Magni, Brokkr, Mimir, Kvasir, Canvas). Si vous disposez déjà d'un répertoire empaqueté, passez à l'étape 3.

Dans l'espace de travail source, exécutez :

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

`prepack` construit d'abord `lib/`, donc les archives contiennent toujours le code le plus récent ainsi que les `scripts/` des exécuteurs et le `knowledge/` de Mimir.

## 3. Installer dans le profil local

### Option A — depuis le registre npm (0.1.0)

Les huit paquets sont publiés sur npm. Créez un profil à partir du modèle web fourni et ajoutez le bundle ; DSH inscrit `dsh-hermod` dans `dsh.profile.bundles` automatiquement :

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.1.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # venv CadQuery de la section 1
export PLATFORMIO_PATH="$HOME/.platformio/penv/bin/pio" # facultatif ; builds firmware
dsh --profile hermod
```

Les paquets npm n'incluent ni KiCad, ni CadQuery, ni PlatformIO ; installez-les comme indiqué à la section 1. Pour l'installateur par tarballs locaux, voir l'option B ci-dessous.

### Option B — depuis des archives locales


L'installateur fusionne (au lieu d'écraser) le manifeste de profil existant, épingle chaque plugin sur l'archive locale via `pnpm.overrides`, puis exécute une fois `pnpm install` :

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs \
  --tarballs ./dist \
  --profile hermod
```

Si vous avez déjà extrait le Bundle, vous pouvez aussi lancer depuis le répertoire du Bundle :

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod
```

Aperçu sans écrire sur le disque :

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod --dry-run --json
```

Lancer après l'installation :

```sh
dsh --profile hermod
```

Ouvrez l'interface Web DSH dans le navigateur, puis accédez au canevas de conception Hermod depuis la barre latérale gauche.

## 4. Auto-vérification

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/doctor.mjs
```

La sortie affiche `PASS`/`WARN`/`FAIL` :

- `FAIL` : Node trop ancien, DSH_HOME non inscriptible, stockage du canevas corrompu — à corriger en priorité.
- `WARN` : KiCad/CadQuery/CLI DSH/profil manquant — le canevas peut quand même démarrer, mais la porte de validation correspondante renverra `KICAD_MISSING` / `CADQUERY_MISSING` de manière structurée.

Sortie lisible par machine :

```sh
node node_modules/dsh-hermod/scripts/doctor.mjs --json > doctor.json
```

## 5. Projet d'exemple (Golden Path)

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/sample.mjs --to "$HOME/hermod-sample"
```

Le script copie l'exemple vers le répertoire cible et résout tous les chemins de `contract.json` en chemins absolus. Ensuite, dans le canevas :

1. Créez un canevas ; sur le nœud produit → « Exigences », renseignez le nom/l'usage/les contraintes.
2. Nœud produit → « Contrat » : collez `~/hermod-sample/contract.json` et enregistrez.
3. Dans l'onglet contrat, exécutez successivement les portes Proposal / Sourcing / Electrical / Mechanical.
4. À l'étape électronique, générez les plans de schéma/PCB ; à l'étape mécanique, générez le STEP et le plan mécanique ; pour l'artefact micrologiciel, exécutez la vérification du manifeste et la compilation.
5. Dans le répertoire d'exemple, exécutez `node node_modules/dsh-hermod/scripts/acceptance.mjs --project "$HOME/hermod-sample/firmware"` pour une acceptation déterministe (vous pouvez joindre le résultat de compilation Brokkr et le rapport `firmware.check`).
6. Exportez une fois le « Paquet de diagnostic » pour confirmer que toute la chaîne est reproductible.

L'exemple contient :

- `board/board.kicad_sch` : schéma KiCad conforme à l'ERC
- `board/board.kicad_pcb` : PCB KiCad conforme au DRC
- `mechanical/part-a.step` : STEP pour la vérification géométrique Magni
- `firmware/` : manifeste `hermod.firmware.json` + sources C
- `contract.json` : contrat complet avec chemins absolus résolus

## 6. Données, métriques et sauvegarde

| Chemin | Contenu | Téléversement |
|---|---|---|
| `$DSH_HOME/hermod-canvases.json` | Canevas, contrats, décisions, rapports de porte, sessions de débogage | Non |
| `$DSH_HOME/hermod-canvases.json.bak` | Instantané précédent du canevas | Non |
| `$DSH_HOME/hermod-metrics.jsonl` | Métriques locales de portes/événements (rotation à 5 MB vers `.1`) | Non |
| `$DSH_HOME/kvasir-traces.jsonl` | Traces de débogage de niveau B | Non |
| `$DSH_HOME/mimir-promotions.json` | Enregistrements de promotion B → P → A | Non |

Le `.bak` est actualisé avant chaque persistance réussie du canevas. Si le fichier principal est corrompu, DSH refuse de l'écraser et désactive la persistance pour cette session ; arrêtez d'abord DSH et vérifiez si `.bak` peut être restauré (faites votre propre sauvegarde avant de le recopier sur le fichier principal).

## 7. Paquet de diagnostic

Le bouton « Paquet de diagnostic » en haut du canevas télécharge un JSON contenant :

- l'instantané actuel du canevas (contrat, décisions, points de risque, rapports de porte, historique)
- la projection en lecture seule du plan d'ingénierie
- la liste des canevas, les informations d'exécution, les chemins de stockage
- les 200 dernières métriques locales et traces Kvasir

Le rapport est généré localement dans le navigateur ; Hermod ne le téléverse jamais. **Avant de le partager, vérifiez les chemins réels, les symptômes de débogage et les preuves qu'il contient, et anonymisez si nécessaire.**

## 8. Retour d'information

- Utilisez le [modèle de retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml).
- Joignez la sortie `doctor --json` et le paquet de diagnostic ; ne joignez pas l'intégralité de `node_modules`.
- Si une porte de validation échoue, précisez l'étape, le nom de la vérification, le code d'erreur et la `library_version`.

## 9. Questions fréquentes

**`KICAD_MISSING`** : `kicad-cli` n'est pas dans le PATH. Redémarrez DSH après correction.

**`CADQUERY_MISSING`** : `HERMOD_PYTHON` n'est pas défini ou le venv n'a pas CadQuery installé. Vérifiez avec `python -I -c "import cadquery"`.

**`CANVAS_STORE_INVALID`** : le JSON du canevas est corrompu. Sauvegardez d'abord, puis inspectez `.bak` ; ne supprimez pas de fichiers inconnus.

**`CANVAS_REVISION_CONFLICT`** : une autre fenêtre a écrit dans le canevas. Le canevas recharge automatiquement l'instantané de référence ; relancez simplement l'opération en cours.

**Version DSH incompatible** : Hermod est épinglé sur `0.2.2-rc.5`. Vérifiez la plage de versions des plugins avant de mettre à jour DSH.
