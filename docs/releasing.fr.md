# Publication des paquets Hermod

[English](releasing.md) · [中文](releasing.zh.md) · [Français](releasing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Préversion : Hermod 0.2.0 est la version actuelle (huit paquets en 0.2.0, journal daté du 2026-12-20), publiée en poussant les tags `v0.2.0` dans l’ordre des dépendances.

Hermod publie ses huit paquets depuis GitHub Actions avec **Trusted Publishing (OIDC)** de npm. Aucun `NPM_TOKEN`, `NODE_AUTH_TOKEN` ni jeton bypass-2FA de longue durée n'est stocké dans les dépôts ou les secrets d'organisation.

## Configuration npm unique

Les paquets existent déjà sur npm (0.1.0, publié le 2026-12-14), chaque paquet peut donc enregistrer son trusted publisher. Pour chaque paquet ci-dessous : connectez-vous à npmjs.com (2FA interactive requise), ouvrez le paquet → **Settings → Trusted publishing**, choisissez **GitHub Actions** et saisissez :

| Champ | Valeur |
|---|---|
| Publisher | GitHub Actions |
| Organization or user | `Hermod-Engine` |
| Repository | nom du dépôt dans le tableau ci-dessous |
| Workflow filename | `release.yml` |
| Environment name | laisser vide |

| Paquet | Dépôt |
|---|---|
| `dsh-hermod-thor` | `Hermod-Engine/dsh-hermod-thor` |
| `dsh-hermod-magni` | `Hermod-Engine/dsh-hermod-magni` |
| `dsh-hermod-mimir` | `Hermod-Engine/dsh-hermod-mimir` |
| `dsh-hermod-kvasir` | `Hermod-Engine/dsh-hermod-kvasir` |
| `dsh-hermod-brokkr` | `Hermod-Engine/dsh-hermod-brokkr` |
| `dsh-hermod-canvas` | `Hermod-Engine/dsh-hermod-canvas` |
| `dsh-hermod-heimdall` | `Hermod-Engine/dsh-hermod-heimdall` |
| `dsh-hermod` | `Hermod-Engine/dsh-hermod` |

Le nom du workflow doit inclure `.yml` et correspondre exactement au fichier sous `.github/workflows/` (`release.yml`). Renommer le workflow impose de mettre à jour le trusted publisher sur npmjs pour chaque paquet.

## Procédure de publication

1. Mettez à jour `version` dans `package.json` pour les paquets concernés. Pour une version mineure ou majeure, mettez aussi à jour les plages de dépendances de `dsh-hermod` ; une publication coordonnée aligne les huit paquets sur la même version.
2. Commitez et poussez sur `main`, puis attendez que la matrice CI trois plateformes soit verte.
3. Créez et poussez un tag `v<version>` :

   ```sh
   git tag v0.1.1
   git push origin v0.1.1
   ```

   Poussez les tags dans l'ordre des dépendances : `thor → magni → mimir → kvasir → brokkr → canvas → heimdall → dsh-hermod`. Tenez à jour la section `Unreleased` du [journal des modifications](changelog.fr.md) avant le tag et déplacez les entrées sous la nouvelle version lors de la publication.
4. Le workflow **Release** vérifie que le tag correspond à `package.json`, lance les tests et le build, puis exécute `npm publish --access public`. npm échange le jeton OIDC GitHub contre un justificatif de publication éphémère et joint automatiquement la provenance.
5. Vérifiez avec `npm view <package>@<version> version` ; après installation, `npm audit signatures` contrôle les signatures et attestations. La page du paquet affiche aussi l'attestation de provenance.

## Essai à blanc et publication manuelle

Ouvrez **Actions → Release → Run workflow**. Avec `publish` à `false` (valeur par défaut), la vérification de tag est ignorée, les tests et le build s'exécutent sans rien publier. Avec `publish=true`, le workflow publie la version courante de `package.json`, uniquement si elle n'existe pas encore sur npm. Pousser un tag `v*` publie toujours.

## Contraintes

- Trusted Publishing exige des runners hébergés par GitHub et un dépôt source public. Le `repository.url` de chaque `package.json` doit correspondre au dépôt GitHub qui exécute le workflow.
- Le workflow conserve `permissions: id-token: write`, fixe npm ≥ 11.5.1 (actuellement 11.7.0) et ne définit ni `registry-url` ni jeton npm ; un `_authToken` vide écrit par `setup-node` masquerait l'échange OIDC.
- Les versions publiées sont immuables. En cas de mauvaise publication, publiez un nouveau patch et utilisez `npm deprecate <package>@<version>` si nécessaire.
- Préparation de version (2026-12-20) : les versions `package.json` et les plages de dépendances `dsh-hermod` passent à `0.2.0` / `^0.2.0` ; le journal est coupé à `[0.2.0] - 2026-12-20`. Après commit, lancez les tests et `scripts/validate-bundle.mjs`, puis poussez les huit tags `v0.2.0` dans l’ordre des dépendances. Une fois 0.2.0 visible sur npm, mettez à jour les références d’installation de `0.1.0` vers `0.2.0` et la date de vérification du statut.
- État actuel (2026-12-14) : les huit dépôts contiennent `release.yml` et les modèles d'organisation sont à jour ; le Trusted Publisher est enregistré sur npmjs pour les huit paquets. Vérification : l'essai `publish=false` a réussi sur `dsh-hermod-thor`, et `publish=true` sur les huit dépôts a exécuté les tests et le build puis franchi l'échange OIDC, échouant uniquement sur le conflit de version attendu puisque 0.1.0 est déjà publié. Aucun jeton npm n'est stocké dans les dépôts ni les secrets d'organisation.
