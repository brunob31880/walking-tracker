# Data Model — Walking Tracker Experience

## Overview

Le modèle de données supporte l'authentification Supabase, les profils santé, les plans personnalisés, le suivi de sessions hors ligne/online, les statistiques et la gamification. Toutes les entités persistées résident dans PostgreSQL (Supabase). Le frontend stocke temporairement certaines données dans IndexedDB (sessions en attente, métriques brutes), puis les synchronise avec FastAPI.

## Entity Catalog

### 1. User
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| id | UUID | Primary key, fourni par Supabase Auth | Référence unique pour tout le domaine |
| email | Text | Format email, unique | Authentification principale |
| phone_number | Text | Optionnel, E.164 | Support SMS pour rappels |
| auth_provider | Enum(`password`,`oauth`,`otp`) | Default `password` | Audit de sécurité |
| onboarding_completed_at | Timestamptz | Nullable | Permet gating de fonctionnalités |
| created_at / updated_at | Timestamptz | Auto | Traçabilité |

**Relationships**: 1:1 avec `HealthProfile`, 1:N avec `WalkSession`, `ReminderNotification`, `BadgeGrant`, `PlanVersion`.

### 2. HealthProfile
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| user_id | UUID | PK/FK → User.id | Shared primary key |
| weight_kg | Numeric(5,2) | 30–250 | Validations côté API |
| height_cm | Numeric(5,2) | 100–220 | |
| birthdate | Date | >=1900-01-01 | Calcul âge |
| biological_sex | Enum(`female`,`male`,`other`,`prefer_not`) | Required | |
| fitness_level | Enum(`beginner`,`intermediate`,`advanced`) | Required | Influence le plan |
| goals | Jsonb | Validé par schéma | Permet objectifs custom |
| last_recalculated_plan_at | Timestamptz | Nullable | Trigger recalcul |

**Relationships**: 1:1 User ; déclencheur pour `PlanVersion`.

### 3. PlanVersion
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| id | UUID | PK | |
| user_id | UUID | FK → User.id | |
| version | Int | Auto increment per user | Historique |
| schedule | Jsonb | Objet { weekly_frequency:int, sessions:[{day,time,duration_min,distance_km,intensity}] } | Validé | |
| intensity | Enum(`low`,`moderate`,`high`) | | |
| next_review_at | Date | Recalcule plan | |
| status | Enum(`active`,`superseded`) | | |
| created_at | Timestamptz | | |

**Relationships**: 1:N vers `ReminderNotification` (instances), 1:N vers `WalkSession` (sessions planifiées).

### 4. WalkSession
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| id | UUID | PK | |
| user_id | UUID | FK → User.id | |
| plan_version_id | UUID | FK → PlanVersion.id | Nullable (sessions libres) |
| started_at | Timestamptz | Required | |
| ended_at | Timestamptz | Must be >= started_at | |
| duration_min | Numeric(5,2) | Auto calculé | |
| distance_km | Numeric(6,3) | >=0 | |
| steps | Int | >=0 | |
| calories | Int | >=0 | |
| intensity | Enum(`low`,`moderate`,`vigorous`) | Optionnel | |
| source | Enum(`gps`,`manual`,`synced_offline`) | Required | |
| sync_status | Enum(`pending`,`synced`,`error`) | Default `pending` | reflète queue offline |
| raw_trace | Jsonb | Trajectoire compressée | conservée 30 jours |
| created_at / updated_at | Timestamptz | | |

### 5. ReminderNotification
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| id | UUID | PK | |
| user_id | UUID | FK → User.id | |
| plan_version_id | UUID | FK → PlanVersion.id | |
| scheduled_for | Timestamptz | Required | |
| channel | Enum(`push`,`email`,`sms`,`local`) | Multi-envoi via table join si nécessaire |
| status | Enum(`scheduled`,`sent`,`snoozed`,`cancelled`) | |
| snoozed_until | Timestamptz | Nullable | |
| payload | Jsonb | message/template | |
| created_at / updated_at | Timestamptz | | |

### 6. BadgeCatalog & BadgeGrant
- **BadgeCatalog**: définit les badges disponibles.
  - fields: `id (text)`, `name`, `description`, `criterion_type (enum distance/streak/plan_adherence)`, `threshold_value`, `icon_url`, `created_at`.
- **BadgeGrant**: badges obtenus par utilisateur.
  - fields: `id uuid`, `user_id`, `badge_id`, `earned_at`, `progress_pct`, `source_session_id` (nullable).

### 7. ExportRequest
| Field | Type | Rules | Notes |
|-------|------|-------|-------|
| id | UUID | PK | |
| user_id | UUID | FK | |
| format | Enum(`csv`,`pdf`) | | |
| requested_at | Timestamptz | | |
| expires_at | Timestamptz | 7 jours max | |
| status | Enum(`pending`,`ready`,`failed`) | | |
| download_url | Text | Signed Supabase Storage URL | |
| failure_reason | Text | Nullable | |

### 8. DeviceCapability (optionnel)
Permet d'enregistrer si l'appareil autorise GPS, notifications, motion sensors pour affiner les comportements offline.

## Derived Views / Aggregations
- **UserStatsDaily** (materialized view): agrège distance, durée, calories par jour pour alimenter le dashboard rapidement.
- **PlanAdherence**: compare sessions complétées vs planifiées (pour badges et rappels).

## Data Lifecycle & Privacy Notes
- Sessions brutes (raw_trace) purgées après 30 jours pour réduire stockage.
- ExportRequest URLs expirent sous 7 jours et nécessitent confirmation explicite avant génération.
- IndexedDB contient uniquement des sessions `sync_status=pending` ; purge locale après confirmation serveur.

## Validation & Triggers
- Trigger Postgres recalculant PlanVersion quand `health_profile` évolue significativement.
- Jobs programmés (worker) calculent `BadgeGrant` quotidiennement et envoient notifications correspondantes.
- Contraintes uniques: `(user_id, version)` sur PlanVersion, `(user_id, badge_id)` sur BadgeGrant (unique partial `status='earned'`).
