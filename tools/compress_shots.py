#!/usr/bin/env python3
"""压缩 shots/ 中的截图：JPEG 重新编码为 quality=85 / optimize / progressive。
仅当新文件小于原文件 90% 时才替换（幂等：已压缩过的文件再次运行会被跳过）。
用法：python3 tools/compress_shots.py [--dry-run] [--min-kb 30]"""
import io, os, sys
from PIL import Image

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)

QUALITY = 85
MIN_KB = 30
dry = '--dry-run' in sys.argv
if '--min-kb' in sys.argv:
    MIN_KB = int(sys.argv[sys.argv.index('--min-kb') + 1])


def compress(path):
    """返回压缩后的 JPEG bytes；不适合压缩（不够小/解码失败）返回 None。"""
    orig = open(path, 'rb').read()
    if len(orig) < MIN_KB * 1024:
        return None
    try:
        im = Image.open(io.BytesIO(orig))
        im.load()
    except Exception:
        return None
    if im.format != 'JPEG':
        return None
    if im.mode not in ('RGB', 'L'):
        im = im.convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=QUALITY, optimize=True, progressive=True)
    new = buf.getvalue()
    return new if len(new) < len(orig) * 0.9 else None


def main():
    files = sorted(f for f in os.listdir('shots') if f.lower().endswith(('.jpg', '.jpeg')))
    saved = 0
    count = 0
    for i, f in enumerate(files, 1):
        p = os.path.join('shots', f)
        old = os.path.getsize(p)
        new = compress(p)
        if new is not None:
            saved += old - len(new)
            count += 1
            print(f'{i}/{len(files)} {f} {old // 1024} -> {len(new) // 1024} KB')
            if not dry:
                with open(p, 'wb') as fh:
                    fh.write(new)
    print(f'压缩 {count} 张，节省 {saved / 1048576:.1f} MB（{"dry-run" if dry else "已写入"}）')


if __name__ == '__main__':
    main()
