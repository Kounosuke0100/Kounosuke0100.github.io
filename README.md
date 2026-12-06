# Portfolio

GitHub Pages で公開しているポートフォリオサイト（ビルド不要の静的 HTML）。

## 更新のしかた

- 文章・画面の一覧は `tools/content.py`。書き換えたら `python3 tools/build.py` で `index.html` と `works/*.html` を作り直す。
- スクリーンショットを差し替えるときは、`<フォルダ>/<worknote|tetra|qbox|ticket>/<画面>.png` を用意して
  `python3 tools/images.py <フォルダ>` を実行する（WebP に変換し `assets/img/manifest.json` を更新）。
- 案内役のイラスト（人物・カワウソ・ペンギン）は、線画シートを `<フォルダ>/{portrait,emotions,more,otter,penguin}.jpg` に置いて
  `python3 tools/guides.py <フォルダ>` で1体ずつ切り出す（`assets/img/guide/`）。どこに誰を立たせるかは `tools/build.py` の `guide(...)` と `CASE_GUIDES`。

掲載しているスクリーンショットは、各アプリを手元で起動し架空のダミーデータで撮影したもの。

## デザインシステム（Figma が起点）

デザインの正は Figma ファイル「Portfolio Design System — 手描きの開発ノート」に置く。
https://www.figma.com/design/2VigpDHqAEGihTgF6ei4Oa

- **Cover**：ファイルの使い方と更新の流れ
- **Foundations**：色・書体・影・角丸・余白の見本
- **Components**：Button / Tag / Pill / Nav Tab / Sticky Note / Tape / Polaroid / Section Head / Work Card / Pager Link / Day Card
- **Reference / Top page**：現在のトップページの取り込み（改修案はここで作る）

### 変数と CSS の対応

Figma の変数には Web のコード構文を設定してあり、Dev Mode で `var(--…)` がそのまま出る。
`assets/css/style.css` の `:root` にある同名のカスタムプロパティと 1:1 で対応する。

| Figma コレクション | 例 | CSS |
| --- | --- | --- |
| Color | `color/bg/paper`、`color/text/accent`、`color/note/yellow` | `--paper`、`--tomato-text`、`--note-yellow` |
| Size | `radius/pill`、`space/lg`、`border/default` | `--radius-pill`、`--space-lg`、`--border` |
| Text styles | `Heading/H2 Section`、`Hand/Default` など | `h2`、`.hand` など（各スタイルの説明欄に対応セレクタ） |
| Effect styles | `Shadow/Hard L`、`Shadow/Note` など | `box-shadow` の値（説明欄に対応セレクタ） |

`Primitives` コレクションは生の色（非公開スコープ）。`Color` はそれを参照する意味づけの層。

### 更新の流れ

1. Figma で変数・部品・Reference のページを直す（新しい色や値は、まず変数として追加する）。
2. 変更した Figma のフレーム／部品のリンクを Claude に渡し、`style.css`（必要なら `tools/content.py` / `tools/build.py`）に反映してもらう。
3. `python3 tools/build.py` で HTML を作り直し、ブラウザで確認して PR を出す。

コード側で先に値を変えた場合は、Figma の変数も同じ値に直して両者をそろえる。
