# Contributing to PulseVector

## Before opening a pull request

Run:

```bash
cd backend
python -m compileall -q .
```

and:

```bash
cd frontend
yarn install --frozen-lockfile
yarn typecheck
yarn build
```

## Change guidelines

- Keep API response contracts backward compatible.
- Keep source adapters honest: never fabricate signals when an external source fails.
- Keep scoring deterministic for identical inputs.
- Keep secrets out of source code and test fixtures.
- Add or update tests when changing API behavior.
- Keep infrastructure changes in `render.yaml` or `infra/` and document operational implications.

## Commit style

Prefer concise, imperative commit messages such as:

- `Fix Atlas connection handling`
- `Add source health endpoint`
- `Harden digest validation`
