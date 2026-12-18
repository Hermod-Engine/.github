# Dépannage

[English](troubleshooting.md) · [中文](troubleshooting.zh.md) · [Français](troubleshooting.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod signale des codes d’erreur structurés plutôt que de réussir ou échouer en silence. Commencez par `doctor`, lisez le code et le détail des preuves, puis consultez la section correspondante. Liste complète dans [Codes d’erreur](errors.fr.md) ; parcours pratiques dans les [guides](guides/quickstart-10-minutes.fr.md).

## Premiers contrôles

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
kicad-cli --version
python3 -c "import cadquery; print(cadquery.__version__)"
pio --version
```

- Node.js doit être ≥ 24.9.0 (exigé par `dsh@0.2.2-rc.5`).
- `doctor` affiche READY/WARN/FAIL ; un outil optionnel manquant (KiCad, CadQuery, PlatformIO) est un WARN avec commande de correction, jamais un faux succès.
- Exportez le paquet de diagnostic depuis l’en-tête du canevas avant de demander de l’aide ; il reste local sauf si vous l’ajoutez au retour.

## Problèmes de chaîne d’outils

### `KICAD_MISSING` ou erreurs d’export (`KICAD_EXPORT_FAILED`, `SCHEMATIC_EXPORT_FAILED`, `PCB_EXPORT_FAILED`, `NETLIST_EXPORT_FAILED`)

- Installez KiCad 10.0.8 ou pointez `KICAD_CLI_PATH` vers `kicad-cli`.
- Chemins par défaut : macOS `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` ; Linux `/usr/bin/kicad-cli` ; Windows `%ProgramFiles%\KiCad\<version>\bin\kicad-cli.exe`.
- Si une analyse ou un export échoue, ouvrez la carte/le schéma dans KiCad, corrigez, puis relancez la génération ou le contrôle.

### `CADQUERY_MISSING` ou échecs géométriques (`STEP_IMPORT_FAILED`, `TESSELLATION_FAILED`, `GEOMETRY_CHECK_FAILED`)

- Installez `cadquery==2.8.0` dans un venv Python et définissez `HERMOD_PYTHON` vers cet interpréteur ; les tests Magni utilisent `MAGNI_TEST_PYTHON`, le plugin utilise `HERMOD_PYTHON` ou le défaut de plateforme.
- Réexportez le STEP de carte et vérifiez `stepPath`. Un CadQuery manquant est signalé, jamais compté comme contrôle réussi.

### `PIO_MISSING`, `ENVIRONMENT_NOT_FOUND`, `FIRMWARE_BUILD_FAILED`, `BUILD_TIMEOUT`

- Installez PlatformIO Core 6.x (`pio`) et définissez `PLATFORMIO_PATH` s’il n’est pas dans `PATH`. La génération fonctionne sans lui, la compilation non.
- `ENVIRONMENT_NOT_FOUND` : choisissez un environnement déclaré dans `platformio.ini` (le générateur utilise le nom de cible par défaut).
- Le premier téléchargement de chaîne PlatformIO peut prendre plusieurs minutes ; augmentez le délai plutôt que de réessayer à l’aveugle.

## Problèmes de génération

- `CANVAS_DESIGN_INCOMPLETE` : résolvez les lacunes requises de la spécification (caméras/moteurs/radios non pris en charge apparaissent comme lacunes).
- `CANVAS_DESIGN_UNAVAILABLE` / `CANVAS_*_UNAVAILABLE` : un service de plugin n’est pas monté (Thor/Magni/Brokkr/Mimir). Vérifiez que le profil DSH charge le bundle et les plugins.
- `BOARD_ENVELOPE_TOO_SMALL` / `CANVAS_BOARD_ENVELOPE_TOO_SMALL` : l’erreur donne largeur/profondeur requises ; agrandissez l’enveloppe ou réduisez les composants.
- `ENCLOSURE_ENVELOPE_TOO_SMALL` : agrandissez l’enveloppe ou régénérez carte/boîtier ; l’erreur inclut les dimensions requises.
- `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS` : les fentes chevauchent des ouvertures ou dépassent la paroi ; changez de paroi, de nombre/taille de fentes ou de dimensions.
- `DRAWING_SOURCE_MISSING` : générez d’abord l’artefact prérequis (schéma → PCB → STEP → plan mécanique).
- Un échec de génération n’avance jamais la révision ; revérifiez après une autre session (`CANVAS_REVISION_CONFLICT` recharge l’état le plus récent).

## Contrôles, preuves et décisions

- Un contrôle en échec reste en `Draft` et crée un point de risque ou une carte de décision. Ouvrez la carte de preuve, lisez le code/chemin, corrigez l’artefact puis relancez.
- `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP` : la carte ou les pièces ne tiennent pas dans le boîtier ; régénérez le boîtier autour de la carte ou ajustez pièces/enveloppe.
- `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED` : ouvrez la carte de preuve pour localiser la broche/le pad surligné, corrigez puis relancez.
- Les contraintes souples (`FEA_INVALID_INPUT`, limites de flèche/contrainte/thermique, `CLEARANCE_VIOLATION`) portent un niveau de confiance et restent consultatives sauf exigence du contrat.
- Les conflits inter-domaines créent des nœuds de décision CCS (`interfaces.<edgeId>`) ; choisissez une option ou saisissez un texte libre puis relancez.

## Micrologiciel et acceptation

- `FIRMWARE_MANIFEST_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_SOURCE_MISSING` : corrigez `hermod.firmware.json` ou régénérez le projet.
- `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING` : régénérez le micrologiciel depuis le schéma ou corrigez `mcuRef`/`pins[]`.
- `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID` : le projet manque `HERMOD_FRAME_PROTOCOL` / la sortie `HERMOD_FRAME v1`, ou les trames capturées ne correspondent pas au manifeste. Recompilez après modification du manifeste et passez `--output` avec la stdout capturée.
- `FIRMWARE_OUTPUT_MISSING` : vérifiez le chemin du fichier de capture ; passez un fichier existant.
- Le flashage et le débogage sur cible ne sont pas exposés par défaut ; ils exigent du matériel réel et une autorisation explicite.

## Synchronisation, stockage et récupération du canevas

- `CANVAS_REVISION_CONFLICT` : une autre session a écrit avant. Le client recharge l’instantané de référence ; vérifiez et réessayez plutôt que de rejouer un écrit obsolète.
- Les mises à jour utilisent SSE `/hermod/events` avec repli long-poll (`canvas.watch`). Si elles s’arrêtent, vérifiez que le processus DSH est joignable ; le client réessaie après 2 secondes.
- `CANVAS_STORE_INVALID` / `STORE_DATABASE_INVALID` : ne remplacez pas le stockage ; restaurez `.bak` ou une sauvegarde vérifiée avec `restore-profile.mjs`.
- Avant mise à jour, créez une sauvegarde :

```bash
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <répertoire vide>
```

  Restaurez après vérification (les hashes sont contrôlés d’abord) :

```bash
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --dry-run
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --force
```

## Comportement simulé et local uniquement

- Les candidats composants sont des données locales ; devis fournisseurs, devis d’usine et commandes sont des simulations déterministes. Aucun téléversement ni vraie commande.
- Les adaptateurs réels (fournisseur/usine) exigent des identifiants et une autorisation explicite ; ne prenez pas les sorties simulées pour des données d’achat.
- Le partage utilise l’identité DSH authentifiée unique : tous les détenteurs du jeton DSH partagent les canevas ; les permissions par utilisateur attendent les multi-principaux.

## Toujours bloqué ?

Ouvrez un [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) avec `doctor --json`, le paquet de diagnostic, l’étape/le contrôle, le code d’erreur et les étapes de reproduction. Voir aussi [Codes d’erreur](errors.fr.md), [Liste de démarrage](cold-start-checklist.fr.md) et [État et limites](status.fr.md).
