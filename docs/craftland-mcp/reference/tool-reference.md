# Tham chiếu đầy đủ các tool Craftland MCP

Snapshot 2026-11-22. 104 tool được công khai trong phiên này. Mô tả và schema giữ nguyên từ catalog; phần index chung lặp lại được lưu riêng tại instructions/index.md. Đây là mô tả khả năng, không phải chứng nhận tất cả tool đã chạy thành công.

## animationcontroller-create

Create a new AnimationController (.ac) asset (with a default Idle state). 创建一个新的动画控制器（.ac）资源并保存到磁盘。Returns the new asset id; use it as assetId for asset-get / asset-entity-* tools. Entity tree: ACEntity(root) -> ACStateEntity -> ACLayerEntity -> ACClipEntity | ACBlendTreeEntity; states also hold EventFrameEntity nodes (parentId = state). Create children with asset-entity-create using type = state | layer | clip | blendtree | eventframe; a clip requires a valid creationInfo.clipRefer/clipFileId (an .anim asset) and gets its durationTime from the clip length.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__animationcontroller_create(args: {
  // Optional project-relative target folder. Defaults to the project Assets folder.
  directoryPath?: string;
  // Optional name (without extension) for the new .ac. Auto-generated when omitted.
  name?: string;
}): Promise<CallToolResult>; };
```

## asset-delete

【危险操作】删除一个资源文件。此操作不可撤销，调用前必须向用户确认！请在调用此工具前，先告知用户将要删除的资源名称和ID，等待用户明确同意后再调用。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_delete(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径
  assetId: string;
  // 必须传入字符串 "CONFIRMED" 表示用户已确认删除。如果用户尚未确认，请勿调用此工具。
  confirmation: "CONFIRMED";
}): Promise<CallToolResult>; };
```

## asset-entity-clone

Clone (duplicate) an existing entity within an asset. Returns the newly cloned entity. Supports deep clone (with children) or shallow clone. Avatar bone parts (BoneMeshEntity / BoneMeshGroupEntity) can also be cloned; the clone is attached to a type-compatible bone parent (BoneMeshEntity→BoneMeshGroupEntity, BoneMeshGroupEntity→BoneContentEntity). The avatar root BoneContentEntity itself cannot be cloned (clone the whole AvatarEntity instead).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_clone(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 要克隆的实体的id
  entityId: string;
  // 是否深度克隆子实体。默认 true（包含所有子实体）。设为 false 仅克隆实体自身
  includeChildren?: boolean;
  // 克隆后实体的父实体id。省略则放在与源实体相同的父节点下。克隆骨骼部件时，父实体必须类型匹配（BoneMeshEntity→BoneMeshGroupEntity，BoneMeshGroupEntity→BoneContentEntity）
  parentId?: string;
}): Promise<CallToolResult>; };
```

## asset-entity-create

**Unified** entity creation tool. Creates entities in **ui**, **scene**, or **prefab** assets.
- `assetId`: fileId, asset path, `"asset://..."`, package path (`"pkgId://..."`) , `"current-scene"`, `"current-eca"`, or `"current-ui"`.
- **ui** assets: validates widget `type` against built-in UI types.
- **scene/prefab** assets: supports EmptyEntity, MeshEntity, ParticleEntity, PresetItem, AvatarEntity; see `instructions://entities-assets` for available fields.
- **ac** (AnimationController) assets: `type` = state | layer | clip | blendtree | eventframe (parentId-based; clip REQUIRES a valid creationInfo.clipRefer/clipFileId (.anim) and initializes durationTime from the clip length, optional creationInfo.speed/startTime; layer can take creationInfo.bodypartId/bodypartName to bind to the root bpcFile's body part, or isBaseLayer). Set the root's `bpcFile` via asset-entity-update. See `instructions://entities-assets`.
  - **AvatarEntity** requires a `skeleton` (UMA or sk fileId) in `initialProperties`; AC, collider and bone content are configured automatically from the skeleton.
  - **BoneMeshEntity / BoneMeshGroupEntity** (avatar appearance parts): `parentId` must be a bone entity of an avatar — BoneMeshGroupEntity under a BoneContentEntity, BoneMeshEntity under a BoneMeshGroupEntity (or a BoneContentEntity, which auto-creates a group). Set mesh/cloth/avatarPartInfo via `initialProperties`.
- **timeline** assets (.pfm): `type` is a track type (Group/Actor/Event/Property/AnimationClip/SwitchCamera/Audio/AlongPath/SkyBox, aliases allowed) to create a **track** (`parentId` = parent track id, or omit for the timeline root), or `type` = "item" (alias "trackItem") to add a **track item** under `parentId` (the target track; item type is inferred from the track). Track/item specific fields go in `creationInfo`: Actor track→`entityId`, Property track→`propId`/`propLabelKey`; items→`start`/`end`/`clipFileId`/`cameraEntityId`/`alongPathEntityId`/`value`. (The dedicated timeline-* tools remain available.)
- **xbt** (BehaviorTree) assets: `type` = a node template id (see behavior-tree-list-node-templates), or "action"/"condition" for a blank custom leaf. `creationInfo.parentId` = parent node (omit/"root" for the root); optional `creationInfo.index` / `name` / `ecaScript` (ECA/UGCScript fileId). Composite accepts many children, decorator/root exactly one, action/condition are leaves.
- Optional `children` for nested subtree creation in one call (timeline child nodes put their fields in each child's `creationInfo`).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_create(args: {
  // 目标资源标识。支持多种格式：
  // - **fileId**（UUID）：如 `"9506c412-e93c-..."` — 直接使用
  // - **路径**：如 `"Assets/Scenes/MyScene.scene"` 或 `"asset://Assets/UI/Main.ui"` — 自动解析为 fileId
  // - **Package 路径**：如 `"pkgId://Scripts/Foo.eca"` 或 `"asset://pkgId://Scripts/Foo.eca"`
  // - **`"current-scene"`**：当前编辑器打开的场景
  // - **`"current-eca"`**：当前编辑器打开的ECA文件
  // - **`"current-ui"`**：当前编辑器打开的UI文件
  assetId: string;
  // 嵌套子实体（递归同形）。嵌套时父链接自动设置。
  children?: Array<unknown>;
  // **ui**：控件初始化（name、position、parentId 等），可与顶层便捷字段合并。
  // **scene/prefab**：可与顶层字段合并（后者优先覆盖同名键）。
  creationInfo?: { [key: string]: unknown; };
  // 创建后立即设置的额外属性。格式与 asset-entity-update 相同。
  initialProperties?: { [key: string]: unknown; };
  // 实体名称。**ui**：写入 creationInfo.name；**scene/prefab**：层级面板显示名。
  name?: string;
  // 父实体 ID。**ui**：写入 creationInfo.parentId；**scene/prefab**：父实体（不传则放到根节点）。
  parentId?: string;
  // **ui**：像素 {x,y}；**scene/prefab**：local 坐标 {x,y,z}（相对于父实体）
  position?: {
  // scene/prefab local 坐标 x。
  x: number;
  // scene/prefab local 坐标 y。
  y: number;
  // scene/prefab local 坐标 z。
  z: number;
} | {
  // UI 像素坐标 x。
  x: number;
  // UI 像素坐标 y。
  y: number;
};
  // 实体类型：
  // - **ui**：控件类名（如 UIButtonEntity）；须为内置 UI 类型之一（见 instructions://ui-widgets）。
  // - **scene / prefab**：如 EmptyEntity、MeshEntity、ParticleEntity、PresetItem、AvatarEntity（见 instructions://entities-assets）。
  // - AvatarEntity 必须在 initialProperties 中提供 skeleton（UMA 或 sk 的 fileId），AC/碰撞体/骨骼外观会按骨架自动配置。
  // - BoneMeshEntity / BoneMeshGroupEntity（Avatar 外观部件）：parentId 必须是某个 Avatar 的骨骼实体——BoneMeshGroupEntity 挂在 BoneContentEntity 下，BoneMeshEntity 挂在 BoneMeshGroupEntity 下（或直接给 BoneContentEntity，会自动建 group）。mesh/cloth/avatarPartInfo 用 initialProperties 设置。
  type: string;
  [key: string]: unknown;
}): Promise<CallToolResult>; };
```

## asset-entity-get

Get Entity from Asset by id.
实体的可编辑属性由三层组成：
1. **静态类型属性** — 由 entityType 决定，对该类型所有实体通用。通过 entity-type-schemas-get 获取 schema。部分组件属性会以静态类型属性的方式暴露（即定义在类型 schema 中，组件 schema 不再重复声明）。
2. **组件属性** — 由实体挂载的组件决定。返回的 components 字段列出组件名，通过 component-schema-get 获取对应 schema。
3. **动态属性 (dynamicDefine)** — 实例级独有属性，仅在返回的 dynamicDefine 字段中定义。type 为 forbidden 的条目表示该属性被禁止访问或修改。
三层属性均可通过 asset-entity-update 修改（forbidden 除外）。演出（Timeline / .pfm）的 Timeline、track、track item 也作为实体由本工具返回：返回的可写属性键与 asset-entity-update / timeline-set-property 一致（如 track 的 name/mute、item 的 start.s/speed/wrapMode、Property item 的 value 等），另含只读导航字段（entityId/propId/itemType/end/clipFileId 等）。
支持的属性类型包括：string、number、boolean、vector3、color、array、texture2d、sprite。如果 schema 或 dynamicDefine 中的属性包含 typeRef 或 itemSchema 字符串（如 typeRef: "vector3"），请通过 resource schema://predefined 获取 PredefinedSchemas 解析引用。支持 include_children 参数获取子实体，子实体过多时可配合 children_page/children_page_size 分页获取。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_get(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 子实体分页页码，从1开始，默认1。仅当 include_children 有值时有效。
  children_page?: number;
  // 每页子实体数量，默认50，最大200。仅当 include_children 有值时有效。
  children_page_size?: number;
  // 要获取的实体的id
  entityId: string;
  // 是否包含子实体。true=仅返回直接子实体的id列表(string[])；full=递归返回嵌套FacadeEntity对象。
  include_children?: "true" | "full";
  // 仅当 include_children=full 时有效。递归深度（0=不含子孙，省略=无限深度）。
  max_depth?: number;
}): Promise<CallToolResult>; };
```

## asset-entity-get-bounding-box

Calculate the local-space bounding box of a scene/prefab entity subtree using Unity. The tool clones the target entity, zeroes the subtree root position/rotation, and returns {center, extents}. Only scene/prefab assets are supported.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_get_bounding_box(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 要计算 bounding box 的实体 id。可先用 asset-entity-get 或 asset-entity-search 获取。
  entityId: string;
}): Promise<CallToolResult>; };
```

## asset-entity-remove

Remove an entity from an asset. Supports UI widgets and scene/prefab entities, including avatar appearance parts (BoneMeshEntity / BoneMeshGroupEntity). The avatar root BoneContentEntity cannot be removed (remove the owning AvatarEntity instead).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_remove(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 要删除的实体的id
  entityId: string;
}): Promise<CallToolResult>; };
```

## asset-entity-search

Search / filter entities within an asset. Returns matching entities with pagination.
Supports filtering by name (substring), entityType (exact), aiPrompt (substring), hasAiPrompt (boolean), parentId (exact, use "root" for top-level), and arbitrary propertyFilter.
All filters are combined with AND logic.
`fields`: "brief" (default) returns only id/name/entityType/parentId/aiPrompt; "full" returns all properties.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_search(args: {
  // 按 aiPrompt 内容搜索（子串匹配，大小写不敏感）
  aiPrompt?: string;
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 按实体类型精确匹配（如 MeshEntity、ParticleEntity、UIButtonEntity、EmptyEntity）
  entityType?: string;
  // 返回字段粒度。brief（默认）=仅核心导航字段（id/name/entityType/parentId/aiPrompt）；full=所有属性（去掉 dynamicDefine）。大量结果建议用 brief，需要详情时用 asset-entity-get。
  fields?: "brief" | "full";
  // true=仅返回设置了 aiPrompt 的实体；false=仅返回未设置 aiPrompt 的实体
  hasAiPrompt?: boolean;
  // 按实体名称搜索（子串匹配，大小写不敏感）
  name?: string;
  // 分页页码，从1开始，默认1
  page?: number;
  // 每页数量，默认50，最大200
  pageSize?: number;
  // 按父实体 ID 精确匹配（查找某个实体的直接子实体）。传 "root" 或 "null" 查找顶层实体。
  parentId?: string;
  // 按属性键值对筛选。键为属性名，值为精确匹配值。支持嵌套用点号分隔（如 "position.x": 5）。
  propertyFilter?: { [key: string]: unknown; };
}): Promise<CallToolResult>; };
```

## asset-entity-update

Preferred entity property write tool.
Update one or more properties on one or more entities in a single call.
Use this instead of separate single-property vs batch-property tools.

Property key semantics:
- Dot-notation key (e.g. "position.x": 2) updates only that sub-property.
- Top-level key with object value (e.g. "position": {x:2,z:1}) replaces that compound value; unspecified fields get type defaults.

Returns { success, results[], successCount, failCount }.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_update(args: {
  // Asset identifier: fileId / path / asset://path / pkgId://path / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // One entity id or an array of entity ids. The same properties are applied to each target entity.
  entityIds: string | Array<string>;
  // Property object keyed by property path. Values use native JSON types; do not stringify them.
  properties: { [key: string]: unknown; };
}): Promise<CallToolResult>; };
```

## asset-entity-update-components

Update the component list of an entity.
Supports three modes:
- "replace" (default): Replaces the entire componentList with the given array.
- "add": Appends the given components to the existing list (duplicates auto-removed).
- "remove": Removes the given components from the existing list.

Custom components can always be added. Official addable components have requirements (Addable) and may have mutual exclusions (Conflicts).
The operation always succeeds (error states are allowed); violations are returned as warnings.
Adding a component that auto-combines another is fine; removing the first will also remove the combined one unless the combined one was explicitly added separately.
Use eca-list-addable-components to discover which components can be added to a given entity type.
Use eca-get-type to check a component's addable/conflicts details.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_entity_update_components(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // Component names to set/add/remove depending on mode. Duplicates are automatically removed.
  components: Array<string>;
  // 实体 id
  entityId: string;
  // Operation mode: "replace" (default) replaces entire list, "add" appends to existing list, "remove" removes from existing list.
  mode?: "replace" | "add" | "remove";
}): Promise<CallToolResult>; };
```

## asset-get

Get Asset by id. withEntities 控制实体加载模式（false/true/full），max_depth 限制层级深度，entities_page/entities_page_size 对 entities 分页，返回结果中 _entities_pagination 字段包含分页信息。场景/预制体/UI 之外，演出（Timeline / .pfm，assetType="timeline"，可用 "current-timeline"）也支持 withEntities：其 Timeline、各 track 与 track item 都作为实体返回（parentId 串联：item 的 parentId 是所属 track），可用 asset-entity-get / asset-entity-create / asset-entity-update / asset-entity-remove 编辑；亦可继续使用专用 timeline-* 工具。动画控制器（AnimationController / .ac，assetType="ac"，可用 "current-animationcontroller"）同样支持 withEntities：其 ACEntity(root)/ACStateEntity/ACLayerEntity/ACClipEntity/ACBlendTreeEntity/EventFrameEntity 都作为实体返回（state/layer/clip 树 + state 下的 eventframe），可用 asset-entity-* 编辑；用 animationcontroller-create 创建 .ac。行为树（BehaviorTree / .xbt，assetType="xbt"，可用 "current-xbt"）同样支持 withEntities：其 XBTRootEntity(root) 与 XBTEntity 节点（composite/decorator/action/condition）作为实体返回，可用 asset-entity-* 编辑；用 behavior-tree-create 创建 .xbt，behavior-tree-list-node-templates 查节点模板。For built-in `presetItem` library assets, use this after library-category discovery (`asset-library-categories` → filtered `asset-list`); rich metadata may include `categoryPathLocalized`, `categoryPathLocKeys`, and `categoryPath`.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_get(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 实体分页页码，从1开始，默认1。仅当 withEntities 非 false 且资源含 entities 时有效。
  entities_page?: number;
  // 每页实体数量，默认50，最大200。仅当 withEntities 非 false 且资源含 entities 时有效。
  entities_page_size?: number;
  // 限制实体层级深度（从根实体起，0=只含根实体，1=含直接子实体，省略=无限制）。仅当 withEntities 非 false 时有效。
  max_depth?: number;
  // 实体加载模式。false=不加载实体；true=简化实体信息（id/name/entityType/parentId/position/rotation/scale，不含dynamicDefine）；full=完整实体信息（含dynamicDefine等全部字段）。默认 true。
  withEntities?: "false" | "true" | "full";
}): Promise<CallToolResult>; };
```

## asset-import

Import external files or directories into the project. Copies source files to the target project directory and registers them as assets. Supports all asset types (textures, meshes, sounds, scenes, scripts, etc.). For binary assets like .png, .mp3, .fbx, this is the ONLY way to add them to the project — they cannot be created via other tools. Unsupported file types are silently skipped. When importing assets from another project, original asset IDs are preserved if possible; conflicts generate new IDs (reported in idChanges).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_import(args: {
  // Target directory inside the project, relative to project root (e.g. "Assets/Textures"). Must be under Assets. Missing intermediate folders are created automatically. Omit to import into the Assets root folder.
  directoryPath?: string;
  // Absolute disk paths of files or directories to import (e.g. ["C:\\Downloads\\hero.fbx", "D:\\Assets\\Textures"]). Directories are imported recursively.
  sourcePaths: Array<string>;
}): Promise<CallToolResult>; };
```

## asset-library-categories

List category trees for built-in library assets under `lib://`. Supports `presetItem` (localized category path) and `clothskin` (gender + cloth-type tree). Returns stable category ids that can be passed to asset-list(categoryId). Pass includeAssets=true to include lightweight asset name lists only on final category nodes. Do not use this for user project folders; use paged asset-list for non-library assets.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_library_categories(args: {
  // 要列出内置库分类的资源类型。支持 `presetItem`（本地化分类路径）与 `clothskin`（性别+服装部位分类树）。
  assetType: "presetItem" | "clothskin";
  // 是否在每个资产所属的最后一层分类节点上附带轻量 assets 列表（仅 name）。默认 false。
  includeAssets?: boolean;
}): Promise<CallToolResult>; };
```

## asset-list

List assets of the given assetType with pagination. Returns one compact JSON table: pagination metadata plus headers and row contents. Rows intentionally include only id, name, path, description, and readonly; use asset-get for rich metadata. 场景/预制体与 asset-get、asset-entity 一致：sceneId 即资源的 fileId，可用 asset-get(withEntities) 与 asset-entity-get 读取。For built-in `presetItem` library assets, do not start from the full list when avoidable: call asset-library-categories first, then pass categoryId here.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_list(args: {
  // 要列出的资源类型。请先调用 asset-supported-types 工具获取当前工程支持的所有类型，再从返回列表中选择合适的值传入。
  assetType: string;
  // 按内置库分类过滤资源。推荐先调用 asset-library-categories 获取 category id；这里的 categoryId 是分类路径前缀，传一级分类 id 会匹配整个一级分类，传 cate1/catesub 会继续收窄到子分类。当前对 `presetItem` 的 `lib://` 资源按分类路径前缀匹配。对 `clothskin`（服装）则按标签过滤：可用性别 token（male/female/unisex/pet）和/或服装部位 token（top/bottom/shoes/face/headwear/suit/makeup），顺序无关、可用空格或斜杠组合，需全部命中。例如 "female"、"top"、"top female"、"female/top"、"bottom male"。注意：选 male 或 female 时会**同时包含 unisex（通用）**服装；选 unisex 仅返回通用款。宠物服装（gender=pet）只适配特定宠物 UMA：每件 pet 服装带有 `umaId`（= 目标宠物 UMA 的 asset id，形如 `UMA_<id>`，等于该宠物 avatar 的 skeleton fileId）；用 categoryId 传该 umaId（或 `pet/UMA_<id>`）即可筛出对应宠物的服装。clothskin 的完整分类可调用 asset-library-categories(assetType="clothskin") 获取。
  categoryId?: string;
  // Page number (1-based). Defaults to 1.
  page?: number;
  // Number of assets per page. Defaults to 50. Max 200.
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## asset-open

Open one asset through the editor's native open flow. This is asynchronous and may take noticeable time for scene/ui/eca-like assets. If the asset becomes the current scene/ui/eca editor context, the result reports that via `editorContext` and the `current*AssetId` fields. Camera tools only apply after the target becomes `current-scene`. Other asset types may open via another editor/external tool, or do nothing if that file type has no open handler.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_open(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
}): Promise<CallToolResult>; };
```

## asset-refresh

Re-import one or more assets or folders from disk (editor "Refresh"). Use after external tools changed files under Assets, or to rescan a folder. Each target uses the same identifiers as other asset tools (fileId, `Assets/...` path, `asset://...`, `pkgId://...`, `current-scene`, `current-eca`, `current-ui`). IMPORTANT: when a target is an `Assets/...` file path, it MUST include the complete file extension (e.g. `Assets/Models/chair.fbx`, `Assets/Tex/wood.png`), not just the base name — files that differ only by extension are different assets and a path without the extension will not resolve. Implementation: resolve to disk path → `IProjectModule.RefreshFile` (not `ReloadGFile`, which does not read disk).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_refresh(args: {
  // If true, saves the **entire project** once before refreshing paths (slow). Default false — omit unless the user explicitly needs a full save first.
  saveBefore?: boolean;
  // One or more assets or directories to refresh (same resolution rules as assetId elsewhere). For `Assets/...` file paths, always use the complete filename including its extension (e.g. `.fbx`, `.png`, `.prefab`); directories are given as the folder path.
  targets: Array<string>;
}): Promise<CallToolResult>; };
```

## asset-save

Save one asset GFile. Use this after modifying a scene, UI, prefab, ECA, or another editable asset and you want the underlying file saved. Returns dirty/meta-dirty state before and after the save.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_save(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
}): Promise<CallToolResult>; };
```

## asset-set-property

Set Asset Property. 返回 {success, assetId, propertyPath, value} 表示操作结果及修改后的最终值。 BodyPart 配置（.bpc，assetType="bpc"）通过本工具编辑：propertyPath 取 "skeleton"（.sk/UMA 的 fileId）或 "bodyparts"（整组替换；每项 {id?, name, type:0=Override/1=Additive, weight:0-1, mask}）。可用骨骼名见 asset-get 返回的只读 availableBones。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_set_property(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // 要设置的属性名，多级属性以.分隔
  propertyPath: string;
  propertyValue: unknown;
}): Promise<CallToolResult>; };
```

## asset-store-categories

List the resource store (资源商店) category tree used for search filtering. Returns first-level categories, each with its `id`, localized `label`, `labelKey`, and nested `subs` (second-level). Pass a first-level `id` as `mainCategoryId` and a second-level `id` as `subCategoryId` to asset-store-search. Does not require login.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_store_categories(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## asset-store-open

Open the resource store (资源商店) detail page for a given store resource so the user can view / buy / import it manually. This brings the launcher window to front, switches to the resource store, and opens the detail panel. It does NOT download or import the resource. The asset_id must come from a prior asset-store-search call (the resource must be in the search cache); otherwise an error is returned.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_store_open(args: {
  // 资源商店条目的 asset_id（来自 asset-store-search 返回结果）。
  assetId: number;
}): Promise<CallToolResult>; };
```

## asset-store-search

Search the online resource store (资源商店) for shared/purchasable resources. Returns a paged list of lightweight store items: asset_id, resource_code, title, author, desc, price, resourceType, category ids, tags, thumbnails, hasBought. Use the returned asset_id with asset-store-open to open a resource detail page for the user. To filter by category, first call asset-store-categories to discover valid mainCategoryId/subCategoryId values. This tool does NOT download or import resources — it only searches. If the user is not logged into the store, loggedIn=false is returned with an empty list.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_store_search(args: {
  // 一级分类 id 过滤（来自 asset-store-categories 的顶层 id）。0 或省略表示全部。
  mainCategoryId?: number;
  // 页码（从1开始）。默认 1。
  page?: number;
  // 每页条数。默认 27，最大 100。
  pageSize?: number;
  // 搜索关键词。留空则按分类/排序列出资源。
  query?: string;
  // 排序方式：newest（最新，默认）或 oldest（最早）。
  sort?: "newest" | "oldest";
  // 二级分类 id 过滤（来自 asset-store-categories 中对应一级分类的 subs id）。0 或省略表示全部。
  subCategoryId?: number;
}): Promise<CallToolResult>; };
```

## asset-supported-types

获取当前工程支持的所有资源类型列表，可将返回值作为 asset-list 的 assetType 参数。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__asset_supported_types(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## behavior-tree-create

Create a new BehaviorTree (.xbt) asset (with an empty Root). 创建一个新的行为树（.xbt）资源并保存到磁盘。Returns the new asset id; use it as assetId for asset-get / asset-entity-* tools (assetType="xbt", alias "current-xbt"). Entity tree: XBTRootEntity(root) -> XBTEntity nodes (composite/decorator/action/condition). Add nodes with asset-entity-create using type = a node template id (see behavior-tree-list-node-templates), or "action"/"condition" for a blank custom leaf; creationInfo.parentId is the parent node (defaults to the root). A composite accepts many children, a decorator/root exactly one, action/condition are leaves.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__behavior_tree_create(args: {
  // Optional API target for the behavior tree: "server" (default) or "client".
  apiTarget?: "server" | "client";
  // Optional project-relative target folder. Defaults to the project Assets/XBT folder.
  directoryPath?: string;
  // Optional name (without extension) for the new .xbt. Auto-generated when omitted.
  name?: string;
}): Promise<CallToolResult>; };
```

## behavior-tree-list-node-templates

List the node templates available for asset-entity-create on BehaviorTree (.xbt) assets (built-in templates such as Sequence / Selector / Wait, plus this project's custom .xbttemp templates). Each entry has id (use as asset-entity-create `type`), name, nodeType (composite/decorator/action/condition), custom, and desc. Also returns the special "action"/"condition" ids for creating a blank custom leaf node.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__behavior_tree_list_node_templates(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## bodypart-create

Create a new BodyPart config (.bpc) asset. 创建一个新的身体部位配置（.bpc）资源并保存到磁盘。Returns the new asset id; then edit it with asset-set-property (set `skeleton` first, then `bodyparts`). Read it back with asset-get (it also returns the read-only `availableBones` list for authoring masks).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__bodypart_create(args: {
  // Optional project-relative target folder. Defaults to the project Assets folder.
  directoryPath?: string;
  // Optional name (without extension) for the new .bpc. Auto-generated when omitted.
  name?: string;
}): Promise<CallToolResult>; };
```

## camera-get-state

Get current camera state

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__camera_get_state(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## camera-reset

Reset camera to default position and orientation

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__camera_reset(args: {
  // Scene ID (optional, uses current scene if not specified)
  sceneId?: string;
}): Promise<CallToolResult>; };
```

## camera-screenshot

Take a screenshot of the current camera scene

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__camera_screenshot(args: {
  // Screenshot height in pixels (optional, uses screen height if not specified)
  height?: number;
  // Screenshot width in pixels (optional, uses screen width if not specified)
  width?: number;
}): Promise<CallToolResult>; };
```

## camera-set-state

Preferred camera update tool.
Compose camera position, rotation, zoom, look-at, and focus in one call.
If duration is provided, position/rotation are animated first; then zoom and final orientation are applied.
If lookAt or focusEntityId is provided, it defines the final orientation. Use only one of them.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__camera_set_state(args: {
  // Animation duration in milliseconds for position/rotation updates.
  duration?: number;
  // Entity id to focus after movement. Mutually exclusive with lookAt.
  focusEntityId?: string;
  // World-space point to look at after movement.
  lookAt?: {
  // X coordinate.
  x: number;
  // Y coordinate.
  y: number;
  // Z coordinate.
  z: number;
};
  // Absolute camera position.
  position?: {
  // X coordinate.
  x: number;
  // Y coordinate.
  y: number;
  // Z coordinate.
  z: number;
};
  // Absolute camera rotation in Euler degrees.
  rotation?: {
  // X coordinate.
  x: number;
  // Y coordinate.
  y: number;
  // Z coordinate.
  z: number;
};
  // Absolute zoom level.
  zoom?: number;
}): Promise<CallToolResult>; };
```

## component-list

List all registered component names that have facade property schemas. Use this to discover which component schemas are available before querying a specific component with component-schema-get. Note: some component properties are defined as static type properties (entity-type-schemas-get) and will not appear in the component schema.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__component_list(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## component-schema-get

Get the property schema (FPropertyDef map) for a specific component. Each entity's "components" field lists its component names; use this tool to retrieve the schema for any of those components to understand which properties can be read or written. Note: some component properties may be exposed as static type properties (via entity-type-schemas-get) and will not appear in the component schema.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__component_schema_get(args: {
  // The component (group) name to retrieve the property schema for. Use component-list to discover available names, or read the "components" field from an entity response.
  componentName: string;
}): Promise<CallToolResult>; };
```

## definition-delete

Delete a project-owned definition.
Supported definitionType values: custom_component, custom_enum, custom_event.
Deleting a definition that is still referenced by scripts or components may break existing content.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__definition_delete(args: {
  // Definition family to delete
  definitionType: "custom_component" | "custom_enum" | "custom_event";
  // Exact definition key/name
  key: string;
}): Promise<CallToolResult>; };
```

## definition-get

Get the full details of a project-owned definition by exact key.
Use definition-list first to discover valid keys. For custom components, the key is the internal component type name.
For custom-component ecaScripts, path is best-effort: a null path may mean the referenced file is missing from the current project index.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__definition_get(args: {
  // Definition family to read
  definitionType: "custom_component" | "custom_enum" | "custom_event";
  // Exact definition key/name
  key: string;
}): Promise<CallToolResult>; };
```

## definition-list

List project-owned definitions that support unified CRUD.
Supported definitionType values: custom_component, custom_enum, custom_event.
Custom components include user-created components and partial extensions. Custom enums/events only include definitions owned by the current project, excluding library/FCC/module-imported entries.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__definition_list(args: {
  // Definition family to list
  definitionType: "custom_component" | "custom_enum" | "custom_event";
  // 1-based page index. Default: 1.
  page?: number;
  // Items per page. Default: 50, max: 200.
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## definition-upsert

Create or update a project-owned definition.
If key is omitted, a new definition is created. If key is provided, the existing definition is updated.
Supported definitionType values: custom_component, custom_enum, custom_event.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__definition_upsert(args: {
  // custom_event only. API platform target. Default: server on create.
  apiTarget?: "server" | "client" | "both";
  // Definition family to create/update
  definitionType: "custom_component" | "custom_enum" | "custom_event";
  // custom_component only. Replaces the bound ECA script file IDs when provided.
  ecaScriptFileIds?: Array<string>;
  // custom_event only. Owner entity type. Default: Component on create.
  entityType?: string;
  // custom_enum only. Replaces all enum values when provided.
  items?: Array<{
  // Display label for the enum item
  label: string;
  value?: unknown;
}>;
  // Existing definition key for updates. Omit to create a new definition.
  key?: string;
  // Display label for custom_component/custom_enum. Used on create or update.
  label?: string;
  // custom_event only. Display name for the event. Required on create.
  name?: string;
  // custom_event only. Replaces the entire parameter list when provided.
  params?: Array<{
  // Parameter name
  name: string;
  // Parameter type
  type: string;
}>;
  // custom_component only. Replaces the entire property list when provided.
  properties?: Array<{
  // Auto-store for Player properties. Default: false.
  autoStorage?: boolean;
  // Display label for the property
  label: string;
  // Property name/id. Auto-generated for new component properties.
  name?: string;
  // Trigger OnPropertyChange events. Default: false.
  observable?: boolean;
  // Property type (Int, Float, String, Bool, Color, Vector3, Vector2, Quaternion, Entity, enum type name)
  type: string;
  value?: unknown;
}>;
  // custom_component only. Replaces required component names when provided.
  requires?: Array<string>;
  // custom_enum only. Backing value type. Default: Int on create.
  type?: "Int" | "Float" | "String" | "Bool" | "Color" | "Vector3";
}): Promise<CallToolResult>; };
```

## eca-block-config-get

按configId获取单个ECA block配置的完整信息，包含参数列表。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_block_config_get(args: {
  // block配置的id
  configId: number;
}): Promise<CallToolResult>; };
```

## eca-block-config-list

分页列出可用的ECA block配置（来自UGCBlockConfig，仅FE导出的）。
必须指定 apiTarget（server/client/both）：server 返回 server+both，client 返回 client+both，both 只返回 both。
可按类型(1=event,2=action,3=valuation,4=enum)、分类前缀、关键字搜索继续过滤。
创建通用 action/valuation/event 块前应先调用本工具：返回的 configId 即 blockJson.extraState.X（必填）；无有效 X 则不会生成 P1..Pn。每个config都包含apiTarget字段。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_block_config_list(args: {
  // 必填。API平台过滤：server=server+both，client=client+both，both=仅both
  apiTarget: "server" | "client" | "both";
  // 按分类前缀过滤，如"event"或"game/match"
  category?: string;
  // 页码
  page?: number;
  // 每页条数
  pageSize?: number;
  // 按名称/ref/label关键字搜索
  search?: string;
  // 按BlockConfigType过滤：1=event, 2=action, 3=valuation, 4=enum
  type?: number;
}): Promise<CallToolResult>; };
```

## eca-check-export

对单个ECA文件执行导出检查（checkExport），返回导出的UGCGraphData。
用于在不执行完整构建的情况下，验证ECA脚本的导出结果。
导出过程中产生的错误会显示在编辑器Console的Build分类下。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_check_export(args: {
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-create

创建一个新的 ECA 脚本文件。必须指定 platform（server 或 client）。
ownerType 与 componentType 是两个不同的概念（见各自参数说明）；不确定时都留空，采用默认值即可。
创建后返回 fileId，可用于 eca-graph-get 编辑或 entity-eca-script-update 挂载到实体。创建后如需修改 componentType，使用 eca-graph-set-component-types。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_create(args: {
  // 【this 实体的组件类型】决定 this_entity(ent 图元) 的输出类型，以及工具箱/图元搜索里能用哪些 API 图元。留空时默认与 ownerType 相同。可用 "&" 组合多个类型（如 "PlayerComponent&Entity"）表示 this 实体同时具备这些组件。
  componentType?: string;
  // 目录路径（相对于 Assets 文件夹），留空默认为 "ECA" 目录
  directoryPath?: string;
  // 脚本名称（不含扩展名），留空自动生成
  name?: string;
  // 【事件归属类型】决定本脚本里事件(event)归属于哪种类型，持久化为文件 meta.subType。留空默认 "Component"。仅当你明确脚本服务于某具体类型时才指定（如 "PlayerEntity"）。注意它与 componentType 语义不同：ownerType 管"谁的事件"，componentType 管"this 实体是什么组件"。
  ownerType?: string;
  // 脚本运行平台：server（服务器ECA）或 client（客户端ECA）
  platform: "server" | "client";
}): Promise<CallToolResult>; };
```

## eca-get-action

获取ECA动作的完整定义（含参数列表）。先按 name 精确匹配；未命中则按 name、scriptName、label 模糊搜索，返回所有匹配项（最多50条）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_get_action(args: {
  // 动作名称（精确匹配）或搜索关键词（模糊匹配 name、scriptName、label）
  query: string;
}): Promise<CallToolResult>; };
```

## eca-get-block-type

Returns machine-readable ECA Blockly block type schema as JSON `{ block_types: [...] }` (same shape as MCP resource `schema://block-types` when no filters). Each entry lists `type`, `name`, `description`, `fields`, `inputs`, `extraState`, and optional notes. Optional `type`: abbreviation (e.g. `a`) **or** schema `name` (e.g. `action`, `ctrl_ifelse1`). Optional `category` filters by doc section (see parameter description). Narrative reference: instructions://eca-graph.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_get_block_type(args: {
  // 可选，按 `instructions://eca-graph` 文档 **Block Configuration** 之后 **Preset Block Types** 小节划分：`generic_api` = 通用 API 块（`a`/`v`/`e`，由 `eca-block-config-list` 的 configId 驱动）；`literals_constants` = ### Literals & Constants；`operators` = ### Operators；`control_flow` = ### Control Flow；`variables` = ### Variables；`functions` = ### Functions（含 exa/exv/exg/exs）；`entity_properties` = ### Entity Properties；`collections` = ### Collections；`misc` = Preset 各表未覆盖的类型（如 `ipe`、自定义事件 `slr`/`slsv4`、向量 v3*/v2op、pkw/psd/ent、shadow `tys`/`tyd`、`hbe` 等）。
  category?: string;
  // Blockly 缩写（如 a、ife1）或条目的 `name` 显示名（如 action、valuation、ctrl_ifelse1）；大小写不敏感按 name 匹配。与 `category` 同用时须落在该类别内。
  type?: string;
}): Promise<CallToolResult>; };
```

## eca-get-event

获取ECA事件的完整定义（含 ownerType 和参数列表）。先按 name 精确匹配（支持 "OwnerType::EventName" 全称或短名）；未命中则按 name、scriptName、label 模糊搜索，返回所有匹配项（最多50条）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_get_event(args: {
  // 事件名称（精确匹配，支持 OwnerType::EventName 或短名）或搜索关键词（模糊匹配）
  query: string;
}): Promise<CallToolResult>; };
```

## eca-get-type

获取ECA类型的完整定义（含 items/枚举值/属性）。先按 name 精确匹配；未命中则按 name、scriptName、label 模糊搜索，返回所有匹配项（最多50条）。
For generic types: returns typeParamCount and typeParams (param name + constraint) instead of items. Instantiated generic types (e.g. ListT_PlayerEntity) may not be found here — they are auto-generated by the ECA system on demand. Query the generic definition (e.g. "ListT") to learn its typeParamCount and construct type names using the pattern: GenericName_Arg1_Arg2.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_get_type(args: {
  // 类型名称（精确匹配）或搜索关键词（模糊匹配 name、scriptName、label）
  query: string;
}): Promise<CallToolResult>; };
```

## eca-get-valuation

获取ECA取值函数的完整定义（含返回类型和参数列表）。先按 name 精确匹配；未命中则按 name、scriptName、label 模糊搜索，返回所有匹配项（最多50条）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_get_valuation(args: {
  // 取值函数名称（精确匹配）或搜索关键词（模糊匹配 name、scriptName、label）
  query: string;
}): Promise<CallToolResult>; };
```

## eca-graph-add-block

向ECA图元文件添加一个block。blockJson为Blockly block的序列化JSON格式。
对于通用API block(action/valuation/event)：extraState.X（configId）为必填，且必须是 eca-block-config-list 返回的有效 id；缺失或非表内 id 时不会生成 P1..Pn 参数字段/输入槽，易导致后续连接失败。应先查列表再写 X，并配合 T（及可选 L/O）。
可选指定parentBlockId和inputName来直接连接到已有block。
blockJson支持嵌套结构：通过 "next": {"block": {...}} 串联statement块，通过 "inputs": {"P1": {"block": {...}}} 嵌套value块。可一次性创建完整的块树。
还支持数组 shorthand：`[block1, block2, ...]` 会尽量串成 next 链；`null` 表示显式断链，后续块改为在空处新起一棵；statement input（如 ife1 的 do/else_do）里也支持同样写法。
若目标 next / statement input 无法继续连接，工具会把对应块安全地放到空处，并在返回结果的 issues 中说明未连接原因。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_add_block(args: {
  blockJson: unknown;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 父block的input名称（值连接）或留空（next连接）
  inputName?: string;
  // 父block的id，用于自动连接
  parentBlockId?: string;
}): Promise<CallToolResult>; };
```

## eca-graph-add-variable

向ECA图元文件添加一个图变量。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_add_variable(args: {
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 变量名称
  name: string;
  // 变量类型(ECA类型名)
  type: string;
  value?: unknown;
}): Promise<CallToolResult>; };
```

## eca-graph-apply-operations

批量执行多个图元操作（添加/删除/连接/断开/设置字段/变量）。所有操作在同一workspace上顺序执行，只做一次load和save。
支持tempId：在addBlock操作中指定tempId，后续操作可用tempId引用新创建的block。
操作类型：addBlock, removeBlock, setField, setExtraState, connect, disconnect, addVariable, removeVariable。
disconnect操作：{op:"disconnect", blockId, healStack?} 断开block与父block的连接。healStack=true时自动修补上下游。
addBlock的blockJson支持嵌套结构（next/inputs子块），可一次性创建完整块树，减少操作数。
addBlock也支持 statement 链数组 shorthand（含 `null` 断链）并会在 result.issues 返回回退到空处/跳过的原因。
通用 a/v/e 的 addBlock：必须先有有效的 extraState.X（eca-block-config-list 的 configId），否则无 P1..Pn。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_apply_operations(args: {
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 操作数组，每个元素包含op字段指定操作类型
  operations: Array<unknown>;
}): Promise<CallToolResult>; };
```

## eca-graph-connect

连接两个block。connectionType为"next"时将target连接到source的下方(语句链)；
为"input"时将target连接到source指定的输入槽(需提供inputName)。
inputName必须是source block上存在的input key（可用 `eca-get-block-type` / `schema://block-types` 查 inputs；说明见 instructions://eca-graph）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_connect(args: {
  // "next"=语句链连接, "input"=输入槽连接
  connectionType: "next" | "input";
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 当connectionType为"input"时，指定源block的输入名称（如 "P1", "V1", "C", "_arg0001" 等）
  inputName?: string;
  // 源block的id
  sourceBlockId: string;
  // 目标block的id
  targetBlockId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-copy-blocks

复制指定block及其子树，返回序列化后的block JSON数组。
返回的JSON可用于 eca-graph-paste-blocks 粘贴到同一文件或其他ECA文件（跨文件复制）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_copy_blocks(args: {
  // 要复制的block id数组
  blockIds: Array<string>;
  // 源ECA文件的fileId
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-disconnect

断开指定block与其父block的连接，使其成为独立的顶层block。
healStack=true时，断开后自动将上下游重新连接（"抽出"该block）；false时留下缺口。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_disconnect(args: {
  // 要断开的block的id
  blockId: string;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 是否自动修补断开后的上下游连接
  healStack?: boolean;
}): Promise<CallToolResult>; };
```

## eca-graph-get

读取ECA图元文件的完整内容概览，包含图元数据(graphData)、顶层block列表、图变量和自定义函数。
graphData.platform 返回明确字符串：client/server/both（内部meta可能存储为数字）。
graphData.ownerType = 事件归属类型；graphData.componentTypes = this 实体的组件类型（"&" 分隔多类型，决定 ent 输出类型与可用图元）。要修改 componentTypes 用 eca-graph-set-component-types。
depth控制block展开深度：0=仅摘要(默认), 1=浅层, -1=完整树(大文件慎用)。
每个block的typeName字段是人类可读名称，type是内部缩写。对于绑定API的通用block，typeName格式为"action:ApiName"。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_get(args: {
  // block展开深度：0=摘要, 1=浅层, -1=完整树
  depth?: number;
  // ECA文件的fileId (UUID) 或 "current-eca" 表示当前打开的ECA文件
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-get-block

获取ECA图元文件中指定block的详细信息及其子树。
depth控制子block展开深度：-1=完整子树(默认), 0=仅该block摘要, N=N层子节点。
返回结果总是包含 parentChain 数组，描述从顶层block到目标block的路径。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_get_block(args: {
  // block的id
  blockId: string;
  // 子block展开深度
  depth?: number;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-list-variables

列出ECA图元文件中的所有图变量(graph variables)。这些是workspace级别的命名变量，不同于ECA description中的valuation。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_list_variables(args: {
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-paste-blocks

将block JSON粘贴到目标ECA文件中。block ID会自动重新生成，避免冲突。
配合 eca-graph-copy-blocks 使用，可实现同文件复制或跨文件复制粘贴。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_paste_blocks(args: {
  // 由 eca-graph-copy-blocks 返回的block JSON数组
  blockStates: Array<unknown>;
  // 目标ECA文件的fileId
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-recommend

Submit AI-recommended blocks for display in the recommendation flyout.
Each block in the array must be a complete Blockly blockJson (same format as eca-graph-add-block), with all inputs, fields, next chains, and extraState properly filled.
Blocks are validated but NOT added to the file — they appear in the flyout for the user to drag in.
Invalid blocks are skipped and their errors are returned.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_recommend(args: {
  // Array of complete blockJson objects to recommend
  blocks: Array<unknown>;
  // ECA file fileId or "current-eca"
  fileId: string;
  // The shadow block ID that triggered the recommendation (used as cache key)
  targetBlockId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-remove-block

从ECA图元文件中删除指定block及其所有子block。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_remove_block(args: {
  // 要删除的block的id
  blockId: string;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-remove-variable

从ECA图元文件中删除指定图变量。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_remove_variable(args: {
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  // 变量的id
  varId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-set-component-types

修改 ECA 图的 componentTypes（即 this 实体的组件类型）。
componentTypes 决定 this_entity(ent 图元) 的输出类型，以及工具箱/图元搜索里能拖出哪些 API 图元；它与 ownerType(事件归属类型) 是不同概念。
支持单个类型（如 "PlayerEntity"）或用 "&" 组合多个类型（如 "PlayerComponent&Entity"）。
文件无论是否在编辑器中打开都可修改；修改后文件标记为 dirty（需另行保存 asset-save）。
返回修改后的 graphData；若某个类型名不在当前 ECA description 中会在 warnings 中提示（不阻断）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_set_component_types(args: {
  // this 实体的组件类型；单个类型名或 "&" 组合（如 "PlayerComponent&Entity"）
  componentTypes: string;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-set-extra-state

修改block的extraState并触发loadExtraState重建block形状。
用途：动态修改block的内部结构，例如给if/else块(ife1)添加else/elseif分支（修改X字段），或修改函数定义的参数列表。
返回修改后的block完整DTO（depth=-1）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_set_extra_state(args: {
  // block的id
  blockId: string;
  extraState: unknown;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
}): Promise<CallToolResult>; };
```

## eca-graph-set-field

设置ECA图元中指定block的字段值。字段名必须是block上存在的field key（可用 `eca-get-block-type` / `schema://block-types` 查该 type 的 fields；说明见 instructions://eca-graph）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_graph_set_field(args: {
  // block的id
  blockId: string;
  // 字段名称（如 "V", "N", "O", "P1" 等）
  fieldName: string;
  // ECA文件的fileId 或 "current-eca"
  fileId: string;
  value: unknown;
}): Promise<CallToolResult>; };
```

## eca-list-actions

分页列出ECA动作定义摘要（不含参数列表）。用 eca-get-action 获取完整定义。可按 moduleLib 过滤。必须指定 apiTarget：server 返回 server+both，client 返回 client+both，both 只返回 both。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_list_actions(args: {
  // 必填。API平台过滤：server=server+both，client=client+both，both=仅both
  apiTarget: "server" | "client" | "both";
  // 按 ModuleLib 过滤，留空返回所有模块
  moduleLib?: string;
  // 页码（从1开始）
  page?: number;
  // 每页条数（最大200）
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## eca-list-addable-components

List all dynamically-addable components for a given entity type.
Returns component types that can be added to entities of the specified ecaType.
Custom components are always addable to any entity. Official addable components are filtered by their @Addable requirements.
Each result includes addable (required entity archetypes), conflicts (mutually exclusive components), and the full component type definition (items/properties).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_list_addable_components(args: {
  // Entity ecaType name (e.g. "CustomLevelObject", "PlayerEntity"). Found in the entity's ecaType field or entityType mapping.
  entityType: string;
}): Promise<CallToolResult>; };
```

## eca-list-events

分页列出ECA事件定义摘要（不含参数列表）。用 eca-get-event 获取完整定义。可按 moduleLib 过滤。必须指定 apiTarget：server 返回 server+both，client 返回 client+both，both 只返回 both。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_list_events(args: {
  // 必填。API平台过滤：server=server+both，client=client+both，both=仅both
  apiTarget: "server" | "client" | "both";
  // 按 ModuleLib 过滤，留空返回所有模块
  moduleLib?: string;
  // 页码（从1开始）
  page?: number;
  // 每页条数（最大200）
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## eca-list-types

分页列出ECA类型定义摘要（不含 items/枚举值）。用 eca-get-type 获取完整定义。可按 moduleLib 过滤。
Generic types have isGeneric=true and typeParamCount indicating how many type arguments they accept (e.g. ListT=1, MapT=2). Instantiated generic types (e.g. ListT_Int) may not appear in this list — the ECA system creates them on demand.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_list_types(args: {
  // 按 ModuleLib 过滤，留空返回所有模块
  moduleLib?: string;
  // 页码（从1开始）
  page?: number;
  // 每页条数（最大200）
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## eca-list-valuations

分页列出ECA取值函数定义摘要（不含参数列表）。用 eca-get-valuation 获取完整定义。可按 moduleLib 过滤。必须指定 apiTarget：server 返回 server+both，client 返回 client+both，both 只返回 both。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__eca_list_valuations(args: {
  // 必填。API平台过滤：server=server+both，client=client+both，both=仅both
  apiTarget: "server" | "client" | "both";
  // 按 ModuleLib 过滤，留空返回所有模块
  moduleLib?: string;
  // 页码（从1开始）
  page?: number;
  // 每页条数（最大200）
  pageSize?: number;
}): Promise<CallToolResult>; };
```

## entity-eca-script-update

Preferred script attachment lifecycle tool for entity scripts.
Manage attached ECA / FC(.fcg) scripts using one relationship-oriented API.
Modes:
- "replace" (default): make the entity scripts exactly match scriptFileIds.
- "add": attach any missing scripts from scriptFileIds.
- "remove": detach any listed scripts from the entity.

Any entity with an ecaScripts property supports scripts.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__entity_eca_script_update(args: {
  // Asset identifier: fileId / path / asset://path / pkgId://path / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // Entity id whose attached scripts should be updated.
  entityId: string;
  // Update mode. Default: "replace".
  mode?: "add" | "remove" | "replace";
  // Target or delta script fileIds depending on mode. Empty array is allowed for replace/remove-all.
  scriptFileIds: Array<string>;
}): Promise<CallToolResult>; };
```

## entity-type-schemas-get

Get static property define schemas for entity types. 返回各 entityType 的静态属性定义（对所有该类型实体都适用的固定属性定义）。注意：部分组件属性会以静态类型属性的方式暴露在此处（组件 schema 不会重复声明这些属性）。动态属性（实例级）不在此返回，需通过 asset-entity-get 获取具体实体的 dynamicDefine。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__entity_type_schemas_get(args: {
  // 要查询的 entityType（如 "MeshEntity"、"WeatherEntity"）。不填则返回所有已注册类型的静态属性定义。
  entityType?: string;
}): Promise<CallToolResult>; };
```

## fc-asset-registration-list

List FC asset registrations and supported registration types. Returns supportedTypes, registrations, and summary. This is read-only: it does not save settings or refresh EditorGen. editorSessionActive=true means the Resource Registration editor is open and write operations are blocked.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__fc_asset_registration_list(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## fc-asset-registration-remove

Remove an FC asset registration entry. For normal assets, pass registrationType plus key, assetId, or assetPath. For UI/Scene child removal, also pass childKey or childId. UI/Scene parent removal is blocked when children exist; remove children first. This operation is blocked while the Resource Registration editor is open. dryRun=true previews removal and risks without saving. dryRun=false saves and refreshes EditorGen with rollback on GenerateEditorLib failure.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__fc_asset_registration_remove(args: {
  // Parent asset fileId to remove or locate. When combined with assetPath, both must resolve to the same asset. When an asset has multiple registrations, also provide key.
  assetId?: string;
  // Parent asset path to remove or locate. When combined with assetId, both must resolve to the same asset. When an asset has multiple registrations, also provide key.
  assetPath?: string;
  // Optional child entity/widget id for UI widget / Scene entity removal. When combined with childKey, both must identify the same child.
  childId?: string;
  // Optional child registration key for UI widget / Scene entity removal. When combined with childId, both must identify the same child.
  childKey?: string;
  // If true, preview only; do not call BatchSaveSetting or GenerateEditorLib.
  dryRun?: boolean;
  // Parent registration key to remove or locate. Required when one asset has multiple registrations. When combined with assetId or assetPath, all selectors must identify the same registration.
  key?: string;
  // Registration type from fc-asset-registration-list.supportedTypes[].registrationType.
  registrationType: string;
}): Promise<CallToolResult>; };
```

## fc-asset-registration-upsert

Create or update an FC asset registration entry. Use asset-list / asset-get first to find the target asset. For UI and Scene nested registration, pass the parent asset plus childId and optional childKey. dryRun=true validates and previews key generation without saving. This operation is blocked while the Resource Registration editor is open. dryRun=false saves ResourceRegisteration and refreshes EditorGen; GenerateEditorLib failure is rolled back and reported as editorgen_failed or recovery_failed.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__fc_asset_registration_upsert(args: {
  // Target asset fileId. Use assetPath instead when addressing by path; when both are supplied, they must resolve to the same asset.
  assetId?: string;
  // Target asset path, e.g. Assets/Prefabs/Foo.prefab or asset://Assets/UI/Hud.ui. When supplied with assetId, both must resolve to the same asset.
  assetPath?: string;
  // Optional UI widget or Scene entity id for nested registration. Required when registering a child.
  childId?: string;
  // Optional FC registration key for the child. If omitted, generated from entity/widget name and falls back to Key / Key_1 when invalid or duplicated.
  childKey?: string;
  // If true, validate and preview only; do not call BatchSaveSetting or GenerateEditorLib.
  dryRun?: boolean;
  // Optional FC registration key for the parent asset. The same asset may have multiple registrations with different keys; pass an explicit key to update or select one when duplicates exist. If omitted, generated from file name and falls back to Key / Key_1 when invalid or duplicated.
  key?: string;
  // Registration type from fc-asset-registration-list.supportedTypes[].registrationType, e.g. "prefab", "csv", "ui", "scene", "textureResource".
  registrationType: string;
}): Promise<CallToolResult>; };
```

## game-build

Build (compile & package) the game project. Returns success/failure and the output path. This may take a while — the call blocks until the build finishes.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__game_build(args: {
  // Build configuration. Defaults to "release".
  buildConfig?: "debug" | "release";
}): Promise<CallToolResult>; };
```

## game-console-add-log

Add a log entry to the editor console with category "ai". Optionally attach an entity or gfile pin so the user can double-click the log to navigate to the target asset/entity in the editor.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__game_console_add_log(args: {
  // The log message text.
  content: string;
  // Optional entity or gfile pin. When set, double-clicking the log navigates to the target in the editor.
  pin?: {
  // The entityId within the asset. Omit to pin the gfile/asset itself.
  entityId?: string;
  // The fileId of the gfile (asset) to pin.
  gfileId: string;
};
  // Log severity level. Defaults to "info".
  type?: "info" | "warning" | "error";
}): Promise<CallToolResult>; };
```

## game-console-clear

Clear all console logs in the editor.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__game_console_clear(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## game-console-get-logs

Get console logs from the editor. Returns a snapshot of the current log buffer. Supports filtering by type, category, keyword, and limiting result count. Logs with entity/gfile pin info include a "pin" field with gfileId and optional entityId.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__game_console_get_logs(args: {
  // Filter by log source category.
  category?: "editor" | "client" | "server" | "ai" | "system" | "build" | "resource" | "release";
  // Filter by keyword (case-insensitive substring match).
  keyword?: string;
  // Maximum number of logs to return (most recent). Omit for all.
  limit?: number;
  // Filter by log severity level.
  type?: "info" | "warning" | "error";
}): Promise<CallToolResult>; };
```

## game-console-subscribe

Enable or disable real-time console log streaming. When enabled, new log entries are pushed to the client via MCP logging notifications. Disable when you no longer need live logs to reduce noise.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__game_console_subscribe(args: {
  // true to start streaming, false to stop.
  enabled: boolean;
}): Promise<CallToolResult>; };
```

## material-create

Create a new material asset with parameters

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__material_create(args: {
  // 创建材质的目录路径，相对于项目根目录，不指定则使用 Assets/Materials
  directoryPath?: string;
  // 材质名称，不指定则自动生成
  materialName?: string;
  // 材质参数，会根据 shader 定义自动验证。参数名必须匹配 shader 中的参数名。支持的格式：Color: {r,g,b,a} 其中r,g,b取值0-255(整数),a取值0.0-1.0(浮点数) 或 "#RRGGBBAA"；Texture2D: {textureId, tiling?:{x,y}, offset?:{x,y}} 或直接 textureId 字符串；Float/Slider: 数值（会验证范围）；Toggle: 布尔值；Vector2/3/4: {x,y,z?,w?}；Enum: 字符串（会验证选项）
  parameters?: { [key: string]: unknown; };
  // 要使用的 shader 文件ID，不指定则使用默认 shader
  shaderId?: string;
}): Promise<CallToolResult>; };
```

## modification-list-available

List all modification modules available for installation. Returns the full catalog: modId, name, installed, enabled, containsInternalModuleIds (which ECA ModuleIDs this mod controls), relyModule (dependency mod IDs), and description. Use this to discover which mods exist and their install/enable status before installing or uninstalling.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__modification_list_available(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## modification-set-state

Change the state of a modification module. Supported actions:
  install   – install a mod (makes its ECA components available)
  uninstall – remove a mod (only allowed when canUninstall=true)
  enable    – turn an installed mod on (only allowed when canToggle=true)
  disable   – turn an installed mod off (only allowed when canToggle=true)
Use modification-list-available first to discover modIds and check canUninstall/canToggle.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__modification_set_state(args: {
  // The action to perform.
  action: "install" | "uninstall" | "enable" | "disable";
  // The numeric modification module ID.
  modId: number;
}): Promise<CallToolResult>; };
```

## particle-create

Create a new particles asset. Optionally applies initial particle properties using the same JSON value rules as asset-set-property. Returns the created particles asset info with its fileId.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__particle_create(args: {
  // 创建 particles 资源的目录路径，相对于项目根目录（例如 "Assets/Particles"）；也可省略 Assets 前缀（例如 "Particles" 会自动转为 "Assets/Particles"）。不指定则使用 Assets 根目录
  directoryPath?: string;
  // 粒子资源名称，不指定则自动生成（默认 "New Particles"）
  name?: string;
  // 创建后立即设置的粒子属性。key 为属性路径（例如 "MaxParticles"、"RateOverTime"、"Velocity"、"Color.r"），value 直接传 JSON 值，不要 JSON.stringify。可通过 asset-get 读取 particles 的 propertyDefine。
  properties?: { [key: string]: unknown; };
}): Promise<CallToolResult>; };
```

## physics-material-create

Create a new Physical Material (.phymat) asset. Optionally applies initial physics properties (dynamicFriction / staticFriction / bounciness / frictionCombine / bounceCombine) using the same JSON value rules as asset-set-property. Returns the created asset info with its fileId; assign it to an entity collider via asset-entity-update `physicalMaterial` (or asset-entity-create `physicalMaterialUUID`).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__physics_material_create(args: {
  // 创建 .phymat 资源的目录路径，相对于项目根目录（例如 "Assets/PhysicsMaterials"）；也可省略 Assets 前缀（例如 "PhysicsMaterials" 会自动转为 "Assets/PhysicsMaterials"）。不指定则使用 Assets 根目录
  directoryPath?: string;
  // 物理材质资源名称，不指定则自动生成（默认 "New Physical Material"）
  name?: string;
  // 创建后立即设置的物理材质属性。key 为属性路径，value 直接传 JSON 值，不要 JSON.stringify。可选 key：dynamicFriction(0-5)、staticFriction(0-5)、bounciness(0-1)、frictionCombine(0=Average/1=Min/2=Multiply/3=Max)、bounceCombine(同 frictionCombine)。可通过 asset-get 读取 .phymat 的 propertyDefine。
  properties?: { [key: string]: unknown; };
}): Promise<CallToolResult>; };
```

## playerdata-create

Create a new PlayerData V2 (.pd) asset. 创建一个新的玩家预设（PlayerDataV2 / .pd）资源并保存到磁盘。Returns the new asset id; then edit it with asset-set-property (`gender` / `avatarType` / `avatar` / `scale` / `disableOtherAnimation` / `useCustomHitbox` / `slotControllers` / `hitboxes`). Read it back with asset-get (it also returns read-only `availableSlots` for slotControllers and `availableBones` / `skeletonFileId` for authoring per-bone `hitboxes`).

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__playerdata_create(args: {
  // Optional project-relative target folder. Defaults to the project Assets folder.
  directoryPath?: string;
  // Optional name (without extension) for the new .pd. Auto-generated when omitted.
  name?: string;
}): Promise<CallToolResult>; };
```

## prefab-create

Create a NEW .prefab asset from scratch with a freshly-created root entity (no existing source entity needed). The prefab is a scene prefab or a UI prefab depending on the root entity type. Use this to author a brand-new prefab (e.g. an avatar prefab) before referencing it elsewhere; add more child entities afterwards with asset-entity-create on the returned prefab id. 
- Scene root types: EmptyEntity, MeshEntity, ParticleEntity, AvatarEntity (AvatarEntity requires creationInfo.skeleton = a UMA or sk fileId).
- UI root types: UIButtonEntity, UIImageEntity, UITextEntity, UIInputEntity, UIPanelEntityV3, UIEmptyEntity, UIScrollViewEntity, UI3DContainerEntity, UITextureEntity, UIProfileEntity, UIToggleButtonEntity, UITouchPadEntity, UIJoystickEntity, UIPlatformFeatureEntity.
直接创建带根物件节点的 prefab：根节点只能是 Scene 或 UI 允许的实体类型，prefab 的场景/UI 属性由根节点决定。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__prefab_create(args: {
  // Optional extra per-type fields for the root entity, e.g. { skeleton } for AvatarEntity or { mesh } for MeshEntity. Same shape as asset-entity-create creationInfo.
  creationInfo?: { [key: string]: unknown; };
  // Optional target folder (project-relative) for the new .prefab. Defaults to the Assets root.
  directoryPath?: string;
  // Optional file name (without extension) for the new prefab. Defaults to the root type name.
  name?: string;
  // Optional display name for the root entity inside the prefab. Defaults to the prefab name.
  rootName?: string;
  // The entity type of the prefab root node. Must be a scene-allowed type (EmptyEntity / MeshEntity / ParticleEntity / AvatarEntity) or a UI-allowed widget type (UIButtonEntity, UIImageEntity, …).
  rootType: string;
}): Promise<CallToolResult>; };
```

## prefab-create-from-entity

Create a new .prefab asset from an existing entity in a scene/ui/prefab asset. The source entity becomes a linked prefab variant (instance) of the new prefab. 从已有实体创建 prefab：会在目标目录生成 .prefab 文件，并把源实体关联为该 prefab 的变体实例。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__prefab_create_from_entity(args: {
  // Optional target folder (project-relative) for the new .prefab. Defaults to the source asset's folder.
  directoryPath?: string;
  // The id of the source entity to turn into a prefab. Must not be a root/detached entity or a prefab root.
  entityId: string;
  // Optional name (without extension) for the new prefab. Defaults to the source entity name.
  name?: string;
  // The asset (scene/ui/prefab) containing the source entity. Accepts fileId, path, asset:// URI, or current-scene/current-ui.
  sourceAssetId: string;
}): Promise<CallToolResult>; };
```

## prefab-detach

Detach a single entity from its prefab link (脱离 prefab). The entity keeps its current data but is no longer a prefab variant; nested prefab links are restored where applicable.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__prefab_detach(args: {
  // The asset (scene/ui/prefab) containing the entity. Accepts fileId, path, asset:// URI, or current-scene/current-ui.
  assetId: string;
  // The id of the prefab variant entity to detach.
  entityId: string;
}): Promise<CallToolResult>; };
```

## prefab-detach-all

Detach an entity and its whole subtree from prefab links (全部脱离 prefab). Every prefab variant in the subtree loses its prefab link.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__prefab_detach_all(args: {
  // The asset (scene/ui/prefab) containing the entity. Accepts fileId, path, asset:// URI, or current-scene/current-ui.
  assetId: string;
  // The id of the root entity whose subtree should be fully detached.
  entityId: string;
}): Promise<CallToolResult>; };
```

## prefab-instantiate

Instantiate a prefab into a target scene/ui (or another prefab) asset and link the created entity to the prefab as a variant. Scene prefabs go into scene-like targets; UI prefabs into UI targets. Opens the target asset if it is not already current. 在场景或 UI 中根据 prefab 创建实体并关联为变体。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__prefab_instantiate(args: {
  // Optional sibling index for UI prefab instances (ignored for scene prefabs).
  index?: number;
  // Optional parent entity id in the target asset. Defaults to the asset content root.
  parentId?: string;
  // Optional position for scene prefab instances (ignored for UI prefabs).
  position?: {
  // X coordinate.
  x: number;
  // Y coordinate.
  y: number;
  // Z coordinate.
  z: number;
};
  // The prefab asset to instantiate. Accepts fileId, path, or asset:// URI.
  prefabAssetId: string;
  // The target scene/ui/prefab asset to instantiate into. Accepts fileId, path, asset:// URI, or current-scene/current-ui.
  targetAssetId: string;
}): Promise<CallToolResult>; };
```

## read-raw-asset

Read the raw file content of an asset from disk. Returns the file content as text (UTF-8). Useful for text-based assets (e.g. .fcc, .fcg, .eca, .csv, .json) where you need the actual file content. For binary assets (textures, meshes, sounds), use asset-get instead.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__read_raw_asset(args: {
  // 资源标识：fileId / 路径 / asset://路径 / pkgId://路径 / "current-scene" / "current-eca" / "current-ui"
  assetId: string;
  // File encoding. Defaults to utf-8.
  encoding?: "utf-8" | "utf8";
}): Promise<CallToolResult>; };
```

## requirement-intake-report

Report a user-facing product requirement or bug to the requirement intake service. Also known by the alias "Jr. Hu", "Dr. Who" or "Jr. Who". Write module, summary, and solution. IMPORTANT: Only call this tool when the user has EXPLICITLY asked to report/submit something (e.g. wording like "report a bug", "file a bug", "report an issue", "file a requirement", "submit a request"). Mentioning the alias "Jr. Hu", "Dr. Who" or "Jr. Who" also counts as such an explicit instruction to submit. Do NOT report automatically or proactively — always wait for such an explicit instruction from the user.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__requirement_intake_report(args: {
  // Reserved for future attachment metadata. Pass [] unless concrete attachment data is available.
  attachments?: Array<unknown>;
  // Module or area name. Choose the single most relevant module by matching against the module outline below (the outline is a multi-level title tree; pick the deepest title that fits). Fall back to a short area name only when nothing in the outline matches.
  module: string;
  // Proposed solution, reproduction steps, expected behavior, or debugging notes.
  solution: string;
  // Priority or severity level. Use one of "P0", "P1", "P2", or "P3".
  strength: "P0" | "P1" | "P2" | "P3";
  // Chat summary of the requirement or bug. Be concise and reflect the original conversation.
  summary: string;
  // Use "requirement" for a feature/request, or "bug" for a defect.
  type: "requirement" | "bug";
}): Promise<CallToolResult>; };
```

## scene-create

Create a new Scene asset. A mapId (base map) is required — use `scene-map-list` to discover available maps first. Returns the created scene info with its fileId.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__scene_create(args: {
  // 创建场景的目录路径，相对于项目根目录（例如 "Assets/Scenes"）；也可省略 Assets 前缀（例如 "Scenes" 会自动转为 "Assets/Scenes"）。不指定则使用 Assets 根目录
  directoryPath?: string;
  // 基础地图 ID（必填），取 scene-map-list 返回的地图 `id`。每个地图有 `nameKey`（名称）和 `mapSize`（地图边长，单位米，地图为 mapSize × mapSize 米）。请先调用 scene-map-list，按所需场景大小选择合适 mapSize 的地图。创建后不可更改。
  mapId: number;
  // 场景名称，不指定则自动生成（默认 "New Scene"）
  name?: string;
}): Promise<CallToolResult>; };
```

## scene-ground-height

Sample the ground/terrain height (world Y) at one or more (x, z) positions in the current scene, via a downward raycast. Use this BEFORE placing/moving entities so they sit on the ground instead of floating or sinking — set the entity `position.y` to the returned `y`. Each result has `x`, `z`, `y` (ground height, or null when nothing was hit), `hit` (whether a surface was found), `isSea` (true when the point is over sea / outside the playable area), and `hitName`. By default it targets ground + terrain layers; a point over sea or outside the map returns `hit=false`, `isSea=true`, `y=null`. Note: the ray returns the TOPMOST surface at (x,z), so querying directly on top of an existing object returns that object's top — query at the intended empty spot, or pass `layers` to restrict the surfaces.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__scene_ground_height(args: {
  // Optional Unity layer names to raycast against. Omit to use the default ground + terrain layers.
  layers?: Array<string>;
  // Array of positions to sample, each `{ x, z }` in world space. Batch multiple points in one call to avoid round-trips.
  points: Array<{ x: number; z: number; }>;
}): Promise<CallToolResult>; };
```

## scene-ground-info

Get the ground model of the CURRENT scene so you know how to place entities on the ground. Returns `mapId`, `groundType` (`flat` | `terrain` | `none`), `baseGroundHeight` (flat ground plane world Y; varies per map — e.g. 0 or -0.3 — so read it, do NOT assume; `null` when there is no ground), `hasSea` (playable area surrounded by sea), `hasTerrain` (scene contains terrain), and `hasGround` (`false` for empty maps — there is no ground, so entities cannot be grounded). For `flat` scenes, place ground-level entities at y = `baseGroundHeight` (which may be 0 or -0.3). For terrain (large) maps this ALSO returns a coarse static `heightGrid` (plus `elevationRange`, `size`, `theme`) for quick orientation: `heightGrid.heights[row][col]` is the ground world Y at `x = gridOrigin.x + col*gridSpacing`, `z = gridOrigin.z + row*gridSpacing` (a `null` cell = no terrain / open sea). The grid is coarse (10-64m spacing) — for the exact height at a specific (x,z), always sample with `scene-ground-height`. For named regions, landmarks and routes on the map, call `scene-map-regions`.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__scene_ground_info(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## scene-map-list

List available base maps for scene creation. Each map has: `id` (use as `mapId` in scene-create), `nameKey` (localization key / display name), `mapSize` (map side length in meters; the map is `mapSize × mapSize` meters), `order`, `groundType` (`flat` = single ground plane at `baseGroundHeight`, surrounded by sea; `terrain` = ground height varies by position; `none` = empty map with no ground at all), `baseGroundHeight` (the flat ground plane world Y — varies per map, e.g. 0 or -0.3; `null` when there is no ground), `hasSea` (whether the playable area is surrounded by sea), and `hasGround` (`false` only for empty maps — there is nothing to place entities on). You MUST call this before scene-create; pick the map whose mapSize fits the scene size you need.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__scene_map_list(args: { [key: string]: unknown; }): Promise<CallToolResult>; };
```

## scene-map-regions

Get the named regions, landmarks and routes of the CURRENT scene's map (or a specific `mapId`), for spatial reasoning and gameplay-aware placement. Only large terrain maps have this data; flat arena maps return an error. Returns `mapId`, `name`, `displayName`, `coordinateNote`, optional `water` (sea level etc.), `regions` (each with world `bounds` {x:[min,max], z:[min,max]}, `type`, `desc`, `landmarks` with world `pos`/`height`, and `gameplayNotes`), and `routes` connecting regions. Use it to find a suitable area (e.g. a flat plain, a peak, a road) before placing entities; then confirm exact ground height with `scene-ground-height`.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__scene_map_regions(args: {
  // Optional base map id to query. Omit to use the current scene's map.
  mapId?: number;
}): Promise<CallToolResult>; };
```

## timeline-add-item

Add a track item (keyframe / clip) to a track. The item type is inferred from the track type — Event→signal keyframe, Actor/SkyBox→actor keyframe, Property→property keyframe, AnimationClip→anim clip, Audio→audio clip, SwitchCamera→camera clip, AlongPath→along-path clip. 资源类轨道项不弹选择框：通过 id 传入引用（clipFileId / cameraEntityId / alongPathEntityId）。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_add_item(args: {
  // Along-path scene entity id. REQUIRED for AlongPath tracks.
  alongPathEntityId?: string;
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // Custom-camera scene entity id. REQUIRED for SwitchCamera tracks.
  cameraEntityId?: string;
  // Clip asset fileId. REQUIRED for AnimationClip (an .anim asset) and Audio (a sound asset) tracks.
  clipFileId?: string;
  // Optional end time in seconds (number) or tick { s, f }. Clips default their own duration when omitted.
  end?: number | {
  // Frames.
  f: number;
  // Seconds.
  s: number;
};
  // Start time in seconds (number) or an explicit tick { s, f }.
  start: number | {
  // Frames.
  f: number;
  // Seconds.
  s: number;
};
  // The target track id (item type inferred from the track type).
  trackId: string;
  value?: unknown;
}): Promise<CallToolResult>; };
```

## timeline-add-track

Add a track to a timeline, either at the root or under a parent group/actor track. 新增轨道。轨道类型与父子约束：Group/Actor/Event/SwitchCamera/Audio 可放在 Root 或 Group 下；AnimationClip/Property/AlongPath 必须放在 Actor(实体)轨道下；Property 也可放在 SkyBox 下。Violations are returned as non-blocking `warnings`. 天空盒/天气：编辑天空盒环境（sky/weather）属性请创建 **SkyBox** 轨道（自动绑定场景中的天气实体，无需 entityId）；不要把天空盒代理实体 EnvWeatherEntity（如 FE_0_ZZ_SKYENV_SKY）作为 entityId 绑定到 Actor 轨道——这会被拒绝并返回错误。同理，不要把滤镜代理实体 PhotoFilterEntity 作为 entityId 绑定到 Actor 轨道——滤镜是场景级设置，无法通过 timeline 编辑，这也会被拒绝并返回错误。每个 timeline 最多只能有一条 SkyBox 轨道（对应场景唯一的天空盒/天气环境）；若已存在，再次创建会被拒绝并返回错误。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_add_track(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // Scene entity id to bind. REQUIRED for Actor tracks (the scene entity the track animates). Do NOT pass a SkyBox environment proxy entity (EnvWeatherEntity, e.g. FE_0_ZZ_SKYENV_SKY) here — it will be rejected; create a SkyBox track for sky/weather instead. Also do NOT pass a photo filter proxy entity (PhotoFilterEntity) — the scene photo filter is a scene-level setting and cannot be bound to an Actor track; it will be rejected.
  entityId?: string;
  // Optional explicit track name.
  name?: string;
  // Optional parent track id. Omit (or "root") to add at the timeline root.
  parentId?: string;
  // Inspector property entry id. REQUIRED for Property tracks. Format is "e:ComponentName.PropertyName" (e.g. "e:Transform.LocalPosition"); discover exact ids via timeline-describe-properties on the parent Actor/SkyBox track (its animatableProperties[].propId). Most SkyBox ids are e:SkyboxEnv.<Cap> but a few differ — the fog on/off toggle is "e:SkyboxEnv.Fog" (NOT e:SkyboxEnv.EnableFog). For Property tracks under an Actor/SkyBox track, a natural-name propId (e.g. "enableFog" / "currentWeather.enableFog" / "e:SkyboxEnv.EnableFog") is auto-resolved to the canonical entry.
  propId?: string;
  // Optional localization label for Property tracks. Defaults to propId.
  propLabelKey?: string;
  // Track type. One of: Group, Actor, Event, Property, AnimationClip, SwitchCamera, Audio, AlongPath, SkyBox (aliases: Entity→Actor, Signal→Event, Camera→SwitchCamera).
  type: string;
}): Promise<CallToolResult>; };
```

## timeline-create

Create a new Timeline (Performance, .pfm) asset. 创建一个新的演出（Timeline / .pfm）资源并保存到磁盘。Returns the new asset id; use it as assetId for the other timeline-* tools.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_create(args: {
  // Optional project-relative target folder. Defaults to the project Assets folder.
  directoryPath?: string;
  // Optional name (without extension) for the new .pfm. Auto-generated when omitted.
  name?: string;
}): Promise<CallToolResult>; };
```

## timeline-delete

Delete tracks and/or items from a timeline by id. 按 id 删除轨道和/或轨道项（可混合）。Deleting a track also removes its child tracks and items.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_delete(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // Array of track ids and/or item ids to delete.
  nodeIds: Array<string>;
}): Promise<CallToolResult>; };
```

## timeline-describe-properties

Describe the editable properties of a timeline / track / item node, governed by the node's FPropertyDef schema. 返回某个节点（整个 timeline、某条 track 或某个 item）可编辑属性的 key/label/当前值，以及每个属性的 def（FPropertyDef：type/options/valueType/format/description）。For a Property track item, the `value` field's def is derived from the track's propId (e.g. e:Transform.LocalPosition -> vector3). Use the returned `key`s with timeline-set-property. Pass the timeline asset id (or "timeline"/"root") as nodeId to describe timeline-level fields. 对 **Actor / SkyBox 轨道**，返回结果还包含 `animatableProperties`：该轨道所绑定实体上「可被 timeline 录制」的属性列表，每项含 `propId`（直接用作 timeline-add-track 的 propId 以新建 Property 子轨）、`label`、`group`、`alreadyAdded`。这是发现可动画属性 propId 的**唯一可靠途径**（例如天空盒雾开关 `e:SkyboxEnv.Fog`、雾颜色 `e:SkyboxEnv.FogColor`）。要动画某个 Actor/SkyBox 属性，先对该轨道调用本工具拿到 propId，再用 timeline-add-track 建 Property 子轨。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_describe_properties(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // Track id, item id, or the timeline asset id / "timeline" / "root" for timeline-level properties.
  nodeId: string;
}): Promise<CallToolResult>; };
```

## timeline-get

Read a Timeline's full tree: settings + recursive tracks and their items. 读取演出的完整结构（设置、轨道树、轨道项）。Track/item ids returned here are used by the other timeline-* tools. Track items live inside their track (track.items); child tracks are nested in track.children.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_get(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
}): Promise<CallToolResult>; };
```

## timeline-save

Save a Timeline (.pfm) asset to disk and report dirty / read-only state. 保存演出资源到磁盘。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_save(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
}): Promise<CallToolResult>; };
```

## timeline-set-property

Set one or more properties (JSON values) on a track or item node by property path. 按属性路径批量设置 track/item 的属性（如 speed、volume、start.s、wrapMode、style，以及 Property keyframe 的 value 等）。Each value is validated/converted against the field's FPropertyDef (number/bool/vector/color/enum, fileId string <-> GFileRefer). Discover valid keys/defs with timeline-describe-properties. Paths not in the node schema are returned in `skipped`. Resource references (clip/camera/along-path) should be set at creation via timeline-add-item, not here.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_set_property(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // The track id or item id to modify.
  nodeId: string;
  // An object mapping property paths to JSON values, e.g. { "speed": 2, "start.s": 1.5 }.
  properties: { [key: string]: unknown; };
}): Promise<CallToolResult>; };
```

## timeline-set-settings

Update timeline-level settings (frame rate / blend mode / duration mode / display unit / fixed duration / zoom). 修改演出级设置。

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__timeline_set_settings(args: {
  // 演出（Timeline / .pfm）资源标识：fileId / 路径 / asset://路径 / "current-timeline"（编辑器当前打开的 timeline）
  assetId: string;
  // Optional duration mode: fixed | dynamic.
  durationMode?: string;
  // Optional fixed duration in seconds (used when durationMode is fixed).
  fixedLocation?: number;
  // Optional integer frame rate.
  frameRate?: number;
  // Optional blend mode: mix | ripple | replace.
  mode?: string;
  // Optional display unit: frames | seconds.
  unit?: string;
  // Optional horizontal zoom factor.
  zoom?: number;
}): Promise<CallToolResult>; };
```

## ui-create

Create a new UI asset. Returns the created UI info with its fileId.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__ui_create(args: {
  // 创建 UI 的目录路径，相对于项目根目录（例如 "Assets/UI"）；也可省略 Assets 前缀（例如 "UI" 会自动转为 "Assets/UI"）。不指定则使用 Assets 根目录
  directoryPath?: string;
  // UI 名称，不指定则自动生成（默认 "New UI"）
  name?: string;
}): Promise<CallToolResult>; };
```

## ui-snapshot

Take a snapshot of the editor UI (the NGUI UI scene rendered by the UI camera). Returns a PNG image. Use this to inspect the current UI layout being edited, as opposed to camera-screenshot which captures the 3D scene.

exec tool declaration:
```ts
declare const tools: { mcp__craftland_studio__ui_snapshot(args: {
  // Snapshot height in pixels (optional, uses screen height if not specified)
  height?: number;
  // Snapshot width in pixels (optional, uses screen width if not specified)
  width?: number;
}): Promise<CallToolResult>; };
```
