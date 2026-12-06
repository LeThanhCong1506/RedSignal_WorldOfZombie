# Bản đồ công cụ Craftland MCP

Snapshot ngày **22/11/2026**, phục vụ project trong thư mục **My project**; cửa sổ editor hiển thị **FFA_Project**, scene **IslandMap**. Cửa sổ launcher hiển thị **Craftland Studio V1.19.2**; gói hướng dẫn FC trong project là **0.5.3**.

Catalog đang công khai **104 tool**, chia thành **13 nhóm**. Đã đọc toàn bộ **9 hướng dẫn instructions://**, mô tả và schema tham số của 104 tool, cùng workflow FC và 4 skill FC trong project. Đã kiểm chứng thao tác đọc của **14 tool** trong cuộc trò chuyện này. Những tool ghi, xóa, build và gửi dữ liệu bên ngoài mới được khảo sát từ tài liệu; việc có trong catalog không chứng minh mọi tình huống thực thi đều thành công.

## Cách tra cứu nhanh

- Đọc bản đồ này để chọn đúng nhóm và quy trình.
- Mở [tham chiếu 104 tool](reference/tool-reference.md) để lấy tham số đầy đủ. Tên rút gọn `asset-get` tương ứng tên gọi `mcp__craftland_studio__asset_get`.
- Mở [chỉ mục nguồn](reference/README.md) để tìm hướng dẫn và schema đã lưu.
- Mở [đối chiếu màn hình editor](editor-ui.md) để biết phần nào cần giao diện.
- Khi thực hiện công việc mới, tra lại tool/schema live của editor. Snapshot không thay thế dữ liệu và ID hiện tại.

## Bản đồ chức năng

```mermaid
flowchart TD
    A[Yêu cầu làm game] --> B[Đọc scene và asset hiện tại]
    B --> C{Loại công việc}
    C --> D[Scene / Entity / Prefab]
    C --> E[ECA / FC / Module]
    C --> F[UI / Animation / Timeline / AI]
    D --> G[Tra schema và ID thật]
    E --> G
    F --> G
    G --> H{MCP hỗ trợ thao tác?}
    H -->|Có| I[Dùng tool chuyên dụng]
    H -->|Chưa đủ| J[Đọc màn hình editor và kiểm tra thao tác UI]
    I --> K[Đọc lại kết quả và lưu asset]
    J --> K
    K --> L[Kiểm tra export hoặc compile phù hợp]
    L --> M[Build và đọc log khi sửa asset editor]
```

| Nhóm | Số tool |
|---|---:|
| Asset và thư viện | 14 |
| Entity và component | 12 |
| Scene và góc nhìn editor | 9 |
| Prefab | 5 |
| UI | 2 |
| Tra cứu ECA | 12 |
| Tạo và chỉnh graph ECA | 18 |
| Định nghĩa, module và FC | 9 |
| Vật liệu, hiệu ứng và nhân vật | 6 |
| Behavior tree | 2 |
| Timeline | 9 |
| Build và console | 5 |
| Gửi phản hồi sản phẩm | 1 |
| **Tổng** | **104** |

UI, animation, physics và behavior tree còn dùng các tool entity/asset chung. Số tool chuyên dụng ít không đồng nghĩa ít khả năng.

## Chọn quy trình theo yêu cầu

| Yêu cầu | Trình tự chính | Kiểm chứng sau sửa |
|---|---|---|
| Tìm/chỉnh vật thể trong scene | `asset-get` → `asset-entity-search` → `asset-entity-get` → schema → `asset-entity-update` | Đọc lại entity, lưu asset, build và log |
| Đặt thêm vật thể | `scene-ground-info` → tra preset theo category → lấy độ cao nếu cần → `asset-entity-create` | Kiểm tra vị trí local/world, collider, material và ảnh viewport |
| Tạo scene | `scene-map-list` → chọn mapId → `scene-create` | Đọc lại scene; mapId không đổi được sau tạo |
| Làm prefab tái sử dụng | `prefab-create` hoặc `prefab-create-from-entity` → chỉnh cây → `prefab-instantiate` | Kiểm tra liên kết và entity trong asset đích |
| Sửa gameplay ECA | `eca-graph-get(depth=0)` → đọc block cần sửa → tra config/API/schema → `eca-graph-apply-operations` | `eca-check-export`, lưu khi còn dirty, build và log |
| Viết hoặc chuyển ECA sang FC | Workflow FC → symbol lookup → asset check → registration → sửa text .fcg/.fcc | Full compile; build và log nếu có sửa asset/gắn script |
| Làm HUD và nút bấm | `ui-create`/asset hiện có → tạo widget → script callback ở UI root → `button.clickHandlers` | Đọc lại root và button; kiểm tra computedRect, ảnh UI và runtime |
| Làm nhân vật/animation | Tra skeleton → .pd/.bpc/.ac → tool asset/entity | Kiểm tra bone/slot, hitbox, clip và giới hạn ghi |
| Làm AI behavior tree | Tra template → tạo .xbt đúng platform → tạo node → gắn script và tree lên entity | Kiểm tra chữ ký hàm, tree target, lưu và build |
| Làm cinematic | .pfm → track → tra animatableProperties → item/keyframe → property | Kiểm tra skipped/warnings, lưu timeline và build |
| Làm vật lý | Tra component addable và type → collider → Rigidbody → .phymat nếu cần | Kiểm tra xung đột, loại body, hình va chạm và runtime |
| Chẩn đoán lỗi | Log theo category/type → pin gfile/entity → đọc graph/asset liên quan | Phân biệt lỗi cũ trong buffer với build mới |

## Quy tắc sử dụng quan trọng

### Nguồn dữ liệu và lưu trữ

1. Craftland Editor là nguồn chuẩn cho asset. Không sửa tay file .eca, scene, UI, prefab hay asset cấu hình.
2. Chỉ .fcc/.fcg được sửa trực tiếp theo workflow FC. Không sửa `Temp/UGCLanguage/editorGen/`.
3. ID lấy từ phản hồi editor; không đoán ID, key, enum, component hoặc API.
4. Đọc thuộc tính theo ba lớp: static type → component → dynamicDefine của instance. Trường `forbidden` không được đọc/ghi.
5. `asset-entity-update` với `position.x` chỉ đổi x; gửi `position` dạng object sẽ thay cả vector, giá trị bỏ sót có thể về mặc định.
6. Phân trang tới hết khi nhiệm vụ đòi toàn bộ dữ liệu. `asset-get` mặc định chỉ một trang entity.
7. Kiểm tra `issues`, `warnings`, `skipped`, `failCount` và thuộc tính “NOT set”; thành công một phần vẫn cần xử lý.
8. Nhiều thao tác chỉ đánh dấu dirty. Đọc lại, `asset-save` hoặc `timeline-save`, rồi xác nhận trạng thái lưu.
9. `asset-refresh` là đọc lại đĩa, không phải lưu. Không refresh đè thay đổi trong bộ nhớ chưa lưu.

### Scene và hiển thị

- Vị trí entity là local so với parent; kết quả ground raycast là world. Cần chuyển hệ tọa độ khi parent có transform.
- Không mặc định mọi nền ở y=0. Scene hiện tại được MCP báo `flat`, mapId 10, baseGroundHeight 0; thông tin này chỉ áp dụng snapshot này.
- Mesh tùy chỉnh không tự có collider. Avatar dùng custom skeleton cũng không được bảo đảm có collider.
- Đổi mesh có thể cần chỉnh lại số slot material theo submesh; thiếu slot có thể làm mất phần hiển thị.
- `camera-*` điều khiển viewport editor. Camera trong game dùng CameraConfig/BasicCamera và API liên kết runtime.
- Bounding box từ tool là local chuẩn hóa, không phải world bounding box tại vị trí hiện tại.

### ECA và FC

- `apiTarget=server` gồm server+both; `client` gồm client+both; `both` chỉ lấy API chung. Chọn theo platform của graph.
- `ownerType` là chủ sở hữu sự kiện; `componentTypes` xác định kiểu của this entity. Hiện không có tool riêng để đổi ownerType.
- Generic block a/v/e cần configId hợp lệ trong `extraState.X`; không tự đoán.
- Graph property dùng `PropertyName:ComponentName`; facade dùng `ecaProps.ComponentName.PropertyName`.
- Graph variable tham chiếu bằng varId. Local variable cần đúng scope và vardefId.
- Khi chuyển ECA sang FC, tra `scriptName` và xác nhận trong .fcc. Ví dụ ECA `GetWidgetFromCustomHud` được tool ánh xạ thành FC `GetWidgetFromCustomUI`.
- Asset biết trước lúc viết FC phải kiểm tra loại đăng ký rồi dùng symbol sinh ra. `ERes*` và `EResKey*` có ý nghĩa khác nhau; tra declaration thực tế.
- Registration editor đang mở có thể khóa thao tác upsert/remove, kể cả dryRun.
- UI callback kiểu hbe/FCG phải gắn script ở UI root rồi bind button. Quy tắc này không tự chứng minh script event gắn trực tiếp trên button hiện tại bị sai.

### Animation, timeline và AI

- .anim chỉ đọc/import; nội dung eventList và blendTreeList trong AC chưa ghi được qua facade.
- Timeline dùng `timeline-describe-properties` để lấy propId. Sky/weather dùng SkyBox track; PhotoFilter không gắn Actor track được.
- Behavior tree root/decorator nhận một con, composite nhiều con, action/condition không có con.
- Tree server gắn qua `BTPath` là mảng; tree client qua `ecaProps.BehaviourTreeAttachableForClient.BTreeID` là một ID.
- Hàm custom behavior phải đúng `PlayAction`/`PlayCondition`, kiểu tham số và return theo hướng dẫn.
- PlayerData hitbox dùng centimet, trong khi transform scene dùng mét.

## Giới hạn đã xác định

| Chức năng | MCP hiện tại | Đường xử lý |
|---|---|---|
| Nội dung source FC | Không có tool sửa text FC | Sửa .fcg/.fcc trực tiếp theo workflow, compile đầy đủ |
| Terrain sculpt/paint | Có đọc nền/độ cao, không có tool điêu khắc/tô địa hình trong 104 tool | UI Terrain đã thấy Create/Sculpt/Paint; kiểm tra thêm khi có nhiệm vụ |
| Playtest nhiều client | Có build/log, không có tool Run/Stop/playtest chuyên dụng | UI có 2 Client và File → Run/Quit; chưa chạy |
| Upload/publish | Không có tool publish trong catalog | UI File → Upload and Publish; chưa kích hoạt |
| Static NavMesh | Không có tool bake riêng trong catalog | Đã thấy menu Tools → Static NavMesh; chưa mở chức năng |
| Tối ưu map qua tiện ích editor | Không có tool Map Performance Optimization riêng | Đã thấy menu và Cost 4805/50000; chưa thực thi tối ưu |
| Event list/blend tree trong AC | Một số trường chỉ đọc | Kiểm tra giao diện asset cụ thể khi cần; chưa chứng minh UI sửa được tất cả |
| Nội dung clip .anim | Facade chỉ đọc | Import clip; chỉnh nguồn ngoài hoặc kiểm tra công cụ editor phù hợp |
| Đổi ECA ownerType sau tạo | Không có tool riêng theo tài liệu | Kiểm tra UI/cách tạo graph thay thế trong nhiệm vụ cụ thể |
| Mua/import trực tiếp từ Store | Tool chỉ tìm/mở trang | Luồng launcher; không suy ra có tool mua tự động |
| Schema tổng quá lớn | Resource tổng có thể bị cắt ở đường trả kết quả | Dùng tool theo type/component/category và kiểm tra JSON trước khi dùng |

“Không có tool riêng” được kết luận từ catalog 104 tool của phiên này; không phải kết luận chức năng đó vĩnh viễn không thể được thêm vào MCP.

## Các điểm tài liệu cần đối chiếu

- Ví dụ callback trong `instructions://ui-widgets` dùng dấu hai chấm ở tham số FC, nhưng workflow và `fc-syntax.md` của project yêu cầu `name Type`. Khi viết FC, theo workflow/grammar của project và full compile, không chép nguyên ví dụ đó.
- `eca-intro` mô tả enum picker ipe dùng `fields.V`, trong khi schema block hiện tại ghi `fields.I`. Tra schema live và đọc lại block thực tế trước khi sửa.
- Mô tả tổng quát tạo Avatar nói có cấu hình collider tự động; hướng dẫn chi tiết phân biệt UMA/NPC với custom skeleton. Luôn đọc lại collider.
- Hướng dẫn UI liệt kê UIPanelEntityV3, nhưng snapshot static entity schema không có entry cùng tên. Không suy ra loại không tồn tại; tra asset instance, component HudPanel hoặc schema live khi cần.
- Chưa thử tạo asset/block để giải quyết các khác biệt này trong lần khảo sát.

## Hiện trạng project liên quan

- Scene IslandMap có 253 entity theo metadata editor; cây trả về có thể thêm scene root.
- Logic hiện dùng ECA; lần khảo sát trước không thấy .fcg/.fcc thuộc Assets.
- Các graph chính: Global, Player, KS_PlayerController, PlayerScoreBoard và Button; có 8 graph Custom trigger.
- Có UI PlayerUI và KillStreak, cùng các tài nguyên thư viện tham chiếu.
- FC registration hiện có 25 loại hỗ trợ và **0 registration**; editorSessionActive=false.
- Console đã thấy lỗi Object → CustomHud trong Global.eca. API live xác nhận tham số HudEntity cần CustomHud; chưa sửa và chưa build lại để xác nhận tình trạng mới.
- Các module cài đặt không nhất thiết đang bật: snapshot cho thấy Economy đã cài nhưng disabled.
- Compiler đã được xác nhận tồn tại tại đường dẫn trong fcconfig. Không chạy compile/build cho lần lập tài liệu này vì không sửa game asset hay source.

## Danh mục đầy đủ

**Đã đọc trực tiếp**: đã nhận phản hồi đọc/chụp ảnh thành công trong cuộc trò chuyện, không có nghĩa đã kiểm thử mọi tham số. **Đã đọc tài liệu**: tool/schema có trong catalog và đã được đọc, chưa gọi thao tác tương ứng.

### Asset và thư viện

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [asset-delete](reference/tool-reference.md#asset-delete) | Xóa asset; yêu cầu xác nhận cụ thể theo tool. | Xóa | Đã đọc tài liệu |
| [asset-get](reference/tool-reference.md#asset-get) | Đọc metadata, cây entity và thuộc tính của asset. | Đọc | Đã đọc trực tiếp |
| [asset-import](reference/tool-reference.md#asset-import) | Import file/thư mục ngoài vào Assets; kiểm tra idChanges và loại file bị bỏ qua. | Ghi | Đã đọc tài liệu |
| [asset-library-categories](reference/tool-reference.md#asset-library-categories) | Tra cây danh mục PresetItem hoặc trang phục trong thư viện. | Đọc | Đã đọc tài liệu |
| [asset-list](reference/tool-reference.md#asset-list) | Liệt kê asset theo loại, phân trang và lọc categoryId. | Đọc | Đã đọc trực tiếp |
| [asset-open](reference/tool-reference.md#asset-open) | Mở asset theo luồng editor; kiểm tra editorContext và openBehavior. | Giao diện | Đã đọc tài liệu |
| [asset-refresh](reference/tool-reference.md#asset-refresh) | Đọc lại dữ liệu trên đĩa; có thể mất thay đổi editor chưa lưu. | Nạp lại | Đã đọc tài liệu |
| [asset-save](reference/tool-reference.md#asset-save) | Lưu một asset; kiểm tra dirty/meta-dirty sau lưu. | Ghi | Đã đọc tài liệu |
| [asset-set-property](reference/tool-reference.md#asset-set-property) | Sửa thuộc tính cấp asset theo propertyDefine. | Ghi | Đã đọc tài liệu |
| [asset-store-categories](reference/tool-reference.md#asset-store-categories) | Đọc danh mục Resource Store. | Đọc | Đã đọc tài liệu |
| [asset-store-open](reference/tool-reference.md#asset-store-open) | Mở trang chi tiết tài nguyên trong launcher; không mua hoặc import. | Giao diện | Đã đọc tài liệu |
| [asset-store-search](reference/tool-reference.md#asset-store-search) | Tìm tài nguyên trên Resource Store; phụ thuộc trạng thái đăng nhập. | Đọc | Đã đọc tài liệu |
| [asset-supported-types](reference/tool-reference.md#asset-supported-types) | Tra các loại asset có thể liệt kê trong project. | Đọc | Đã đọc trực tiếp |
| [read-raw-asset](reference/tool-reference.md#read-raw-asset) | Đọc nội dung UTF-8 qua editor; không dùng cho asset nhị phân. | Đọc | Đã đọc tài liệu |

### Entity và component

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [asset-entity-clone](reference/tool-reference.md#asset-entity-clone) | Nhân bản entity hoặc cây con; có thể chọn parent mới. | Ghi | Đã đọc tài liệu |
| [asset-entity-create](reference/tool-reference.md#asset-entity-create) | Tạo entity cho scene, UI, prefab, AC, timeline hoặc behavior tree. | Ghi | Đã đọc tài liệu |
| [asset-entity-get](reference/tool-reference.md#asset-entity-get) | Đọc entity, component, dynamicDefine và con có phân trang. | Đọc | Đã đọc tài liệu |
| [asset-entity-get-bounding-box](reference/tool-reference.md#asset-entity-get-bounding-box) | Lấy bounding box cục bộ chuẩn hóa của cây scene/prefab. | Đọc | Đã đọc tài liệu |
| [asset-entity-remove](reference/tool-reference.md#asset-entity-remove) | Xóa entity; không xóa riêng gốc BoneContentEntity. | Xóa | Đã đọc tài liệu |
| [asset-entity-search](reference/tool-reference.md#asset-entity-search) | Tìm entity bằng tên, loại, parent, aiPrompt hoặc giá trị thuộc tính. | Đọc | Đã đọc tài liệu |
| [asset-entity-update](reference/tool-reference.md#asset-entity-update) | Sửa một/nhiều thuộc tính trên một/nhiều entity. | Ghi | Đã đọc tài liệu |
| [asset-entity-update-components](reference/tool-reference.md#asset-entity-update-components) | Thêm, bỏ hoặc thay danh sách component; kiểm tra warnings. | Ghi | Đã đọc tài liệu |
| [component-list](reference/tool-reference.md#component-list) | Liệt kê component có schema thuộc tính facade. | Đọc | Đã đọc trực tiếp |
| [component-schema-get](reference/tool-reference.md#component-schema-get) | Đọc schema của một component theo tên. | Đọc | Đã đọc tài liệu |
| [entity-type-schemas-get](reference/tool-reference.md#entity-type-schemas-get) | Đọc schema tĩnh của một hoặc mọi loại entity. | Đọc | Đã đọc trực tiếp |
| [entity-eca-script-update](reference/tool-reference.md#entity-eca-script-update) | Gắn, tháo hoặc thay danh sách script ECA/FCG. | Ghi | Đã đọc tài liệu |

### Scene và góc nhìn editor

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [scene-create](reference/tool-reference.md#scene-create) | Tạo scene từ mapId đã tra; mapId không đổi được sau tạo. | Ghi | Đã đọc tài liệu |
| [scene-ground-height](reference/tool-reference.md#scene-ground-height) | Raycast độ cao tại các điểm x/z trên scene hiện tại. | Đọc | Đã đọc tài liệu |
| [scene-ground-info](reference/tool-reference.md#scene-ground-info) | Đọc mô hình nền flat/terrain/none và độ cao nền. | Đọc | Đã đọc trực tiếp |
| [scene-map-list](reference/tool-reference.md#scene-map-list) | Tra bản đồ nền, kích thước và loại địa hình. | Đọc | Đã đọc tài liệu |
| [scene-map-regions](reference/tool-reference.md#scene-map-regions) | Tra vùng, landmark và route; chỉ hỗ trợ bản đồ terrain lớn. | Đọc | Đã đọc tài liệu |
| [camera-get-state](reference/tool-reference.md#camera-get-state) | Đọc vị trí và góc xoay camera viewport. | Đọc | Đã đọc trực tiếp |
| [camera-reset](reference/tool-reference.md#camera-reset) | Đưa camera viewport về mặc định. | Góc nhìn | Đã đọc tài liệu |
| [camera-screenshot](reference/tool-reference.md#camera-screenshot) | Chụp viewport 3D, không chụp toàn bộ giao diện editor. | Đọc | Đã đọc trực tiếp |
| [camera-set-state](reference/tool-reference.md#camera-set-state) | Chỉnh vị trí, góc, zoom, lookAt hoặc focusEntityId của viewport. | Góc nhìn | Đã đọc tài liệu |

### Prefab

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [prefab-create](reference/tool-reference.md#prefab-create) | Tạo prefab mới có root scene hoặc UI. | Ghi | Đã đọc tài liệu |
| [prefab-create-from-entity](reference/tool-reference.md#prefab-create-from-entity) | Tạo prefab từ entity; entity nguồn trở thành instance liên kết. | Ghi | Đã đọc tài liệu |
| [prefab-detach](reference/tool-reference.md#prefab-detach) | Tách liên kết prefab ở một entity. | Ghi | Đã đọc tài liệu |
| [prefab-detach-all](reference/tool-reference.md#prefab-detach-all) | Tách liên kết prefab trên toàn bộ cây con. | Ghi | Đã đọc tài liệu |
| [prefab-instantiate](reference/tool-reference.md#prefab-instantiate) | Đặt instance prefab vào scene/UI/prefab phù hợp; có thể mở asset đích. | Ghi | Đã đọc tài liệu |

### UI

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [ui-create](reference/tool-reference.md#ui-create) | Tạo asset giao diện; dùng tool entity để thêm widget. | Ghi | Đã đọc tài liệu |
| [ui-snapshot](reference/tool-reference.md#ui-snapshot) | Chụp canvas UI đang chỉnh, khác camera-screenshot. | Đọc | Đã đọc tài liệu |

### Tra cứu ECA

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [eca-block-config-get](reference/tool-reference.md#eca-block-config-get) | Lấy config block cụ thể bằng configId. | Đọc | Đã đọc tài liệu |
| [eca-block-config-list](reference/tool-reference.md#eca-block-config-list) | Tìm config theo keyword, loại, category và apiTarget. | Đọc | Đã đọc tài liệu |
| [eca-get-action](reference/tool-reference.md#eca-get-action) | Tra đầy đủ chữ ký action ECA. | Đọc | Đã đọc tài liệu |
| [eca-get-block-type](reference/tool-reference.md#eca-get-block-type) | Tra schema Blockly, field, input và extraState. | Đọc | Đã đọc trực tiếp |
| [eca-get-event](reference/tool-reference.md#eca-get-event) | Tra sự kiện bằng tên hoặc OwnerType::EventName. | Đọc | Đã đọc tài liệu |
| [eca-get-type](reference/tool-reference.md#eca-get-type) | Tra type, enum, generic và yêu cầu component. | Đọc | Đã đọc tài liệu |
| [eca-get-valuation](reference/tool-reference.md#eca-get-valuation) | Tra hàm trả về giá trị và scriptName tương ứng. | Đọc | Đã đọc trực tiếp |
| [eca-list-actions](reference/tool-reference.md#eca-list-actions) | Liệt kê action theo module và apiTarget. | Đọc | Đã đọc tài liệu |
| [eca-list-addable-components](reference/tool-reference.md#eca-list-addable-components) | Tra component có thể thêm theo ecaType của entity. | Đọc | Đã đọc tài liệu |
| [eca-list-events](reference/tool-reference.md#eca-list-events) | Liệt kê sự kiện theo module và apiTarget. | Đọc | Đã đọc tài liệu |
| [eca-list-types](reference/tool-reference.md#eca-list-types) | Liệt kê type/enum/generic theo module. | Đọc | Đã đọc tài liệu |
| [eca-list-valuations](reference/tool-reference.md#eca-list-valuations) | Liệt kê hàm trả về giá trị theo module và apiTarget. | Đọc | Đã đọc tài liệu |

### Tạo và chỉnh graph ECA

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [eca-create](reference/tool-reference.md#eca-create) | Tạo graph server/client; phân biệt ownerType và componentType. | Ghi | Đã đọc tài liệu |
| [eca-check-export](reference/tool-reference.md#eca-check-export) | Kiểm tra export một ECA; có thể thêm lỗi vào console. | Kiểm tra/log | Đã đọc tài liệu |
| [eca-graph-add-block](reference/tool-reference.md#eca-graph-add-block) | Thêm block hoặc cây block; kiểm tra issues khi không nối được. | Ghi | Đã đọc tài liệu |
| [eca-graph-add-variable](reference/tool-reference.md#eca-graph-add-variable) | Tạo graph variable có tên, kiểu và giá trị. | Ghi | Đã đọc tài liệu |
| [eca-graph-apply-operations](reference/tool-reference.md#eca-graph-apply-operations) | Đường sửa chính: gom nhiều thao tác, hỗ trợ tempId, một lần load/save. | Đọc | Đã đọc tài liệu |
| [eca-graph-connect](reference/tool-reference.md#eca-graph-connect) | Nối next hoặc input bằng key đã tra schema. | Ghi | Đã đọc tài liệu |
| [eca-graph-copy-blocks](reference/tool-reference.md#eca-graph-copy-blocks) | Đọc/copy block và cây con thành JSON. | Đọc | Đã đọc tài liệu |
| [eca-graph-disconnect](reference/tool-reference.md#eca-graph-disconnect) | Tách block; healStack có thể nối lại phần trên và dưới. | Ghi | Đã đọc tài liệu |
| [eca-graph-get](reference/tool-reference.md#eca-graph-get) | Đọc tổng quan graph, platform, biến và hàm; depth=0 để bắt đầu. | Đọc | Đã đọc trực tiếp |
| [eca-graph-get-block](reference/tool-reference.md#eca-graph-get-block) | Đọc block và parentChain; giới hạn depth khi cần. | Đọc | Đã đọc tài liệu |
| [eca-graph-list-variables](reference/tool-reference.md#eca-graph-list-variables) | Liệt kê graph variable và varId. | Đọc | Đã đọc tài liệu |
| [eca-graph-paste-blocks](reference/tool-reference.md#eca-graph-paste-blocks) | Dán block đã copy; tạo ID mới. | Ghi | Đã đọc tài liệu |
| [eca-graph-recommend](reference/tool-reference.md#eca-graph-recommend) | Đưa block gợi ý vào flyout; không tự chèn vào graph. | Gợi ý UI | Đã đọc tài liệu |
| [eca-graph-remove-block](reference/tool-reference.md#eca-graph-remove-block) | Xóa block và toàn bộ block con. | Xóa | Đã đọc tài liệu |
| [eca-graph-remove-variable](reference/tool-reference.md#eca-graph-remove-variable) | Xóa graph variable. | Xóa | Đã đọc tài liệu |
| [eca-graph-set-component-types](reference/tool-reference.md#eca-graph-set-component-types) | Đổi kiểu this entity; không đổi ownerType; cần lưu. | Ghi | Đã đọc tài liệu |
| [eca-graph-set-extra-state](reference/tool-reference.md#eca-graph-set-extra-state) | Đổi cấu trúc động của block, ví dụ nhánh if hoặc tham số hàm. | Ghi | Đã đọc tài liệu |
| [eca-graph-set-field](reference/tool-reference.md#eca-graph-set-field) | Sửa một field đã được xác nhận trong schema. | Ghi | Đã đọc tài liệu |

### Định nghĩa, module và FC

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [definition-delete](reference/tool-reference.md#definition-delete) | Xóa custom component/enum/event; có thể phá tham chiếu đang dùng. | Xóa | Đã đọc tài liệu |
| [definition-get](reference/tool-reference.md#definition-get) | Đọc một định nghĩa thuộc project bằng key chính xác. | Đọc | Đã đọc tài liệu |
| [definition-list](reference/tool-reference.md#definition-list) | Liệt kê định nghĩa project; không coi thư viện/FCC là nội dung có thể sửa. | Đọc | Đã đọc tài liệu |
| [definition-upsert](reference/tool-reference.md#definition-upsert) | Tạo hoặc cập nhật custom component, enum, event. | Ghi | Đã đọc tài liệu |
| [modification-list-available](reference/tool-reference.md#modification-list-available) | Tra module, phụ thuộc, trạng thái và khả năng bật/tắt/gỡ. | Đọc | Đã đọc tài liệu |
| [modification-set-state](reference/tool-reference.md#modification-set-state) | Cài, gỡ, bật hoặc tắt module theo khả năng đã tra. | Ghi | Đã đọc tài liệu |
| [fc-asset-registration-list](reference/tool-reference.md#fc-asset-registration-list) | Đọc loại đăng ký, key hiện có và trạng thái cửa sổ đăng ký. | Đọc | Đã đọc trực tiếp |
| [fc-asset-registration-remove](reference/tool-reference.md#fc-asset-registration-remove) | Gỡ đăng ký; cha UI/Scene phải hết child trước. | Xóa | Đã đọc tài liệu |
| [fc-asset-registration-upsert](reference/tool-reference.md#fc-asset-registration-upsert) | Đăng ký asset hoặc child rồi sinh lại EditorGen; có rollback khi lỗi. | Ghi | Đã đọc tài liệu |

### Vật liệu, hiệu ứng và nhân vật

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [material-create](reference/tool-reference.md#material-create) | Tạo material; tham số phải khớp schema shader. | Ghi | Đã đọc tài liệu |
| [particle-create](reference/tool-reference.md#particle-create) | Tạo particles; cần particle material để hiển thị. | Ghi | Đã đọc tài liệu |
| [physics-material-create](reference/tool-reference.md#physics-material-create) | Tạo vật liệu vật lý .phymat cho ma sát và độ nảy. | Ghi | Đã đọc tài liệu |
| [animationcontroller-create](reference/tool-reference.md#animationcontroller-create) | Tạo .ac với Idle; chỉnh state/layer/clip bằng tool entity. | Ghi | Đã đọc tài liệu |
| [bodypart-create](reference/tool-reference.md#bodypart-create) | Tạo .bpc; tra skeleton/availableBones rồi đặt bodyparts. | Ghi | Đã đọc tài liệu |
| [playerdata-create](reference/tool-reference.md#playerdata-create) | Tạo preset nhân vật .pd; chỉnh avatar, slot controller và hitbox. | Ghi | Đã đọc tài liệu |

### Behavior tree

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [behavior-tree-create](reference/tool-reference.md#behavior-tree-create) | Tạo .xbt có root và apiTarget server/client. | Ghi | Đã đọc tài liệu |
| [behavior-tree-list-node-templates](reference/tool-reference.md#behavior-tree-list-node-templates) | Tra template node thật trước khi tạo cây. | Đọc | Đã đọc trực tiếp |

### Timeline

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [timeline-add-item](reference/tool-reference.md#timeline-add-item) | Thêm keyframe/clip theo loại track; cung cấp asset/entity ref phù hợp. | Ghi | Đã đọc tài liệu |
| [timeline-add-track](reference/tool-reference.md#timeline-add-track) | Thêm track; tra propId chính xác và quy tắc parent/child. | Ghi | Đã đọc tài liệu |
| [timeline-create](reference/tool-reference.md#timeline-create) | Tạo asset .pfm. | Ghi | Đã đọc tài liệu |
| [timeline-delete](reference/tool-reference.md#timeline-delete) | Xóa track/item; xóa track kéo theo các con. | Xóa | Đã đọc tài liệu |
| [timeline-describe-properties](reference/tool-reference.md#timeline-describe-properties) | Tra key, kiểu và animatableProperties của node. | Đọc | Đã đọc tài liệu |
| [timeline-get](reference/tool-reference.md#timeline-get) | Đọc settings, tracks và items. | Đọc | Đã đọc tài liệu |
| [timeline-save](reference/tool-reference.md#timeline-save) | Lưu timeline và kiểm tra dirty. | Ghi | Đã đọc tài liệu |
| [timeline-set-property](reference/tool-reference.md#timeline-set-property) | Sửa thuộc tính theo schema; kiểm tra các key trong skipped. | Ghi | Đã đọc tài liệu |
| [timeline-set-settings](reference/tool-reference.md#timeline-set-settings) | Chỉnh frame rate, duration, mode, đơn vị và zoom. | Ghi | Đã đọc tài liệu |

### Build và console

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [game-build](reference/tool-reference.md#game-build) | Compile và đóng gói; chờ hoàn tất; không đồng nghĩa playtest hay publish. | Build | Đã đọc tài liệu |
| [game-console-add-log](reference/tool-reference.md#game-console-add-log) | Ghi log AI, tùy chọn pin tới asset/entity. | Ghi log | Đã đọc tài liệu |
| [game-console-clear](reference/tool-reference.md#game-console-clear) | Xóa toàn bộ buffer log. | Xóa log | Đã đọc tài liệu |
| [game-console-get-logs](reference/tool-reference.md#game-console-get-logs) | Đọc log có bộ lọc severity, category, keyword và limit. | Đọc | Đã đọc trực tiếp |
| [game-console-subscribe](reference/tool-reference.md#game-console-subscribe) | Bật/tắt stream log; phụ thuộc client nhận MCP notification. | Stream | Đã đọc tài liệu |

### Gửi phản hồi sản phẩm

| Tool | Dùng để làm gì | Tác động | Kiểm chứng |
|---|---|---|---|
| [requirement-intake-report](reference/tool-reference.md#requirement-intake-report) | Gửi bug/yêu cầu tới dịch vụ bên ngoài; chỉ khi người dùng yêu cầu gửi rõ ràng. | Gửi bên ngoài | Đã đọc tài liệu |

## Bảo trì bản đồ

Khi editor thay phiên bản hoặc kết nối lại: liệt kê tool/resources, so sánh với `reference/tool-catalog.json`, đọc phần thay đổi và cập nhật ngày snapshot. Nếu schema live khác tài liệu lưu, kiểm chứng bằng schema live cùng workflow project. Chỉ nâng trạng thái kiểm chứng sau khi có phản hồi thực tế. Không dùng bản đồ làm lý do chạy thử thao tác ghi/xóa trên asset đang làm việc.

Điểm vào cho phiên làm việc sau được ghi ở phần tùy chỉnh của AGENTS.md. Bộ tài liệu này nằm ngoài `.craftland/agents/` để tránh bị editor đồng bộ ghi đè.

