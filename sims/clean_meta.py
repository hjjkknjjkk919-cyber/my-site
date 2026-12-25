"""Готовые файлы — без метаданных, ВСЕГДА, перед каждой отправкой (приказ пользователя 25.12.2026: «метаданные у всего убирай»).

python3 clean_meta.py готовый.mp4 чистый.mp4   картинка и звук те же до бита, ничего не пересжимается
python3 clean_meta.py обложка.jpg чистая.jpg   те же точки, без EXIF, XMP, комментариев и текстовых блоков
python3 clean_meta.py --check файл …           ничего не меняет; ошибка, если что-то осталось

Где они прячутся в видео: теги файла и дорожек (encoder), имена обработчиков, главы, строка настроек x264 в первом кадре каждого куска (SEI), подпись кодека внутри звука (Lavc раз в 256 блоков)."""
import json, mmap, re, struct, subprocess, sys
from pathlib import Path

NO_META = ["-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-bsf:v", "filter_units=remove_types=6", "-empty_hdlr_name", "1"]      # в конец команды ffmpeg, которая пишет mp4
TRACE = re.compile(rb"Lav[fc]\d\d\.|x264 - core|x265 \(build|VideoHandler|SoundHandler|<\?xpacket|Exif\x00\x00|c2pa\.(?:claim|assert|signat)|jumbf")
MARK = re.compile(rb"[\x01-\x1f]Lavc[\d.]* lib\w+|Lavc\d\d\.\d+\.\d+")       # имя кодека в описании видеодорожки (вместе с байтом длины) | подпись внутри звука
PLAIN = {"major_brand", "minor_version", "compatible_brands", "vendor_id"}       # это устройство файла, а не метаданные


def probe(f): return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-show_chapters", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)


def hush(f):
    """То, что ffmpeg вписывает сам, как его ни проси: затираем нулями на месте. Подпись в звуке лежит в пустом заполнителе блока, плеер его пропускает, поэтому ни звук, ни картинка не меняются."""
    with open(f, "r+b") as h, mmap.mmap(h.fileno(), 0) as m:
        for a, b in [x.span() for x in MARK.finditer(m)]: m[a:b] = bytes(b - a)


def video(src, dst):
    v = [q["codec_name"] for q in probe(src)["streams"] if q["codec_type"] == "video"]; assert v == ["h264"], f"{src}: видео {v}, а строку настроек умеем вырезать только из h264"      # в других кодеках «тип 6» — это сама картинка
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-map", "0:v", "-map", "0:a?", "-c", "copy", *NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", str(dst)], check=True); hush(dst)


def jpeg(b):
    """Точки не пересжимаются: выкидываем только служебные куски. APP0 (JFIF) и APP14 (как считать цвет) нужны для показа."""
    o, i = [b[:2]], 2
    while b[i] == 0xFF and b[i + 1] != 0xDA:
        n = struct.unpack(">H", b[i + 2:i + 4])[0] + 2; t = b[i + 1]
        if not (0xE1 <= t <= 0xEF and t != 0xEE or t == 0xFE): o.append(b[i:i + n])
        i += n
    return b"".join(o) + b[i:]


def png(b):
    o, i = [b[:8]], 8
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0] + 12
        if b[i + 4:i + 8] not in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"): o.append(b[i:i + n])
        i += n
    return b"".join(o)


def left(f):
    """Что осталось. Пустой список — файл чистый."""
    f = Path(f); o = []
    if f.suffix.lower() in (".jpg", ".jpeg", ".png"): b = f.read_bytes(); return [] if (jpeg if b[:2] == b"\xff\xd8" else png)(b) == b else ["служебные куски картинки"]
    q = probe(f)
    for x in [q["format"], *q["streams"], *q["chapters"]]: o += [f"{k}={v}" for k, v in x.get("tags", {}).items() if k not in PLAIN and v and (k, v) != ("language", "und")]
    with open(f, "rb") as h, mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ) as m: s = {x.group().decode("latin1") for x in TRACE.finditer(m)}
    return o + sorted(s)


def check(f):
    q = left(f); assert not q, f"{f}: остались метаданные — {q[:6]}"; print(f"{Path(f).name}: метаданных нет", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--check": [check(f) for f in a[1:]]
    else:
        if Path(a[0]).suffix.lower() in (".jpg", ".jpeg", ".png"): b = Path(a[0]).read_bytes(); Path(a[1]).write_bytes((jpeg if b[:2] == b"\xff\xd8" else png)(b))
        else: video(*a)
        check(a[1])
