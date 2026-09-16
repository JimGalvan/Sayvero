# CLAUDE.md

## Required reading

Read `docs/conventions.md` before writing code. It defines the project structure,
layer boundaries, and naming rules, and it is authoritative on all three.

## Coding conventions

- Favor readable code.
- Don't write comments (class, method, inline).
- Check for existing reusable code before creating a new method, class, utility, or script.
- Avoid magic numbers; put constants in `constants` files.
- Put models in `models` files, exceptions in `exceptions` files.
- Put reusable helpers in `<name>_utils` files as a class of `@staticmethod`s: `Utils.perform_util()`.
- Use UUIDs for IDs unless there's a reason not to.
- Minimize blank lines, except to break up long blocks.
- Skip try/except and defensive checks unless a real failure is known; prefer `if var:` over explicit comparisons.
- Persistence models inherit a `Base` (UUID `id`, `created_at`, `updated_at` in UTC); create them if missing.
- Use the ORM, not raw SQL.
- Use normal for loops instead of short-hands

## Django

- No JavaScript embedded in templates.
- Build reusable components as templates.

## Commits

- One sentence or less per message.
- No author/attribution lines.
- Commit in small batches.

## Stack

- Fullstack web: Django backend; HTML/CSS/JS with Alpine.js, Tailwind, django-htmx.
- Desktop: PySide.
- Standalone Servers: FastAPI with SQLAlchemy.
