# Feature Specification: Walking Tracker Experience

**Feature Branch**: `001-walking-tracker`  
**Created**: 2025-11-21  
**Status**: Draft  
**Input**: User description: "Application de suivi de marche quotidienne avec :
- Comptes utilisateurs avec authentification sécurisée
- Profil utilisateur avec poids, taille, âge, sexe, niveau de forme
- Calcul personnalisé de plans de marche (durée, distance, fréquence)
- Suivi quotidien avec enregistrement des sessions
- Tableau de bord avec progression et statistiques
- Notifications de rappel pour les sessions
- Interface responsive (mobile first)
- Support offline pour l'enregistrement des marches
- Export des données d'activité
- Badge et système de gamification"

## Clarifications

### Session 2025-11-21

- Q: Comment gérer le consentement pour les fonctionnalités sensibles (rappels, exports, partage) ? → A: Opt-in explicite par fonctionnalité avec horodatage conservé dans le profil.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sécuriser mon compte et mon profil (Priority: P1)

En tant que nouveau marcheur, je crée un compte, complète mon profil santé (poids, taille, âge, sexe, niveau de forme) et configure mes préférences de marche afin d'obtenir un plan personnalisé fiable.

**Why this priority**: Sans profil fiable et authentifié, les plans personnalisés, les statistiques et les notifications ultérieures ne peuvent pas fonctionner.

**Independent Test**: Vérifier qu'un utilisateur peut s'inscrire, confirmer son identité, compléter son profil et recevoir un premier plan de marche sans dépendre d'autres fonctionnalités.

**Acceptance Scenarios**:

1. **Given** un utilisateur non inscrit, **When** il saisit des informations d'inscription valides et confirme son adresse courriel, **Then** un compte sécurisé est créé et il accède à l'écran de profil.
2. **Given** un utilisateur connecté, **When** il renseigne ses attributs physiques et son niveau de forme, **Then** un plan de marche initial (durée, distance, fréquence) est généré et stocké.

---

### User Story 2 - Enregistrer une marche quotidienne même hors ligne (Priority: P1)

En tant qu'utilisateur régulier, je dois pouvoir lancer, mettre en pause et terminer une session de marche, même sans connexion, et synchroniser ensuite mes données pour suivre ma progression quotidienne.

**Why this priority**: Le suivi des marches est le cœur de l'application et doit fonctionner partout où l'utilisateur marche.

**Independent Test**: Simuler une session en mode avion, capturer durée/distance/calories, puis synchroniser une fois la connexion rétablie et vérifier la présence de la session dans l'historique.

**Acceptance Scenarios**:

1. **Given** une session démarrée hors ligne, **When** l'utilisateur termine la marche, **Then** la session est stockée sur l'appareil avec heure, distance estimée et effort.
2. **Given** des sessions stockées localement, **When** le réseau revient, **Then** elles sont automatiquement synchronisées et apparaissent dans l'historique sans doublons.

---

### User Story 3 - Visualiser ma progression et mes badges (Priority: P2)

En tant qu'utilisateur assidu, je veux consulter un tableau de bord responsive montrant ma progression hebdomadaire/mensuelle, mes statistiques clés et les badges gagnés afin de rester motivé.

**Why this priority**: La visualisation et la gamification entretiennent l'engagement et réduisent l'abandon.

**Independent Test**: Alimenter le compte avec des sessions enregistrées, ouvrir le tableau de bord sur mobile et bureau et vérifier l'affichage cohérent des indicateurs et badges.

**Acceptance Scenarios**:

1. **Given** un historique de sessions, **When** l'utilisateur ouvre le tableau de bord, **Then** il voit les indicateurs (distance cumulée, durée moyenne, fréquence respectée) et des comparaisons temporelles.
2. **Given** des badges disponibles, **When** un objectif est atteint, **Then** le badge correspondant est attribué, affiché sur le tableau de bord et notifie l'utilisateur.

---

### User Story 4 - Recevoir des rappels adaptés à mon plan (Priority: P3)

En tant qu'utilisateur occupant, je souhaite recevoir des notifications de rappel avant mes sessions planifiées, avec possibilité de les reprogrammer ou de les ignorer pour rester en cohérence avec mon plan personnalisé.

**Why this priority**: Les rappels réduisent l'oubli des sessions et améliorent le respect du plan.

**Independent Test**: Configurer un plan avec trois sessions hebdomadaires, observer la réception des rappels sur mobile, modifier une notification et vérifier la mise à jour du plan.

**Acceptance Scenarios**:

1. **Given** un plan actif, **When** l'heure d'une session approche, **Then** l'utilisateur reçoit une notification push ou locale avec actions rapides (démarrer, reporter, ignorer).
2. **Given** un rappel reporté, **When** l'utilisateur choisit une nouvelle heure, **Then** le plan et le calendrier se mettent à jour et la prochaine notification reflète le changement.

---

### Edge Cases

- Synchronisation intermittente : que se passe-t-il si l'utilisateur alterne rapidement entre connexion et mode hors ligne pendant une session ?
- Sessions dupliquées : comment éviter de compter deux fois la même marche lorsque l'utilisateur relance une synchronisation manuelle ?
- Plans obsolètes : comment gérer l'ajustement automatique d'un plan lorsque les attributs du profil changent (poids, niveau de forme) ?
- Notifications silencieuses : que faire si l'utilisateur désactive les notifications système mais souhaite recevoir des rappels par un autre canal ?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Le système DOIT permettre la création de comptes sécurisés avec vérification d'identité (email ou téléphone) et options de récupération.
- **FR-002**: Le système DOIT stocker et mettre à jour les attributs du profil (poids, taille, âge, sexe, niveau de forme, objectifs personnels) et recalculer les plans associés.
- **FR-003**: Le système DOIT générer des plans de marche personnalisés incluant durée par session, distance estimée, fréquence hebdomadaire et intensité recommandée.
- **FR-004**: Les utilisateurs DOIVENT pouvoir démarrer, mettre en pause, reprendre et terminer une session de marche avec suivi automatique ou manuel des métriques.
- **FR-005**: Le système DOIT enregistrer les sessions hors ligne sur l'appareil et les synchroniser de manière fiable dès qu'une connexion est disponible, sans perte ni doublon.
- **FR-006**: Le tableau de bord DOIT afficher des statistiques quotidiennes/hebdomadaires/mensuelles, des tendances et la progression vers les objectifs.
- **FR-007**: Le système DOIT attribuer des badges et points de gamification basés sur des jalons (distance cumulée, séries de jours actifs, objectifs atteints) et les afficher dans le profil.
- **FR-008**: Les utilisateurs DOIVENT recevoir des notifications de rappel configurables (push ou locales) liées à leur plan, avec options de report/annulation.
- **FR-009**: Le système DOIT supporter une interface responsive (mobile-first) garantissant l'accès aux principales fonctionnalités sur smartphone, tablette et desktop.
- **FR-010**: Le système DOIT permettre l'export des données d'activité (sessions, plans, badges) dans un format standard lisible (p. ex. CSV ou PDF) partageable avec un coach ou médecin.
- **FR-011**: Le système DOIT fournir une vue d'historique détaillée des sessions avec filtres par date, type de terrain ou intensité.
- **FR-012**: Le système DOIT protéger les données personnelles (profil, historique, badges) via contrôle d'accès et consentement explicite pour toute utilisation externe, en exigeant un opt-in distinct par fonctionnalité sensible (rappels, exports, partage) et en consignant l'horodatage + portée du consentement dans le profil utilisateur.

### Key Entities *(include if feature involves data)*

- **Utilisateur**: Identité authentifiée, informations de contact, préférences de notification et paramètres de confidentialité.
- **Profil Santé**: Attributs biométriques et niveau de forme qui alimentent les calculs de plan ; lié 1:1 à l'utilisateur.
- **Plan de Marche**: Ensemble d'objectifs (fréquence, durée, distance) générés à partir du profil ; versionné lorsqu'il est recalculé.
- **Session de Marche**: Occurrence enregistrée avec date/heure, durée, distance estimée, calories/effort, statut de synchronisation.
- **Badge & Gamification**: Récompenses avec critères d'obtention, date d'acquisition, points associés.
- **Notification**: Rappels programmés, canal (push/local), statut (envoyée, reportée, ignorée).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 95 % des utilisateurs complètent l'inscription et le profil initial en moins de 5 minutes selon les tests d'utilisabilité.
- **SC-002**: 90 % des sessions enregistrées hors ligne sont synchronisées automatiquement dans les 10 minutes suivant le retour du réseau, sans doublon.
- **SC-003**: Le tableau de bord affiche les indicateurs clés en moins de 2 secondes sur un appareil mobile de milieu de gamme avec un historique de 6 mois.
- **SC-004**: Les rappels réduisent de 30 % le nombre de sessions manquées sur une période de 4 semaines par rapport aux utilisateurs sans notifications actives.
- **SC-005**: Au moins 70 % des utilisateurs actifs gagnent un badge au cours du premier mois, indiquant que la gamification est efficace.

## Assumptions

- Les notifications push reposent sur les services natifs des plateformes mobiles ; pour les utilisateurs web, des notifications locales ou emails sont utilisés comme alternative.
- L'estimation de distance pour les sessions hors ligne s'appuie sur les capteurs de l'appareil et est recalibrée lors de la synchronisation si des données GPS deviennent disponibles.
- L'export de données est limité à l'utilisateur propriétaire et nécessite une confirmation explicite à chaque génération afin de protéger la confidentialité.
