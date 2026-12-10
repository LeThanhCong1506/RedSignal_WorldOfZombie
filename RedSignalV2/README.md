# RedSignal M1 · quy trình dựng và kiểm tra V2

Thư mục này chứa mã nguồn tạo hình học FBX, đóng gói vật liệu, đặt đối tượng qua MCP và đo scene. Các mesh đã nhập nằm trong thư viện của Studio. Chỉ mở project để dùng bản đã dựng. Các lệnh tạo và dọn scene trong mã nguồn là lịch sử thi công có kiểm tra ID. Không chạy lại trên một bản dựng mới.

## Chạy lại phép đo ngoại tuyến

Dùng Python 3.12 và NumPy. Ở thư mục gốc repo, chạy `python -B -X utf8 RedSignalV2/tools/recheck.py`. Chương trình giải nén riêng dữ liệu kiểm tra do MCP trả về trong QA, chạy phép đo và bộ kiểm thử, rồi ghi báo cáo tạm. Bản kiểm này dùng dữ liệu ngày 12/12/2026. Để đo scene của lần sửa sau, lấy bản kê mới từ Studio qua MCP sau khi đọc hướng dẫn hiện hành. Công cụ không đọc trực tiếp dữ liệu scene tuần tự hóa trên đĩa.

## Nguồn hình học và quy ước

- `geometry.py` dùng mét và trục Y hướng lên, đổi trục và đơn vị khi xuất. `finishes.py` đóng gói vật liệu và chữ lên atlas 2048 × 2048. `batching.py` chỉ ghép khối hộp không có script, giữ cùng vật liệu và hình va chạm theo từng vùng.
- `district.py` gọi các mô-đun nội thất, tháp công viên, nhà ga, đường phố và di dời. `finish.py` và `frontages.py` là các lượt sửa từ ảnh. Xuất FBX cần chỉ định thư viện Assimp phù hợp bằng biến ASSIMP_DLL, NumPy và Pillow. Không đóng gói thư viện nhị phân của máy phát triển.
- `studio_v2.py` đọc cấu hình MCP cục bộ, kiểm ID scene, nạp chỉ mục và tài liệu Studio. Các lệnh ghi cần đúng mốc đầu vào. Bản kê JSON trong QA chỉ là dữ liệu đo. Không ghi JSON ngược vào thư mục game.
- `media.py` và `map_report.py` tạo bảng ảnh bằng Pillow, video bằng PyAV và bản đồ tuyến. Tệp ảnh camera gốc dùng để dựng các bảng nằm ở máy dựng. Bảng đã xuất và video được lưu cùng báo cáo.
- Không lưu URL phiên, khóa truy cập hoặc thư viện DLL trong repo. Không sử dụng Computer Use.
