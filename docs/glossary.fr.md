# Glossaire

[English](glossary.md) · [中文](glossary.zh.md) · [Français](glossary.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Termes courants utilisés dans la documentation Hermod, l’interface du canevas, les sorties d’outils et les messages d’erreur. Chaque entrée renvoie au guide ou à la référence détaillée.

| Terme | Signification |
| --- | --- |
| **Canevas (Canvas)** | Enregistrement d’espace de conception (`CanvasSnapshot`) contenant le contrat d’exigence, décisions, points de risque, historique, rapports de contrôle et arbre optionnel. Persisté sous `$DSH_HOME`. |
| **Contrat** | JSON structuré attaché au canevas : `requirement`, chemins d’artefacts (`schematicPath`, `boardPath`, `stepPath`, `firmwarePath`), `enclosure`, `design`, `manufacturing*`, sélections et revues. |
| **Révision / CAS** | Chaque écriture incrémente `revision`. Les écritures passent `expectedRevision` ; un écart renvoie `CANVAS_REVISION_CONFLICT` et recharge l’instantané de référence. Modifier un canevas `Accepted`/`Rejected` le renvoie à `Draft`. |
| **Étape / Point de contrôle** | Les six contrôles ordonnés : `proposal`, `sourcing`, `electrical`, `mechanical`, `cross_domain`, `debug`. Un succès avance le canevas ; un échec le garde en `Draft` avec preuves. |
| **Rapport de contrôle** | Résultat structuré dans `gateReports` : outil, passed, library_version, errors, evidence et details. |
| **Enveloppe de preuves** | Forme commune des résultats d’exécuteur : `{ passed, evidence, library_version, errors, details }`. Un « c’est fait » de modèle ne suffit jamais. |
| **Spécification de conception** | Compilation déterministe d’une exigence en blocs, rails, interfaces, enveloppe, configuration micrologiciel (broches, périphériques I²C, descripteur USB) et lacunes (`buildDesignSpec`, version `hermod-design-spec@0.1.0`). |
| **Vocabulaire d’échafaudage** | Ensemble ciblé de circuits et structures pris en charge (alimentation, régulation 3,3 V, un MCU, capteurs/écran I²C, USB Type-C, boîtier, cibles micrologiciel). Les capacités non prises en charge deviennent des lacunes requises explicites. |
| **Arbre de conception / Carte** | Hiérarchie fonctionnelle proposée (produit → domaine → carte → artefact). Chaque carte a des ports, un statut (`Draft`/`Accepted`/`Rejected`/`Withdrawn`), un `selectionType`, une `selection` principale et des `alternates`. |
| **Nœud de décision (CCS)** | Carte créée quand une information manque ou entre en conflit : preuves, 2–4 options avec coût/risque/impact aval, recommandation optionnelle et champ libre. |
| **Recommandation** | Suggestion Mimir attachée à un nœud de décision à partir des connaissances S/A ; option, palier, confiance, base et impact aval. Le niveau P n’entre jamais dans les recommandations. |
| **Point de risque** | Note de gravité (`Critical`/`Warning`/`Info`) sur une décision ou un champ du contrat ; triée et reliée aux preuves. |
| **Artefact** | Fichier ou paquet généré suivi dans le contrat : schéma, PCB, STEP, boîtier, micrologiciel, plans, paquet de fabrication. |
| **Projection d’espace de travail** | Graphe en lecture seule issu de l’instantané (`canvas.workspace`) : produit, domaines, cartes et artefacts avec badges, disponibilité et `nextActions` déterministes. La lecture ne change pas la révision. |
| **Action suivante** | Action priorisée déterministe dérivée de la projection (répondre à une décision, remplir le contrat, lancer un contrôle, générer un artefact, revoir la BOM, ouvrir le débogage). |
| **Sélection / Contrainte dure** | Composant lié avec instantané d’attributs/ports. Les contraintes de carte (`min`/`max`/`equals`/`includes`) rejettent les candidats inéligibles ; une sélection verrouillée doit être déverrouillée avant remplacement. |
| **Alternative / Promotion** | Pièces de secours sur une carte (8 max). La promotion récupère le candidat Mimir, revérifie les contraintes et remplace la sélection principale, l’ancienne retournant dans les alternatives. |
| **Revue de sélection** | Décision créée après application d’une amélioration liée : `keep`, `switch:<mpn>` (si non verrouillé) ou `defer` ; enregistrée dans `selectionReviews[]` avec annulation, lot, comparaison et rejeu. |
| **BOM** | Nomenclature agrégée avec alternatives, risques de devis, verrouillages et problèmes de contraintes ; export CSV déterministe. |
| **Devis fournisseur** | Offre simulée déterministe (prix, stock, MOQ, délai) en cinq scénarios ; les vrais adaptateurs exigent identifiants et autorisation. |
| **Paquet de fabrication** | Gerber, perçage Excellon et CSV de position produits par `kicad-cli`, avec contrôle de disponibilité et pré-vérification DFM (contour, panélisation, impédance IPC-2141). |
| **Manifeste de remise** | Liste SHA-256 locale uniquement des fichiers du paquet (`transport: "local"`) ; Hermod ne téléverse rien. |
| **Usine (Board house)** | Adaptateur pluggable de devis/commande ; celui intégré est une simulation déterministe (reçus `SIM-…`) sans réseau. |
| **Contrainte souple** | Contrôle consultatif (FEA poutre linéaire confiance moyenne, thermique 1-D faible) qui signale des limites sans bloquer sauf exigence du contrat. |
| **Paliers de connaissance (S/A/P/B)** | Les entrées S/A guident les recommandations ; les traces B viennent de Kvasir et doivent être promues via seuils déterministes (B → P) et revue humaine (P → A/Rejected). P ne participe jamais aux recommandations. |
| **Trace / Reflux** | Kvasir consigne décisions, points de risque, révisions, confirmations de débogage et échecs d’exécuteurs sous forme de traces JSONL B (symptôme, cause racine, contre-mesure) sous `$DSH_HOME`. |
| **Session de débogage / Amélioration** | Symptôme consigné avec cartes candidates déterministes, contrôle de preuves mesurées et propositions d’amélioration convertibles en décisions `upgrade.<cardId>`. |
| **SSE / Watch** | Mises à jour en direct via `GET /hermod/events` (événements `revision`, battement 15 s) avec repli long-poll `canvas.watch`. |
| **Doctor** | Pré-vérification du bundle (`scripts/doctor.mjs`) : Node, DSH, KiCad, CadQuery, PlatformIO, stockage, disque et dérive de versions avec pistes de correction. |
| **Local uniquement** | Canevas, traces, métriques, conceptions générées et diagnostics restent sous `$DSH_HOME` ; le paquet de diagnostic est assemblé dans le navigateur et jamais téléversé automatiquement. |

Voir aussi les [guides](guides/quickstart-10-minutes.fr.md), la [référence des outils](reference/tools.fr.md), la [référence RPC](reference/rpc.fr.md), les [codes d’erreur](errors.fr.md) et la [contribution](contributing.fr.md).
