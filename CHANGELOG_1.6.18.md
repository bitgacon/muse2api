# Muse2API Studio 1.6.18 — 19/12/2026

Đối chiếu upstream 1.6.17, commit 3db24a118e619b203bf1b18a8fbe27ef19170325 (17/12/2026), với Studio 1.6.9.

## Đã tích hợp

- Lõi engine mới: chọn đúng nút Send trong composer, không nhầm nút lịch sử; CDP upload tệp lần lượt và xác nhận đủ attachment; phát hiện giao tin chưa được xác nhận; chờ ảnh/video xuất hiện muộn và xử lý viewer video mới/ảnh bìa chưa sẵn sàng.
- Lấy ảnh gốc phía sau thumbnail; giữ tên file ngắn và lưu media theo tài khoản của Studio.
- Muse Video 2 / Image 2: model alias muse-video-2.0, muse-image-2.0; video 4–30 giây; tỷ lệ 21:9, 16:9, 4:3, 1:1, 3:4, 9:16. GUI/web/batch/Telegram đồng bộ giới hạn thời lượng. Thông số gửi Muse là yêu cầu, không bảo đảm file đầu ra chính xác tuyệt đối.
- API video nhận videos/audios dạng chuỗi data URL hoặc URL công khai; video_mode edit/extend. Khi edit, video được tải lên trước. GUI hiện giữ bộ chọn ảnh/tài liệu; không có bộ chọn video/audio mới trong đợt này.
- Store/engine đồng bộ phiên mới, lọc cookie handshake tạm, lưu cookie xoay phiên ngay cả khi VM chưa được gán. One-Tap dùng thông tin đăng nhập đã có khi Muse hỗ trợ; trường hợp cần đăng nhập/2FA vẫn phải xác nhận trên website.
- Bộ đếm video trong cửa sổ 24 giờ và cooldown khi Muse báo hết quota. Chọn tự động bỏ qua tài khoản đang cooldown; tài khoản chọn rõ hoặc chuỗi đã ghim sẽ báo chờ thay vì âm thầm đổi tài khoản.
- Extension tiếng Việt 1.0.3 đọc đúng cookie store của tab đang dùng.
- Giữ chat Studio theo thread/tài khoản, chuỗi cảnh, tài liệu MD/TXT/CSV/Excel/PDF/DOCX, batch và Telegram.

## Phạm vi

Đây là bản tích hợp chọn lọc; số phiên bản Studio độc lập với upstream. Không thay web UI tiếng Việt bằng UI upstream mới; chưa thêm quản trị proxy từng tài khoản, endpoint Anthropic /v1/messages, bộ tính token ước lượng, video hedging hay hàng đợi timeout tách biệt. Không bật cơ chế gửi nhiều yêu cầu video dự phòng vì có thể tạo nội dung trùng/tiêu quota. Thư viện proxy được mang theo để engine import, chưa có cấu hình proxy trong giao diện Studio.

## Cập nhật

Dùng Muse2API_Update_to_1.6.18.zip cho portable 1.6.8/1.6.9: giải nén ở thư mục tạm, tắt phiên cũ và chạy CAP_NHAT.bat. Bộ cập nhật sao lưu các file chương trình trước khi thay, giữ .env/data. Gói portable đầy đủ cũng được cung cấp để cài mới. Giữ bản sao dữ liệu riêng trước khi nâng cấp.

## Kiểm tra

Kiểm tra offline API/chat/batch, chuỗi 20/200 cảnh, tương thích tài liệu, ratio/duration/edit/extend, cookie rotation, wake confirmation, quota localization và media/upload hardening. Pipeline Windows kiểm tra DOM bằng trình duyệt cục bộ, EXE GUI/API và bộ cập nhật sao lưu/giữ dữ liệu trước khi phát hành. Báo cáo QA trong Release ghi kết quả build thực tế. Chưa tạo nội dung bằng tài khoản Muse thật trong phiên này.
