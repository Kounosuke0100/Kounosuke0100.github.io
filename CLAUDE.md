# このリポジトリでの作業ルール

- デザインの正は Figma（https://www.figma.com/design/2VigpDHqAEGihTgF6ei4Oa）。見た目の変更は Figma の変数・部品を確認してから CSS に反映する。
- `assets/css/style.css` の `:root` のカスタムプロパティは Figma の変数（Color / Size コレクション）と 1:1 で対応する。値を変えるときは両方をそろえ、新しい色・角丸は直書きせず変数を足す。
- HTML は `tools/build.py` で生成する。`index.html` / `works/*.html` を直接編集しない。CSS を変えたら `python3 tools/build.py` でキャッシュ番号を更新する。
- 詳細は README の「デザインシステム」を参照。
