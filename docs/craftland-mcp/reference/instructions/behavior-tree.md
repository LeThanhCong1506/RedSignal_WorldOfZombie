> Nguồn: instructions://behavior-tree. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# BehaviorTree (.xbt) editing

BehaviorTree assets (`.xbt`, `assetType = "xbt"`) drive AI/logic behavior trees. They are exposed
through the generic asset tools plus a couple of dedicated `behavior-tree-*` tools.

- Resolve the currently open behavior tree with the alias **`current-xbt`** (usable anywhere an
  `assetId` is accepted).
- Read a tree with `asset-get` (`withEntities`) or `asset-entity-get` / `asset-entity-search`.
- Mutate a tree's nodes with `asset-entity-create` / `asset-entity-update` / `asset-entity-remove`.

## Entity model

Every node is a FacadeEntity in a single parent/child tree:

- `XBTRootEntity` — the tree root (exactly one, `parentId = null`). Read-only `apiTarget`
  (`server` / `client`). It accepts **one** child.
- `XBTEntity` — a behavior node. Its `nodeType` (read-only) is one of:
  - `composite` — has an ordered list of children (e.g. Sequence, Selector). Accepts **many** children.
  - `decorator` — wraps exactly **one** child (e.g. Inverter, Repeat).
  - `action` — a leaf that performs work. **No** children.
  - `condition` — a leaf that tests something. **No** children.

The parent/child link is authoritative (runtime + export walk it). `nodeInfo.out` and the visual
canvas layout are kept in sync automatically.

Read-only fields on each node FacadeEntity: `nodeType`, `templateId`, `iscustom`, `icon` (root also
has `apiTarget`).

## Node templates (asset-entity-create `type`)

`asset-entity-create` on an `.xbt` uses the create **`type`** to pick a node template:

- Call **`behavior-tree-list-node-templates`** to list available templates. Each entry has:
  - `id` — pass this as the create `type`.
  - `name`, `nodeType` (composite/decorator/action/condition), `custom`, `desc`.
  - Built-ins include composites/decorators (Sequence, Selector, …) and `Wait@ms`, plus this
    project's custom `.xbttemp` templates.
- Special ids **`action`** / **`condition`** create a **blank custom leaf** (attach logic via
  `ecaScript`).

`creationInfo` fields:

- `parentId` — the parent node id. Omit (or `"root"`) to attach under the root.
- `index` — optional insertion index among a composite's children.
- `name` — optional display name.
- `ecaScript` — optional ECA / UGCScript asset fileId to mount as the node's logic.

Parent/child rules are enforced: a `composite` accepts many children, a `decorator`/root exactly
one, and `action`/`condition` are leaves (creating a child under them errors).

## Editable node properties (asset-entity-update)

| Property | Applies to | Notes |
|----------|------------|-------|
| `name` | any node | Display name. |
| `desc` | custom action/condition (`iscustom=true`) | Description; errors on non-custom nodes. |
| `varArr` | any node | Node variables/blackboard params. Replaces the whole list. Each item `{ name, type, val }` (type = Int/Float/Bool/String/Vector3/Color/…). |
| `ecaScript` | behavior nodes | ECA / UGCScript fileId that provides the node's logic; pass `null` / `""` to clear. See the contract below. |

## Mounting a behavior tree on a scene entity (the two attachable components)

A `.xbt` tree only runs once it is **mounted on a scene entity** through one of two components. These
are added with `asset-entity-update-components` (add the component first), then the tree reference is
set with `asset-entity-update`. **The two components store their tree(s) differently — do not mix them
up:**

| Component | 中文名 | Runs on | Property (asset-entity-update) | Value shape | Tree apiTarget |
|-----------|--------|---------|--------------------------------|-------------|----------------|
| `BehaviourTreeAttachable` | 可挂载行为树组件（服务器） | server | **`BTPath`** | an **array** of `.xbt` fileIds (a list; replaces the whole list) | **server** |
| `BehaviourTreeAttachableForClient` | 客户端可挂载行为树组件 | client | **`ecaProps.BehaviourTreeAttachableForClient.BTreeID`** | a **single** `.xbt` fileId | **client** |

- The **server** component takes a **list** (`BTPath`) — you can mount one or more server-target trees.
  Example: `asset-entity-update` with `{ "BTPath": ["<xbt fileId>"] }`.
- The **client** component takes a **single** tree, stored in the component property map
  (`ecaProps`), NOT `propsData`.
  Example: `asset-entity-update` with `{ "ecaProps.BehaviourTreeAttachableForClient.BTreeID": "<xbt fileId>" }`.
- The referenced tree's `apiTarget` **must match** the component (server tree for the server
  component, client tree for the client component); a mismatched tree is rejected in the editor. Set a
  tree's target when creating it (`behavior-tree-create` `apiTarget`).
- Both properties only appear / are writable once the corresponding component is on the entity, so add
  the component before setting the tree.

## Custom action/condition logic: the ecaScript contract

Only **custom** `action` / `condition` nodes run logic, and that logic comes from a mounted
ECA / UGCScript (`ecaScript`). On export the runtime does **not** scan the whole script — it looks
for a **graph function with an exact name and signature**. If it is missing or the signature does
not match, the node exports with no logic.

| Node type | Required graph function | Parameter (1st) | Return type |
|-----------|-------------------------|-----------------|-------------|
| `action` | `PlayAction` | `BehaviourTreeAttachable` (the attached entity) | `BTreeNodeState` |
| `condition` | `PlayCondition` | `BehaviourTreeAttachable` (the attached entity) | `Bool` |

- **Script `ownerType`**: when you `eca-create` the script that a node mounts, set its
  `ownerType` to **`BehaviourTreeNode`** (行为树自定义节点 — the behavior-tree node type). Do **not**
  use `BehaviourTreeAttachable` as the `ownerType`: that type is the *attached entity* and is only
  the **first parameter** of `PlayAction` / `PlayCondition` (see below), never the script owner.
- The function **name must be exactly** `PlayAction` / `PlayCondition`.
- The first parameter is the behavior-tree entity the node runs on; its type must be assignable to
  `BehaviourTreeAttachable` (for a client-target tree, `BehaviourTreeAttachableForClient`).
- Author these functions inside the ECA graph (e.g. with the `eca-graph-*` tools) before mounting
  the script via `ecaScript`.

## Typical flow

1. `behavior-tree-create` → new `.xbt` (optionally `apiTarget`).
2. `behavior-tree-list-node-templates` → pick template ids.
3. `asset-entity-create` (type = a composite template) with `parentId = "root"`.
4. `asset-entity-create` more nodes under that composite (actions/conditions/decorators).
5. `asset-entity-update` to set `name` / `varArr` / `ecaScript` etc.
6. `asset-save` to persist.

## Canvas layout note

Structural edits made headlessly (create / remove) clear the cached canvas layout; the editor
re-lays-out the tree automatically the next time the `.xbt` is opened. A behavior tree already open
in the editor is refreshed best-effort, but may need a manual reopen to reflect headless changes.

