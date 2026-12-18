# Guide : nœud capteur environnemental

[English](environment-sensor-node.md) · [中文](environment-sensor-node.zh.md) · [Français](environment-sensor-node.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Ce guide construit un nœud environnemental intérieur avec USB Type-C, capteurs I²C température, humidité, pression et IMU, boîtier ventilé et micrologiciel natif. Il reflète ce que M35 et M36 ont ajouté au vocabulaire du générateur.

## Exigence

```json
{
  "requirement": {
    "name": "Environment Node",
    "useCase": "Indoor temperature, humidity and barometric pressure monitoring with vibration awareness.",
    "form": "120x80x30 mm ABS enclosure",
    "power": "USB 5 V, 0.5 A",
    "interfaces": "I2C sensor bus and USB Type-C service port.",
    "constraints": { "firmware": "native" }
  }
}
```

Gardez une enveloppe d’au moins 120×80×30 mm pour ce nombre de composants ; le générateur utilise une grille déterministe 6×2 pour 11 composants et renvoie `BOARD_ENVELOPE_TOO_SMALL` avec les dimensions requises si l’enveloppe est trop petite.

## Contenu de la spécification

- Blocs : `power-input`, `power-regulation`, `mcu`, `sensor-temperature`, `sensor-humidity`, `sensor-pressure`, `sensor-imu`, `usb`, `enclosure`, `mounting`, `firmware`.
- Interfaces : `usb` (connecteur + MCU D-/D+), `i2c` (MCU + quatre capteurs), `mechanical`.
- Broches micrologiciel : 1 `+3V3`, 2 `GND`, 3 `SDA`, 4 `SCL`, 5 `USB_DM`, 6 `USB_DP`.
- Table I²C : temperature `0x48`, humidity `0x40`, pressure `0x76`, imu `0x68`.
- Squelette de descripteur USB : classe `cdc` (par défaut pour les données capteur), nom produit issu de l’exigence.
- Ventilation du boîtier : 5 fentes par paroi sur `left`, `right` et `back` (2×8 mm nominal, ajustées à la hauteur de paroi).

## Générer et vérifier

Générez schéma, PCB, STEP, boîtier et micrologiciel depuis l’inspecteur produit comme dans le [démarrage rapide](quickstart-10-minutes.fr.md). Résultats réels de la chaîne actuelle :

- **Schéma** : 12 composants, connecteur USB `J1` avec D-/D+ vers le MCU, 0 erreur ERC (les avertissements de bibliothèque sont des preuves).
- **Carte** : 11 composants, 7 nets, placement en grille respectant l’enveloppe, connecteur USB sur le bord avant, 0 erreur DRC et 0 non connecté.
- **STEP** : exporté automatiquement lors de la génération STEP depuis la carte.
- **Boîtier** : boîtier ouvert avec ouverture USB avant et 15 fentes de ventilation ; la cavité générée passe le contrôle B-rep réel de contenance.
- **Micrologiciel** : projet PlatformIO de 6 fichiers avec `include/hermod_board.h` et `include/hermod_usb_descriptor.h` (CDC 115200 8N1). La compilation native imprime une trame par tick :

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="Environment Node" samples=temperature=24.00;humidity=48.00;pressure=1013.20;imu=0.00
```

## Vérifier le micrologiciel localement

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <projet micrologiciel> --output <stdout capturé>
```

Le script d’acceptation vérifie le manifeste, la déclaration `hermod-frame@1` dans la source/l’en-tête et les trames capturées (séquence, classe/produit USB, clés température/humidité/pression/IMU ; les écrans sont exclus des échantillons).

## Remarques et limites

- Les adresses I²C et les fentes de ventilation sont des valeurs par défaut déterministes consignées dans `assumptions` ; vérifiez-les avec les pièces et le boîtier retenus.
- Les échantillons du modèle natif sont des valeurs de démonstration déterministes, pas de vraies lectures I²C. Branchez votre pilote sur la table générée sans changer le format du protocole.
- Le boîtier prend en charge les ouvertures de connecteurs et les fentes de ventilation ; les autres fixations (inserts filetés, vis) ne sont pas encore générées.
