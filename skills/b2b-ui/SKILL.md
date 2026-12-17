---
name: b2b-ui
description: >-
  Rules for building and reviewing B2B application UI: dense, calm, data-heavy screens such
  as dashboards, tables, review queues, client and record detail pages, settings, forms, and
  live-update panels in web or Electron apps. Covers tone and density, theme tokens, number
  display, tables, loading/empty/error states, accessibility, motion, and component choice
  with shadcn/ui in a monorepo. Use when creating, restyling, or reviewing any React or
  shadcn screen or component in an internal or business app, or when the user asks to
  "make this look professional", "clean up this page", "design the UI for", or "review the
  UI". Not for marketing sites, landing pages, or brand experiments.
---

# B2B UI

B2B users spend hours a day in the app. They scan, compare and act. Good B2B UI is dense, calm, predictable and fast. It is not distinctive. When a choice is unclear, pick the option that is easier to scan and that matches the existing screens.

## Before you build

1. Find the app's `components.json`. In a monorepo, run `npx shadcn@latest info --json -c packages/<app>`. The command fails with `monorepo_root` at the repo root.
2. Read the existing screens near the one you change. Copy their layout, spacing, header pattern and table pattern.
3. Look for a component in this order: the project's own components and registry, then the shadcn registries (shadcn skill or MCP), then write a new one. In a monorepo, install with `npx shadcn@latest add <item> -c packages/<app>`.
4. Find the project's number and date format helpers. Use them. Do not write a new formatter.

## Tone and density

- Use neutral surfaces and one accent color. Save strong color for status and primary actions.
- No gradients, glows, shaders, glass effects, large hero blocks or decorative illustrations.
- Prefer compact sizes: `size="sm"` controls in toolbars and tables, and text-sm body text in data views.
- Keep one primary action per view. Other actions are secondary, ghost or in a menu.
- Use sentence case for labels, buttons and headings, unless the project already uses Title Case.
- Write short, specific labels: "Approve 3 actions", not "Continue".

## Tokens

- Use semantic theme tokens only: `bg-background`, `bg-muted`, `text-muted-foreground`, `border`, `text-destructive`, and similar.
- No raw palette colors (`bg-blue-500`), no hex values and no arbitrary values (`p-[13px]`, `rounded-[10px]`).
- Do not add new radii, shadows, font sizes or spacing steps. Use the scale that exists.
- Status colors come from the theme. If the theme has no success or warning token, add one to the theme. Do not hard-code one in a component.
- Every screen works in light and dark mode.

## Numbers

- Use `tabular-nums` on every number that people compare: table cells, totals, prices and percentages.
- Right-align numbers in tables. Align the column header with its numbers.
- Format with `Intl.NumberFormat` through the shared helper. Show units and signs on purpose: `+2.4%`, `$1,250.00`, `-$310`.
- Use the same precision down a column.
- Show changes with color and a sign or arrow. Do not use color alone.
- Animate a number only when it is a headline figure that changes live. Never animate table cells.

## Tables

- Tables are the main B2B view. Use TanStack Table with the shadcn `Table` for anything with sorting, filtering or selection.
- Sticky header. Left-align text and right-align numbers. Truncate long text and show the full text in a tooltip.
- Row selection shows an action bar with the count and the bulk actions.
- Put filters, sort, page and the selected tab in the URL.
- Large lists (more than about 100 rows) use server pagination or virtual scrolling.
- Click a row to open the detail view. Keep the list state when the user comes back.

## States

Each data view needs all of these states. Build them with the main view, not after it.

- **Loading:** skeletons that match the final layout. No layout shift when the data arrives.
- **Empty:** say what is missing and give the next action. Separate "no data yet" from "no results for these filters".
- **Error:** say what failed and how to fix it. Keep the rest of the page usable. Add a retry action.
- **Partial or stale:** show when data is old, still loading in part, or from a failed source.
- **Permission:** hide or disable actions the user cannot take, and say why when it is disabled.

## Live updates

- New items must not move the content under the user's cursor or focus. Add them at a stable place, or show a "3 new" control.
- Alerts that need action stay on screen until the user acts on them or dismisses them. Info updates can fade.
- Use `aria-live="polite"` for updates and `assertive` only for blocking alerts.
- Mark the age of each item ("2 min ago") when time matters.

## Forms and actions

- Labels above the fields. Errors inline under the field. Focus the first error on submit.
- Destructive actions need a confirm dialog with the object name, or an undo toast.
- Keep the submit button enabled until the request starts. Show the pending state on the button.
- Warn before the user leaves a page with unsaved changes.

## Accessibility

- Every interactive element has a visible `focus-visible` state and works with the keyboard.
- Every control has a label. Icon-only buttons have an `aria-label` and a tooltip.
- Use `<button>` for actions and links for navigation.
- Text contrast meets WCAG AA in both themes.

## Motion

- Use motion only to show a change of state: open, close, add, remove, reorder.
- Keep it short (150 to 200 ms) and animate only `transform` and `opacity`.
- Respect `prefers-reduced-motion`.

## Check your work

1. Check the change against `references/web-interface-guidelines.md`. These B2B rules take priority if the two conflict.
2. Use `references/b2b-patterns.md` for page layouts: queues, list and detail, settings, live panels.
3. After a visible UI change, run the `ui-reviewer` agent on the running app. If you do not have that agent, follow `.claude/agents/ui-reviewer.md` yourself. Fix the Blocker and High findings before you finish.
