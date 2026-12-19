"""Visible, language-aware generation instructions; original scene text is intact."""
import re


def language(prompt, requested='auto'):
    if requested in ('vi','en'): return requested
    return 'vi' if re.search(r'[ăâđêôơưĂÂĐÊÔƠƯ\u1ea0-\u1ef9]',prompt) else 'en'


def build_prompt(r, kind):
    vi = language(r.prompt,r.prompt_language)=='vi'
    from muse_v2 import video_ratio, video_seconds
    ratio = video_ratio(r.aspect_ratio, r.size) or '1:1'
    duration = video_seconds(getattr(r, 'duration', None) or 10)
    refs=r.reference_images or []
    has_ref=bool(refs or r.reference_image or r.image or getattr(r,'image_url',None) or getattr(r,'images',None))
    coherent=r.generation_mode=='coherent'
    if vi:
        parts=[f"Tạo một {'video dài '+str(duration)+' giây' if kind=='video' else 'ảnh'}, tỷ lệ {ratio}."]
        parts.append('Đây là một cảnh trong cùng kịch bản. Giữ nhất quán nhân vật, khuôn mặt, trang phục, đạo cụ và phong cách từ bộ ảnh tham chiếu và các cảnh trước trong hội thoại. Chỉ tạo riêng cảnh mô tả bên dưới; không gộp nhiều cảnh thành một video dài.' if coherent else 'Tạo kết quả độc lập cho yêu cầu này, không lấy ngữ cảnh hay nhân vật từ các hội thoại trước.')
        names={'character':'nhận dạng nhân vật','background':'bối cảnh nền','scene':'bố cục cảnh','first_frame':'khung hình đầu','reference':'tham khảo hình ảnh'}
        if refs:
            roles=r.reference_roles or ['reference']*len(refs)
            parts.append(('Dùng bộ ảnh tham chiếu đã gửi ở đầu hội thoại: ' if coherent else 'Dùng toàn bộ ảnh đính kèm: ')+'; '.join(f'Ảnh {i+1} / @Image{i+1}: {names[role]}' for i,role in enumerate(roles))+'. Chỉ dùng làm khung hình đầu khi được gán vai trò đó; không làm collage/slideshow từ bộ ảnh.')
        elif has_ref:parts.append('Dùng ảnh đính kèm làm tham chiếu, giữ nhận dạng nhân vật. Không tự coi ảnh là khung hình đầu nếu mô tả không yêu cầu.')
        if coherent and r.continuity_notes:parts.append('Quy ước chung cho chuỗi: '+r.continuity_notes.strip())
        parts.append('Mô tả cảnh:\n'+r.prompt.strip())
    else:
        parts=[f"Create one {str(duration)+'-second video' if kind=='video' else 'image'} with a {ratio} aspect ratio."]
        parts.append('This is one scene in the same story sequence. Keep the character identities, faces, clothing, props and visual style consistent with the reference images and earlier scenes in this conversation. Generate only the scene below; do not combine the sequence into one long video.' if coherent else 'Generate an independent result for this request. Do not reuse characters or context from previous conversations.')
        names={'character':'character identity','background':'background','scene':'scene and composition','first_frame':'starting frame','reference':'visual reference'}
        if refs:
            roles=r.reference_roles or ['reference']*len(refs)
            parts.append(('Use the reference images established at the beginning of this conversation: ' if coherent else 'Use ALL images attached to this message: ')+'; '.join(f'Image {i+1} / @Image{i+1}: {names[role]}' for i,role in enumerate(roles))+'. Use a starting frame only for that role; do not make a collage or slideshow from the references.')
        elif has_ref:parts.append('Use the attached image as a visual/character reference. Do not automatically treat it as the starting frame unless requested.')
        if coherent and r.continuity_notes:parts.append('Shared sequence rules: '+r.continuity_notes.strip())
        parts.append('Scene instructions:\n'+r.prompt.strip())
    if getattr(r,'reference_files',None):
        parts.append(('Tài liệu tham chiếu trong hội thoại: ' if vi else 'Reference documents in this conversation: ')+', '.join(x['name'] for x in r.reference_files)+('. Dùng nội dung liên quan để thực hiện mô tả cảnh.' if vi else '. Use relevant content to follow the scene instructions.'))
    if getattr(r,'resolution',None):parts.append(('Yêu cầu chất lượng: ' if vi else 'Quality requirements: ')+r.resolution)
    if r.extra:parts.append(r.extra)
    if kind == 'video' and getattr(r, 'videos', None):
        mode = getattr(r, 'video_mode', None)
        if mode == 'edit':
            parts.append('Edit @Video1, do not continue it. ' + ('Sửa video tham chiếu theo mô tả, không nối dài.' if vi else 'Edit the reference video as requested.'))
        elif mode == 'extend':
            parts.append('Continue seamlessly from the end of @Video1.')
        parts.append('@Video1: ' + ('video tham chiếu đầu tiên.' if vi else 'first reference video.'))
    return '\n\n'.join(parts)
