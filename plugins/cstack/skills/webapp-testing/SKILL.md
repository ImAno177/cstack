---
name: webapp-testing
description: "Prove a web app works the way a user would: drive its flows in a real browser with Playwright, assert what the user sees and what was stored, and keep screenshots, console errors, and failed requests as evidence. Use for web UI QA, reproducing a browser bug, or Playwright tests. Not for a reusable project harness; use create-verification-skill."
license: MIT
---

# Web app testing

A frontend change is verified only when a browser ran the flow and you looked at the result.

## Set up

Start the dev server in the background, wait until the URL answers, and stop it at the end. Use the project's Playwright setup if it has one; otherwise a scratch script outside the repo (`npm i -D @playwright/test`, `npx playwright install chromium`). Add Playwright to the project only if the user wants permanent tests.

## Drive the flows

- Write each flow as steps and an expected outcome first.
- Locate as a user would (`getByRole`, `getByLabel`, `getByText`), not by layout CSS.
- Wait on conditions (`expect(...).toBeVisible()`, `waitForURL`, `waitForResponse`), never fixed sleeps.
- Assert what the user sees and, where it matters, what was stored.
- Cover validation errors, empty states, failing requests (`page.route`), and a mobile viewport.

## Evidence

- Fail on unexplained `console` errors, `pageerror`, and 4xx/5xx responses.
- Screenshot each checkpoint and look at it; a pass with an error banner on screen is not a pass.
- Keep traces on failure and quote the first real error, not the final timeout. Never loosen an assertion to pass.

## Hand back

Flows and results, the rerun command, key screenshots, errors found, and flows not tested. To make the flows a repeatable harness, use `create-verification-skill`.
