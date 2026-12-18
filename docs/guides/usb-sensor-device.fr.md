# Guide : dispositif capteur USB

[English](usb-sensor-device.md) · [中文](usb-sensor-device.zh.md) · [Français](usb-sensor-device.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Ce guide construit un dongle capteur USB : interface de données USB Type-C, MCU, capteur I²C de température, en-tête de descripteur USB CDC ou HID, trames micrologiciel natives et boîtier avec ouverture USB avant.

## Exigence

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

Une enveloppe de 100×80×25 mm convient à la carte de 8 composants ; 80×50×20 mm est trop petite et renvoie `BOARD_ENVELOPE_TOO_SMALL`.

### CDC ou HID ?

- Les données USB sont détectées par les termes hors alimentation (nom, cas d’usage, interfaces). Un simple `USB 5 V` ne crée pas d’interface de données USB.
- La classe par défaut est `cdc` (trames capteur en port série virtuel).
- Incluez `hid`, `human interface`, `keyboard`, `mouse`, `键盘` ou `鼠标` pour choisir `hid`.
- Le nom produit vient du nom de l’exigence (repli `Hermod USB Sensor`).

## Artefacts générés

- **Schéma** : 9 composants, connecteur USB `J1` (VBUS/GND/D-/D+), MCU avec D-/D+, 0 erreur ERC.
- **Carte** : 8 composants, 7 nets, profil connecteur USB `usb` (9×7,5×3,4 mm nominal), 0 erreur DRC.
- **Boîtier** : boîtier ouvert avec ouverture USB avant (environ 11×4 mm avec marge de 1 mm) respectant l’enveloppe.
- **Micrologiciel** : 6 fichiers dont `include/hermod_usb_descriptor.h` ; broches 1 `+3V3`, 2 `GND`, 3 `SDA`, 4 `SCL`, 5 `USB_DM`, 6 `USB_DP`.

### Contenu de l’en-tête descripteur

- CDC (`usb.class = "cdc"`) : `HERMOD_USB_DESCRIPTOR_KIND "cdc"`, `HERMOD_USB_CDC_BAUD 115200u`, macros 8N1 et `hermod_usb_cdc_config_t HERMOD_USB_CDC`.
- HID (`usb.class = "hid"`) : descripteur de rapport vendor-defined de 33 octets pour rapports entrée/sortie de 64 octets (`HERMOD_HID_REPORT_DESCRIPTOR[]`), `HERMOD_HID_REPORT_BYTES 64u` et macro de longueur.

Les modèles natifs et Arduino impriment un résumé, par exemple :

```text
usb_descriptor kind=cdc baud=115200 data_bits=8 parity=0 stop_bits=1
usb_descriptor kind=hid report_bytes=64 descriptor_length=33
```

## Sortie de trames et acceptation locale

Chaque tick capteur imprime une ligne stable `hermod-frame@1` :

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="USB Temperature Sensor" samples=temperature=24.00
```

Compilez le projet natif, capturez la sortie du programme et lancez l’acceptation :

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs   --project <projet micrologiciel> --output <stdout capturé>
```

Attendu : `FIRMWARE_FRAME_PROTOCOL` et `FIRMWARE_FRAMES_VALID` PASS ; `frames` indique le protocole, le nombre de trames, la classe/le produit USB et les clés d’échantillons.

## Remarques et limites

- L’en-tête descripteur est un squelette : il définit le line coding ou les octets du descripteur de rapport et les métadonnées pour votre pile USB, sans implémenter une pile TinyUSB/ESP-IDF complète ni l’énumération.
- Les rapports HID sont un format générique vendor-defined de 64 octets, pas une page d’usage capteur normalisée.
- Le flashage et le débogage sur cible ne sont pas exposés par défaut.
