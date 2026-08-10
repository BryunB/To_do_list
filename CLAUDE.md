# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A personal to-do list app, in Korean. Currently a single static file, `index.html`, containing all HTML/CSS/JS inline — no build tools, package manager, or framework. The user is open to adding tooling (npm, a bundler, etc.) later if a real need comes up, but don't introduce it unprompted; keep changes as plain HTML/CSS/JS unless asked.

This directory is not yet a git repository. Don't assume branch/PR/commit conventions exist — ask before initializing git or suggesting a workflow that depends on it.

## Data model

Each to-do is `{ id, title, category, dueAt, completed, createdAt, updatedAt }`, stored as a JSON array in `localStorage` under the key `todos`. `category` is one of `업무` / `개인` / `기타`. `dueAt` is the raw value of a `datetime-local` input (or `null`) — format it manually (see `formatDue` in `index.html`) rather than relying on `Intl.DateTimeFormat`, which renders midnight as "24:00" in this environment.

## Design system

CSS custom properties defined on `:root` (light palette) and re-defined inside `@media (prefers-color-scheme: dark)` — no light/dark toggle in the UI, it follows the OS setting. Categories are color-coded via `[data-category="..."]` attribute selectors on list items, not inline styles or JS-computed colors. Keep all user-facing text in Korean.

## Linting

`npm run lint` runs ESLint and Stylelint against the inline `<script>`/`<style>` in `index.html` (via `eslint-plugin-html` / `postcss-html`). Run it after editing `index.html`, but only when asked — the user prefers to trigger it manually rather than have it run automatically after every edit. `no-descending-specificity` is disabled in `.stylelintrc.json` since the stylesheet is organized by feature/section, not by cascade order.

## Previewing changes

There's no dev server script. Use the `preview` skill to launch the app and check changes in a real browser — it covers the local-server workaround needed because the browser automation extension can't open `file://` URLs directly.
