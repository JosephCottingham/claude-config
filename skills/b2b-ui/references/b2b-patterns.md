# B2B Page Patterns

Use these layouts as defaults. If the project already has a pattern for the same page type, follow the project.

## Review queue

Users work through items one by one: approve, reject, edit or assign.

- A table or list on the left with status, owner, age and priority columns. A filter bar above it with saved views.
- The detail pane opens on the right, or as a full page on narrow windows.
- The detail pane shows the item, its source and evidence, and the actions in a fixed footer.
- Keyboard: `j`/`k` or arrows to move, and one key for each main action. Show the keys in tooltips.
- After an action, move to the next item. Keep a short undo window.
- Show the queue count and the user's progress.

## List and detail

Use this pattern for clients, accounts, records and jobs.

- The list page has a title, a count, a search field, filters, and one primary action ("New client").
- The detail page has a header with the name, status, key facts and actions. Tabs or sections come below it.
- The key facts are a compact grid of label and value pairs. Numbers use `tabular-nums`.
- Related records appear as small tables with a "View all" link, not as long cards.
- Show the source and the last update for data that comes from a pipeline or an import.

## Settings

- A left nav with sections and the content on the right. One form for each section.
- Each section saves on its own with an explicit Save button. Do not auto-save mixed forms.
- Put danger actions in a separate section at the end, with a confirm step.

## Dashboard

- Start with 3 to 5 stat tiles: label, value, change and period. No more.
- Then the charts and tables people use to act. Remove a chart that leads to no action.
- Every tile and chart links to the list that explains it.
- Use the same time period selector for the whole page.

## Live panel (copilot, monitor, feed)

- A narrow column of cards, newest first or grouped by topic. Each card has a type, a title, one or two lines of body text, the time, and at most two actions.
- Alerts that need action are visually different from suggestions: a status color, an icon and a stable position at the top.
- Do not reorder cards while the user reads or hovers. Show a "N new" control instead.
- Show the connection state (live, reconnecting, offline) in a small, fixed place.
- Collapse old cards. Do not delete them during the session.

## Numbers in text and tiles

- Currency: the symbol, thousands separators and fixed decimals for the column or tile.
- Percentages: one decimal place by default, and a sign for changes.
- Large values in tiles: compact notation (`$1.2M`) with the full value in a tooltip. Tables show the full value.
- Dates: relative time for recent events, an absolute date for older ones, and the full timestamp in a tooltip.
