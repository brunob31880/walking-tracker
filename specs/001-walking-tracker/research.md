# Research & Decisions — Walking Tracker Experience

## Decision 1: Offline session capture & synchronization
- **Decision**: Use the SvelteKit PWA shell with IndexedDB (via `idb`) for local session storage, coupled with the Background Sync API to enqueue POST `/sessions` payloads when connectivity resumes.
- **Rationale**: IndexedDB handles structured data (GPS samples, metrics) without size limits of localStorage, and Background Sync ensures automatic retries without requiring the user to reopen l'application.
- **Alternatives considered**:
  - **Service Worker cache-only**: insuffisant pour persister des données structurées et gérer les conflits.
  - **Supabase offline mode**: encore beta et couplerait le frontend au SDK fournisseur plutôt qu'aux contrats FastAPI.

## Decision 2: Distance & calorie estimation lorsque le GPS est dégradé
- **Decision**: Capturer les positions via l'API de géolocalisation Web avec `enableHighAccuracy`, compléter avec les capteurs de mouvement pour estimer les pas, et réconcilier côté backend en privilégiant la distance GPS quand le flag de qualité ≥ 0,8.
- **Rationale**: Offre un suivi résilient en extérieur comme en intérieur tout en gardant le calcul déterministe côté serveur.
- **Alternatives considered**:
  - **GPS-only**: échoue en intérieur et consomme plus de batterie.
  - **SDK fitness tiers**: coût de licence et problématiques de confidentialité.

## Decision 3: Notifications multi-plateformes
- **Decision**: Utiliser les notifications push Web (VAPID) et des notifications locales programmées via le service worker, avec un relais via Supabase Edge Functions pour email/SMS si l'utilisateur désactive les push.
- **Rationale**: Garantit la livraison des rappels même lorsque la PWA est fermée tout en offrant un canal de secours conforme.
- **Alternatives considered**:
  - **Invitations calendrier**: mises à jour complexes et dépendance au client.
  - **Bannières in-app**: inopérantes application fermée.

## Decision 4: Frontière API FastAPI ↔ Supabase
- **Decision**: FastAPI reste l'unique API backend; il se connecte à PostgreSQL (Supabase) via `asyncpg`. Les webhooks Supabase Auth notifient FastAPI (clé de service) pour provisionner les profils.
- **Rationale**: Centralise la logique métier, permet les jobs en arrière-plan (badges, recalculs) sans exposer Supabase RPC public.
- **Alternatives considered**:
  - **Client Supabase direct côté frontend**: dupliquerait les validations et complexifierait la queue offline.
  - **Couche GraphQL**: complexité inutile pour ce périmètre.

## Decision 5: Visualisations et UI
- **Decision**: Envelopper Chart.js dans des composants Svelte hydratés par les endpoints REST `/stats/*`, utiliser DaisyUI pour les cartes et `chartjs-adapter-date-fns` pour les axes temporels.
- **Rationale**: Chart.js couvre les besoins interactifs avec un coût d'intégration réduit et garde le bundle raisonnable.
- **Alternatives considered**:
  - **D3.js**: plus flexible mais coûteux en temps.
  - **Dashboards Supabase**: pas assez personnalisables pour la gamification.

Tous les précédents NEEDS CLARIFICATION sont résolus par ces décisions.
