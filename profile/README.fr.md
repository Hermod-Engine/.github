<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

**Un Copilot de conception de bout en bout pour les produits mécatroniques.** Basé sur DSH (DeepSeek Harness), il transforme « proposition → sélection de composants → conception électronique → conception mécanique → validation inter-domaines → reflux de débogage » en une boucle fermée dotée de portes de validation déterministes.

```text
Proposition ──► Sélection ──► Conception électronique ──► Conception mécanique ──► Validation inter-domaines ──► Reflux de débogage
    │              │                    │                          │                            │                            │
    └──────────────┴────────────────────┴── Porte Heimdall ─────────┴────────────────────────────┴────────────────────────────┘
                                        Exécuteurs Thor / Magni
                                        Volant de connaissances Mimir ◄── Traces Kvasir
```

## Architecture en un coup d’œil

[![Boucle de conception Hermod](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.fr.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.fr.svg)

*Six portes déterministes transforment une proposition en électronique, mécanique et micrologiciel testés, avec des preuves locales auditables.*

[![Architecture d’exécution Hermod](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.fr.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.fr.svg)

*Canevas, Heimdall, exécuteurs Python et volant de connaissances local, reliés par JSON-RPC authentifié.*

## Pourquoi Hermod

- **Porte de validation d'abord** : un LLM qui dit « c'est fait » ne suffit pas ; ERC, DRC, géométrie STEP, FEA/thermique et complétude du BOM renvoient tous des preuves structurées fournies par les exécuteurs.
- **Boucle fermée inter-domaines** : les plans électroniques et l'assemblage mécanique partagent le même contrat de canevas ; interférences, broches, nets et preuves peuvent se localiser mutuellement.
- **Volant de connaissances** : Kvasir n'écrit que des traces de niveau B ; Mimir effectue les promotions selon des seuils déterministes, et les entrées n'entrent dans les recommandations qu'après approbation humaine en niveau A ; le niveau P n'est jamais recommandé.
- **Le canevas fait foi** : décisions, points de risque, sélections de composants, plans et débogage sont attachés au même plan d'ingénierie, et toute écriture passe par un CAS de révision.

## Dépôts

| Dépôt | Responsabilité |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Point d'entrée du Bundle produit, scripts d'installation/auto-vérification/exemple |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Machine à états des étapes de conception, portes de validation, décisions CCS et services de canevas |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Exécuteur électronique : schéma/PCB KiCad, ERC/DRC, BOM, netlist, STEP |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Exécuteur mécanique : géométrie CadQuery/OCP, interférences, maillage, FEA/thermique, plans mécaniques |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Exécuteur micrologiciel : détection de PlatformIO et preuves de compilation `pio run` |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Classement des connaissances, recommandations S/A, portes de promotion B → P → A, vivier de candidats |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Reflux de débogage et compression des traces (symptôme → cause racine → contre-mesure) |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Canevas de plan d'ingénierie Web DSH et liaison preuves/géométrie |
| [.github](https://github.com/Hermod-Engine/.github) | Normes d'organisation, modèles CI, portail et guides de bêta |

## Bêta en démarrage à froid

Actuellement en **version de test interne M24** (chacun avec son propre profil DSH local ; les données restent en local).

- [Portail bêta](https://hermod-engine.github.io/.github/) ([source](https://github.com/Hermod-Engine/.github/blob/main/docs/index.fr.md)) · [Guide d'installation locale](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.fr.md) · [Liste de contrôle de démarrage à froid](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.fr.md) · [État et limitations connues](https://github.com/Hermod-Engine/.github/blob/main/docs/status.fr.md)
- Pré-vérification : `node scripts/doctor.mjs` (Node, DSH, KiCad, CadQuery, DSH_HOME, stockage du canevas, disque)
- Exemple : `node scripts/sample.mjs` génère un projet Hello Hermod qui passe les vérifications électronique/mécanique/micrologiciel
- Diagnostic : le « Paquet de diagnostic » en haut du canevas exporte un JSON local ; il suffit de le joindre au retour
- Retour : [Soumettre un retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)

**Références de version** : DSH `0.2.2-rc.5` · Node 24 (≥24.9) · KiCad `10.0.8` · CadQuery `2.8` · pnpm 9.

## Discipline d'ingénierie

- Les conclusions d'un LLM ne constituent pas une base de validation ; les exécuteurs doivent renvoyer `{ passed, evidence, library_version, errors }`.
- Node ne gère que le cycle de vie des plugins DSH et les E/S ; tous les calculs lourds sont en Python dans `scripts/`.
- Les sous-processus sont gérés par `ctx.effect()` ; lorsqu'un outil externe manque, renvoyer une erreur structurée et ne jamais fabriquer de preuves.
- La communication entre dépôts se fait uniquement via des dépendances versionnées et les services/événements Cordis, sans import de code source entre dépôts.
