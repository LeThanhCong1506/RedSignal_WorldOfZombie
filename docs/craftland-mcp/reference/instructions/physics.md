> Nguồn: instructions://physics. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Physics

This is a **locator / index** for physics tasks in Craftland. It does **not** restate every field — its job is to point you at the exact schemas, tools, and other instruction documents to read **before** you start editing. Physics data lives across several systems, so identify which piece you need and fetch its schema on demand.

## Mental model

A physically simulated object in Craftland is built from up to four independent pieces:

| Piece | What it does | Kind |
|-------|--------------|------|
| **Collider** | Gives the entity a physical shape (Box / Sphere / Capsule / MeshCollider) so it can collide, block, or trigger. | Component (`Collider`, `ColliderShape`) + `colliders` shape data |
| **Physical Material** (`.phymat`) | Defines the collider surface's friction and bounciness. | Asset, assigned onto a collider |
| **Rigidbody** | Makes the entity obey physics: gravity, mass, forces, velocity (Static / Dynamic / Kinematic). | Addable component |
| **Physics ECA logic** | Runtime behavior: collision/trigger events, applying forces/impulses/velocity, raycasts. | ECA events / actions / valuations |

`Collider` and `Rigidbody` are **mutually exclusive with `Character Controller`** on the same entity — a character-controlled entity manages its own physics.

## Where to read each schema (do this first)

| You want to… | Read this schema source |
|--------------|--------------------------|
| Add/edit a collider shape, `collidable`, `isTrigger`, `physicalLayer`, `physicalMaterial` | `instructions://entities-assets` → *Scene/prefab extra fields* + *Collidable* notes; the `colliders` array items are `{ colliderType, position?, size?, rotation?, radius?, height?, meshUUID?, isConvexIfMesh? }` |
| Create / edit a Physical Material asset | `instructions://entities-assets` → *Physical Material (`.phymat`)*; tool `physics-material-create`; read/write with `asset-get` / `asset-set-property` |
| Add & configure a **Rigidbody** (or any physics) component | Discover its exact component schema at runtime: `eca-list-addable-components` with the target `entityType`, then `eca-get-type` (fuzzy search `"Rigidbody"`). Do **not** assume property keys — the component's item list is the source of truth. |
| Write physics gameplay logic (forces, collisions, triggers) | `instructions://eca-intro` (ECA overview) + `instructions://eca-graph` (graph editing). Find the concrete blocks with `eca-list-events` / `eca-list-actions` / `eca-list-valuations` / `eca-get-type` using the keywords below. |

### ECA discovery keywords for physics

When searching ECA definitions (`eca-get-type`, `eca-list-events`, `eca-list-actions`, `eca-list-valuations`), try: `collision`, `collide`, `trigger`, `force`, `impulse`, `velocity`, `torque`, `gravity`, `mass`, `rigidbody`, `raycast`, `physical layer`. Remember `apiTarget` (`server` / `client` / `both`) is required for the list APIs and must match the target ECA file's platform.

## Collider (shape + surface)

- A plain `MeshEntity` created via MCP has **no collider by default** — setting a `mesh` does not make it solid. To make it collidable/steppable:
  1. `asset-entity-update-components` → add `"Collider"` (and `"ColliderShape"` when you need editable shape data).
  2. Provide at least one shape in the `colliders` array (a `Box` sized to the mesh, or a `MeshCollider` referencing the mesh's `meshUUID`).
  3. Keep `collidable: true`; use `isTrigger: false` for a solid walkable surface, `true` for an overlap-only trigger volume.
- Collider shapes scale with the owning entity's `transform`; you do not re-size `ColliderShape` when you change the node `scale`.
- `physicalLayer` controls the collision layer/matrix. `physicalMaterial` (or `physicalMaterialUUID` at `asset-entity-create` time) assigns a `.phymat` surface.

## Physical Material (`.phymat`)

Editable via `asset-set-property` (values follow the standard JSON rules, no stringify):
- `dynamicFriction` (`0`–`5`, default `0.6`) — friction while sliding.
- `staticFriction` (`0`–`5`, default `0.6`) — friction to overcome before sliding.
- `bounciness` (`0`–`1`, default `0`) — `0` = no bounce, `1` = fully elastic.
- `frictionCombine` / `bounceCombine` — how two touching materials combine: `0=Average, 1=Min, 2=Multiply, 3=Max`.

Create with `physics-material-create` (optional `properties` applied + saved on creation), then assign the returned fileId to a collider's `physicalMaterial`.

## Rigidbody (verify keys via `eca-get-type` before writing)

The Rigidbody component makes an entity physics-driven. Its editor-facing fields (confirm the exact MCP schema keys and storage paths with `eca-get-type("Rigidbody")` — they surface through the component/`ecaProps` schema, not a fixed built-in define).

### Body `Type` — pick one of three

`Type` is the single most important choice; it determines whether the body moves, what moves it, and which other fields even apply:

| `Type` | Value | Moves? | Driven by | Use for |
|--------|-------|--------|-----------|---------|
| **Static** | `1` | Never moves | Nothing — it is fixed in place | Immovable world geometry: ground, walls, buildings, obstacles. Cheapest; other bodies collide with it but it never reacts. |
| **Dynamic** | `2` | Yes | The physics simulation (gravity, forces, impulses, collisions) | Fully simulated objects: crates, balls, debris, ragdoll-like props. Responds to `UseGravity`, `Mass`, `Drag`, applied forces, and bounces off collisions. |
| **Kinematic** | `3` | Yes | Your script / animation only (**not** by forces or gravity) | Script- or animation-driven movers: moving platforms, elevators, doors, swinging hazards. It pushes Dynamic bodies it hits, but forces/gravity/collisions never push it back. |

Key distinctions to convey to callers:
- **Static vs Kinematic** — both are unaffected by forces; Static never moves at all, Kinematic is meant to be moved every frame by script/animation (move it via its transform / physics move APIs, not by applying force).
- **Dynamic vs Kinematic** — only **Dynamic** reacts to gravity, forces, and collisions. If you apply a force/impulse to a Kinematic (or Static) body, nothing happens; use `Type = 2` (Dynamic) whenever the object should be *simulated* rather than *scripted*.
- The gravity/mass/drag/freeze fields below are **Dynamic-only** — they have no effect on Static or Kinematic bodies.

### Fields

- Dynamic-only fields: `UseGravity`, `Mass` (`>0`), `Drag` (linear damping), `AngularDrag` (rotational damping), `CenterOfMass` (`{x,y,z}`), and per-axis freeze constraints `FreezePosX/Y/Z`, `FreezeRotX/Y/Z` (lock position/rotation on that world axis).
- ⚠️ A **non-convex `MeshCollider` cannot be used with a Dynamic Rigidbody** — set `isConvexIfMesh: true` on the collider (or use a primitive Box/Sphere/Capsule shape) for dynamic bodies. Non-convex mesh colliders are fine for Static bodies.

## Quick start: make object X physically simulated

1. Ensure X has a collider (see *Collider* above); for dynamic bodies prefer a primitive or convex mesh shape.
2. `eca-list-addable-components` for X's `entityType`, then `asset-entity-update-components` to add the Rigidbody component; set `Type` and the dynamic fields via `asset-entity-update` (paths from `eca-get-type`).
3. (Optional) create a `.phymat` with `physics-material-create` and assign it to the collider's `physicalMaterial` for custom friction/bounce.
4. For interactions/forces, author ECA logic — locate blocks via the discovery keywords, then edit with the `eca-graph-*` flow (see `instructions://eca-graph`).
5. `asset-save` the asset (edits set dirty but do not auto-save).

