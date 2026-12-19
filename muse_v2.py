import re

VIDEO_MIN_SECONDS, VIDEO_MAX_SECONDS = 4, 30

VIDEO_RATIOS = {"21:9": 21 / 9, "16:9": 16 / 9, "4:3": 4 / 3, "1:1": 1.0, "3:4": 3 / 4, "9:16": 9 / 16}

_RATIO_WORDS = {
    "9:16": ("9:16", "9/16", "portrait", "vertical", "竖屏"),
    "16:9": ("16:9", "16/9", "landscape", "horizontal", "横屏"),
    "21:9": ("21:9", "21/9", "ultrawide", "ultra-wide", "cinema", "超宽"),
    "1:1": ("1:1", "1/1", "square", "正方形", "方形"),
    "4:3": ("4:3", "4/3"),
    "3:4": ("3:4", "3/4"),
}

def video_ratio(aspect_ratio: str | None, size: str | None) -> str | None:
    """把 aspect_ratio / size 归到 Muse Video 2 支持的 6 种画幅；WxH 尺寸按最接近的比例；认不出返回 None。"""
    for text in ((aspect_ratio or "").strip().lower(), (size or "").strip().lower()):
        if not text:
            continue
        for ratio in ("21:9", "16:9", "9:16", "4:3", "3:4", "1:1"):
            if any(word in text for word in _RATIO_WORDS[ratio]):
                return ratio
        m = re.match(r"^(\d+(?:\.\d+)?)\s*[x×*:/]\s*(\d+(?:\.\d+)?)$", text)
        if m and float(m.group(2)) > 0:
            value = float(m.group(1)) / float(m.group(2))
            return min(VIDEO_RATIOS, key=lambda k: abs(VIDEO_RATIOS[k] - value))
    return None

def video_seconds(duration: int | None) -> int:
    """时长收紧到 Muse Video 2 的 4–30 秒（不填默认 6 秒）。"""
    try:
        value = int(duration) if duration else 6
    except (TypeError, ValueError):
        value = 6
    return max(VIDEO_MIN_SECONDS, min(VIDEO_MAX_SECONDS, value))
