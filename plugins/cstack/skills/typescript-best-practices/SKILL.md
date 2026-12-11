---
name: typescript-best-practices
description: Type-safe TypeScript rules (discriminated unions, branded types, no `as` casts, boundary validation, exhaustiveness) with worked patterns. Use when writing or editing .ts or .tsx files. Not for JavaScript-only projects or build configuration.
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript best practices

Apply [`principle-type-system-discipline`](../principle-type-system-discipline/SKILL.md) first.

| Rule | Summary |
|------|---------|
| Discriminated unions | Model variants with a `kind` literal discriminant so impossible states can't be represented. No optional-field bags. |
| Branded types | Brand primitives with `& { readonly __brand: "X" }` so they can't be mixed up. Validate once at the boundary. A brand comes from a verifying type guard (`input is AgentId`), never from `as`. |
| Constructive modeling | Build the shape so the illegal value can't be constructed. `[T, ...T[]]` for non-empty, `[T, T][]` for even length, `start` plus `duration` for a range. Not a runtime guard, not a wish for refinement types. |
| Simplest total type | Keep `T[]` while every operation on it stays total. Strengthen to `NonEmpty<T>` only where the loose type forces `!`, a cast, or a "should never happen" throw. |
| `unknown` over `any` | External data is `unknown`. |
| Schemas before guards | Before hand-writing a property-by-property type guard, use the repository's runtime schema library and infer the type from the schema, such as `z.infer`. |
| No `as` casts | Every `as` is a runtime crash waiting. Cast only after validation. |
| Narrowing hierarchy | Discriminant switch > `in` operator > `typeof`/`instanceof` > user-defined type guard > `as`. |
| Type guards | Must verify the claim. A lying guard is worse than `as` because the bug hides behind a name that says it's safe. Name them `isX` or `hasX`. |
| Exhaustiveness | Inline `const _exhaustive: never = x;` in default arms so the compiler errors when a new variant is added. |
| `satisfies` over `as` | Validates the value without widening literal types. |
| Boundary validation | Parse where data crosses in, into a named domain type. `Record<string, unknown>` (however spelled) stops at that parse. Trust types inside. See [`principle-boundary-discipline`](../principle-boundary-discipline/SKILL.md). |
| Schema-derived types | Reach for `Pick`/`Omit`/`Parameters`/`ReturnType`/`Awaited`/`typeof` before declaring a new interface. |
| Object args | Pass objects, not positional, so argument order is self-documenting. Skip on hot paths (per-frame render, tokenizers, parsers). |
| Real tests | Don't mock what you can run. Prefer the framework's real test primitives with leak/disposable checks, and verify UI in a running build. Mock only what you can't run locally. |
| Structured telemetry | Prefer structured logger diagnostics with enough context to debug from an id. No `console.log` in shipped code. |

Read `references/patterns.md` for worked examples before writing a union, brand, or guard.

## Not for

- JavaScript-only files or generated `.d.ts` output.
- Style the repo's formatter or linter already enforces; run them instead.

## Done when

- `tsc --noEmit` (or the repo's typecheck script) passes and the repo's tests pass.
- The diff adds no `as`, `any`, or `!` without a validation or a comment naming why it is safe.

## If it fails

Fix the type that the error points at. Do not add `as`, `any`, or `// @ts-ignore` to silence it. When a union change breaks callers, update each caller through its exhaustiveness error. Stop and ask when the correct type needs a product decision.
