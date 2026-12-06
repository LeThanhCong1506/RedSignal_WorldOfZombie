# Nguồn tham chiếu Craftland MCP

Snapshot 22/11/2026. Các file tại đây là tài liệu tra cứu, không phải game asset và không được dùng làm nguồn ID cố định cho các project khác.

## Hướng dẫn chính thức đã đọc

| Resource live | Bản lưu | Nội dung |
|---|---|---|
| instructions://index | [index](instructions/index.md) | Điểm vào, thứ tự tài liệu và tool ưu tiên |
| instructions://entities-assets | [entities-assets](instructions/entities-assets.md) | Entity, schema, avatar, AC, .pd/.bpc, scene, prefab, material, import/save |
| instructions://ui-widgets | [ui-widgets](instructions/ui-widgets.md) | Layout, computedRect, widget và callback |
| instructions://eca-intro | [eca-intro](instructions/eca-intro.md) | Module, script, registration, custom definition, API platform |
| instructions://eca-graph | [eca-graph](instructions/eca-graph.md) | Block, biến, scope, graph mutation và export |
| instructions://game-tools | [game-tools](instructions/game-tools.md) | Build và console |
| instructions://timeline | [timeline](instructions/timeline.md) | Track, keyframe, propId và lưu timeline |
| instructions://behavior-tree | [behavior-tree](instructions/behavior-tree.md) | Node, script contract và gắn tree |
| instructions://physics | [physics](instructions/physics.md) | Collider, Rigidbody, material và API vật lý |

## Tool và schema

| File | Nguồn và phạm vi |
|---|---|
| [tool-reference.md](tool-reference.md) | Mô tả và schema tham số đầy đủ của 104 tool; chỉ bỏ đoạn instructions index lặp lại |
| [tool-catalog.json](tool-catalog.json) | Cùng metadata ở dạng máy đọc |
| [entity-schemas.json](entity-schemas.json) | 46 loại entity từ entity-type-schemas-get; dynamicDefine vẫn phải đọc từng instance |
| [block-schemas.json](block-schemas.json) | 146 loại Blockly từ 9 truy vấn category của eca-get-block-type |
| [component-index.json](component-index.json) | 91 tên component có facade schema; tra chi tiết bằng component-schema-get |
| [predefined-schemas.json](predefined-schemas.json) | Vector, màu, kiểu dữ liệu và tham chiếu asset |
| [modules.json](modules.json) | Danh mục ECA module và trạng thái modification tại thời điểm khảo sát |
| [project-probes.json](project-probes.json) | Ground, FC registration, behavior templates và chữ ký API HUD đã đọc |
| [../tool-map.json](../tool-map.json) | Phân nhóm, tác động và trạng thái kiểm chứng từng tool |

Đường đọc resource tổng cho entity-types/components/block-types có phản hồi bị cắt hoặc không parse được JSON ở lần khảo sát. Đã lấy lại entity schema đầy đủ bằng entity-type-schemas-get và block schema theo 9 category. Với component, lưu chỉ mục 91 tên và dùng component-schema-get theo tên khi cần; **không lưu bản cắt như schema đầy đủ**.

Đây không phải toàn bộ chữ ký của mọi API gameplay hoặc mọi config block trong Craftland. Các danh mục đó được tra theo module/platform/configId bằng eca-list-*, eca-get-* và eca-block-config-*. Phạm vi hoàn tất là toàn bộ hướng dẫn MCP công khai và metadata của 104 tool trong phiên này.

## Resources và templates live

Các resource đã phát hiện:
- schema://predefined
- schema://entity-types
- schema://asset-supported-types
- schema://components
- schema://modifications
- schema://block-types
- eca://modules
- 9 resource instructions ở bảng trên.

Các template đã được server trả về:
- instructions://{topic}
- asset://{assetId}
- asset://{assetId}/entity/{entityId}
- eca-block://{fileId}/{blockId}

Dùng đúng cơ chế đọc resource của client; khi client hạn chế URI template, các tool asset-get, asset-entity-get và eca-graph-get-block là đường tra tương ứng.

## Quy trình FC trong project

Nguồn chuẩn nằm ngoài snapshot này và vẫn phải đọc theo yêu cầu task:

- [AGENTS.md](../../../AGENTS.md)
- [FC workflow](../../../.craftland/agents/rules/fc-workflow.mdc)
- [FC symbol lookup](../../../.craftland/agents/skills/fc-symbol-lookup/SKILL.md)
- [FC asset check](../../../.craftland/agents/skills/fc-asset-check/SKILL.md)
- [FC asset registration](../../../.craftland/agents/skills/fc-asset-registration/SKILL.md)
- [FC lint fix](../../../.craftland/agents/skills/fc-lint-fix/SKILL.md)
- [FC syntax](../../../.craftland/agents/references/fc-syntax.md)

Đã đọc các nguồn trên trong cuộc trò chuyện, cùng README và VERSION của gói .craftland/agents. Không sửa bản managed của editor.

