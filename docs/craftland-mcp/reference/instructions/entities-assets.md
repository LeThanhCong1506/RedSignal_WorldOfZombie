> Nguồn: instructions://entities-assets. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Entities, properties, assets & scenes

## Entity Property Model

Entity properties come from **three layers**, merged in order (later layers override):

1. **Static type properties** — determined by `entityType` (e.g. "MeshEntity", "UIButtonEntity"). Shared by all instances of that type. Query with `entity-type-schemas-get` or resource `@schema://entity-types`.
2. **Component properties** — determined by the entity's `components` array (e.g. ["Collidable"]). Query with `component-schema-get` or resource `@schema://components`. Some component properties are promoted to static type properties and will NOT appear in component schemas.
3. **Dynamic properties (dynamicDefine)** — instance-specific, returned on each entity by `asset-entity-get`. Entries with `type: "forbidden"` indicate properties that must not be read or modified.

All three layers can be modified via `asset-entity-update` (preferred, works for both single-property and batch updates, except `forbidden` entries).

### Batch Property Setting

Use `asset-entity-update` to set one or more properties on one or more entities in a single call. Two batching dimensions:
1. **Multiple entities** — pass an array of entityIds.
2. **Multiple properties** — pass a properties JSON object with multiple key-value pairs.

Property key semantics (option-c):
- **Dot-notation** (e.g. `"position.x": 2`) → targeted sub-property update; sibling fields (y, z) are preserved.
- **Top-level key** with object value (e.g. `"position": {"x":2, "z":1}`) → full replacement; unspecified fields get type defaults (y defaults to 0 for vector3).

`asset-entity-create` accepts an optional `initialProperties` parameter using the same format. It also accepts optional `children` for nested creation in one call (recursive same shape per node; parent linkage is set automatically — ignore `parentId` / `creationInfo.parentId` on nested items).

Invalid `initialProperties` (unknown property name or bad value) do **not** fail creation: the entity is still created successfully and the response lists any properties that were **NOT set** (as `property NOT set` entries plus a summary count). When you see these, the entity exists but those properties keep their defaults — verify valid names with `entity-type-schemas-get` and re-apply via `asset-entity-update`.

### Ground height (placing entities on the ground)

Scenes do **not** all share the same ground height, so never assume `y = 0` when placing entities:

- **Flat maps** (small arena maps): the playable area is a single flat plane at a fixed height (`baseGroundHeight`), surrounded by **sea**. This height **varies per map** (e.g. `0` on one arena, `-0.3` on another) — always read `baseGroundHeight`, never assume. Ground-level entities go at `y = baseGroundHeight`.
- **Terrain maps** (large maps): the ground has terrain and its height **varies by (x, z)**. You must sample the actual height at each position.
- **Empty maps** (`groundType = none`, `hasGround = false`): there is **no ground at all** — nothing to stand on. `baseGroundHeight` is `null` and `scene-ground-height` finds no surface. Don't try to ground entities; place them at an explicit `y` the user intends.

Workflow:

1. Call **`scene-ground-info`** first to learn the current scene's ground model: `groundType` (`flat` | `terrain` | `none`), `baseGroundHeight`, `hasSea`, `hasTerrain`, `hasGround`. (`scene-map-list` exposes the same fields per map before a scene exists.)
   - For **terrain (large) maps**, this also returns a coarse static `heightGrid` plus `elevationRange` for quick orientation. `heightGrid.heights[row][col]` is the ground world Y at `x = gridOrigin.x + col*gridSpacing`, `z = gridOrigin.z + row*gridSpacing`; a `null` cell means no terrain (open sea). Treat it as a rough map — it is coarse (10–64m spacing), so never place directly from it.
   - When `hasRegionInfo` is true, call **`scene-map-regions`** to get named regions (with world `bounds`), landmarks, routes and gameplay notes — use these to choose *where* to place things (a flat plain, a peak, a road, avoiding sea).
2. For **flat** scenes, place ground-level entities at `y = baseGroundHeight` (read it — may be `0` or `-0.3`).
   - For **empty** scenes (`groundType = none` / `hasGround = false`) there is no ground; don't attempt to ground entities — use the `y` the user specifies.
3. For **terrain** scenes (or whenever unsure), call **`scene-ground-height`** with the target `(x, z)` positions (batch them in one call) and set each entity's `position.y` to the returned `y`. The `heightGrid` / regions are only for picking candidate spots; the exact `y` MUST come from `scene-ground-height`.
   - `hit=false` / `isSea=true` / `y=null` means the point is over sea or outside the map — pick a different spot.
   - The ray returns the **topmost** surface at `(x,z)`; if you query on top of an existing object you get that object's top. Query at the intended empty spot.

### Creating entities

Use **`asset-entity-create`** — the single unified tool for all entity creation:

| Scenario | `assetId` | `type` | Notes |
|----------|-----------|--------|-------|
| **Current editor scene** (3D) | `"current-scene"` | `EmptyEntity`, `MeshEntity`, `ParticleEntity`, `PresetItem`, `AvatarEntity` | Supports `position`, `rotation`, `scale`, `mesh`, `particle`, `colliders`, `materials`, etc. |
| **Scene/prefab by asset id** | Scene or prefab `fileId` | `EmptyEntity`, `MeshEntity`, `ParticleEntity`, `PresetItem`, `AvatarEntity` | Same fields as above. |
| **Avatar appearance parts** | Scene/prefab `fileId` or `"current-scene"` | `BoneMeshGroupEntity`, `BoneMeshEntity` | Inside an avatar's bone subtree; `parentId` required (see below). |
| **UI widgets** | UI asset `fileId` | `UIButtonEntity`, `UITextEntity`, etc. | Uses `creationInfo` + optional `name`/`parentId`/`position` shortcuts. |
| **AnimationController nodes** | `.ac` `fileId` or `"current-animationcontroller"` | `state`, `layer`, `clip`, `blendtree`, `eventframe` | See the AnimationController section below. Create the `.ac` itself with `animationcontroller-create`. |

- **`assetId`** accepts multiple formats:
  - **fileId** (UUID): e.g. `"9506c412-e93c-..."`
  - **Asset path**: e.g. `"Assets/Scenes/MyScene.scene"` or `"Assets\\UI\\Main.ui"`
  - **asset:// URI**: e.g. `"asset://Assets/Scenes/MyScene.scene"`
  - **Package path**: e.g. `"pkgId://Scripts/Foo.eca"` or `"asset://pkgId://Scripts/Foo.eca"` (package-internal files use `pkgId://` prefix)
  - **`"current-scene"`**: resolves to the currently open editor scene
  - **`"current-eca"`**: resolves to the currently open ECA script file
  - **`"current-ui"`**: resolves to the currently open UI file
- Optional `children` for creating entire subtrees in one call.
- The tool auto-detects the asset type (ui / scene / prefab) and routes accordingly.

> **Note:** All MCP tools that accept `assetId` support these same formats.

**Scene/prefab extra fields** (passed as top-level keys via the tool's open schema):
- `name`: the entity's display name. **Do NOT use special symbols** such as `` ~ ! @ # $ % ^ & * - + = | \ [ ] { } `` in names.
- `position`: `{x, y, z}` **local** coordinates relative to parent (meters). If no parent, this equals world position.
- `rotation`: `{x, y, z}` Euler angles in degrees. Defaults to `{0,0,0}`.
- `scale`: `{x, y, z}` scale factors. Defaults to `{1,1,1}`.
- `mesh`: mesh resource ID (MeshEntity only; omit for empty node).
- `particle`: particles asset file ID (ParticleEntity only).
- `item`: preset resource ID (PresetItem only).
- `materials`: array of material resource IDs (MeshEntity only).
- `skeleton`: skeleton resource ID — **required for AvatarEntity** (a UMA fileId like `"UMA_1300000120"`, or a custom `sk` fileId). Pass it inside `initialProperties` (or as a top-level key). The avatar's bone content and AnimationController are configured automatically from the skeleton's type/gender (UMA male/female/pet, or sk). **Collider is NOT guaranteed:** only NPC/UMA avatars auto-mount `Collider`/`ColliderShape` (with a gender-sized capsule); custom `sk`-skeleton avatars do **not** get a collider automatically. Don't assume — verify with `asset-entity-get` and, if missing, add `Collider`/`ColliderShape` + a `colliders` shape yourself.

**Avatar appearance parts (`BoneMeshGroupEntity` / `BoneMeshEntity`)**

An avatar's appearance lives in its embedded `BoneContentEntity` → `BoneMeshGroupEntity` (appearance group) → `BoneMeshEntity` (a single mesh/cloth slot). These are not scene `children`; create them with an explicit `parentId`:
- `BoneMeshGroupEntity`: `parentId` must be the avatar's `BoneContentEntity` id (read it from the AvatarEntity's `boneEntity` field via `asset-entity-get`).
- `BoneMeshEntity`: `parentId` is a `BoneMeshGroupEntity` id. Passing a `BoneContentEntity` id instead auto-creates a group first.
- Set the slot's content (`mesh`, `cloth`, `materials`, `avatarPartInfo` such as `bone`/`partType`/`bindType`) via `initialProperties`. Valid `bone` names are exposed on the BoneMeshEntity's dynamic `bone` options and on the BoneContentEntity's read-only `skeletonBones` list.
- Cloning: `asset-entity-clone` works on `BoneMeshEntity`/`BoneMeshGroupEntity` (attached to a type-compatible parent). The avatar root `BoneContentEntity` cannot be cloned — clone the whole `AvatarEntity` instead.
- Removing: `asset-entity-remove` works on `BoneMeshEntity`/`BoneMeshGroupEntity` (and regular scene/prefab entities). The avatar root `BoneContentEntity` cannot be removed — remove the owning `AvatarEntity` instead.
- `colliders`: array of collider definitions `{ colliderType, position?, size?, rotation?, radius?, height? }`.
- `collidable`, `isTrigger`, `physicalLayer`, `physicalMaterialUUID`: physics options.
- `aiPrompt`: AI hint stored on the entity for future reference.

> **⚠️ Collision is NOT automatic for custom meshes.** A `MeshEntity` you create via MCP (e.g. a white-box / blockout `mesh`) has **no collision shape by default**, so players and physics objects will pass through it and **cannot stand or walk on it**. Setting a mesh does **not** generate a collider. To make a custom object solid/steppable you must explicitly give it a collider:
> 1. Add the collision component(s) with `asset-entity-update-components` (add `"Collider"`, and `"ColliderShape"` when you need editable shape data).
> 2. Provide at least one shape via the `colliders` array (e.g. a `Box` sized to the mesh, or a `MeshCollider` referencing the mesh's `meshUUID`) and keep `collidable: true` (`isTrigger: false` for a solid, walkable surface).
>
> **Note:** A collider shape scales with its owning entity's `transform`. If you change the node's `scale`, the shape follows automatically — you do **not** need to re-adjust the `ColliderShape` `size` to compensate.

> **⚠️ Materials do NOT auto-fit the mesh's submeshes.** A `MeshEntity`'s MeshRender needs its `materials` array populated for the mesh to render correctly. The `materials` count only auto-adapts to the mesh's `SubMeshCount` for the mesh set **at creation time** — if you later change the `mesh` to a different one (e.g. via `asset-entity-update`), the `materials` array is **not** resized to match the new mesh's `SubMeshCount`, so you must adjust it yourself. Rendering rules:
> - A `materials` slot that exists but is `null` renders that submesh with a **white placeholder** model.
> - If `materials.length` is **less than** the mesh's `SubMeshCount`, the trailing submeshes (those without a corresponding material slot) are **not displayed** at all.
> - Ensure `materials.length` equals the mesh's `SubMeshCount`, with a valid (non-null) material per submesh, for the whole mesh to render.

**AnimationController (`.ac`)**

AnimationController assets (`assetType: "ac"`) expose their tree through the standard asset tools (`asset-get` with entities, `asset-entity-get` / `-create` / `-update` / `-remove` / `-search`). Use `animationcontroller-create` to create a new `.ac` (it starts with a default Idle state). Resolve the open one with `"current-animationcontroller"`.

Entity tree (flattened to a `parentId`-linked list):
- `ACEntity` (root, `parentId = null`) — editable: `name`, `aliasName`, `bpcFile` (fileId of a `.bpc` body-part config; drives which body-part layers can be added). Read-only: `preModel`, `readonly`.
- `ACStateEntity` (`parentId` = root) — editable: `name`, `isLoop`, `muteEvent`. Read-only: `durationStr`, `hasBlendTree`.
- `ACLayerEntity` (`parentId` = state) — editable: `name`, `mute`, `bodypartId`. Read-only: `isBaseLayer`.
- `ACClipEntity` (`parentId` = layer) — editable: `clipRefer` (an `.anim` fileId), `speed`, `wrapMode` (0=Hold,1=Loop,2=LoopForever,3=Once), `postExtrapolate` (0=None,1=Hold,2=Loop), `fadeInTime`, and the timeline trio `startTime` / `endTime` / `durationTime`. Read-only: `clipDurationOneLoop`, `clipFileId`.
  - Timeline rules (all three are in seconds; `durationTime` = on-track playback length = `endTime - startTime`): setting **`startTime`** keeps `endTime` fixed and changes `durationTime` (clamped to <= `endTime`); setting **`endTime`** keeps `startTime` fixed and changes `durationTime`; setting **`durationTime`** keeps `startTime` and moves `endTime`. If `durationTime` and `endTime` are sent in the same update, `endTime` is ignored; if `startTime` and `durationTime` are sent together, `endTime` = `startTime` + `durationTime`. `clipDurationOneLoop` is the clip resource's intrinsic single-loop length (`timelength ÷ speed`) and is read-only.
  - `fadeInTime` note: when a clip overlaps the previous clip, the runtime applies extra blending roughly equal to the overlap duration, so the effective blend may differ from the `fadeInTime` you set; if the overlap is not logically valid, the blend is unpredictable.
- `ACBlendTreeEntity` (`parentId` = layer) — editable: `startTime`, `durationStr`. Read-only: `endTime`, `blendTreeList`.
- `EventFrameEntity` (`parentId` = state) — editable: `EventFrameName`, `startTime`, `FrameIndex`. Read-only: `from`, `eventList`.

Creating nodes with `asset-entity-create` (`type` is case-insensitive):
- `state`: `parentId` omitted (or the root id). A new state is created with a default Base Layer.
- `layer`: `parentId` = a state id. By default a plain layer. To bind it to a body part declared in the AC's `bpcFile`, pass `creationInfo.bodypartId` (or `creationInfo.bodypartName`) — the layer is named after the body part and validated against the bound `.bpc` (set the root's `bpcFile` first). Pass `creationInfo.isBaseLayer: true` for a base layer (one per state).
- `clip`: `parentId` = a layer id. A valid `creationInfo.clipRefer` (or `clipFileId`, an `.anim` asset) is **required** — creation fails otherwise. The clip's `durationTime` is initialized from the clip resource length (÷ speed); pass `creationInfo.speed` to factor it in at creation (changing `speed` later does not auto-adjust the timeline). Optional `creationInfo.startTime` (default 0).
- `blendtree`: `parentId` = a layer id.
- `eventframe`: `parentId` = a state id; optional `creationInfo.frame` / `name` / `startTime`.

Notes:
- An AnimationController must keep at least one state; removing the last state is rejected.
- NPC/UMA and library `.ac` files are read-only.
- Editing the contents of a clip's animation events (`EventFrameEntity.eventList`) and a blend tree's `blendTreeList` is not yet writable via the facade (frame-level create/remove is supported).

**BodyPart config (`.bpc`)**

A `.bpc` body-part config (`assetType: "bpc"`) is a flat-property asset (no entity tree). Create one with **`bodypart-create`**, read it with `asset-get`, and edit it with **`asset-set-property`** (not asset-entity-*). Editable properties:
- `skeleton`: fileId of a `.sk` skeleton or a UMA — the appearance resource that defines the available bones.
- `bodyparts`: the full list of body-part definitions. Setting it **replaces** the whole array. Each item: `{ id?, name, type (0=Override, 1=Additive), weight (0-1, used by Additive), mask }`. `id` is auto-generated when omitted.
  - `mask` is a bone-tree: an array of `{ BoneName, Include, ChildBoneList? }` nodes. `BoneName` values must come from the asset's read-only `availableBones` list (returned by `asset-get`, derived from `skeleton`).

`asset-get` on a `.bpc` also returns read-only `availableBones` (flat bone-name list) to help author masks. Library `.bpc` files are read-only.

**Animation clip (`.anim`)**

`.anim` animation clips (`assetType: "anim"`) are **read-only** imported resources. `asset-get` / `asset-list` surface them with `fps` and `timelength` (seconds) metadata, but they cannot be created or edited via the facade. Use a clip's fileId as `creationInfo.clipFileId` when creating an AnimationController `clip`, or as the `clipRefer` value when updating one.

**PlayerData V2 (`.pd`)**

A PlayerData V2 config (`assetType: "playerdata"`) is a flat-property asset (no entity tree) that defines a preset avatar: its model, gender, scale, and per-slot animation controllers. Create one with **`playerdata-create`**, read it with `asset-get`, and edit it with **`asset-set-property`** (not asset-entity-*). Editable properties:
- `gender`: number — `0=Male`, `1=Female`.
- `avatarType`: number — drives how `gender` + `avatar` validate together. `0`=platform default avatar: `avatar` must be empty, only pick `gender` (male/female). `1`=platform custom avatar (standard skeleton): `avatar` must contain a **standard** skeleton whose `standardSkeleton` **matches `gender`** (double check: standard rig AND gender-consistent). Because it uses the standard rig, this avatar **can blend with native FF character animations**. `2`=platform custom avatar (non-standard skeleton): `avatar` is required but the skeleton is **not restricted** (any skeleton, standard or non-standard); `gender` is just a gender hint/label, the custom skeleton itself has no male/female constraint.
- `avatar`: avatar model resource fileId — a rigged `.fbx` or a scene prefab that contains a skeleton. Pass an empty string (`""`) to use the platform default avatar. Validity depends on `avatarType` (see above); check a skeleton's `standardSkeleton` field to confirm a match.
- `scale`: number — avatar uniform scale (`>0`, default `1.5`).
- `disableOtherAnimation`: boolean — disable animations other than the configured slot controllers.
- `useCustomHitbox`: boolean — use the custom hitbox map (set this `true` for authored `hitboxes` to take effect).
- `slotControllers`: array — animation-controller bindings per gameplay slot. Setting it **replaces** the whole map. Each item: `{ slot, controller }` where `slot` is one of the read-only `availableSlots` and `controller` is an AnimationController (`.ac`) asset fileId. Slots omitted from the array are cleared.
- `hitboxes`: array — per-bone hit/collision capsules for the **current skeleton** (read-only `skeletonFileId`). Setting it **replaces** the whole hitbox list for that skeleton; bones omitted have no hitbox. **Lengths (`center`/`radius`/`height`) are in centimeters.** Each item: `{ boneName, bodyType, center: {x,y,z}, radius, height, direction }` where `boneName` is a full bone path from the read-only `availableBones` list, `bodyType` is an `EFFColliderType` (`0=None, 1=Head, 2=Body, 3=Limb, ...`), and `direction` is the capsule axis (`0=X, 1=Y, 2=Z`). Editing hitboxes requires an avatar whose skeleton can be resolved; also set `useCustomHitbox=true`.

`asset-get` on a `.pd` also returns read-only `availableSlots` (valid slot-name list for `slotControllers`), `skeletonFileId`, `availableBones` (full bone paths for authoring `hitboxes`), `hitboxes` (current skeleton's list) and `hitboxSkeletonCount`. Library `.pd` files are read-only.

**Skeleton (`.sk`)**

A skeleton (`assetType: "sk"`) is the bone hierarchy used by rigged avatars. `asset-get` surfaces:
- `standardSkeleton`: `"male"`, `"female"`, or `null` (custom / non-standard rig) — whether its bones match the platform's **standard rig**.
- `bones`: the full bone-path list (parent/child joined with `/`, same convention as PlayerData `availableBones`), usable directly as PlayerData hitbox `boneName` values. (`asset-list` only shows the dense columns, so `bones` appears in `asset-get`, not in list rows.)

Use `standardSkeleton` to choose a PlayerData `avatarType`: an avatar built on a standard male/female skeleton is a standard-rig avatar (`avatarType=1`), while a `standardSkeleton: null` skeleton is a custom rig (`avatarType=2`). The skeleton of a rigged `.fbx` appears as a child `.sk` asset.

**Physical Material (`.phymat`)**

A Physical Material (`assetType: "phymat"`) is a flat-property asset (no entity tree) describing how a collider's surface behaves physically — friction and bounciness. Create one with **`physics-material-create`**, read it with `asset-get`, and edit it with **`asset-set-property`** (not asset-entity-*). Editable properties:
- `dynamicFriction`: number — friction when the surface is already moving (`0`–`5`, default `0.6`).
- `staticFriction`: number — friction when the surface is at rest (`0`–`5`, default `0.6`).
- `bounciness`: number — how bouncy the surface is (`0`–`1`, default `0`; `0` = no bounce).
- `frictionCombine`: number — how two touching materials' frictions combine: `0=Average, 1=Min, 2=Multiply, 3=Max`.
- `bounceCombine`: number — how two touching materials' bounciness combines: `0=Average, 1=Min, 2=Multiply, 3=Max`.

To apply a physical material to a scene/prefab entity's collider, assign its fileId to the collider's material: use `asset-entity-update` with the `physicalMaterial` property (or `physicalMaterialUUID` as a top-level key at `asset-entity-create` time). The entity needs a collider (`Collidable` component) for the material to have an effect. Library `.phymat` files are read-only.

### Searching Entities

Use `asset-entity-search` to find entities within an asset by various criteria. All filters combine with **AND** logic.

| Filter | Type | Description |
|--------|------|-------------|
| `name` | substring (case-insensitive) | Match entity display name |
| `entityType` | exact | Match entity type (e.g. `MeshEntity`, `UIButtonEntity`) |
| `aiPrompt` | substring (case-insensitive) | Match AI hint content |
| `hasAiPrompt` | boolean | `true` = has aiPrompt set; `false` = no aiPrompt |
| `parentId` | exact | Find direct children of a given entity; `"root"` or `"null"` for top-level |
| `propertyFilter` | key-value pairs | Exact match on arbitrary entity properties (dot-notation supported) |

Results are paginated (`page`, `pageSize`). Use `fields` to control output verbosity:
- `"brief"` (default): only `id`, `name`, `entityType`, `parentId`, `aiPrompt` — token-efficient for large result sets.
- `"full"`: all entity properties (except dynamicDefine) — same as `asset-get` with `withEntities=true`.

Useful for large assets (e.g. complex UI) where `asset-get` returns too much data.

## Preferred write path

If the task is "change entity data", start with:

| Intent | Preferred tool | Notes |
|--------|----------------|-------|
| Update entity properties | `asset-entity-update` | Use even for a single property; native JSON values, no stringification |
| Update component list | `asset-entity-update-components` | Supports `replace` / `add` / `remove` |
| Create entities | `asset-entity-create` | Supports nested `children` and `initialProperties` |
| Find target entities first | `asset-entity-search` | Use when `asset-get` would be too large |
| Find a target `PresetItem` asset | `asset-library-categories` (`assetType="presetItem"`) | Discover built-in library categories first, then call `asset-list` with `categoryId`; use `asset-get` only on a shortlist |

#### `aiPrompt` — AI hint field

Every entity has an optional `aiPrompt` string property — a human/AI-readable description of the entity's purpose (e.g. *"This is the main menu button"*). It can be:
- **Set at creation** via `asset-entity-create` (pass `aiPrompt` in the top-level or `initialProperties`).
- **Read/written** via `asset-entity-update` (property path: `"aiPrompt"`).
- **Searched** via `asset-entity-search` (`aiPrompt` or `hasAiPrompt` filters).

Using `aiPrompt` to annotate entities makes them discoverable by name semantics, not just display names.

### Cloning Entities

Use `asset-entity-clone` to duplicate an existing entity within an asset. By default the clone is placed under the same parent as the source (sibling). Options:
- `parentId`: move the clone under a different parent.
- `includeChildren`: `true` (default) deep-clones the entire subtree; `false` clones only the entity itself.

The cloned entity receives new unique IDs and an auto-refined name. All extension hooks (e.g. SceneEdit duplicate handlers) are triggered, and the operation is recorded for undo.

### Calculating Bounding Boxes

Use `asset-entity-get-bounding-box` for **scene/prefab** entities when you need a subtree's canonical local-space bounds.

- Input: `assetId` + `entityId`
- Output: `boundingBox = { center, extents }`
- Internally, the editor clones the target subtree, zeroes the target root's `position` and `rotation`, then calls Unity `RequestBoundingBox`.
- This means the result is **not** a world-space box for the entity's current placement; it is the subtree's normalized local-space bounding box.

### Managing Entity Components

Entities can have a `componentList` — an array of component type names that extend the entity's capabilities and properties. Use `asset-entity-update-components` to replace the entire component list.

#### Component Types

- **Custom components** — always addable to any entity. Created via `definition-upsert` with `definitionType = "custom_component"`.
- **Official addable components** — have an `addable` field listing required entity archetypes. The entity's ecaType must extend at least one of those archetypes for the component to be valid.
- **Conflicts** — some components have a `conflicts` field listing mutually exclusive component names. Having both present is a validation warning.

#### Workflow

1. **Discover addable components**: use `eca-list-addable-components` with the entity's ecaType to get all valid components.
2. **Check component details**: use `eca-get-type` to inspect a component's `addable`, `conflicts`, and `items` (properties).
3. **Update component list**: use `asset-entity-update-components` with the complete new list. Duplicates are auto-removed.
4. The operation **always succeeds** — error states (missing requirements, conflicts) are allowed. Warnings are returned in the response.
5. Validation errors will be reported at **build time** and will block publishing.

#### Component Combine Behavior

Adding component A may automatically "combine" component B (B becomes visible on the entity). This is internal engine behavior:
- If you also explicitly add B to the componentList, the total visible component count stays the same.
- If you remove A, the combined B disappears — but an explicitly-added B stays.
- You do NOT need to worry about combine-induced duplicates; only `componentList` deduplication matters.

#### ECA Type Info

When querying types via `eca-list-types` or `eca-get-type`, component types now include:
- `isDynamicAddable`: whether this type can be dynamically added to entities
- `addable`: entity archetype names this component requires (empty for custom components)
- `conflicts`: mutually exclusive component names

## Camera: configs, BasicCamera & runtime linking

Camera **configs** (presets you author) are separate from the **actual runtime camera**. A config does nothing until it is **linked** to the real camera at runtime via ECA. Two config types:

- **`CameraConfig`** (`ecaType` / `ugcType` = `"CameraConfig"`) — a **preset camera mode** chosen via `CameraType` (`FirstPerson`/`FirstPersonModel` FPS, `ThirdPerson`/`ThirdPersonLock`, `LookDown`, `TwoDimension`, `Performance`, `Free`, `Classic`). The applicable properties depend on `CameraType` — e.g. `CameraFov`, `CameraOffset`, `CameraPitch`/`CameraYaw`, `CameraBlockMode`, `CameraProjectionMode`, `CameraViewingAngleRestrictionType`. Convenient for most cases, but each preset has built-in behaviors you can't remove.
- **`BasicCamera`** — only basic attributes plus the camera's own transform (position/orientation), no follow/mode logic. Meant to be **driven directly from scripts/ECA**. Use it to build a camera from scratch — it's the **only** option for full, unconstrained control.

Read/write config properties like any entity via `asset-entity-get` / `asset-entity-update`. Both types can be **pre-placed in the scene**, or supplied as the camera's **initial config** on the Player module (under PlayerSetting); either way they stay inert until linked.

> This is the **in-game** camera. Not the `camera-*` MCP tools (`camera-get-state`/`set-state`/`reset`/`screenshot`), which only drive the editor viewport.

### Linking & control APIs (ECA, `ModuleLib = Camera`)
"Link" is the set of `Camera`-module ECA APIs below (script names `@ScriptName`; get full params via `eca-get-action` / `eca-get-valuation`, `apiTarget` from the ECA file's `platform`):

- **Switch / link** (make a config the current camera): `SwitchCamera` (CameraConfig, server) · `SwitchCustomCamera` / `SwitchCustomCameraClient` (BasicCamera, server/client) — each takes a transition type + time.
- **Query current:** `GetCurrentCamera` (CameraConfig) · `GetCurrentNewCamera` / `GetCurrentCustomCameraClient` (BasicCamera).
- **Create at runtime:** `CreateCamera` (CameraConfig of a `CameraType`) · `CreateCustomCamera` (BasicCamera).
- **Drive behavior:** `SetCameraFollow` (follow entity) · `SetCameraFocus` (look at entity).
- **Culling mask:** `SetCameraCullingMask` / `GetCameraCullingMask` / `AddOrRemoveCameraCullingMask` (CameraConfig) · `SetCustomCameraCullingMask` / `GetCustomCameraCullingMask` / `SetCustomCameraCullingMaskLayer` (BasicCamera).

## Scene photo filter (post-process, `PhotoFilterEntity`)

Each scene has a single, auto-created photo-filter proxy entity (`entityType: "PhotoFilterEntity"`, a scene-level post-process setting). Find it via `asset-get("current-scene", withEntities:true)` or `asset-entity-search(entityType:"PhotoFilterEntity")`, then read/write it with `asset-entity-get` / `asset-entity-update` like any entity.

- **`filterType`** selects the effect: `None` | `Basic` | `Comic` | `Drawing` | `Pixel` | `RGB_Split` | `GoldenAge` | `Cyberpunk`. `None` disables the filter.
- **The visible/editable properties depend on `filterType`** — they are returned per-instance in the entity's `dynamicDefine`, so always `asset-entity-get` the current entity to see which keys apply before writing:
  - `None`: only `filterType`.
  - Any enabled type (`Basic` and beyond): the shared `Common.Brightness` / `Common.Contrast` / `Common.Saturation`.
  - Plus a type-specific section (only for the currently selected type): `Comic.*`, `Drawing.*`, `Pixel.*`, `RGBSplit.*`, `GoldenAge.*`, or `Cyberpunk.*`. `Basic` has no extra section.
- Section fields use dotted keys (e.g. `Common.Brightness`, `Cyberpunk.EdgeColor1`). Colors are RGBA objects (r/g/b 0-255, a 0-1); `Drawing.PaperTex` / `Cyberpunk.EdgeNoiseTex` are texture asset IDs (`""` = none).
- To switch effect and tune it: first set `filterType`, then `asset-entity-get` again to discover that type's fields, then set them.
- This is a scene-level setting; it **cannot** be animated via a timeline Actor track (see `timeline-add-track`). The proxy entity is not movable/scalable — transform properties are not exposed.

## Schema References

Property definitions (`FPropertyDef`) may contain string references in `typeRef` or `itemSchema` fields (e.g. `"vector3"`, `"color"`). Resolve these via resource `@schema://predefined` or tool `entity-type-schemas-get` to obtain the full structure (e.g. vector3 = {x, y, z}).

Supported property types: string, number, boolean, vector3, color, array, texture2d, sprite, mesh, material, entity.

## Assets & Scenes

Assets are identified by `fileId` (UUID), **path** (e.g. `"Assets/Scenes/MyScene.scene"`), or **package path** (e.g. `"pkgId://Scripts/Foo.eca"`). All tools accepting `assetId` support: UUID, path, `asset://` URI, package path, `"current-scene"`, `"current-eca"`, or `"current-ui"`. Scenes and prefabs are asset types; their identifier is the `assetId` used across all entity operations. Use `asset-supported-types` to discover available asset types, then `asset-list` to enumerate.

`asset-list` returns a compact table-shaped JSON payload:

```json
{
  "headers": ["id", "name", "path", "description", "readonly"],
  "contents": [["asset-id", "asset-name", "asset-path", "short description", false]]
}
```

The table intentionally omits rich per-asset metadata. Use `asset-get` for detailed fields after narrowing the candidate set.

**All GFile types** are valid `asset://` references. Via `asset-get`, asset types with full editor integration (scene, ui, prefab, material, etc.) return rich metadata and support entity/property operations. Other types return a basic descriptor (id, path, type, description) — useful as references in entity scripts, pins, or cross-asset links.

### PresetItem Library Discovery

When searching for a built-in `PresetItem` asset to place in a scene or prefab, treat **library category discovery** as a separate step from **asset listing**.

`asset-library-categories` for `presetItem` returns a lightweight category tree for `lib://` library assets only:
- `id`: stable category id intended to be passed back into `asset-list(categoryId=...)`.
- `label`: localized display name of the current category node.
- `assetCount`: number of assets under that category subtree.
- `children`: child category nodes.
- `assets`: only present when `includeAssets=true`, and only on the final category node for each asset; it is a `string[]` of asset names.

`asset-list(categoryId=...)` treats the category id as a category-path prefix. Passing a top-level id such as `catelevel1` lists everything under that top-level category; passing a nested id such as `cate1/catesub` narrows the result to that subcategory.

Do not use this tool to interpret user project folders as semantic categories. User assets can be organized arbitrarily, so for non-library assets prefer `asset-list` pagination and direct asset metadata.

`asset-get` results for `presetItem` may then include richer per-asset metadata:
- `categoryPathLocalized`: localized category chain intended for human/LLM understanding.
- `categoryPathLocKeys`: stable localization keys for the category chain.
- `categoryPath`: raw internal folder path under `lib://ffmod/...`.
- `description`: item tip text, plus a category line when available.
- `boundingBox`: `{ center, extents, dynamic }` in the item's normalized local space (extents are half-sizes), present only for built-in library items that have a configured box. When `dynamic` is `true`, the real box changes with other property selections and the reported `center`/`extents` describe the default-property box. Absent for items with no meaningful box (e.g. pure triggers/generators).
- `deprecated`: `true` only when the preset is a legacy/retired resource that is hidden from the editor's object palette. **Do not create new entities from a `deprecated` preset** — prefer the current, non-deprecated equivalent. The field is omitted for normal items.

Recommended search workflow:
1. Call `asset-library-categories` with `assetType="presetItem"` to learn what built-in library categories exist. Keep `includeAssets=false` for the smallest category overview; use `includeAssets=true` when you want leaf categories to include direct asset-name hints.
2. Pick the most relevant category id from that tree based on the user's intent. Use a top-level id when you only know the broad category, or a nested id when the subcategory is clearly relevant.
3. Call `asset-list` with `assetType="presetItem"` and that `categoryId` to fetch only the relevant subset.
4. Inside that narrowed subset, compare only the compact table columns (`name`, `path`, `description`, `readonly`).
5. If several candidates still look plausible, call `asset-get` on a **small shortlist** to inspect `ugcType`, `presetInfo`, and category metadata instead of paging through the whole preset library.
6. Once selected, use the asset `id` as the `item` field for `asset-entity-create`.

Practical guidance:
- Do **not** start with the full `asset-list(assetType="presetItem")` unless you truly need exhaustive enumeration.
- Do **not** rely on `name` alone when many presets are near-synonyms.
- Prefer `asset-library-categories` and `categoryId` filtering over raw `assetPath`; raw paths are mainly internal identifiers.
- If an expected preset seems missing, avoid guessing from unrelated categories. Verify with `asset-get` on nearby candidates, or ask for clarification.
- If a shortlisted candidate returns `deprecated: true` from `asset-get`, skip it and look for the current equivalent — deprecated presets are hidden from the palette and should not be used for new creation.

### Reading Raw Asset Content

Use **`read-raw-asset`** to read the raw file content from disk (UTF-8). This is useful for text-based assets like `.fcc`, `.fcg`, `.eca`, `.csv`, or `.json` files.

### Opening and saving assets

Use **`asset-open`** to trigger the editor's native open flow for an asset. This is an **async** operation and may take noticeable time for heavier assets.

- If the asset becomes the current scene/UI/ECA editor context, the tool returns:
  - `editorContext`: `"scene"`, `"ui"`, or `"eca"`
  - `currentSceneAssetId`, `currentUiAssetId`, `currentEcaAssetId`
- If `editorContext === "scene"`, follow-up camera tools can use that asset through `current-scene`.
- If `openBehavior === "delegated"`, an open handler ran but the asset did **not** become `current-scene`, `current-ui`, or `current-eca`. This is common for file types that open in another editor surface or via the OS.
- If `openBehavior === "none"`, that file type currently has no native open handler.

Use **`asset-save`** to save a single asset file. The response reports:
- `readonly`
- `wasDirty` / `wasMetaDirty`
- `isDirty` / `isMetaDirty`

This is useful after MCP edits to scenes, UI, prefabs, or ECA files when you want the underlying asset persisted immediately.

### FC Scripts (.fcc / .fcg)

FC scripts are **text-based code files** stored on disk. They appear as assets but their content is best handled by an external agent that can read and write files directly.

- **Reading**: use `read-raw-asset` to get the file content via the MCP server, or read the file directly from disk using the `assetPath`.
- **Writing/Editing**: use an external agent to modify the file on disk. The editor does not provide MCP tools for editing FC script content.
- After editing, use `game-build` to compile and `game-console-get-logs` to check for errors.

### Importing Assets

Use **`asset-import`** to import external files or directories into the project. This copies source files into the target project directory and registers them as assets.

- **Binary assets** (`.png`, `.jpg`, `.mp3`, `.fbx`, `.mesh`, etc.) can **only** be added to the project via `asset-import` — they cannot be created with `scene-create`, `ui-create`, or any other creation tool.
- **Project-native assets** use dedicated creation tools: `scene-create`, `ui-create`, `particle-create`, and `material-create`.
- Supports **files and directories**. Directories are imported recursively.
- **Unsupported file types** are silently skipped.
- When importing assets from another project, original asset IDs are **preserved** when possible. If an ID conflict occurs (the project already has an asset with the same ID), a new ID is generated. The response includes an `idChanges` array listing all such changes — **update any references** to these assets accordingly.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `sourcePaths` | Yes | Array of absolute disk paths (files or directories) |
| `directoryPath` | No | Target directory in the project under **Assets** (e.g. `"Assets/Textures"`). Defaults to Assets root. If any segment does not exist yet, empty folders are created automatically. |

### Refreshing assets from disk

Use **`asset-refresh`** to re-import one or more **files or folders** that already belong to the project, after their content changed on disk (e.g. an external editor saved a texture, or files were copied into `Assets/...` outside the editor).

| Parameter | Required | Description |
|-----------|----------|-------------|
| `targets` | Yes | Array of asset identifiers — same formats as `assetId` elsewhere (fileId, `Assets/...`, `asset://...`, `pkgId://...`, `current-scene`, `current-eca`, `current-ui`). |
| `saveBefore` | No | If `true`, saves the **entire project** before refreshing (slow). Default `false`. |

The MCP server resolves each target to an absolute disk path, then calls **`IProjectModule.RefreshFile`** in the renderer (`update: true` re-import + `REIMPORT` event for UI consistency).

#### `IProjectModule` — which API for “refresh”?

| Method | Reads disk / re-import | Typical use |
|--------|------------------------|--------------|
| **`RefreshFile(fullPath \| GFile, saveBefore)`** | **Yes** — runs `ReimportFile` with `{ update: true }`, then fires `REIMPORT`. | Editor “Refresh”, MCP **`asset-refresh`**. Pass **absolute** disk path when using a string. |
| **`ReImportGFile(fullPath \| GFile, importOption?)`** | **Yes** — calls `ReimportFile` directly; optional `ImportOption`. | Lower-level; does **not** add the extra `REIMPORT` step that `RefreshFile` does. Prefer `RefreshFile` for tooling unless you need custom `ImportOption`. |
| **`ReloadGFile(fileId)`** | **No** — only clears in-memory `content` and fires `UPDATE`. | **Not** for syncing from disk; use when you only need to drop loaded content without re-reading files. |

### Scene Creation

Creating a scene **requires** a `mapId` (base map). This determines the underlying terrain, resources, and map size. The `mapId` is set at creation time and **cannot be changed afterwards**. Workflow: `scene-map-list` (discover available maps) → `scene-create` (with chosen mapId).

### Particle Creation

Use **`particle-create`** to create a new `.particles` asset. `directoryPath` may be under `Assets` or omit the `Assets` prefix; the tool normalizes it automatically. Pass optional `properties` as direct JSON values (not `JSON.stringify`) to set initial particle properties such as `MaxParticles`, `RateOverTime`, `Velocity`, or `Color.r`.

> **⚠️ A particle material is required.** Particle data **must** include a particle material — without it the particles will not render. Make sure a valid particle material is assigned when authoring `.particles` data.

### Prefab Creation

Two ways to create a `.prefab`:

- **`prefab-create-from-entity`** — turn an existing entity (inside a scene/ui/prefab) into a prefab; the source entity becomes a linked variant.
- **`prefab-create`** — create a brand-new prefab **from scratch** with a freshly-created root node (no pre-existing entity required). The prefab's scene-vs-UI nature is derived from the root entity type. The root **must** be a Scene-allowed or UI-allowed entity type:
  - Scene roots: `EmptyEntity`, `MeshEntity`, `ParticleEntity`, `AvatarEntity` (AvatarEntity requires `creationInfo.skeleton` = a UMA or sk fileId).
  - UI roots: `UIButtonEntity`, `UIImageEntity`, `UITextEntity`, `UIInputEntity`, `UIPanelEntityV3`, `UIEmptyEntity`, `UIScrollViewEntity`, `UI3DContainerEntity`, `UITextureEntity`, `UIProfileEntity`, `UIToggleButtonEntity`, `UITouchPadEntity`, `UIJoystickEntity`, `UIPlatformFeatureEntity`.

  After creating the prefab, add child entities with **`asset-entity-create`** targeting the returned prefab id.

