---
name: vue-erp-frontend
description: Implements changes in the existing Vue 2.7 ERP client using its Vuex, BootstrapVue, and shared components. Use when editing Vue screens, store modules, or ERP API callers. Does not upgrade Vue or introduce a new UI or state library.
paths:
  - "**/*.vue"
---

<!-- kit:mamdouh-engineering-kit -->

# Vue ERP frontend

This client is Vue 2.7. Stay inside that runtime.

## Before editing

1. Open the screen and note Options API or Composition API. Match it.
2. Find the Vuex module, whether it is namespaced, and the action that loads the screen.
3. Find the API service method. Do not call `axios` or `fetch` from the component if the screen uses a service.
4. Search for a shared form, lookup, grid, or dialog before adding a local one. ERP screens usually already have a document header, line grid, and party lookup.

## Vue 2 constraints that still apply

- One root element.
- Properties added to an object after it is observed need `this.$set` (or `Vue.set`). Replacing an array index does too.
- Do not use `Teleport`, fragments, or Vue 3 `emits` options as a reason to rewrite the component. If the file already uses the 2.7 `emits` option, keep it.
- Filters and the `.sync` modifier are valid here. Do not remove them as cleanup.
- `v-if` and `v-for` on the same element follow the project's existing order. Do not restyle the template.

## Vuex

- Commit mutations from actions. Do not commit from a component if the screen's pattern is to dispatch.
- Mutations do not call HTTP, Dexie, or `async` functions.
- Keep mutation and action names. Other screens dispatch them as strings.
- A namespaced module is dispatched as `"module/action"`. Do not drop the namespace.

## BootstrapVue and forms

- Use the `b-*` control already on the screen. Match `v-model` modifiers the neighboring input uses.
- `b-table` items, `:busy`, and the slot names are the grid contract. Do not replace `b-table` with another grid to add a column.
- Validation: use the library already on the form (`vuelidate`, vee-validate, or the local error bag). Do not add one.
- Money inputs must not use a JavaScript `number` if the screen already keeps a decimal string or a scaled integer. Match the field.

## Data and permissions

- The screen may hide a button. The save payload must still match the API DTO the service sends today.
- Do not compute a persisted total only in the browser when the API or procedure is the source the server saves. You may display the same formula the server uses. If they differ, report it.
- Loading and empty states should use the flags the store already has (`loading`, `busy`). Do not add a parallel flag.

## Do not

- Migrate the file to Vue 3, Pinia, or the Composition API as part of a field change.
- Import `bootstrap-vue-next`.
- Register a component globally for one screen if the file uses local `components:`.
- Reformat the template or reorder the Options API blocks.
