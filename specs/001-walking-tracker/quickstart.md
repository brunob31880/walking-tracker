# Quickstart — Walking Tracker Experience

## Prerequisites
- Node.js 20+, pnpm 9+
- Python 3.12 + uv/poetry (choose one) and pipx for scripts
- Docker (optionnel) si vous souhaitez lancer Postgres localement
- Supabase project avec Auth, Postgres et Storage activés
- VAPID key pair pour Web Push
- Variables d'environnement gérées via `.env` (frontend) et `.env.backend`

## 1. Cloner et installer
```bash
# Frontend
pnpm install
pnpm dlx svelte-add@latest tailwindcss

# Backend
uv sync  # ou `poetry install`
```

## 2. Configurer les secrets
| Variable | Description |
|----------|-------------|
| `VITE_SUPABASE_URL` | URL Supabase (frontend) |
| `VITE_SUPABASE_ANON_KEY` | Clé publique Supabase |
| `API_BASE_URL` | URL FastAPI |
| `SUPABASE_SERVICE_ROLE_KEY` | clé sécurisée pour webhooks (backend) |
| `DATABASE_URL` | Connexion Postgres (Supabase ou locale) |
| `REDIS_URL` | File de tâches pour badges/rappels |
| `VAPID_PUBLIC_KEY` / `VAPID_PRIVATE_KEY` | Notifications Push |

## 3. Lancer les services locaux
```bash
# Terminal 1 – backend
cd backend
uv run fastapi dev --reload  # ou `poetry run uvicorn app.main:app --reload`

# Terminal 2 – worker
cd backend
uv run rq worker badges

# Terminal 3 – frontend
cd frontend
pnpm dev --open
```

Le service worker se construit automatiquement lors de `pnpm dev`. Pour tester le mode offline, activer "Application > Service Workers > Offline" dans DevTools.

## 4. Seeds & migrations
```bash
cd backend
alembic upgrade head
uv run python scripts/seed_badges.py
```

## 5. Tests
```bash
# Frontend unit + component
pnpm test

# Frontend e2e (PWA)
pnpm exec playwright test

# Backend unit/integration
uv run pytest

# Contrats API
uv run schemathesis run http://localhost:8000/openapi.json
```

## 6. Build & déploiement
- Frontend : `pnpm build` → Vercel (adapter auto SvelteKit)
- Backend : `uv run scripts/package.py` puis déploiement Railway/Render (Dockerfile)
- CI : GitHub Actions `ci.yml` lance lint/tests pour frontend & backend, `deploy.yml` pousse vers Vercel/Railway après validation.

## 7. Vérifications avant release
1. Vérifier `research.md`, `plan.md`, `data-model.md` à jour
2. S'assurer que les contrats `/contracts/openapi.yaml` reflètent les derniers endpoints
3. Régénérer les assets PWA (icônes, manifest) via `pnpm run pwa-assets`
4. Confirmer que les notifications push fonctionnent via environnement de staging (VAPID)
5. Tester export CSV/PDF sur compte réel avec données synthétiques
