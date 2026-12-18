# Démarrage rapide : de l’exigence à une conception vérifiée en 10 minutes

[English](quickstart-10-minutes.md) · [中文](quickstart-10-minutes.zh.md) · [Français](quickstart-10-minutes.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Ce parcours construit un capteur de température USB à partir d’une exigence écrite, génère de vrais artefacts schéma, PCB, STEP, boîtier et micrologiciel, puis franchit les six points de contrôle jusqu’à `Proposed`. Tout reste local ; aucun fichier n’est téléversé.

> Préversion : utilisez `dsh-hermod@0.1.0` ou une version locale plus récente. Si l’espace de travail n’est pas installé, suivez d’abord [Installation locale](../onboarding-local.fr.md).

## Prérequis

- Un profil DSH avec le bundle Hermod chargé et `doctor` READY (voir [Installation locale](../onboarding-local.fr.md)).
- KiCad 10.0.8, CadQuery 2.8 (optionnel pour explorer) et PlatformIO 6.x pour la compilation native.
- Un éditeur de texte pour copier l’exigence ci-dessous.

## Étape 1 — Créer un canevas et coller l’exigence

Ouvrez DSH, choisissez **Hermod** dans la barre latérale, créez un nouveau canevas et ouvrez le nœud produit. Collez ce JSON d’exigence dans l’éditeur d’exigence/contrat :

```json
{
  "requirement": {
    "name": "USB Temperature Sensor",
    "useCase": "USB sensor reporting temperature to a host.",
    "form": "100x80x25 mm ABS enclosure",
    "power": "USB Type-C 5 V, 0.5 A",
    "interfaces": "USB Type-C data port and I2C temperature sensor.",
    "constraints": { "firmware": "native" }
  }
}
```

Hermod le compile en spécification : entrée d’alimentation, régulation 3,3 V, un MCU, capteur de température, interface de données USB, boîtier et montage. Les capacités non prises en charge sont listées comme lacunes explicites plutôt que devinées.

## Étape 2 — Générer les artefacts de conception

Ouvrez l’onglet **Génération de conception** de l’inspecteur produit, lisez d’abord la spécification, puis générez dans l’ordre en vérifiant chaque résultat :

1. **Schéma** — vrai fichier KiCad avec ERC à la génération ; attendez 0 erreur ERC.
2. **PCB** — placement en grille respectant l’enveloppe avec vrai DRC ; attendez 0 erreur DRC et 0 élément non connecté.
3. **STEP** — export STEP de la carte depuis le PCB.
4. **Boîtier** — boîtier ouvert CadQuery autour du STEP de carte avec l’ouverture du connecteur USB ; il doit tenir dans l’enveloppe 100×80×25 mm.
5. **Micrologiciel** — projet PlatformIO avec contrat de broches, en-tête de descripteur USB CDC et table de périphériques I²C.

Chaque génération écrit le chemin du contrat, renvoie le canevas à `Draft` et ajoute une entrée d’historique. Un échec conserve la révision précédente et renvoie un code d’erreur structuré.

## Étape 3 — Franchir les six points de contrôle

Lancez les contrôles dans l’ordre depuis l’espace de travail ou l’inspecteur produit :

| Étape | Ce qu’elle prouve |
| --- | --- |
| Proposition | Exigence et arbre de conception complets |
| Sélection | Sélections et nomenclature présentes |
| Électronique | ERC et DRC réels réussis sur les fichiers générés |
| Mécanique | La carte tient dans la cavité du boîtier généré (vrai B-rep) |
| Inter-domaines | Directions, tensions, protocoles et budgets cohérents |
| Débogage | Manifeste micrologiciel, broches contre la netlist du schéma et compilation native réussis |

Un contrôle réussi renvoie des preuves structurées et avance le canevas ; un échec le laisse en `Draft` et crée un point de risque ou une carte de décision. Corrigez la cause et relancez.

## Étape 4 — Vérifier localement

Depuis le bundle installé, lancez les contrôles déterministes :

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <répertoire du projet micrologiciel>
```

Pour vérifier la sortie native de trames, capturez stdout du programme compilé et passez-le avec `--output` :

```bash
<artefact pio> > /tmp/hermod-stdout.txt
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <répertoire du projet micrologiciel> --output /tmp/hermod-stdout.txt
```

Le script d’acceptation vérifie le manifeste, les rapports optionnels de compilation/broches, le protocole `hermod-frame@1` et les trames capturées (`seq`, `usb`, `product`, clés d’échantillons).

## Étape 5 — Sauvegarder et continuer

- Exportez un paquet de diagnostic depuis l’en-tête du canevas pour signaler un problème.
- Sauvegardez avant mise à jour : `node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <répertoire vide>`.
- Continuez avec le [guide capteur USB](usb-sensor-device.fr.md), le [guide nœud environnemental](environment-sensor-node.fr.md) ou le [guide remise fabrication](manufacturing-handoff.fr.md).

Si une étape bloque, consultez [Dépannage](../troubleshooting.fr.md) et le [catalogue d’erreurs](../errors.fr.md).
