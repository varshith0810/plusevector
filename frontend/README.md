# PulseVector Web

React 19 + TypeScript + Vite + Tailwind CSS dashboard for the public PulseVector API.

## Commands

```bash
yarn install
yarn dev
yarn typecheck
yarn build
yarn preview
```

## API configuration

Set `VITE_API_BASE_URL` to the API base URL including `/api`.

Example:

```env
VITE_API_BASE_URL=https://pulsevector-api.onrender.com/api
```

Vite embeds `VITE_*` variables at build time, so a change requires a new frontend build/deploy.
