# Installer Hermod localement

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : `dsh-hermod@0.2.0` et ses sept plugins sont sur npm ; la dernière préversion peut aussi s'installer depuis des archives locales.

Ce guide vous mène d'une machine vierge à un espace de conception local fonctionnel : un profil DSH avec le canevas Hermod, les vrais contrôles KiCad et CadQuery, et la compilation PlatformIO en option. Tout reste local — Hermod ne téléverse jamais canevas, traces, métriques ni diagnostics.

Vous connaissez déjà la procédure ? Allez directement au [démarrage rapide](#démarrage-rapide) en fin de page, ou poursuivez avec le [parcours de 10 minutes](guides/quickstart-10-minutes.fr.md) et le [dépannage](troubleshooting.fr.md).

## Ce qu'il vous faut

| Composant | Version | Rôle |
| --- | --- | --- |
| Node.js | 24 LTS, minimum 24.9.0 | Requis par DSH 0.2.2-rc.5 et les plugins |
| pnpm | 9 | Installe les paquets du profil DSH |
| DSH | `0.2.2-rc.5` | CLI et application web DeepSeek Harness |
| KiCad | `10.0.8` | Vrais ERC/DRC, génération schéma/PCB, BOM, netlist, STEP et exports de fabrication |
| CadQuery | `2.8` | Contrôles B-rep réels, génération de boîtier, maillages et plans mécaniques |
| PlatformIO | 6.x (facultatif) | Vraies compilations de micrologiciel ; sans lui, manifestes et modèles restent disponibles |

KiCad, CadQuery et PlatformIO sont facultatifs pour explorer le canevas, mais Hermod renvoie une erreur structurée de l'outil manquant (`KICAD_MISSING`, `CADQUERY_MISSING`, `PIO_MISSING`) au lieu de prétendre qu'un contrôle a réussi.

## Étape 1 — Préparer les outils

### Node.js, pnpm et DSH

```sh
node --version   # doit être >= 24.9.0
pnpm --version   # 9.x
npm install -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

### KiCad

Installez KiCad 10.0.8 et vérifiez que `kicad-cli --version` fonctionne. Hermod le cherche dans cet ordre : paramètre explicite → `KICAD_CLI_PATH` → `PATH` → répertoire d'installation de la plateforme.

| Plateforme | Emplacement habituel |
| --- | --- |
| macOS | `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` |
| Linux | `/usr/bin/kicad-cli`, `/snap/bin/kicad-cli` |
| Windows | `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe` |

S'il est installé ailleurs :

=== "macOS / Linux"

    ```sh
    export KICAD_CLI_PATH="/path/to/kicad-cli"
    ```

=== "Windows PowerShell"

    ```powershell
    $env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
    ```

### CadQuery

Un environnement virtuel dédié est recommandé. Hermod utilise `HERMOD_PYTHON` si défini, sinon `python3` sous macOS/Linux et `python` sous Windows.

=== "macOS / Linux"

    ```sh
    python3 -m venv ~/.hermod-py
    ~/.hermod-py/bin/pip install "cadquery==2.8.0"
    export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
    "$HERMOD_PYTHON" -I -c "import cadquery; print(cadquery.__version__)"
    ```

=== "Windows PowerShell"

    ```powershell
    py -3 -m venv $HOME\.hermod-py
    $HOME\.hermod-py\Scripts\pip install "cadquery==2.8.0"
    $env:HERMOD_PYTHON = "$HOME\.hermod-py\Scripts\python.exe"
    & $env:HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"
    ```

### PlatformIO (facultatif)

Installez PlatformIO Core dans un environnement virtuel ou le répertoire standard `~/.platformio/penv`, puis indiquez le chemin de l'exécutable :

```sh
python3 -m venv ~/.hermod-pio
~/.hermod-pio/bin/pip install platformio
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
"$PLATFORMIO_PATH" --version
```

## Étape 2 — Installer Hermod

### Option A — depuis npm (0.2.0)

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # étape 1
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"      # facultatif
dsh --profile hermod
```

### Option B — depuis des archives locales (dernière préversion)

Les huit paquets sont le bundle (`dsh-hermod`) et sept plugins : heimdall, thor, magni, brokkr, mimir, kvasir et canvas. Si vous avez déjà un répertoire `dist/`, passez directement à la commande d'installation.

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

Installez dans un profil DSH. L'installateur fusionne le manifeste existant, épingle chaque plugin sur son archive locale et lance `pnpm install` une seule fois :

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod
```

Prévisualisez sans rien écrire :

```sh
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod --dry-run --json
```

## Étape 3 — Vérifier et lancer

```sh
# Précontrôle : Node, DSH, KiCad, CadQuery, PlatformIO, DSH_HOME, stockage, disque
node node_modules/dsh-hermod/scripts/doctor.mjs

# Créer un projet d'exemple qui passe les contrôles électriques, mécaniques et micrologiciel
node node_modules/dsh-hermod/scripts/sample.mjs --to ~/hermod-sample

# Lancer l'application web, puis ouvrir Hermod dans la barre latérale
dsh --profile hermod
```

`doctor` affiche une liste pass/warn/fail avec une commande de correction pour ce qui manque. Seuls les blocages durs (Node inférieur à 24.9, répertoire DSH non inscriptible) sont `FAIL` ; les outils facultatifs sont `WARN`.

## Étape 4 — Réaliser votre première conception

1. **Ouvrez Hermod** dans la barre latérale et créez un canevas (ou collez le `contract.json` de `~/hermod-sample` dans l'inspecteur produit).
2. **Décrivez le produit** dans le formulaire d'exigence : usage, alimentation, interfaces, taille du boîtier. Hermod compile l'exigence en spécification de conception avec des lacunes explicites pour ce qui n'est pas pris en charge.
3. **Générez les artefacts** depuis l'onglet de conception de l'inspecteur produit : schéma, PCB, STEP, boîtier et micrologiciel. Chaque étape renvoie un chemin réel, des preuves et des avertissements ; un contrôle en échec n'écrase jamais la révision du canevas.
4. **Examinez preuves et décisions.** Lancez les portes électronique, mécanique et inter-domaines. Les champs manquants deviennent des cartes de décision avec options et saisie libre ; les échecs créent des points de risque avec codes d'erreur.
5. **Étendez ou déboguez.** Liez des composants depuis le bassin de candidats, ajoutez alternatives et devis simulés, exportez les fichiers de fabrication, consignez les mesures de débogage et appliquez les propositions d'amélioration.

La [liste de démarrage](cold-start-checklist.fr.md) transforme ce parcours en vérification concrète.

## Étape 5 — Vos données, sauvegardes et diagnostics

Hermod stocke tout localement sous `$DSH_HOME` (par défaut `~/.dsh`) :

- **Canevas** : `hermod-canvases.json` par défaut, avec une copie `.bak` avant chaque enregistrement ; option SQLite (`canvasBackend: sqlite`, `$DSH_HOME/hermod-canvases.sqlite`) pour un usage partagé.
- **Traces et métriques** : `kvasir-traces.jsonl`, `hermod-metrics.jsonl`, `mimir-promotions.json`.
- **Conceptions générées** : `$DSH_HOME/hermod-designs/<canvas>/`.
- **Diagnostics** : le bouton 「诊断包」 du canevas exporte un JSON local (instantané, projection du workspace, métriques, traces). Rien n'est téléversé automatiquement.

Créez une sauvegarde locale vérifiée avant une mise à niveau, puis restaurez-la au besoin :

```sh
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out ~/hermod-backup
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup ~/hermod-backup --dry-run
```

Ajoutez `--include-designs` pour inclure les conceptions générées, et `--force` seulement si vous voulez remplacer des cibles existantes. La sauvegarde contient un `manifest.json` avec SHA-256 et est vérifiée avant toute écriture.

Migrer ou sauvegarder un stockage SQLite :

```sh
node node_modules/dsh-hermod-heimdall/scripts/migrate-store.mjs \
  --source ~/.dsh/hermod-canvases.json --db ~/.dsh/hermod-canvases.sqlite
node node_modules/dsh-hermod-heimdall/scripts/backup-store.mjs \
  --db ~/.dsh/hermod-canvases.sqlite --out ~/.dsh/hermod-canvases.backup.sqlite
```

## Dépannage

| Symptôme | À vérifier |
| --- | --- |
| `KICAD_MISSING` | Installer KiCad 10.0.8 ou définir `KICAD_CLI_PATH` ; vérifier `kicad-cli --version` |
| `CADQUERY_MISSING` | Installer CadQuery 2.8 dans le venv et pointer `HERMOD_PYTHON` vers cet interpréteur |
| `PIO_MISSING` | Installer PlatformIO Core et définir `PLATFORMIO_PATH`, ou ne pas lancer de compilation |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` | Agrandir l'enveloppe du boîtier ; l'erreur indique la largeur/profondeur minimale |
| `CANVAS_REVISION_CONFLICT` | Une autre session a mis à jour le canevas ; l'interface recharge la dernière révision, réessayez |
| `FIRMWARE_SCHEMATIC_MISSING` | Générer le schéma avant le micrologiciel pour vérifier le contrat de broches |

**Notes Windows** : utilisez PowerShell ; l'installateur appelle `pnpm.cmd` et normalise les chemins `file:`, les sous-processus Python masquent leur console. **Notes Linux** : KiCad des dépôts est généralement dans `/usr/bin` ; pour Flatpak/Snap, définissez `KICAD_CLI_PATH`.

## Démarrage rapide

```sh
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
dsh --profile hermod
```

Toujours bloqué ? Joignez `doctor --json` et le paquet de diagnostic au [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml). Voir aussi [Codes d'erreur](errors.fr.md), [État et limites](status.fr.md) et le [portail documentaire](index.fr.md).
