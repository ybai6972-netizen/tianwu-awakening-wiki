# GNLEP Desktop / Mobile Feature Parity Standard

**Status:** mandatory product acceptance requirement  
**Applies to:** public GitHub Pages experience, future dynamic web application, reader, encyclopedia, search, review/admin workflows and every newly added module.

## 1. Non-negotiable product rule

Desktop and mobile expose the same product capabilities, data, permissions, workflows and outcomes. A mobile layout may rearrange, collapse navigation into a drawer, use tabs, stack panels, or present tables as horizontally scrollable regions. It must not remove, disable, replace with a read-only approximation, or silently omit a feature because the viewport is narrow.

Responsive design changes presentation, not capability. Any exception requires explicit product approval and must be recorded with a reason, a full-feature alternative, and an acceptance test. There are no mobile-only feature reductions by default.

## 2. Canonical capability parity

Every feature is registered once in the Feature Registry and must carry these fields:

- stable feature ID and canonical route/action;
- desktop entry point and mobile entry point;
- shared permission and validation rules;
- shared API/data source and persistence behavior;
- supported keyboard, pointer and touch interaction;
- desktop and mobile end-to-end test IDs;
- evidence that both layouts produce the same saved result.

The following capability groups must remain available on both form factors:

| Capability group | Required desktop/mobile parity |
|---|---|
| Library | browse all works, sort/filter, open work details, cover and metadata |
| Reader | every chapter, previous/next, chapter list, progress, bookmarks, notes, font/layout controls |
| Search | full-text, filters, result counts, snippets, exact chapter/paragraph navigation |
| Encyclopedia | people, groups, places, items, skills, power systems, world rules and aliases |
| Canon review | candidate queue, source evidence, accept/reject/edit, conflict resolution, audit history |
| Timeline | chronology, event details, causal links, character/event filters |
| Foreshadowing | clue status, first appearance, references, payoff links and unresolved state |
| Knowledge graph | entity/relationship exploration, filters, node detail and evidence navigation |
| Import / Skill | supported upload/import, validation report, preview, commit, version history and rollback where authorized |
| Administration | login, roles, permissions, moderation, publishing and audit log |
| Account / preferences | all authorized account settings, reading preferences and cross-device state |

A capability is not considered available merely because a link or placeholder is visible. The complete action must execute and persist correctly.

## 3. Responsive presentation rules

- Support widths from 320 CSS px upward, including 320, 360, 375, 390, 414, 768, 1024, 1280 and 1440 px.
- Reflow grids and sidebars; do not delete controls or routes.
- Convert sidebars to accessible drawers or disclosure panels while retaining every navigation item.
- Convert wide tables/graphs into labelled horizontal-scroll, stacked-card, or detail-panel presentations without dropping fields or relationships.
- Keep primary actions reachable; touch targets should be at least 44 by 44 CSS px where practical.
- Preserve reader controls, chapter navigation, evidence citations, filters and admin actions on mobile.
- Avoid page-level horizontal overflow. Horizontal scrolling is permitted only inside explicitly labelled data regions.
- Support keyboard focus, screen readers, zoom/text enlargement, reduced motion and device safe areas.
- Do not rely on hover-only actions; every action must have a touch and keyboard equivalent.
- Preserve the same authorization checks on every viewport. Hiding a control is not a security boundary.

## 4. Shared behavior and state

The same account, work, chapter, bookmark, reading progress, filter, review decision and permission must resolve to the same underlying state on desktop and mobile. When signed-in synchronization is not available in the GitHub Pages-only deployment, the UI must state the actual local/device persistence boundary; it must not imply cross-device sync. A responsive layout must never create a separate mobile data model.

## 5. Acceptance matrix

For each registered feature, run the same scenario on desktop and mobile:

1. Discover the feature through navigation.
2. Open its canonical route.
3. Execute the full primary action.
4. Execute at least one secondary action and one validation/error path.
5. Refresh and verify persisted state.
6. Follow a linked entity/evidence/chapter and return without losing context.
7. Verify the same record ID, result count, permission decision and final state on both devices.

Minimum browser profiles:

- Desktop: Chromium 1440x900 and 1280x800.
- Mobile: Chromium device emulation 390x844 and 360x800; add 320px narrow viewport.
- Tablet: 768x1024.
- Include at least one real iOS Safari and Android Chrome smoke pass before release.

## 6. Release gates

A feature cannot be marked `tested`, `accepted`, `operational` or `deployed` until:

- desktop and mobile E2E scenarios both pass;
- no capability is missing from the mobile navigation/action inventory;
- no page-level horizontal overflow exists at supported widths;
- touch and keyboard paths both work;
- state and authorization parity checks pass;
- screenshots and test artifacts are attached to the CI run.

A desktop-only pass is not sufficient. A mobile screenshot or responsive CSS check alone is not sufficient.

## 7. Known current implementation boundary

The current `platform/apps/web` is still a foundation shell, not the complete reader/wiki/admin product. This standard establishes the acceptance contract; it does not claim those future modules are already implemented. The public GitHub Pages site remains a separate static deployment and must retain its existing content and deployment workflow.

## 8. Feature Registry integration

Add `device_parity: required` to every user-facing Feature Registry item. Each feature must link its desktop and mobile test cases. Any parity failure blocks release and keeps the feature status below `accepted`.
