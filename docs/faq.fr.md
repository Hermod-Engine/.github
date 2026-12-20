# Questions fréquentes

[English](faq.md) · [中文](faq.zh.md) · [Français](faq.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Réponses courtes aux questions les plus posées. Voir [Comment ça marche](how-it-works.fr.md) pour les mécanismes sous-jacents et [État et limites](status.fr.md) pour ce qui est vérifié.

## Qu'est-ce que Hermod ?

Hermod est un copilote de conception mécatronique qui s'exécute dans DeepSeek Harness (DSH). Vous décrivez un besoin produit, et il génère de vrais schémas et cartes KiCad, une géométrie STEP et de boîtier, ainsi que des projets de micrologiciel PlatformIO — puis vérifie chaque artefact avec la vraie chaîne d'outils (ERC, DRC, B-rep, compilation) avant que quoi que ce soit ne quitte votre machine.

## Est-ce gratuit et open source ?

Hermod est publié sous licence Apache-2.0 et est actuellement en préversion `0.2.0` sur npm. Les chaînes d'outils qu'il pilote (KiCad, CadQuery, PlatformIO) sont elles-mêmes open source.

## Hermod remplace-t-il mes outils EDA / CAO ?

Non. Hermod utilise KiCad et CadQuery comme outils sous-jacents et est un **copilote, pas un substitut** à la revue d'ingénierie professionnelle. Les artefacts générés sont un point de départ vérifié ; ils méritent toujours la revue d'un ingénieur avant production.

## Puis-je faire confiance à un modèle qui dit « c'est terminé » ?

Non — et Hermod non plus. L'affirmation d'un modèle n'est jamais traitée comme un résultat de point de contrôle. Chaque porte exécute un vrai contrôle déterministe (ERC/DRC KiCad, confinement B-rep CadQuery, compilation PlatformIO) et renvoie une enveloppe de preuve structurée avec `passed`, `evidence`, `library_version` et `errors`. Voir [Comment ça marche](how-it-works.fr.md).

## Mes données quittent-elles ma machine ?

Non. Les canevas, traces, métriques et archives de diagnostic sont stockés sous votre répertoire DSH home local. Hermod n'effectue aucune requête réseau, aucun téléversement de fichier et aucune commande réelle. Les archives de diagnostic sont assemblées localement et jamais téléversées automatiquement.

## Les devis fournisseur et d'atelier sont-ils réels ?

Non. Les données de composants sont un jeu de départ local, et les devis fournisseur, devis d'atelier et commandes sont des **simulations locales déterministes** avec des scénarios clairement indiqués. Elles servent à modéliser le risque et à s'exercer au flux, pas à passer de vraies commandes.

## Que dois-je installer ?

Node ≥ 24.9, DeepSeek Harness `0.2.2-rc.5`, KiCad `10.0.8`, CadQuery `2.8` et, en option, PlatformIO. Le script `doctor` vérifie chaque prérequis et affiche une commande de correction pour tout ce qui manque. Voir [Installation locale](onboarding-local.fr.md).

## Quelles plateformes sont prises en charge ?

macOS, Linux et Windows. Chaque dépôt exécute une matrice CI sur trois plateformes, et les installateurs et la découverte d'outils sont conscients de la plateforme (recherche de `kicad-cli`, `python3` vs `python`, `pnpm.cmd` sous Windows). Voir [État et limites](status.fr.md).

## Comment signaler un bogue ou donner un avis ?

Utilisez le [modèle de retour bêta](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) et joignez l'archive de diagnostic — elle contient l'instantané du canevas, la projection de l'espace de travail, les métriques et les traces locales sans quitter votre machine. Voir [Dépannage](troubleshooting.fr.md) pour les premières étapes courantes.

## Par où commencer ?

Le [démarrage rapide en 10 minutes](guides/quickstart-10-minutes.fr.md) vous mène à travers les six points de contrôle. Pour une explication plus profonde des mécanismes, lisez [Comment ça marche](how-it-works.fr.md).
