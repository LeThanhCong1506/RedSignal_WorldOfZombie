> Nguồn: instructions://index. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Craftland Studio MCP Server

This server exposes the game editor's scene, asset, entity, and ECA (Event-Condition-Action) systems.

## On-demand documentation

Full guides are split into **markdown** documents exposed as MCP **resources** (`text/markdown`).  You **MUST** fetch following documents first when you are going to edit or create response things.

| Topic | Resource URI | Contents |
|-------|----------------|----------|
| Overview (this file) | instructions://index | Index and links |
| Entities, properties, assets, scenes | instructions://entities-assets | Property model, batch set, `asset-entity-create` (unified), `asset-entity-search`, cloning, `aiPrompt`, camera configs (`CameraConfig` / `BasicCamera`) & runtime linking, schema refs, assets & scenes, PresetItem discovery by built-in library categories |
| UI widgets | instructions://ui-widgets | UI workflow, widget types, button callbacks (`hbe`) |
| Mods, scripts, ECA intro | instructions://eca-intro | Modifications, ECA/FC scripts general, FC asset registration, `entity-eca-script-update`, `definition-*`, custom components/properties/events |
| ECA graph editing | instructions://eca-graph | Guides for ECA blocks' editting, with `eca-graph-apply-operations` as the default mutation entry point |
| Game Editor tools | instructions://game-tools | `game-build`, console logs |
| Timeline (Performance / .pfm) | instructions://timeline | Timeline/track/item model, track-type hierarchy, supplying refs by id, the `timeline-*` create→add-track→add-item→set-property→save flow |
| BehaviorTree (.xbt) | instructions://behavior-tree | Behavior node model (composite/decorator/action/condition), node templates, parent/child rules, `ecaScript` mount, the `behavior-tree-*` + `asset-entity-*` flow |
| Physics | instructions://physics | Locator for physics work: Collider (shape/`collidable`/`isTrigger`/`physicalLayer`), Physical Material (`.phymat`), Rigidbody component, and physics ECA logic — which schema/tool to read for each piece |

## Project-local rules

Some workflow rules live in the user's project rather than as MCP resources. Read these directly from disk when the related task comes up:

| Topic | Project path | Contents |
|-------|--------------|----------|
| FC workflow | `{project root}/.craftland/agents/rules/fc-workflow.mdc` | FC scripting workflow rules for this project |

## Preferred entry points

When multiple tools could solve the task, start with the higher-level write tool first:

| Intent | Preferred tool |
|-------|----------------|
| Update entity properties | `asset-entity-update` |
| Update entity scripts | `entity-eca-script-update` |
| Update camera state | `camera-set-state` |
| Update entity components | `asset-entity-update-components` |
| Manage custom definitions | `definition-list` / `definition-get` / `definition-upsert` / `definition-delete` |
| Register project assets for FC code (generates `Res` / `EResKey*` / `ERes*` symbols) | `fc-asset-registration-list` → `asset-list` / `asset-get` → `fc-asset-registration-upsert` → edit `.fcg` → `game-build`; details in instructions://eca-intro § FC Asset Registration |
| Apply non-trivial ECA graph edits | `eca-graph-apply-operations` |
| Find a semantic `PresetItem` | `asset-library-categories` (`assetType="presetItem"`) → `asset-list` with `categoryId` → `asset-get` only for a small shortlist |

Use lower-level tools only when you specifically need one small isolated operation.

