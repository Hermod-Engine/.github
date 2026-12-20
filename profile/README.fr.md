<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Portail documentaire](https://hermod-engine.github.io/.github/)

> Préversion : `dsh-hermod@0.2.0` et ses sept plugins sont sur npm.

**Hermod transforme une exigence produit en conception mécatronique vérifiée dans DeepSeek Harness (DSH).** Décrivez ce que vous voulez construire ; Hermod compile une spécification, génère schémas et cartes KiCad réels, modèles STEP et boîtiers, et micrologiciel PlatformIO, avec des contrôles déterministes à chaque étape.

[![Cycle fermé Hermod](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.fr.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.fr.svg)

[![Architecture d'exécution Hermod](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.fr.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.fr.svg)

## Ce qui le distingue

- **Des preuves, pas des promesses.** ERC/DRC, géométrie B-rep, boîtier, tolérance, thermique et FEA renvoient des preuves structurées avec chemins et codes d'erreur.
- **Un seul espace de dessin technique.** Produit, domaines, cartes fonctionnelles, livrables, décisions et risques sur un même canevas, avec synchronisation en direct et sécurité de révision.
- **Local par défaut.** Canevas, traces, conceptions générées et diagnostics restent sous `$DSH_HOME` ; rien n'est téléversé.

## Essayer

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
dsh --profile hermod
```

- [Portail documentaire](https://hermod-engine.github.io/.github/)
- [Installation locale](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.fr.md)
- [Liste de démarrage](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.fr.md)
- [État et limites](https://github.com/Hermod-Engine/.github/blob/main/docs/status.fr.md)
- [Envoyer un retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [Bundle installable](https://github.com/Hermod-Engine/dsh-hermod) · [Canevas](https://github.com/Hermod-Engine/dsh-hermod-canvas) · [Orchestration](https://github.com/Hermod-Engine/dsh-hermod-heimdall) · [Électronique](https://github.com/Hermod-Engine/dsh-hermod-thor) · [Mécanique](https://github.com/Hermod-Engine/dsh-hermod-magni) · [Micrologiciel](https://github.com/Hermod-Engine/dsh-hermod-brokkr) · [Connaissances](https://github.com/Hermod-Engine/dsh-hermod-mimir) · [Traces](https://github.com/Hermod-Engine/dsh-hermod-kvasir)

**Versions de référence** : DSH `0.2.2-rc.5` · Node 24 (≥24.9) · KiCad `10.0.8` · CadQuery `2.8` · PlatformIO 6.x (facultatif) · pnpm 9.
