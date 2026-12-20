[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**Concevez électronique, mécanique et micrologiciel ensemble — avec des preuves à chaque étape.**

Hermod est un copilote de conception mécatronique pour DeepSeek Harness (DSH). Décrivez un besoin produit, générez de vrais schémas, cartes PCB, STEP, boîtiers et projets de micrologiciel, puis vérifiez-les avec de vrais outils EDA, CAO et de compilation avant que quoi que ce soit ne quitte votre machine. Qu'un modèle dise « c'est terminé » ne suffit jamais : chaque point de contrôle renvoie des preuves structurées et inspectables.

[Démarrage rapide — 10 min](guides/quickstart-10-minutes.fr.md){ .md-button .md-button--primary }
[Installer localement](onboarding-local.fr.md){ .md-button }
[État et limites](status.fr.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24.9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>Données <strong>locales</strong></span>
<span>Préversion <strong>0.2.0</strong></span>
</div>

Hermod est un **copilote de conception, pas un substitut** à la revue EDA/CAO professionnelle. Il ne se connecte à aucune API de distributeur ou d'atelier en direct et ne passe jamais de commande réelle — l'approvisionnement et la fabrication sont des simulations locales clairement indiquées.

## Ce que vous pouvez faire

- **Partir d'une exigence, pas d'un fichier vide.** Décrivez le produit en langage naturel. Hermod le compile en spécification structurée : rails d'alimentation, blocs fonctionnels, interfaces, enveloppe mécanique, cible micrologiciel et lacunes explicites.
- **Générer de vrais artefacts.** À partir de la même spécification, Hermod produit un schéma KiCad et une carte PCB bicouche propre au DRC dimensionnée pour le boîtier, exporte la carte en STEP, construit un boîtier ouvert assorti avec ouvertures de connecteurs, et génère un projet PlatformIO dont le contrat de broches est vérifié face au schéma.
- **Vérifier avec de vrais outils.** ERC/DRC KiCad, contenance et interférences B-rep CadQuery, estimation FEA linéaire et thermique, manifestes et brochages du micrologiciel, compilations PlatformIO — chaque contrôle renvoie des preuves structurées et des codes d'erreur clairs.
- **Décider sur le canevas.** Une information manquante ou contradictoire devient une carte de décision : preuves, options structurées, impact aval, recommandation issue des connaissances et saisie libre. Rien d'important n'est deviné en silence.
- **Voir les liens entre les éléments.** Un espace de travail unique réunit produit, domaines, cartes de fonction et artefacts. Cliquez sur une violation ERC/DRC, une zone d'interférence ou un problème de fabrication pour la localiser dans le schéma ou la géométrie 3D.
- **Garder vos données en local.** Canevas, traces, métriques et diagnostics restent sur votre machine. Devis fournisseurs et commandes d'usine sont clairement des simulations ; rien n'est téléversé et aucune commande réelle n'est passée.

## Visite guidée

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.webp"><img width="1440" height="900" src="portal/assets/ui/workspace.webp" alt="Espace de travail Hermod : en-tête, lentille en six étapes, graphe d'ingénierie, navigateur et inspecteur"></a>
</figure>

*Un seul espace pour tout le produit : la lentille en six étapes, le graphe d'ingénierie, les actions suivantes et l'inspecteur partagent la même sélection.*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/selection.webp" alt="Contraintes de sélection et tiroir de candidats"></a>
  <figcaption>Contraintes de sélection et candidats</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/drawing.webp" alt="Génération de plans et aperçu du schéma"></a>
  <figcaption>Génération de plans et aperçu du schéma</figcaption>
</figure>
</div>

[Mode sombre](portal/assets/ui/dark.webp) · [Mise en page 390 px](portal/assets/ui/mobile.webp)

<figure class="hermod-demo" markdown>
  <video autoplay loop muted playsinline controls width="960" height="600" src="portal/assets/hermod-flow.mp4" aria-label="Visite de l'interface Hermod : espace de travail, sélection, génération de conception, aperçu de plan, recherche et mode sombre"></video>
</figure>

*Visite en six étapes : actions suivantes, contraintes de sélection, spécification de conception, aperçu de plan, recherche ⌘K et mode sombre. L'enregistrement antérieur des six portes reste disponible comme [parcours en six étapes](portal/assets/hermod-flow-m25.mp4).*

## Un espace de travail, six points de contrôle

| Point de contrôle | Ce que vous faites | Ce que Hermod vérifie |
| --- | --- | --- |
| 01 Proposition | Décrire l'exigence et les contraintes ; revoir l'arbre fonctionnel suggéré | Champs obligatoires, arbre structuré, décisions ouvertes |
| 02 Sélection | Choisir les composants, poser des contraintes, verrouiller le composant principal, ajouter des alternatives et devis | Éligibilité, verrous, complétude de la BOM, risque d'approvisionnement simulé |
| 03 Électronique | Générer ou ouvrir le schéma et la carte ; revoir les preuves ERC/DRC | ERC/DRC KiCad réels, cohérence BOM et netlist |
| 04 Mécanique | Vérifier l'assemblage STEP face au boîtier et aux tolérances | Contenance et interférences B-rep, chaîne de tolérances, estimations FEA/thermiques |
| 05 Inter-domaines | Relier alimentation et interfaces entre cartes | Direction/type de port, tension, protocole et budget de puissance |
| 06 Débogage | Consigner les symptômes, confirmer par des mesures, accepter les améliorations | Manifeste et brochage du micrologiciel, compilation PlatformIO réelle, traces de retour |

Le canevas est la source de vérité unique. Chaque modification incrémente la révision ; modifier une proposition acceptée ou rejetée la remet en `Draft` pour que décisions et conception restent alignées. Une information manquante ne bloque pas brutalement : elle devient une carte de décision à renseigner.

## Générer une conception de départ complète

Avec une exigence du type « station de mesure de température, USB 5 V, I2C, boîtier 120 × 80 × 30 mm », l'onglet de conception peut vous mener d'une page blanche à un ensemble vérifié :

1. **Schéma** — entrée d'alimentation, LDO 3,3 V facultatif, MCU, capteurs/écran I2C, résistances de tirage et condensateurs de découplage, dans un fichier KiCad à symboles intégrés validé par un ERC réel.
2. **PCB** — placement tenant compte de l'enveloppe (connecteur ancré au bord, découplage près du MCU/régulateur, voies de bus triées par fanout) avec DRC réel, métriques HPWL et longueur de pistes.
3. **STEP et 3D** — carte exportée en STEP depuis KiCad et rendue en maillage triangulaire réel ; basculez entre assemblage 3D et vue de dessus PCB, localisez interférences et positions DRC.
4. **Boîtier** — coque ouverte générée autour de la carte, avec parois, fond, supports et ouvertures de connecteurs positionnées depuis les descripteurs enregistrés.
5. **Micrologiciel** — projet PlatformIO avec `include/hermod_board.h`, modèles native / ESP-IDF / Arduino par cible et contrat de broches vérifié contre le schéma ; les projets native se compilent et s'exécutent localement.

## Démarrage rapide

```sh
# 1. Vérifier la machine (Node, DSH, KiCad, CadQuery, PlatformIO, stockage)
node scripts/doctor.mjs

# 2. Créer l'exemple Hello Hermod
node scripts/sample.mjs --to ~/hermod-sample

# 3. Lancer le profil Hermod et ouvrir le canevas depuis la barre latérale
dsh --profile hermod
```

Hermod fonctionne comme un profil local personnel. Voir le [guide d'installation locale](onboarding-local.fr.md) pour les options npm et archives, les versions de référence et les notes par plateforme, ainsi que la [liste de démarrage](cold-start-checklist.fr.md) pour un premier parcours guidé.

## Guides et dépannage

- [Démarrage rapide : de l’exigence à une conception vérifiée en 10 minutes](guides/quickstart-10-minutes.fr.md) — capteur de température USB jusqu’aux six points de contrôle.
- [Nœud capteur environnemental](guides/environment-sensor-node.fr.md) — température, humidité, pression et IMU avec boîtier ventilé et trames natives.
- [Dispositif capteur USB](guides/usb-sensor-device.fr.md) — en-têtes de descripteur CDC/HID, sortie de trames et acceptation locale.
- [Paquet de fabrication, DFM et remise locale](guides/manufacturing-handoff.fr.md) — paquet de fabrication, manifeste SHA-256 local et usine simulée.
- [Dépannage](troubleshooting.fr.md) — chaîne d’outils, génération, contrôles, micrologiciel, synchronisation et récupération.

- [Journal des modifications](changelog.fr.md) — notes de version et changements non publiés depuis 0.1.0.
- [Référence des outils de modèle](reference/tools.fr.md) et [Référence RPC du canevas](reference/rpc.fr.md) — générées depuis les sources des plugins.
- [Glossaire](glossary.fr.md) et [Contribution](contributing.fr.md) — terminologie partagée et workflow de contribution.
## Dépôts

| Dépôt | Rôle |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Installation en un paquet : canevas, orchestration, exécuteurs et base de connaissances ; outils doctor, sample, install et acceptation |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Espace de conception web DSH : graphe d'ingénierie, inspecteur, vues schéma/3D/PCB, décisions, BOM, fabrication et débogage |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Orchestration : machine à états, preuves de portes, cartes de décision, stockage sûr en révision, génération de conception et RPC |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Chaîne électrique KiCad : ERC/DRC, génération schéma/PCB, BOM, netlist, STEP, plans, paquet de fabrication, DFM et analyse DC |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Chaîne mécanique CadQuery : contrôles B-rep, génération de boîtier, maillages, plans, tolérances, FEA et thermique |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Chaîne micrologiciel PlatformIO : génération de projet, modèles/en-tête, sondage et vraies compilations `pio run` |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Bassin local de composants, recommandations, recherche de traces, revue de promotion et métriques d'adoption |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Consigne décisions, sessions de débogage et échecs d'exécuteurs en traces locales pour revue et promotion |
| [.github](https://github.com/Hermod-Engine/.github) | Portail documentaire, guides d'installation, notes de version et normes d'organisation |

## Données et confidentialité

- Canevas, traces, métriques et paquets de diagnostic restent dans votre répertoire DSH local.
- Devis fournisseurs, devis de fabrication et commandes d'usine sont des simulations locales déterministes.
- Les diagnostics sont assemblés localement et ne sont jamais téléversés automatiquement.
- Les canevas partagés peuvent utiliser une base SQLite locale avec édition concurrente sûre en révision.

## État et retour

Hermod est en préversion. Le code actuel passe une régression locale complète avant publication : 448 contrôles automatisés, exécutions réelles KiCad/CadQuery/PlatformIO et un parcours de bout en bout dans un profil neuf qui génère tous les artefacts et franchit les six points de contrôle. Voir [État et limites](status.fr.md) pour ce qui est vérifié et ce qui n'est pas encore de qualité production.

Un souci au premier lancement ? Envoyez le paquet de diagnostic — [retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
