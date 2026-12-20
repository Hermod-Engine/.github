# État et limites d'Hermod

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md) · [Portail documentaire](https://hermod-engine.github.io/.github/)

> Statut préversion — **0.2.0** publiée le **2026-12-20** (tags `v0.2.0`, npm latest) ; la régression d’installation npm sur 0.2.0 a réussi le **2026-12-20** (base 0.1.0 vérifiée le 2026-12-14). `dsh-hermod@0.2.0` et ses sept plugins sont la préversion actuelle ; une compilation locale par archives reste possible.

Cette page indique ce qui fonctionne aujourd'hui, comment cela a été vérifié, quelles parties sont simulées et ce qui reste volontairement hors périmètre.

## La version actuelle en bref

| Élément | État |
| --- | --- |
| Publication npm | `dsh-hermod@0.2.0` + 7 plugins publiés sur npm (`latest` = 0.2.0, tags `v0.2.0`) ; régression d’installation npm sur 0.2.0 réussie |
| Vérification automatisée | **448** contrôles réussis sur 8 dépôts (Heimdall 254, Thor 45, Magni 21, Brokkr 22, Mimir 22, Kvasir 12, Canvas 44, Bundle 28) |
| Régression préversion | Profil DSH neuf installé depuis les archives ; exigence → schéma, PCB, STEP, boîtier, micrologiciel ; les six points de contrôle passent avec ERC/DRC réels, géométrie B-rep et compilation PlatformIO |
| Outils | `doctor` READY avec Node 24/25, DSH `0.2.2-rc.5`, KiCad `10.0.8`, CadQuery `2.8`, PlatformIO `6.2` |
| Données | Entièrement locales sous `$DSH_HOME` ; aucun téléversement, aucune commande réseau |

## Ce que vous pouvez faire aujourd'hui

| Capacité | Vérification |
| --- | --- |
| Exigence → spécification | Compilation déterministe pour nœuds capteurs environnementaux (température, humidité, pression, IMU) et dispositifs capteurs USB (connecteur USB Type-C + broches D-/D+ du MCU, squelette de descripteur USB CDC/HID et table de périphériques I²C déterministe) ; les capacités non prises en charge deviennent des lacunes requises explicites |
| Générer schéma et PCB | Vrais fichiers KiCad avec ERC/DRC à la génération ; placement en grille respectueux de l'enveloppe, condensateurs de découplage et métriques de routage |
| Générer STEP et boîtier | STEP de carte réel ; boîtier ouvert CadQuery avec ouvertures de connecteurs, fentes de ventilation latérales déterministes pour capteurs environnementaux et couvercle plat optionnel (compté dans la hauteur d’enveloppe, avec fentes de ventilation supérieures déterministes pour la détection environnementale) ; contrôle B-rep de contenance réussi |
| Générer et compiler le micrologiciel | Projet PlatformIO avec en-tête de broches, squelette de descripteur USB (`HERMOD_USB_CLASS`/`HERMOD_USB_PRODUCT`), table de périphériques I²C (`HERMOD_I2C_DEVICES`), modèle cible et protocole de sortie stable `hermod-frame@1` ; les en-têtes de descripteur USB générés couvrent le line coding CDC 115200 8N1 et un descripteur de rapport HID vendor-defined de 64 octets ; les compilations natives émettent des trames déterministes validées par l’acceptation ; contrat de broches vérifié sur la netlist du schéma |
| Six points de contrôle | Proposition, sélection, électronique, mécanique, inter-domaines et débogage ; preuves structurées avec codes d'erreur et chemins |
| Sélection, nomenclature, alternatives, devis | 20 types de sélection intégrés avec contraintes et verrou ; alternatives promouvables ; devis fournisseurs simulés à cinq scénarios |
| Paquet de fabrication | Gerber, perçage Excellon et position ; DFM pour contour, panélisation et impédance microstrip IPC-2141 ; manifeste de remise local avec SHA-256 |
| Flux d'usine simulé | Devis déterministe et reçu de commande simulé (`SIM-…`), clairement marqué comme simulation |
| Décisions et workspace | Cartes de décision avec recommandations, points de risque, espace de dessin technique unique, synchronisation en direct, recherche, historique, comparaison/rejeu de canevas |
| Boucle de débogage et connaissances | Localisation du symptôme, confirmation par mesures, propositions d'amélioration, revues de sélection, traces B, promotions revues par humain et métriques d'adoption |
| Persistance et diagnostics | Stockage JSON avec `.bak`, stockage SQLite optionnel avec migration/sauvegarde, CAS par ligne multi-processus, mises à jour SSE, paquet de diagnostic local avec résumé des échecs |
| Sécurité de mise à niveau | Scripts `backup-profile` / `restore-profile` vérifiés SHA-256, alertes de dérive de versions dans `doctor`, catalogue trilingue des codes d'erreur |

## Parcours d'installation vérifiés

- **Voie npm** : profil `web` neuf `hermod-npm-020` → `dsh plugin add -w dsh-hermod@0.2.0` → `doctor` prêt (10 pass / 0 warn) et `validate-bundle` propre → application web chargée avec 0 erreur console → schéma, PCB, STEP, boîtier et micrologiciel natif générés, les six points de contrôle réussis avec ERC/DRC réels, géométrie B-rep et compilation PlatformIO (révision 20 `Proposed`, 6 rapports, 0 décision, 0 point, 17 cartes) ; redémarrage restaure la révision 20 et `acceptance.mjs` valide 3 trames `hermod-frame@1`.
- **Voie archives** : huit paquets locaux → `install-beta.mjs` → profil neuf → parcours complet exigence → artefacts, six points de contrôle réussis (révision 20 `Proposed`, 6 rapports, 0 décision ouverte, 0 point), interface avec 25 nœuds et 0 erreur console, flux SSE actif.
- **Voie exemple** : `sample.mjs` produit schéma/carte KiCad, STEP, manifeste micrologiciel et contrat qui passent ERC/DRC, contenance géométrique et contrôles micrologiciel ; `acceptance.mjs` valide le manifeste, les résultats optionnels de compilation/broches, le protocole `hermod-frame@1` et les trames natives capturées (`--output`).
- **CI** : matrices Ubuntu, macOS et Windows pour chaque dépôt ; les workflows de publication npm utilisent OIDC Trusted Publishing.

## Simulé ou manuel par conception

- **Données composants** : le bassin de candidats est un jeu local de 22 composants couvrant les 20 types intégrés ; aucune API de distributeur en direct n'est branchée. Vérifiez stock, prix et cycle de vie avant tout achat réel.
- **Devis fournisseurs** : prix, stocks, MOQ et délais sont des simulations déterministes de cinq scénarios.
- **Devis et commandes d'usine** : simulations déterministes ; Hermod **n'effectue aucune requête réseau, aucun téléversement, aucune commande réelle**.
- **Enveloppes de connecteurs** : les ouvertures utilisent des empreintes nominales.
- **FEA et thermique** : contraintes souples de confiance moyenne (poutre linéaire statique) et faible (résistance thermique 1-D) ; jamais des portes dures isolées.

## Limites connues

- **Périmètre de génération** : le générateur de départ vise un vocabulaire ciblé — entrée d'alimentation ou USB Type-C, régulateur 3,3 V optionnel, un MCU, capteurs/écran I²C (température, humidité, pression/environnement, IMU), découplage, pull-ups et masse. Caméras, moteurs, LoRa/cellulaire/Ethernet, bus industriels et audio sont signalés comme lacunes requises.
- **Placement** : la grille respectueuse de l'enveloppe est un échafaudage déterministe, pas un routeur automatique complet.
- **Micrologiciel** : les modèles couvrent `native`, ESP32/ESP32-S3 et Arduino ; le flashage et le débogage embarqué ne sont pas exposés par défaut.
- **Windows** : tests unitaires et CI couvrent les chemins Windows ; la régression réelle KiCad/CadQuery sur machine Windows reste à faire.
- **Collaboration** : le partage utilise une seule identité authentifiée — tous les porteurs du jeton DSH partagent les mêmes canevas ; les permissions par utilisateur attendent le multi-principal.
- **Concurrence de stockage** : le backend SQLite coordonne plusieurs processus par CAS de ligne ; le backend JSON est mono-processus. Les mises à jour en direct utilisent HTTP long (SSE avec repli long-poll), pas WebSocket.
- **Connaissances** : seuls les éléments S/A curatés et les promotions approuvées par un humain entrent dans les recommandations ; le niveau P jamais. Les métriques d'adoption sont en lecture seule.

## Confidentialité

Canevas, contrats, traces, métriques, conceptions générées et diagnostics restent sous `$DSH_HOME` sur votre machine. Le paquet de diagnostic est créé localement par votre navigateur et n'est jamais téléversé automatiquement. Relisez et masquez les chemins locaux avant de le partager.

## Retour

Un problème ou une lacune ? Ouvrez un [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) avec `doctor --json`, le paquet de diagnostic, l'étape/contrôle, le code d'erreur et les étapes de reproduction. Voir aussi [Codes d'erreur](errors.fr.md), [Installation locale](onboarding-local.fr.md), la [liste de démarrage](cold-start-checklist.fr.md) et le [portail documentaire](index.fr.md).
