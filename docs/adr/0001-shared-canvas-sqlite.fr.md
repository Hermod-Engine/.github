# ADR 0001 : Le canevas partagé utilise une base de données SQLite côté serveur

[English](0001-shared-canvas-sqlite.md) · [中文](0001-shared-canvas-sqlite.zh.md) · [Français](0001-shared-canvas-sqlite.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.1.0 est publié sur npm (`dsh-hermod@0.1.0` et sept paquets de plugins) ; la bêta peut toujours s'installer à partir d'archives locales.

- Statut : accepté (2026-12-09)
- Décideur : responsable du projet (choix de SQLite)
- Jalon concerné : M23-A

## Contexte

Le canevas est actuellement persisté par le `CanvasStore` de Heimdall sous la forme d'un unique fichier JSON à écriture atomique (`$DSH_HOME/hermod-canvases.json`). Le service Web DSH est lui-même un serveur local, mais les données ne sont visibles que par un seul processus et un seul utilisateur :

- En collaboration à plusieurs, impossible de partager le même canevas ;
- En cas de déploiements/contenerisations répétés, le fichier JSON est difficile à écrire en concurrence et à sauvegarder ;
- Il faudra ensuite enregistrer par utilisateur l'attribution des opérations, les permissions et l'audit.

Le responsable du projet a décidé : **les canevas collaboratifs/partagés utilisent une base de données côté serveur**, et a spécifié **SQLite**.

## Décision

1. Heimdall introduit une interface enfichable `CanvasPersistence` ; `CanvasStore` conserve l'instantané autoritaire en mémoire, le CAS de révision et la machine à états inchangés, et délègue seulement le chargement/l'enregistrement au backend.
2. Ajout de `SqliteCanvasPersistence`, utilisant le module intégré de Node `node:sqlite` (`DatabaseSync`), sans dépendance de compilation native.
3. Le backend par défaut reste le fichier JSON local (`canvasBackend: 'file'`), préservant le déploiement existant et le comportement de sauvegarde `.bak` ; un déploiement partagé définit explicitement :
   ```yaml
   canvasBackend: sqlite
   canvasDatabasePath: /var/lib/hermod/hermod-canvases.sqlite
   ```
4. Schéma de la base (ensemble minimal M23-A) :
   ```sql
   CREATE TABLE canvases (
     id TEXT PRIMARY KEY,
     revision INTEGER NOT NULL,
     state TEXT NOT NULL,
     stage TEXT NOT NULL,
     updated_at TEXT NOT NULL,
     snapshot TEXT NOT NULL
   );
   ```
   - `snapshot` stocke le JSON complet de `CanvasSnapshot`, toujours validé de manière défensive par `parseSnapshot` ;
   - `revision/state/stage/updated_at` sont dupliqués en colonnes pour faciliter les requêtes, index et audits ultérieurs, sans changer la sémantique de l'instantané ;
   - Les lignes JSON invalides sont ignorées avec un avertissement et n'écrasent pas les données d'origine.

## Concurrence et cohérence

- **Hypothèse d'un seul processus serveur** : M23-A suppose qu'un processus de service DSH détient l'état autoritaire en mémoire ; plusieurs opérateurs accèdent en concurrence via les RPC du même processus, et le CAS de révision de `CanvasStore` continue de s'appliquer.
- Chaque modification réécrit toutes les lignes de canevas dans une transaction `BEGIN IMMEDIATE` ; le mode WAL + `busy_timeout=5000` garantissent la cohérence des lectures.
- Un échec d'initialisation (fichier non SQLite, chemin non accessible en écriture) lève `CANVAS_STORE_INVALID` ; le plugin l'intercepte, **désactive la persistance pour cette session et se replie en mode mémoire**, sans écraser le fichier inconnu.
- La coordination des écritures multi-processus (par exemple deux instances DSH partageant la même base) sort du périmètre de cet ADR et est listée comme travail futur ; elle exigera un CAS par ligne ou des verrous côté serveur, plutôt qu'une réécriture complète.

## Sécurité

- Le fichier de base se trouve côté serveur (par défaut `$DSH_HOME/hermod-canvases.sqlite`) et n'entre ni dans les canevas, ni dans les contrats, ni dans les paquets de diagnostic, ni dans Git.
- Les routes `/hermod/*` existantes continuent de réutiliser l'authentification `connection.admit` ; la base elle-même ne stocke aucun identifiant de fournisseur/usine de circuits imprimés.
- Les permissions de fichier suivent la politique de déploiement de DSH_HOME ; pour un déploiement partagé, il est recommandé de restreindre le répertoire en lecture/écriture au compte de service.

## Migration et repli

- Le mode fichier local reste par défaut ; le JSON existant continue de fonctionner sans migration.
- Après passage à SQLite, le premier démarrage crée une base vide ; pour importer d'anciens canevas, utiliser l'outil d'export/import fourni ultérieurement (M23-C) ; cet ADR n'effectue aucune migration implicite.
- En mode SQLite, `hermod-canvases.json.bak` n'est pas écrit ; la sûreté en cas de panne est assurée par les transactions et le WAL. Pour une sauvegarde en ligne, utiliser `VACUUM INTO` (script fourni ultérieurement).

## Alternatives

- **PostgreSQL** : concurrence et exploitation plus puissantes, mais nécessite un service et des identifiants supplémentaires ; l'utilisateur a explicitement choisi SQLite. L'interface reste générique, une implémentation Postgres pourra être ajoutée.
- **better-sqlite3** : API mature, mais nécessite une compilation native, coût CI multiplateforme élevé ; `node:sqlite` est disponible dans Node ≥24.9 exigé par DSH.
- **Continuer avec des fichiers JSON** : ne répond pas aux besoins de partage/concurrence et d'audit ; conservé uniquement comme mode local par défaut.

## Identité et autorisation (décision M23-B)

L'actuel `PrincipalMap` de DSH 0.2.2-rc.5 ne comporte qu'une seule identité, `owner` ; `connection.admit` peut distinguer authentifié/non authentifié, mais pas identifier un membre précis. Le responsable du projet a décidé de commencer par un **partage à identité unique** :

- Tous les navigateurs détenant le token/cookie de démarrage DSH sont considérés comme le même `owner` et partagent le même canevas SQLite ;
- Les clients multiples découvrent les changements de révision en interrogeant `canvas.list` et rechargent automatiquement (intervalle de 5 secondes, en pause lorsque la page est masquée) ;
- L'attribution d'acteur, la liste blanche des membres et les permissions lecture seule/édition attendront que DSH prenne en charge plusieurs principals ou un système de tokens de membres maison.

## Migration et sauvegarde (M23-C)

- `dsh-hermod-heimdall/scripts/migrate-store.mjs` : importe le JSON `hermod-canvases@1` dans SQLite. `--dry-run` rapporte seulement et ne crée pas la base ; une cible non vide exige `--force` ; chaque entrée est validée par `parseSnapshot`, les entrées invalides sont ignorées et listées ; après écriture, relit et compare chaque canevas (révision et instantané complet), `verified=true` conditionne le succès. Le JSON source n'est pas modifié.
- `dsh-hermod-heimdall/scripts/backup-store.mjs` : utilise `VACUUM INTO` pour produire un instantané cohérent, relit la sauvegarde et compare chaque canevas ; une cible existante exige `--force` ; pas de réseau, pas de téléversement.
- Le `save` normal est devenu **upsert uniquement, sans suppression** des canevas non vus, pour éviter que deux écrivains se vident mutuellement des lignes ; `replaceAll` est réservé à l'outil de migration. (L'ancienne réécriture complète supprimait les lignes ajoutées par d'autres processus lorsque la base est partagée entre processus.)

## Évaluation de la coordination des écritures multi-processus

- État actuel : le CAS de révision de `CanvasStore` s'effectue en mémoire ; SQLite ne garantit que l'atomicité d'une transaction. Lorsque deux processus DSH partagent la même base, l'édition du même canevas est du type dernier écrivain gagnant, sans déclencher `CANVAS_REVISION_CONFLICT`.
- Solutions candidates :
  1. **CAS par ligne** : `UPDATE ... WHERE id = ? AND revision = ?`, lire la révision courante en base avant l'écriture et la vérifier ; un conflit renvoie `CANVAS_REVISION_CONFLICT`. Nécessite de passer le store à une écriture par canevas et de gérer l'invalidation du cache mémoire.
  2. **Abonnement aux jeux de modifications** : les clients/processus interrogent `updated_at`/révision, rechargent après un changement d'autrui, puis exécutent l'opération locale (similaire au polling de 5 secondes de M23-B, mais le serveur doit aussi percevoir les changements).
  3. **Base externe** : PostgreSQL + verrous de ligne/notifications, interface inchangée.
- Décision (implémentée en M23-D) : CAS par ligne. Chaque sauvegarde n'écrit que les canevas dont la révision a changé ; SQLite utilise `UPDATE ... WHERE id = ? AND revision = ?` (INSERT pour les nouvelles lignes, conflit = annulation du lot) pour garantir que les écritures inter-processus ne s'écrasent pas ; un conflit lève `CanvasCasConflictError`, et `CanvasStore` recharge les lignes autoritaires puis renvoie `CANVAS_REVISION_CONFLICT`. Chaque RPC de canevas appelle `syncFromPersistence()` avant distribution, adopte les révisions supérieures des autres processus et abandonne les lignes supprimées à l'extérieur.
- Limites actuelles : le backend fichier JSON local ne prend toujours en charge qu'un seul processus (pas de CAS inter-processus) ; SQLite multi-processus prend désormais en charge la détection des conflits d'écriture. La synchronisation client (M23-E) utilise un long polling en lecture seule `canvas.watch` : les écritures locales réveillent immédiatement, les changements des processus externes sont détectés par le serveur toutes les 1 seconde ; M30 ajoute un flux Server-Sent Events authentifié (`GET /hermod/events`) que l'interface canevas privilégie, en conservant `canvas.watch` comme point de terminaison de compatibilité et repli ; les bases externes restent non implémentées.

## Diffusion en temps réel (M30)

- Décision : utiliser Server-Sent Events sur la route authentifiée `/hermod` existante (`GET /hermod/events?canvasId=<id>&since=<revision>`) plutôt que WebSocket. La notification de révision est uniquement serveur→client, l'authentification par cookie existante (`connection.admit`) s'applique sans changement et aucune dépendance n'est ajoutée.
- Sémantique : `CanvasService.subscribe()` livre immédiatement la révision courante lorsqu'elle diffère de `since`, puis une fois par changement avec la même charge utile que `canvas.watch`. Les écritures locales réveillent les abonnés via `#emit` ; les changements de processus externes dépendent toujours du polling `syncFromPersistence` à `watchIntervalMs` (1 seconde par défaut). Les flux inactifs envoient un commentaire `: ping` toutes les 15 secondes ; la déconnexion du client ou le déchargement du plugin ferme l'abonnement. `canvas.watch` reste un point de terminaison de compatibilité.
- Client (`dsh-hermod-canvas`) : le flux SSE est lu par streaming `fetch` ; 404/405/415/501 ou un type média non SSE retombe sur `canvas.watch` ; la fin du flux ou une erreur réseau réessaie après 2 secondes. L'édition hors ligne reste hors périmètre.
- Vérification : tests Heimdall 243 / Canvas 44 ; dans un DSH réel la page a ouvert un seul `GET /hermod/events` avec 0 appel `canvas.watch` et synchronisé r19→r20 en 29 ms, sans erreur console.

## Travaux futurs

1. Attribution des membres et permissions (propriété du canevas, lecture seule/édition, traces d'acteur) : en attente de la prise en charge de plusieurs principals par DSH ou de tokens de membres maison.
2. Édition hors ligne au-dessus du flux SSE M30 (transport WebSocket si des flux bidirectionnels deviennent nécessaires) ; la stratégie de conflit reste le CAS de révision, le client recharge l'instantané autoritaire en cas de conflit.
3. Informations de backend dans le paquet de diagnostic : `runtime.storePath` contient déjà le chemin ; `backend: 'sqlite'` et l'heure de sauvegarde pourront être ajoutés ultérieurement.
