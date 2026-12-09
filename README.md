# blog-assets

X2BEE 블로그 본문 이미지 저장소입니다. 본문 HTML에는 jsDelivr 주소로 들어갑니다.

- 주소 형식: `https://cdn.jsdelivr.net/gh/x2beespt-maker/blog-assets@main/<경로>`
- 경로 형식: `연-월/글 식별자/번호-영문 설명.jpg` (예: `2026-12/detail-page/04-mobile-shopping-product-detail-page.jpg`). 영문 설명은 그 이미지의 대체 텍스트를 줄여 2~8단어로 쓰고, 대표 키워드가 있으면 넣습니다. 영문 소문자·숫자·하이픈만 씁니다(한글 파일명은 주소에서 %EC… 형태로 바뀌어 길고 깨지기 쉬움).
- 이미 올린 파일은 덮어쓰지 않고, 저장소 이름과 경로도 바꾸지 않습니다. 바꾸면 발행된 글의 이미지가 깨집니다.

## 올리는 방법

`queue/` 폴더에 요청 파일(JSON)을 커밋하면 GitHub Actions(`Ingest blog images`)가 실행됩니다.

```json
{
  "record": "recndvd1haenf1D0Z",
  "items": [
    {"n": 0, "url": "https://이미지 주소", "path": "2026-12/detail-page/01-mobile-product-detail-page.jpg"}
  ]
}
```

Actions가 이미지를 내려받아 가로 1200px, 장당 300KB 이하 JPG로 줄여 저장하고, `results/`에 주소와 크기를 남깁니다. 결과의 `line` 값(`번호 | 주소 | 가로x세로`)을 에어테이블 '본문 이미지 URL' 칸에 그대로 넣으면 됩니다.

원본 이미지는 Figma '[2026] 콘텐츠 아카이빙' 파일의 '블로그_X2BEE' 페이지에 글마다 프레임으로 보관합니다.
