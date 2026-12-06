> Nguồn: instructions://eca-intro. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Modifications, scripts & ECA overview

## Modification Modules

Modifications (mods) are high-level feature toggles controlling game mechanics. Each mod maps to internal ECA ModuleIDs (`containsInternalModuleIds`). When installed/enabled, the associated ECA definitions (types, events, actions, valuations) become available. Each mod reports `canUninstall` (Type=1 optional mods) and `canToggle` (SwitchType=2 mods). Workflow: `modification-list-available` → `modification-set-state` (install / uninstall / enable / disable).

## Script Creation & Attachment

### Creating ECA Scripts
Use `eca-create` to create a new ECA script file. You must specify `platform`: "server" (server-side logic) or "client" (client-side logic). The `ownerType` defaults to "Component" — specify a concrete type (e.g. "PlayerEntity") only when you know the target. Returns a `fileId` for use in graph editing or entity attachment.

The ECA file platform is also the block/API compatibility target. A server ECA can only use API blocks whose `apiTarget` is `server` or `both`; a client ECA can only use API blocks whose `apiTarget` is `client` or `both`. When searching for blocks or APIs to add to a specific ECA file, use the same platform as the file: call `eca-block-config-list` and `eca-list-events/actions/valuations` with `apiTarget = "server"` for server ECA, or `apiTarget = "client"` for client ECA. Do not add `client`-only API blocks to server ECA files, or `server`-only API blocks to client ECA files.

### FC Scripts (.fcc / .fcg)
FC scripts (.fcc, .fcg) are text-based code files. They are valid asset references (appear in `asset-list` as types `fcc` and `fcg`). To read their content, use `read-raw-asset` or let an external agent read the file directly from disk using the `assetPath`. For editing, use an external agent to modify the file on disk — the editor does not provide MCP tools for editing FC script content. After editing, use `game-build` to compile and `game-console-get-logs` to check for errors.

### FC Asset Registration

Asset registration exposes project assets to `.fcg` code: each registration generates symbols in `EditorGenLib.fcc` — `ERes*` element-typed enums whose members ARE the asset id values (static access, the default), plus a `Res` declare graph for dynamic access with runtime-computed keys. Registration is the **default** way for FC code to reference any edit-time-known asset, scene, scene entity, or UI widget — not a last resort. Whenever FC code is about to use such a target, first check `fc-asset-registration-list` to see whether its type is registrable (`supportedTypes`); if it is, register it and use the generated symbols. Passing an asset/scene/entity/widget name as a string literal to an asset-identifying API parameter, or locating an edit-time-known target through a find-by-name API, is a registration bypass: it compiles but is wrong (and a display name is not even a valid asset id).

```fcg
import "EditorGenLib.fcc" as EditorLib
import Res from "EditorGenLib.fcc"   // only needed for dynamic Res map access

// Wrong: bypasses registration with a raw string (a display name is not a scene id)
SwitchScene("Fishing Break Scene")

// Right: register the scene (key IsleLand), then use the enum member (it IS the scene id)
SwitchScene(EResScene.IsleLand)

// Right: entity Cone001 registered under scene key IsleLand is an entity value
var cone = EResSceneIsleLand.Cone001

// Right: widget MyPic registered under UI key NewUI
CreateCustomUI(out var ui, player, EResUI.NewUI)
var pic = GetWidgetFromCustomUI(player, ui, EResUINewUI.MyPic)

// Dynamic access: runtime-computed key (e.g. from CSV), cast to the EResKey* enum
var spriteID = Res.Sprite[csvKey as EResKeySprite]
```

When converting ECA scripts to FCG: ECA selector values (scene ids, entity refs, UI widget refs, and similar editor-picked assets) must become registered symbols in the generated FCG (`ERes*` enum members, or `Res` map lookups for runtime keys). Do not copy the selector's value into the code as a string literal.

Workflow:

1. Use `fc-asset-registration-list` to inspect supported registration types, occupied keys, missing assets, and UI/Scene child registrations.
2. If `editorSessionActive=true`, close the Resource Registration editor before calling an upsert, remove, or dry run; these write-capable operations are blocked while that editor is open.
3. Use `asset-list` / `asset-get` to locate the parent asset. Use `asset-entity-search` / `asset-entity-get` to locate a UI widget or Scene entity child when nested registration is needed.
4. Run `fc-asset-registration-upsert` directly to save the registration and refresh EditorGen. Omit `key` / `childKey` to reuse the editor's key generation rule: file or entity name with whitespace removed, falling back to `Key`, `Key_1`, etc. when invalid or duplicated. Use `dryRun=true` only when the outcome is uncertain — the intended key may be invalid or duplicated, or the same asset already has multiple registrations to disambiguate; a failed upsert reports the reason and rolls back, so a routine registration does not need a dryRun round-trip.
5. Edit the `.fcg` file on disk to reference the generated symbol.
6. Run `game-build`; if it fails, call `game-console-get-logs` with `category="build"` or `type="error"`.

Notes:

- Normal registrations are `type + key + asset`. UI and Scene are nested: parent asset first, then widget/entity child key under that parent.
- CSV registration is asset-level only. It generates a `CsvID` for the CSV asset, not keys for rows, columns, or strings inside the CSV.
- `fc-asset-registration-remove` blocks deleting a UI/Scene parent while child registrations exist. Remove child registrations first.
- Registration save and EditorGen refresh are treated as one operation. If EditorGen fails, the tool attempts to roll back the registration and reports `editorgen_failed` or `recovery_failed`.

### Attaching Scripts
Use `entity-eca-script-update` as the supported script attachment tool. Both ECA scripts and FC scripts (.fcg) can be attached to any entity that supports scripting (has an `ecaScripts` property). Use the entity's `assetId`, `entityId`, `scriptFileIds`, and `mode` (`replace` / `add` / `remove`). The script must be an existing ECA or FC script (.fcg) asset. Each entity's `scripts` property (array of fileIds) reflects the currently attached scripts.

## Custom Components & Properties

Custom components extend the ECA type system with user-defined component types and properties.

### Component Types
- **Custom component**: fully user-created, supports CRUD (create/read/update/delete)
- **Partial extension**: adds custom properties to an existing official component (e.g. adding `health` to `PlayerEntity`). `isPartial: true`.
- **FCC component**: defined by `.fcc` scripts, read-only through MCP. `isFcc: true`.
- **Library component**: from reference packages, read-only. `isLibrary: true`.

### Workflow
1. `definition-list` with `definitionType = "custom_component"` — discover custom components and partial extensions
2. `definition-get` with `definitionType = "custom_component"` — get full details (properties, scripts, requires)
3. `definition-upsert` with `definitionType = "custom_component"` and no `key` — create a new custom component
4. `definition-upsert` with `definitionType = "custom_component"` and `key = componentName` — modify label, properties, scripts, or requires
5. `definition-delete` with `definitionType = "custom_component"` — remove a custom component

### Adding properties to official components (partial extension)
To extend an official component with custom properties, use `definition-upsert` with `definitionType = "custom_component"` and `key = componentName`.
If the component already has a partial extension in `TypeDefines`, it will be updated. Property types include: `Int`, `Float`, `String`, `Bool`, `Color`, `Vector3`, `Vector2`, `Quaternion`, `Entity`, or any custom enum type defined in the ECA description.

### Bound script paths on component definitions
For `definition-get` on `custom_component`, `ecaScripts[].path` is resolved best-effort from the current project file index.
If a bound script file can be resolved to a real `GFile`, `path` is filled from that `GFile.path`.
If `path` is `null`, the reference may still exist by `fileId`, but the target file may currently be missing from the project index.

### Reading & writing ecaProps on entities
Preferred write path: use `asset-entity-update` with `properties = { "ecaProps.ComponentName.PropertyName": value }`. Entities (scene and UI) expose `ecaProps` as a nested object on `asset-entity-get` results: `ecaProps.<ComponentName>.<PropertyName>`. Both official component properties (with registered schemas) and custom component properties (schema-less) are supported.

> **This `ecaProps.ComponentName.PropertyName` dot form is ONLY for `asset-entity-update` (the facade layer).** ECA graph property blocks (`prg`/`prs`/`glg`/`gls`/`gpi`) use a different token in their `P` field: `"PropertyName:ComponentName"` — property first, colon, then component, i.e. the reverse order. See instructions://eca-graph § Entity and Global Properties.

### Managing entity componentList

Use `asset-entity-update-components` to add/remove dynamically-addable components on an entity.

**Modes:**
- `"add"` — append components to the existing list
- `"remove"` — remove components from the existing list
- `"replace"` (default) — replace the entire list

**Rules:**
- Custom components can always be added to any entity.
- Official addable components have `addable` requirements (entity must extend one of the listed archetypes) and may have `conflicts` (mutually exclusive components). Use `eca-list-addable-components` to discover valid components for a given entity type, or `eca-get-type` to check a specific component's addable/conflicts details.
- The operation always succeeds — error states (e.g. missing requirements, conflicts) are allowed. Violations are returned as `warnings` in the response. Errors will surface at build time.
- Duplicates in `componentList` are automatically removed.
- When a component auto-combines (inherits) another component, both are visible on the entity. If the "parent" component is removed, the combined one disappears — unless it was explicitly added to `componentList` separately.

### Restrictions
- Cannot modify FCC or library components via MCP tools.
- Cannot extend reference package components (no UI support, not planned).
- Custom properties added to official components become part of the entity's `ecaProps.<ComponentName>` in the property system.

## ECA (Event-Condition-Action) System

ECA is the visual scripting system. Definitions are organized by `ModuleLib` (module libraries). Use @eca://modules resource (via `read_resource`) to list available modules, then query types/events/actions/valuations by module.
- **Types (varTypes)**: data type definitions with enum items.
- **Events**: triggered occurrences, grouped by `ownerType`, with parameters.
- **Actions**: executable operations (no return value), with parameters.
- **Valuations**: functions with return values (counterpart to actions).

### Generic Types

Some ECA types are **generic** (`isGeneric: true`). They act as type constructors — e.g. `ListT` produces concrete types like `ListT_Int`, `ListT_String`.

**Naming convention for instantiated generic types:**

`GenericName_TypeArg1_TypeArg2...`

| Generic definition | Type params | Instantiation example | Meaning |
|--------------------|:-----------:|----------------------|---------|
| `ListT` | 1 | `ListT_Int` | `List<Int>` |
| `MapT` | 2 | `MapT_String_Float` | `Map<String, Float>` |
| `PropertyT` | 1 | `PropertyT_PlayerEntity` | `Property<PlayerEntity>` |

**Key rules:**

1. **Type param count is fixed** per generic definition. `eca-get-type` returns `typeParamCount` and `typeParams` for generic types. Each generic consumes exactly that many `_`-separated segments as type arguments.
2. **Nested generics resolve unambiguously**: `MapT_ListT_Int_Float` → `Map<List<Int>, Float>` because `ListT` consumes 1 param (`Int`), leaving `Float` for the second param of `MapT`.
3. **Complex type args with `&` or `|`** must be wrapped in `<>`: `ListT_<Int&Float>` → `List<Int&Float>`. Without angle brackets, `ListT_Int&Float` would be parsed as `List<Int> & Float`.
4. **Simple types must not contain underscores** — underscores are reserved as the generic type argument separator.
5. **Auto-generation**: Instantiated generic types (e.g. `ListT_PlayerEntity`) may **not** exist in `eca-list-types` / `eca-get-type` results. This is normal — the ECA system creates them on demand at runtime. You can safely use these type names in graph variables, parameters, etc.
6. **Runtime has no generics**: `generic ListT extends List` means the underlying runtime type is always `List` regardless of `T`. The generic layer is purely a compile-time/editor abstraction.
7. **The trailing `T` is not a generic marker** — whether a type is generic is determined solely by `isGeneric` / `typeParamCount` from `eca-get-type`, not by its name suffix.
8. **`bases` field** on a generic type indicates the underlying runtime type (e.g. `ListT`'s `bases` = `"List"`).

### List vs Get Pattern
- **`eca-list-*`** tools return **summaries** (no items/params) with pagination. Use for browsing/discovery. When the listed definitions have an API platform, `apiTarget` is required: `server` returns server+both, `client` returns client+both, and `both` returns only both. For graph editing, choose `apiTarget` from the target ECA file's `graphData.platform`, not from preference or guesswork.
- **`eca-get-*`** tools return **full definitions** (with items, params) via **fuzzy search** on name, scriptName, and label. Use when you need details or you know exact id. Max 50 results. Get results include `apiTarget` for definitions that carry API platform semantics.
- For FC/FCG generation, `name` is the ECA internal identifier and `scriptName` is the FC-facing symbol: use `scriptName` when present, otherwise `name`; if the symbol is absent from its owning `.fcc`, report the unresolved mapping instead of falling back.

### Custom Enums

Users can define **custom enum types** in the project. Custom enums appear in `eca-list-types` / `eca-get-type` with `isEnum: true`.

**Unified definition tools:**
- `definition-list` with `definitionType = "custom_enum"` — list project-owned custom enums only.
- `definition-get` with `definitionType = "custom_enum"` — get one custom enum by exact key.
- `definition-upsert` with `definitionType = "custom_enum"` — create when `key` is omitted; update when `key` is provided.
- `definition-delete` with `definitionType = "custom_enum"` — delete a custom enum by key.

**Notes:**
- Changing the backing type resets all enum values to the type's default.
- Only custom (user-created) enums can be modified/deleted. Official and library enums are read-only.
- **Using in graphs**: Use the `ipe` block with `extraState` = enum key (e.g. `"CustomEnum42503673"`) and `fields.V` = selected item label. See @instructions://eca-graph for details.

### Custom Events

Users can define **custom events (signals)** in the project. Each custom event generates both a **receive-event** block (for listening) and a **shoot/send-event** action block.

**Unified definition tools:**
- `definition-list` with `definitionType = "custom_event"` — list project-owned custom events only.
- `definition-get` with `definitionType = "custom_event"` — get one custom event by exact key (`signal_xxx`).
- `definition-upsert` with `definitionType = "custom_event"` — create when `key` is omitted; update when `key` is provided.
- `definition-delete` with `definitionType = "custom_event"` — delete a custom event by key.

**Notes:**
- Event parameters have a name and a type (e.g. "Int", "String", "Entity").
- Custom events default to server-only API target for backward compatibility.
- Deleting an enum or event used by existing ECA scripts may break those scripts.
- **Using in graphs**: Use `slr` block to listen (receive) and `slsv4` block to send (shoot). Both require `extraState.T` = event key (e.g. `"signal_30093128"`). The send block has an `ow` input for the target entity. See @instructions://eca-graph for details.

For graph editing details, see @instructions://eca-graph (use `read_resource` to fetch).

