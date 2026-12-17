---
name: react-nextjs-engineering
description: Implements changes in an existing React or Next.js app using its router, MUI theme, and React Hook Form patterns. Use when editing TSX pages, forms, or route handlers. Does not apply Vue ERP patterns or add a UI or form library.
---

<!-- kit:mamdouh-engineering-kit -->

# React and Next.js

Detect the app before editing. App Router has `app/` and Server Components. Pages Router has `pages/`. A Vite or CRA React app has neither data-fetch convention. Follow the one this repository uses.

## Before editing

1. Open the nearest page and note client versus server. A file with `"use client"` or with `useState`, `useEffect`, or React Hook Form stays a client component.
2. Open one existing MUI form. Note `Controller` versus `register`, the shared `TextField` wrapper, and how errors are shown.
3. Open the fetch used by that page: server component call, route handler, `getServerSideProps`, or a client API module. Reuse it.
4. Check the path alias in `tsconfig.json` before importing.

## Next.js

- Do not add a Pages route to an App Router app, or the reverse.
- Do not import a client form into a Server Component. Put the form in the client file the page already splits out, or follow the split a sibling page uses.
- Route handlers and server actions must use the auth helper the project already calls. Do not trust a tenant or user id from `formData` when the session helper exists.
- Keep search-param names. A renamed query key breaks bookmarks and the current client.

## Forms and MUI

- One input is either controlled through React Hook Form or uncontrolled. Do not set both `value` and `register` on the same MUI input. Use the `Controller` pattern the form already uses.
- Validation rules live in the resolver or `rules` the neighboring form uses (Zod or Yup only if that package is already imported in the app).
- Money and quantity fields: keep them as strings until the submit mapper if that is what the other forms do. Do not coerce with `parseFloat` in the component if a mapper already produces the API decimal.
- Use theme spacing, the existing `Dialog`, and the shared button. Do not add a second component library.

## Data

- Match the API client's error handling. Do not add React Query or SWR for one screen if the page fetches in `useEffect` or on the server.
- A response type is the type the client already parses. Do not widen it with a required field the server does not always send.
- Loading and error UI should use the existing pattern (suspense boundary, a local `status`, or a snackbar helper).

## Do not

- Convert the page to a different router or to Vue.
- Add MUI, Emotion, or React Hook Form to a project that does not already depend on them.
- Disable the TypeScript error with `any` or `@ts-ignore` to finish a form. Fix the props against the existing component's types.
- Memoize the page by default. Extract a child only when the file already does that for the same reason.
