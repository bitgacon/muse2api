"""Package a complete frozen runtime update, excluding all user state."""
import zipfile
from pathlib import Path

def package_update(portable, release, version):
    archive = release / f'Muse2API_Update_to_{version}.zip'
    guide = f'''MUSE2API STUDIO {version} — GÓI CẬP NHẬT PORTABLE WINDOWS x64

Dùng cho bản portable 1.6.8 / 1.6.9 đã có Muse2API_Studio.exe.
1. Chờ các tác vụ xong; đóng GUI, dịch vụ và CMD của bản cũ.
2. Giải nén TOÀN BỘ ZIP update vào một thư mục tạm riêng.
3. Chạy CAP_NHAT.bat; nhập đường dẫn thư mục đang cài. Kiểm tra kỹ đường dẫn.
4. Bộ cập nhật di chuyển file chương trình cũ vào backup_update_* trước khi thay file.
5. Mở Muse2API_Studio.exe trong thư mục đã cài. Giữ nguyên cổng trong .env.
6. Reload extension tiếng Việt 1.0.3 nếu cần nhập lại cookie Muse.

.env, data (tài khoản, lịch sử, media) không nằm trong payload và không bị thay thế.
Nếu không chạy được: đóng bản mới, chép nội dung backup_update_* trở lại thư mục cài. Backup không xóa dữ liệu.
Bản Python/source: dùng source mới thay cho gói update EXE này.
Video: chọn 4–30 giây. Kích thước/thời lượng là yêu cầu gửi Muse, cần kiểm tra file thực tế.
Engine đã đồng bộ chọn lọc upstream 1.6.17; xem CHANGELOG_1.6.18.md để biết phạm vi.
'''
    root = Path(f'Muse2API_Update_to_{version}')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for file in sorted(portable.rglob('*')):
            if not file.is_file(): continue
            rel=file.relative_to(portable)
            if rel.parts[0]=='data' or rel.as_posix()=='.env': continue
            z.write(file, root/'payload'/rel)
        z.write(Path(__file__).with_name('apply_portable_update.ps1'), root/'apply_portable_update.ps1')
        z.writestr(str(root/'CAP_NHAT.bat'), '@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0apply_portable_update.ps1"\r\npause\r\n')
        z.writestr(str(root/'HUONG_DAN_UPDATE.txt'),guide)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any('/payload/data/' in n or n.endswith('/.env') for n in z.namelist())
        assert str(root/'payload/Muse2API_Studio.exe').replace('\\','/') in z.namelist()
    return archive
