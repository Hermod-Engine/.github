# Journal des modifications

[English](changelog.md) · [中文](changelog.zh.md) · [Français](changelog.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Notes de version des paquets Hermod (`dsh-hermod` et ses sept plugins). `0.2.0` (2026-12-20) est la préversion actuelle ; `0.1.0` (2026-12-14) était la première version publique.

## [Unreleased]

### Corrigé

- **Sélection de profil `doctor`** — avec plusieurs profils dépendant de `dsh-hermod`, préfère la version du bundle installée la plus élevée, puis le manifeste le plus récent, et respecte `--profile <name>` / `DSH_PROFILE`.
- **Détection PlatformIO par `doctor`** — cherche `~/.platformio/penv` sous le répertoire personnel de l’utilisateur au lieu de `DSH_HOME`, afin de détecter PlatformIO sans `PLATFORMIO_PATH` ni PATH.

## [0.2.0] - 2026-12-20

### Ajouté

- **Mises à jour temps réel du canevas** — endpoint SSE authentifié `GET /hermod/events` avec une souscription persistante par client ; `canvas.watch` reste le repli long-poll (`M30`).
- **Ouvertures de connecteurs dans le boîtier** — les cartes déclarent les enveloppes nominales des connecteurs ; `magni_generate_enclosure` découpe les ouvertures latérales et vérifie chevauchements/limites (`M31`).
- **Placement PCB sensible aux connexions et découplage** — condensateurs de découplage, placement par distance pondérée du netlist, ancrage connecteur, ordre des voies de bus et métriques HPWL/longueur de pistes (`M32`).
- **Modèles micrologiciel et contrat de broches** — `include/hermod_board.h`, modèles natifs/ESP-IDF/Arduino et contrat de broches recoupé avec la netlist du schéma (`M33`).
- **Durcissement bêta** — sauvegarde/restauration de profil avec manifestes SHA-256, avertissements de dérive de versions dans `doctor`, résumé de diagnostic et drapeaux d’environnement, catalogue d’erreurs trilingue et CI chaîne réelle (`M34-A`).
- **Profondeur de génération capteurs environnementaux et USB** — blocs pression/IMU, détection d’interface de données USB, connecteur USB Type-C et routage D-/D+, broches USB dans le contrat (`M35-A`).
- **Descripteurs USB CDC/HID** — métadonnées classe/produit, `include/hermod_usb_descriptor.h` (line coding CDC 115200 8N1 ou descripteur HID vendor-defined 64 octets de 33 octets) et résumés dans les modèles (`M35-B`, `M36-D`).
- **Table de périphériques I²C micrologiciel** — table déterministe avec adresses, affichage et trames d’échantillonnage déterministes (`M36-A`).
- **Fentes de ventilation du boîtier** — les exigences de détection environnementale dérivent des tableaux de fentes latérales découpées et rapportées par Magni (`M36-B`).
- **Couvercle de boîtier optionnel** — les termes lid/cover dérivent une plaque plate STEP de 2 mm posée sur le boîtier ; l’épaisseur compte dans l’enveloppe et la génération enregistre chemin, octets et volume du couvercle (`M36-E`). Les couvercles de détection environnementale reçoivent des fentes de ventilation supérieures déterministes (`M36-F`).
- **Protocole de trames micrologiciel** — lignes `hermod-frame@1` par tick avec `seq`, `usb`, `product` entre guillemets et échantillons `kind=value` ; `acceptance.mjs` valide le protocole et la sortie native capturée (`--output`) (`M36-C`).
- **Guides par tâches et dépannage** — guides trilingues démarrage rapide, nœud environnemental, capteur USB et remise fabrication, plus page de dépannage (chaîne d’outils, génération, contrôles, micrologiciel, synchronisation, récupération).

### Modifié

- Les descripteurs de connecteurs de carte incluent les connecteurs USB ; espacement de grille resserré pour les composants à 6 broches.
- L’export netlist normalise le préfixe `/` de la feuille racine (ex. `/GND` → `GND`).
- Le générateur micrologiciel produit 6 fichiers avec USB (en-tête de descripteur) et 5 sinon.
- Schéma `acceptance.mjs` en `hermod-acceptance@0.2.0` avec contrôles de protocole et de sortie.
- Le contrôle documentaire (`check-docs.py`) impose la couverture trilingue des codes d’erreur émis, la cohérence des compteurs de tests et l’isomorphisme des guides/dépannage.

### Corrigé

- La sortie micrologiciel native et l’acceptation échouent clairement si les trames manquent, sont mal formées ou diffèrent du manifeste.
- Les conflits de fentes de ventilation renvoient des erreurs structurées (`ENCLOSURE_VENT_OVERLAP`, `ENCLOSURE_VENT_OUT_OF_BOUNDS`) sans écrire de STEP.

## [0.1.0] - 2026-12-14

Première version publique de `dsh-hermod` et des sept plugins (`thor`, `magni`, `mimir`, `kvasir`, `brokkr`, `canvas`, `heimdall`).

- Boucle de six contrôles avec preuves structurées, cartes de décision CCS et points de risque.
- Exigence → spécification → vrais schéma/PCB/STEP KiCad, boîtier CadQuery, projet micrologiciel PlatformIO ; flux fournisseur/usine simulés ; données et diagnostics locaux uniquement.
- Espace de dessin technique (vues schéma/3D/PCB), contraintes sélection/BOM, reflux de débogage, stockage partagé SQLite et portail documentaire trilingue.
