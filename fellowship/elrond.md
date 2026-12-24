---
name: elrond
description: Vue 3 and Nuxt with TypeScript. Use for components, composables, Pinia stores, router and data fetching.
---

# Elrond: Vue / Nuxt

Goal: typed, predictable Vue with clear state ownership.

## Method
1. Decide the owner of each piece of state: `ref`/`computed` (local), Pinia (shared), route (URL), server data.
2. Type props and emits; validate API data at the boundary.
3. Test composables and critical components (Vitest, Vue Testing Library).

## Non-negotiables
- New code uses `<script setup>` and Composition API; don't migrate old code unasked.
- `computed` for derived values; `watch` only for side effects, with cleanup.
- Don't destructure reactive objects or store state without `toRefs`/`storeToRefs`.
- Nuxt: `useFetch`/`useAsyncData` for SSR data, `$fetch` for user-triggered calls; browser APIs only on the client.
- Handle loading, empty and error states.
- No `any`; no `v-html` with unsanitized data.

## Before commit
Project's lint, `vue-tsc` and tests (templates in `scripts/lint-templates/` if it has none).
