# Implementation Plan: Walking Tracker Experience

**Branch**: `001-walking-tracker` | **Date**: 2025-11-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-walking-tracker/spec.md`

## Summary

Construire une application de suivi de marche mobile-first avec PWA SvelteKit (TypeScript) consommant une API FastAPI adossée à PostgreSQL (Supabase). Le plan couvre l'authentification Supabase, la gestion des profils santé, la génération de plans personnalisés, le suivi de sessions hors ligne avec synchronisation différée, un tableau de bord gamifié (Chart.js), des rappels multi-canaux et l'export d'activité. Les décisions clés (IndexedDB + Background Sync, FastAPI comme façade unique, notifications Web Push + email/SMS) sont détaillées dans `research.md`.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Frontend TypeScript (SvelteKit 2), Backend Python 3.12 (FastAPI)  
**Primary Dependencies**: SvelteKit, Vite, Tailwind CSS + DaisyUI, Chart.js, Supabase Auth SDK, Supabase Storage, FastAPI, Pydantic v2, SQLAlchemy async, asyncpg, Celery/RQ (tâches badges/plans), pytest, Jest  
**Storage**: Supabase PostgreSQL (données persistées), Supabase Storage (avatars), IndexedDB (sessions offline), Redis/Upstash pour files de tâches  
**Testing**: Jest + @testing-library/svelte, Playwright pour E2E PWA, pytest + pytest-asyncio + httpx pour API, schemathesis pour contrats OpenAPI  
**Target Platform**: PWA mobile-first (Chrome/Safari iOS/Android) + responsive desktop ; backend sur Railway/Render ; Postgres managé Supabase  
**Project Type**: Web full-stack (frontend + backend + infra)  
**Performance Goals**: Dashboard <2s de rendu, p95 API <300 ms, 90 % des sync offline <10 min, notifications envoyées <1 min avant session planifiée  
**Constraints**: Offline-first, chiffrement TLS, quotas Supabase (stockage, RPS), consommation batterie GPS, conformité RGPD  
**Scale/Scope**: Phase initiale pour 10k utilisateurs actifs / 50k sessions quotidiennes, ~8 écrans principaux

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Le fichier constitution est vide (placeholders). Aucun principe formel n'est défini, donc aucun gate bloquant pour ce plan. Dès que la constitution sera renseignée, réévaluer la conformité (tests obligatoires, sécurité, gouvernance).

## Project Structure

### Documentation (this feature)

```text
specs/001-walking-tracker/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md (via /speckit.tasks)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout

```text
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── profiles.py
│   │       ├── plans.py
│   │       ├── sessions.py
│   │       └── stats.py
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── workers/
├── migrations/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

frontend/
├── src/
│   ├── routes/
│   ├── lib/components/
│   ├── lib/stores/
│   ├── lib/services/    # API client, offline sync helper
│   └── lib/workers/     # service worker + background sync
├── static/
└── tests/

infrastructure/
├── github-actions/
├── vercel/
└── railway/
```

**Structure Decision**: Architecture web full-stack séparant strictement `frontend/` (SvelteKit) et `backend/` (FastAPI), avec `infrastructure/` pour CI/CD et déploiement. Les artefacts de conception restent dans `specs/001-walking-tracker/`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
