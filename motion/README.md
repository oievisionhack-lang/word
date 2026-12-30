# CommunityCreate 12秒ブランド動画

| ファイル | 役割 |
|---|---|
| `dist/*_yoko.mp4` / `*_tate.mp4` / `*_seihoukei.mp4` | 完成動画（1920x1080 / 1080x1920 / 1080x1080） |
| `PROMPT.md` | 他の題材にも使える日本語の統合プロンプト |
| `timeline.json` | 尺・拍・文言の正本 |
| `look.json` | 色・書体・ロゴ |
| `scene.js` / `audio.py` | 絵と音の本体 |

## 絵コンテ（30fps、360フレーム）

| フレーム | 文言 | 絵 | 音 |
|---|---|---|---|
| 0–59 | 情報をつなぎ、 | 散らばった粒がつながり球になる | 和音が立ち上がる |
| 60–119 | 見つかる。／SEO対策 | 虫めがね、検索窓に入力 | 着地音、入力音 |
| 120–179 | 伝わる。／AIO対策 | 吹き出し、公式情報3項目を確認 | 確認音 |
| 180–239 | 仕事が進む。／AI導入支援 | 流れる矢印、AIと人の分担 | 札の音 |
| 240–359 | AIで、事業の可能性を動かす。 | 緑の円から白く開き、波とロゴ | 低い着地音と余韻 |

## 作り直す

```bash
mkdir -p out && python3 audio.py out/audio.wav
node render.js still 1920x1080 100,335
node render.js video 1920x1080 dist/communitycreate_12s_yoko.mp4
```

必要なもの：Node.js、Playwright（Chromium）、ffmpeg、Python 3 と numpy。
文言に新しい漢字を足したときは、`npm pack` で取得した Fontsource を展開し、`python3 build_fonts.py 展開先` を実行する。

## 素材の出どころ

- 文言・色・ロゴ：https://community-create.co.jp/ （2026-12-30 確認）
- フォント：Zen Kaku Gothic New、JetBrains Mono（SIL Open Font License 1.1、`fonts/` に全文）
- 絵と音：すべてコードで生成。外部の映像・音源・動画生成AIは不使用
