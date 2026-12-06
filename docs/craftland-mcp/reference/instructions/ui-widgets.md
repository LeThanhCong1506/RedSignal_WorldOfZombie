> Nguồn: instructions://ui-widgets. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# UI Widgets

Preferred property write path for UI widgets: use `asset-entity-update`. The older split single-property / batch-property MCP tool names are removed from the public tool surface.

UI assets contain a tree of UI widget entities (controls). Each widget has a 2D transform with anchored position, size, anchors, and pivot. Workflow: `ui-create` (new UI asset) → `asset-entity-create` with that UI asset’s `fileId` as `assetId` (tool detects `assetType=ui`; optional `children` for a widget subtree).

Available widget types: `UIImageEntity` (image), `UIButtonEntity` (button), `UITextEntity` (text label), `UIInputEntity` (text input), `UIPanelEntityV3` (panel with clipping/depth control), `UIEmptyEntity` (empty grouping node), `UIScrollViewEntity` (scroll view), `UILayoutEntityV2` (auto layout), `UITextureEntity` (texture display), `UIToggleButtonEntity` (toggle), `UITouchPadEntity` (touch pad), `UIJoystickEntity` (joystick), `UIProfileEntity` (avatar), `UI3DContainerEntity` (3D viewport), `UIPlatformFeatureEntity` (platform feature).

**Grouping & hierarchy**: To organize widgets into parent-child groups, always use `UIEmptyEntity`. It is a lightweight node designed purely for hierarchy organization. Do NOT use `UIPanelEntityV3` as a grouping container — panels are functional widgets with clipping masks and depth sorting features; use them only when you need those capabilities.

Workflow: `asset-list` (type=ui) → `asset-entity-create` (add widgets) → `asset-entity-get` (inspect widget tree with `include_children='full'`) → `asset-entity-update` (modify widget properties). Use `entity-type-schemas-get` to discover available properties for each widget type.

**Resolved layout (`computedRect`)**: Each returned UI widget entity includes a read-only `computedRect` field giving the widget's actual on-screen rect, resolved from its anchor/pivot `transform` against the current view size. It contains `size` (actual pixel width/height), `position` (top-left corner), and `center` (rect center); the root widget additionally has `viewSize` (the UI root canvas size, default 1500×750). Coordinates are in canvas space: origin `(0,0)` at the top-left of the view, y axis growing downward. Use `computedRect` to understand where a widget really sits and how big it is (since `transform.sizeDelta`/`anchoredPosition` are relative to anchors and don't directly give absolute size/position). `computedRect` is informational only — to move or resize a widget, write the `transform.*` properties via `asset-entity-update`.

## Widget Colors (Tint)

All widget color properties (`image.color`, `button.normal`/`highlight`/`pressed`/`disabled`, `toggle.*Color`, `texture.colorTint`) are **tint** colors that multiply over the underlying texture — they are NOT the final displayed color. The default button sprite artwork itself is `#FAC000` (gold), so a white tint leaves it gold.

Default color conventions to follow when creating UI buttons:
- Button tint should be white: set `button.normal` to `#FFFFFF`.
- The default pressed-state tint is `#C5C5C5`: set `button.pressed` to `#C5C5C5`.

## Button Click Callbacks

UIButtonEntity supports click callback handlers via the `button.clickHandlers` property. A callback can be defined either as an `hbe` (hud_buttonevent) block in an **ECA** script, or as a function in a **UGCScript (.fcg)**. In both cases the script (ECA `hbe` block / UGCScript function) **must be attached to the UI ROOT entity** (`root.ecaScripts`), then bound to specific buttons.

> **Attachment location is mandatory.** At runtime the callback is invoked on the host HUD (the UI root) entity, so both the block/graph and its script file must live on the UI root entity. Attaching the script to the button widget itself or to a child grouping node (e.g. `UIEmptyEntity`) makes the callback fail at runtime with **"CallCustomFunc failed"**, and the editor's callback dropdown (which only lists callbacks from `root.ecaScripts`) will not offer it.

**Workflow**: Create the callback in an ECA `hbe` block or a UGCScript function → attach that script to the UI root entity → set `button.clickHandlers` on the UIButtonEntity.

Each handler in the array has: `{ type: "eca"|"ugcscript", fileID: "<script fileId>", funcKey: "<hbe block ID for eca, or function name for ugcscript>", eventName: "OnClick"|"OnPress"|"OnDoubleClick"|"OnRelease" }`.

### UGCScript (.fcg) callback function signature

When `type` is `"ugcscript"`, `funcKey` is the **function name**, and the function must match the button callback signature, otherwise it will neither appear in the editor dropdown nor be exported:

- **No return value.**
- **Exactly 2 parameters**:
  - param[0] type `UIWidgetButton` — the button that was clicked (the `this` widget).
  - param[1] type `Player` — the player who triggered the event.

> In `.fcg` source the button widget type is written as `UIWidgetButton` (this is the UGCScript-facing type name). Do not use the ECA-internal name `HudButtonWidget` in `.fcg` code.

```fcg
// Valid button callback: no return, (UIWidgetButton, Player)
func OnStartClicked(button: entity<UIWidgetButton>, player: entity<Player>) {
    // ... handle click ...
}
```

(For reference, `UIJoystickEntity` callbacks use a different signature: a joystick widget param plus a `Player` param, and a trailing `Vector2` param for the `OnMove` event.)

The `hbe` block type (hud_buttonevent) is a special event block for UI button callbacks:
- `extraState.X`: configId — 135 (OnClick), 423 (OnPress), 425 (OnRelease), 427 (OnDoubleClick). Use `eca-block-config-list` with `search="HudButton"` to discover.
- `extraState.T`: event ref name matching `eventName` (e.g. "OnClick", "OnPress").
- `extraState.OT`: always "HudButtonWidget".
- `extraState.L`: param indices to display (e.g. `[1]` for Player param).
- `extraState.O`: param operators (`["o"]` — all event params are OutVar).
- `fields.N`: callback name (user-visible label).
- `fields.H`: `{ name: "Button", type: "HudButtonWidget" }` — the `this` reference.
- `fields.P1`: `{ name: "玩家", type: "Player" }` — Player OutVar param.
- Code body connects via `"next"` connection (same as regular events).

Example `blockJson` for an OnPress callback:

```json
{ "type": "hbe", "extraState": { "X": 423, "L": [1], "O": ["o"], "T": "OnPress", "OT": "HudButtonWidget" }, "fields": { "N": "MyCallback", "H": { "name": "Button", "type": "HudButtonWidget" }, "P1": { "name": "玩家", "type": "Player" } } }
```

