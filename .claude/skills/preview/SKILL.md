---
name: preview
description: Launch this project's index.html in a real browser and verify a change. Use whenever you've edited index.html and want to check it actually works, not just that it looks right on paper.
---

This project is a single static `index.html` with no dev server. To preview it:

1. Start a local static server in the project directory (any free port), running it in the background:
   `python -m http.server 8811`
   Confirm it's up with a quick `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8811/index.html` before moving on.

2. Load the `claude-in-chrome` browser tools if they're deferred, then get a tab via `tabs_context_mcp` (`createIfEmpty: true`) and navigate to `http://localhost:8811/index.html`.
   **Do not use a `file://` URL** — the browser automation extension refuses to interact with it.

3. **The browser aggressively caches this page.** After editing `index.html` and re-navigating to the same URL, the old version can still be served. Append a cache-busting query string on every reload while iterating, e.g. `http://localhost:8811/index.html?v=2`, bumping the number each time. If a function you just added shows up as `undefined` in the console, this is almost always why — reload with a fresh `?v=`, don't assume the edit failed.

4. The `computer` screenshot action has been unreliable in this environment (frequent `Page.captureScreenshot` timeouts). Don't loop retrying it. Prefer functional verification instead:
   - `get_page_text` to check rendered content/structure
   - `read_console_messages` (`onlyErrors: true`) to catch JS errors
   - `javascript_tool` to call the app's own functions directly (e.g. `addTodo(...)`, `toggleCompleted(...)`), inspect `localStorage.getItem('todos')`, and read `getComputedStyle(...)` for CSS checks — this project's functions are plain top-level `function` declarations, so they're reachable on `window` from the console
   If a screenshot is genuinely needed, one retry is reasonable; after that, fall back to the above and say so rather than fabricating what the page looks like.

5. When done: clear any test data you wrote (`localStorage.removeItem('todos')`), close the tab, and stop the background `http.server` process.
