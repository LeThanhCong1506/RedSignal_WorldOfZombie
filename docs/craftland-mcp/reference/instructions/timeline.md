> Nguồn: instructions://timeline. Snapshot ngày 2026-11-22; bản live trong editor có ưu tiên.

# Timeline (Performance / `.pfm`) editing

This document explains how to create and edit **Timeline** assets (a.k.a. "演出 / Performance", file extension `.pfm`) through the `timeline-*` MCP tools in an AI-friendly way.

A Timeline is an entity tree: the **timeline root** holds **tracks**, and each track holds **items** (keyframes / clips) and optional **child tracks**.

## Operating model

- All `timeline-*` tools take an `assetId` that accepts the usual formats (fileId / project path / `asset://…`) plus **`current-timeline`** — the timeline currently open in the editor.
- Editing works **headlessly**: you can edit any `.pfm` without opening it in the editor UI or entering Unity preview. The tool temporarily activates the target timeline for the operation and restores the editor's previous state afterwards.
- Edits set the asset dirty but are **not auto-saved**. Call **`timeline-save`** when you are done (or `asset-save`).

## Typical flow

1. **`timeline-create`** → get a new `.pfm` `assetId` (or use `current-timeline` / an existing id).
2. **`timeline-get`** → inspect the current tree (settings + tracks + items). All track/item `id`s used by the other tools come from here.
3. **`timeline-add-track`** → add tracks (root or nested).
4. **`timeline-add-item`** → add keyframes / clips to a track.
5. **`timeline-describe-properties`** → discover editable property `key`s for a node.
6. **`timeline-set-property`** / **`timeline-set-settings`** → edit properties.
7. **`timeline-delete`** → remove tracks/items.
8. **`timeline-save`** → persist to disk.

## Track types and the parent/child hierarchy

Track `type` strings (aliases accepted): `Group`, `Actor` (alias `Entity`), `Event` (alias `Signal`), `Property`, `AnimationClip`, `SwitchCamera` (alias `Camera`), `Audio`, `AlongPath`, `SkyBox`.

Parent/child rules (violations are returned as non-blocking `warnings`, the track is still created):

| Track type | Allowed parents | Allowed children |
|------------|-----------------|------------------|
| `Group` | Root, `Group` | `Actor`, `Event`, `Group` |
| `Actor` | Root, `Group` | `AnimationClip`, `Property`, `Event`, `AlongPath` |
| `SkyBox` | Root, `Group` | `Property`, `Event` |
| `Event` | Root, `Group` | — |
| `SwitchCamera` | Root, `Group` | — |
| `Audio` | Root, `Group` | — |
| `AnimationClip` | `Actor` | — |
| `AlongPath` | `Actor` | — |
| `Property` | `Actor`, `SkyBox` | — |

### Track creation requirements

- **`Actor`** track: requires `entityId` — the scene entity the track drives. Do **not** pass a SkyBox environment proxy entity (`EnvWeatherEntity`, e.g. `FE_0_ZZ_SKYENV_SKY`); such an entity is driven by a `SkyBox` track, not an `Actor` track, and `timeline-add-track` will reject it with an error. Likewise, do **not** pass a photo filter proxy entity (`PhotoFilterEntity`); the scene photo filter is a scene-level setting that cannot be animated via timeline, so `timeline-add-track` will reject it with an error.
- **`SkyBox`** track: edits the sky/weather environment. It auto-binds to the scene's weather entity, so **no `entityId` is needed**. Use this (not an `Actor` track) whenever you want to animate sky/weather/skybox environment properties. **At most one `SkyBox` track is allowed per timeline** (it represents the single scene sky/weather environment); creating a second one returns an error.
- **`Property`** track: requires `propId` (the Inspector property entry id; `propLabelKey` optional). Property tracks must live under an `Actor` (or `SkyBox`) track. The `propId` format MUST be `e:ComponentName.PropertyName` (e.g. `e:Transform.LocalPosition`, `e:Transform.LocalRotation`, `e:Transform.LocalScale`) — a bare name like `position` is invalid. If the id is wrong, `timeline-add-track` returns an error listing valid prop ids.
  - **Discovering valid `propId`s:** call **`timeline-describe-properties`** on the parent `Actor`/`SkyBox` track — its result carries an **`animatableProperties`** array listing every recordable property of the bound entity, each with the exact `propId` (and the underlying `propName`). This is the authoritative source; prefer it over guessing.
  - **Most** SkyBox propIds are just `e:SkyboxEnv.<PropertyName capitalized>` (e.g. `lightColor` -> `e:SkyboxEnv.LightColor`, `fogColor` -> `e:SkyboxEnv.FogColor`), but a few differ from the property name. The most important exception is the **fog on/off toggle**: its property is `enableFog` but its canonical propId is **`e:SkyboxEnv.Fog`** (not `e:SkyboxEnv.EnableFog`). To animate it, add a `Property` track under the SkyBox track with `propId: "e:SkyboxEnv.Fog"` and keyframe it with `value: true` / `value: false`. As a convenience, for Property tracks under an Actor/SkyBox track a natural-name `propId` (`enableFog`, `currentWeather.enableFog`, or even `e:SkyboxEnv.EnableFog`) is auto-resolved to the canonical entry, so those forms also work. (Fog *mode* and *density* are intentionally not exposed.)
- All other track types need no extra args.

## Items: type inferred from the track

`timeline-add-item` infers the item kind from the track type. Provide `start` (seconds number or `{ s, f }` tick) and, for clips, an optional `end`.

| Track type | Item created | Required ref (by id) |
|------------|--------------|----------------------|
| `Event` | signal keyframe | — |
| `Actor` / `SkyBox` | actor keyframe | — |
| `Property` | property keyframe | optional `value` (JSON) |
| `AnimationClip` | anim clip | `clipFileId` (an `.anim` asset) |
| `Audio` | audio clip | `clipFileId` (a sound asset) |
| `SwitchCamera` | camera clip | `cameraEntityId` (a custom-camera scene entity) |
| `AlongPath` | along-path clip | `alongPathEntityId` (an along-path scene entity) |

**Important:** resource-backed items normally use an interactive picker in the editor. Through MCP you instead **supply the reference by id** (`clipFileId` / `cameraEntityId` / `alongPathEntityId`); no UI is shown. The clip's natural duration is used for the clip's default `end`.

Scene-entity refs (camera / along-path) are resolved against the **current scene**, so the relevant scene should be open for correct preview/bounds, but the timeline data is written regardless.

## Editing properties

- **`timeline-describe-properties`** returns, for a node (timeline / track / item), the list of editable fields: `key` (the path to use), `label`, `currentValue`, and a `def` (an `FPropertyDef` carrying `type`, `options`, `valueType`, `format`, `description`). The set of fields and their types is governed by the node's `FPropertyDef` schema (not the editor UI). For a **Property** track item, the `value` field's `def` is derived from the track's `propId` — so e.g. a `e:Transform.LocalPosition` keyframe reports `value` as `{ type: 'vector3' }`, an enum prop reports its `options`, etc.
- **`timeline-set-property`** takes `nodeId` + a `properties` object of `path → JSON value`, e.g. `{ "speed": 2, "start.s": 1.5, "volume": 80 }` or `{ "value": { "x": 1, "y": 0, "z": 0 } }` for a Property keyframe. Dotted paths edit sub-fields. Each value is validated/converted against the field's `def`. Paths not present in the node's schema are returned in `skipped` and left unchanged.
- **`timeline-set-settings`** edits timeline-level settings: `frameRate`, `mode` (`mix`/`ripple`/`replace`), `durationMode` (`fixed`/`dynamic`), `unit` (`frames`/`seconds`), `fixedLocation` (seconds), `zoom`.

Set resource references (clip/camera/along-path) at creation time via `timeline-add-item`, not through `timeline-set-property`.

## Notes

- Track items live inside their track (`track.items` in `timeline-get` output), **not** as direct children; child tracks are in `track.children`.
- File-reference properties follow the standard entity-property convention: `timeline-get` / `timeline-describe-properties` return them as plain `fileId` **strings** (a `GFileRefer` is serialized to its `fileId`), and `timeline-set-property` accepts a `fileId` string for such a slot — it is converted back to a `GFileRefer` automatically (the slot's existing file type is preserved).
- Result DTOs always carry an explicit `success` flag and, on failure, an `error` string.
- Deleting a track also deletes its child tracks and items.

