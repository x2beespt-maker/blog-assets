"""queue/*.json 요청을 처리합니다.

요청 파일 형식:
{
  "record": "recXXXXXXXXXXXXXX",          # 선택: 에어테이블 레코드 ID
  "items": [
    {"n": 0, "url": "https://...", "path": "2026-12/detail-page/01-mobile-product-detail-page.jpg", "alt": "선택"}
  ]
}

결과는 results/<요청 파일 이름>.json 에 남고, 요청 파일은 지워집니다.
같은 경로에 이미 파일이 있으면 덮어쓰지 않고 오류로 남깁니다(발행된 글의 이미지가 바뀌지 않게).
"""
import io
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image

MAX_W = 1200
MAX_BYTES = 300 * 1024
REPO = os.environ.get("GITHUB_REPOSITORY", "x2beespt-maker/blog-assets")
CDN = f"https://cdn.jsdelivr.net/gh/{REPO}@main/"
# 번호 뒤에 대체 텍스트를 줄인 영문 설명 2~8단어를 하이픈으로 붙인다(예: 01-mobile-product-detail-page.jpg)
PATH_RE = re.compile(r"^[0-9]{4}-[0-9]{2}/[a-z0-9-]+/[0-9]{2}(-[a-z0-9]+){2,8}\.jpg$")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "blog-assets-ingest"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def shrink(data: bytes):
    im = Image.open(io.BytesIO(data))
    im = im.convert("RGB")
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    for q in (88, 84, 80, 76, 72, 68, 64, 60):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= MAX_BYTES:
            return buf.getvalue(), im.width, im.height, q
    raise ValueError(f"could not get under {MAX_BYTES} bytes")


def main() -> int:
    queue = sorted(Path("queue").glob("*.json"))
    if not queue:
        print("queue empty")
        return 0
    Path("results").mkdir(exist_ok=True)
    for qf in queue:
        req = json.loads(qf.read_text(encoding="utf-8"))
        out = {"request": qf.name, "record": req.get("record", ""), "items": []}
        for it in req.get("items", []):
            row = {"n": it.get("n"), "path": it.get("path")}
            try:
                path = it["path"]
                if not PATH_RE.match(path):
                    raise ValueError("path must look like YYYY-MM/slug/NN-english-words.jpg")
                dest = Path(path)
                if dest.exists():
                    raise FileExistsError("already exists, not overwritten")
                jpg, w, h, q = shrink(fetch(it["url"]))
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(jpg)
                row.update(ok=True, url=CDN + path, width=w, height=h,
                           bytes=len(jpg), quality=q,
                           line=f"{it.get('n')} | {CDN + path} | {w}x{h}")
            except Exception as e:  # noqa: BLE001
                row.update(ok=False, error=f"{type(e).__name__}: {e}")
            out["items"].append(row)
            print(json.dumps(row, ensure_ascii=False))
        (Path("results") / qf.name).write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        qf.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
