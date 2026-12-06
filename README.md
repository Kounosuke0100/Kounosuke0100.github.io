# Portfolio

GitHub Pages で公開しているポートフォリオサイト（ビルド不要の静的 HTML）。

## 更新のしかた

- 文章・画面の一覧は `tools/content.py`。書き換えたら `python3 tools/build.py` で `index.html` と `works/*.html` を作り直す。
- スクリーンショットを差し替えるときは、`<フォルダ>/<worknote|tetra|qbox|ticket>/<画面>.png` を用意して
  `python3 tools/images.py <フォルダ>` を実行する（WebP に変換し `assets/img/manifest.json` を更新）。
- 案内役のイラスト（人物・カワウソ・ペンギン）は、線画シートを `<フォルダ>/{portrait,emotions,more,otter,penguin}.jpg` に置いて
  `python3 tools/guides.py <フォルダ>` で1体ずつ切り出す（`assets/img/guide/`）。どこに誰を立たせるかは `tools/build.py` の `guide(...)` と `CASE_GUIDES`。

掲載しているスクリーンショットは、各アプリを手元で起動し架空のダミーデータで撮影したもの。
