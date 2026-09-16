# Project Structure Conventions

Where code lives in a backend service, stated in terms of roles rather than
libraries. Copy this file into a project as `CONVENTIONS.md` or `CLAUDE.md`.

## 1. Package layout

Packages are named after the layer, never after a feature.

```
<entrypoint>     composition root: application object, middleware, route registration, startup hooks
controller/      transport boundary
core/            business logic and orchestration
domain/          data shapes, no behavior
  dto/           external contracts, grouped in a folder per feature
  entities/      persistence models
  model/         internal value objects and enums
  mapper/        entity -> dto translation
  constants/     tunables and failure taxonomies
repository/      persistence access
services/        one class per external system
providers/       abstraction over interchangeable services
common/          cross-cutting: persistence setup, config loading, factory, helpers
tests/
```

Optional top-level packages (`prompts/`, `jobs/`, `migrations/`) sit beside these
rather than inside them.

`controller/` is the transport boundary whatever the transport is. HTTP routes,
message-queue consumers, gRPC handlers, and CLI commands all live there.

## 2. Dependency direction

| Layer        | May import                                                 |
|--------------|------------------------------------------------------------|
| `controller` | `core`, `domain`, `repository`, `common`                   |
| `core`       | `domain`, `repository`, `services`, `providers`, `prompts` |
| `repository` | `domain`, `common`                                         |
| `providers`  | `domain`, `services`                                       |
| `services`   | `domain.constants` only                                    |
| `domain`     | `domain`                                                   |
| `common`     | anything (it is the wiring layer)                          |

No upward imports. A service never knows a core exists. `domain` imports nothing
from outside `domain`. If two cores need each other, the shared part belongs in a
policy module or in `domain`.

## 3. Naming

- snake_case filenames without exception, including modules that hold a single
  class: `source_index_core.py` defines `SourceIndexCore`.
- The suffix declares the layer: `_controller`, `_core`, `_service`,
  `_repository`, `_provider`, `_policy`, `_mapper`, `_constants`.
- No leading-underscore names for private members. Dunders are fine.
- Test modules mirror the module under test: `tests/test_source_index_core.py`.

## 4. What belongs in each layer

**controller/** — One module per resource, declaring that resource's routes and
nothing else; the composition root registers them. No branching, no I/O, no logic
past delegating to a core. Split the route prefix by audience and version: a public
prefix for outside callers, an internal prefix for service-to-service calls. A
breaking change gets a new version prefix with its own core, policy, and storage
namespace, leaving the live version untouched.

**core/** — One workflow per core, end to end. Collaborators arrive through the
constructor; nothing is constructed inside. Past roughly 300 lines, split the rules
out into a policy module (`*_policy.py`). No literal tunables; they live in
`domain/constants/`.

**domain/** — Data shapes only. Nothing here performs I/O or makes a decision.
`dto/` carries external contracts and their validation, one folder per feature.
`entities/` carries persistence models, one per table, with shared columns in a
mixin. `model/` carries immutable value objects and enums passed between layers,
touching neither the database nor the wire. `mapper/` carries stateless translation
between the two. `constants/` carries one small module per concern, with failure
taxonomies as enums rather than strings.

**repository/** — One class per aggregate root. Each method acquires and releases
its own connection; callers never pass one in, so a workflow needing several writes
in one transaction gets a single method rather than a shared handle. Returns
entities, never contracts or driver result objects.

**services/** — One class per external system, named for the system. Credentials
and config arrive as constructor arguments; a service never reads the environment.
Thin by design: translate arguments, call the client, return plain types. Retry
policy, fallbacks, and caching decisions belong in `core`.

**providers/** — An abstract type per role with one implementation per vendor, each
taking its service through the constructor. Add one only when two vendors serve the
same role; a single vendor needs only a service. Implementation choice happens in
the factory and nowhere else.

**common/** — The wiring layer. A single `ServiceFactory` exposes one static
constructor per dependency, and it plus the config loader are the only places the
environment is read. A library that wants to own object construction is confined
here and to `controller/`; cores stay plain constructible objects.
