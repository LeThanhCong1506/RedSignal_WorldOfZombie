# Đối chiếu giao diện Craftland Editor

Quan sát ngày 22/11/2026 bằng Computer Use: ảnh cửa sổ và cây accessibility. Chỉ mở menu và đổi tab Object/Terrain; kết thúc tại tab Object với scene IslandMap. Không bấm Run, Build, Publish, tạo terrain hay sửa asset.

## Cửa sổ và vùng làm việc đã thấy

- Cửa sổ project: FFA_Project. Launcher: Craftland Studio V1.19.2.
- Tab đang có: IslandMap.scene, Global.eca, KS_PlayerController.eca, Player.eca, PlayerScoreBoard.eca.
- Thanh menu: File, Edit, Assets, Tools, Window, Help; nút Module và lựa chọn 2 Client.
- Viewport: Select, Move, Rotate, Scale; gợi ý phím Q/W/E/R; Full Screen F11.
- Hierarchy: IslandMap, Skybox, Filter, SpawnPoints, HousesAndFurnitures, Weapons.
- Các panel: Object/Terrain, Hierarchy, Overview, Project, Console, Inspector.
- Performance hiển thị Cost 4805/50000. Đây là giá trị cost của editor ở thời điểm chụp, không phải đo FPS hay xác nhận hiệu năng runtime.

## Menu đã mở và đọc

| Vị trí | Mục thấy trên màn hình | Liên hệ MCP |
|---|---|---|
| File | New Project, Open Project, Save Project, Save as, System Settings, Build, Run, Quit, Upload and Publish, Exit | Có game-build; asset-save lưu từng asset. Không thấy tool chuyên dụng tạo/mở project, Run/Quit hoặc publish trong catalog |
| Tools | Search All, Component Manager, Enum Manager, Module Manager, Event Manager | definition-* và modification-* hỗ trợ nhiều dữ liệu tương ứng; Search All chưa có tool tổng hợp riêng |
| Tools | Profanity Filter, Static NavMesh, Open Log, Preferences, Map Performance Optimization | Chưa thấy tool chuyên dụng tương ứng; console MCP không đồng nghĩa toàn bộ file log |
| Tools | Quick Register | fc-asset-registration-* cung cấp luồng đăng ký; chưa mở cửa sổ Quick Register để xác minh chi tiết |
| Tools → Script Tools | Quick Script Naming, Manually Deploy FCG Environment | Không có tool chuyên dụng tương ứng trong catalog |
| Tools | Developer Tools, AI Tool | Chỉ thấy tên menu, chưa khảo sát submenu/chức năng |
| Terrain | Create, Sculpt, Paint; trong Create có New | MCP có đọc ground/map nhưng không có tool sculpt/paint |
| Thanh trên | 2 Client cùng nút chạy | Chưa chạy playtest; không suy ra trạng thái server/client chỉ từ tên lựa chọn |

Các menu Edit, Assets, Window, Help đã thấy trên thanh menu nhưng chưa mở toàn bộ. Không tuyên bố đã khảo sát mọi hộp thoại hoặc mọi chức năng ẩn của editor.

## Quy trình dự phòng bằng màn hình

1. Kiểm tra tool MCP và schema live trước; dùng MCP khi có khả năng phù hợp.
2. Chọn đúng cửa sổ project từ danh sách cửa sổ đang mở; không nhầm launcher.
3. Đọc ảnh và accessibility mới để xác định control cụ thể.
4. Thực hiện một thao tác UI, rồi đọc trạng thái mới; không tái dùng tọa độ/index cũ sau khi giao diện đổi.
5. Nếu có thay đổi game asset, đọc lại qua MCP khi dữ liệu đó được hỗ trợ, lưu và build theo workflow.
6. Với phần chưa có MCP đọc lại, đối chiếu trạng thái UI và kết quả chức năng thực tế; ghi rõ giới hạn kiểm chứng.

Khả năng đọc màn hình đã được kiểm chứng. Khả năng thực hiện một quy trình đặc thù như sculpt, bake NavMesh hoặc publish vẫn cần kiểm tra trong nhiệm vụ cụ thể. Quan sát tên menu không phải bằng chứng thao tác đó đã hoạt động.

