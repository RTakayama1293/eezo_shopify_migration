# CLAUDE.md - EEZO Shopify画像移行プロジェクト

## プロジェクト概要

- **目的**: CS-Cart → Shopify移行に伴い、商品画像のURL整合とフォーマット統一を行う
- **組織**: 新日本海商事（北海道食材専門商社）のECサイト「EEZO」
- **成果物**: Shopify上の画像URLが正しく反映された商品CSVファイル

---

## ワークフロー（5ステップ）

### Step 1: CSVからファイル名ステム抽出
- `data/raw/shopify_products.csv` の `Product image URL` 列を読み取り
- URLからファイル名を取得し、拡張子を除いたステム一覧を生成
- 出力: `data/processed/csv_image_stems.txt`

### Step 2: リポジトリ画像との突合
- `images/` 配下の画像ファイル名からステムを取得
- CSVのステム一覧と比較し、不足ファイルを特定
- 出力: `data/processed/missing_images.txt`, `data/processed/match_report.md`

### Step 3: webp変換
- `images/` 配下のwebp以外の画像（jpg, png等）をwebpに変換
- 変換後ファイルは `outputs/webp/` に出力
- 元ファイルは変更しない
- 出力: `outputs/webp/*.webp`

### Step 4: （手動）Shopifyアップロード
- `outputs/webp/` のファイルをShopify管理画面からアップロード

### Step 5: Shopify GraphQL APIでURL取得・CSV更新
- Admin GraphQL API で files クエリ実行
- 取得したURLとCSVのファイル名ステムを突合
- `Product image URL` 列を Shopify の実URLに差し替え
- 出力: `outputs/shopify_products_final.csv`

---

## Critical Rules

- `data/raw/` のファイルは **絶対に編集しない**
- 画像ファイル突合は **拡張子を無視してステム（ファイル名本体）で比較** する
- APIキー・トークンは **絶対にコードにハードコードしない**（環境変数 `SHOPIFY_ACCESS_TOKEN` と `SHOPIFY_STORE_URL` を使用）
- webp変換の元ファイルは残す（上書き禁止）

---

## ディレクトリ構成

```
eezo-shopify-migration/
├── CLAUDE.md                       # このファイル
├── README.md
├── requirements.txt
├── .gitignore
├── .claude/
│   └── settings.json
│
├── data/
│   ├── raw/                        # 元データ（編集禁止）
│   │   └── shopify_products.csv    # Shopifyフォーマット商品CSV
│   └── processed/                  # 中間成果物
│       ├── csv_image_stems.txt
│       ├── missing_images.txt
│       └── match_report.md
│
├── images/                         # 手持ち画像をここに配置
│   └── (*.jpg, *.png, *.webp ...)
│
├── scripts/
│   ├── step1_extract_stems.py      # Step1: ステム抽出
│   ├── step2_match_images.py       # Step2: 突合チェック
│   ├── step3_convert_webp.py       # Step3: webp変換
│   └── step5_fetch_and_update.py   # Step5: API取得＆CSV更新
│
└── outputs/
    ├── webp/                       # webp変換済みファイル
    └── shopify_products_final.csv  # 最終CSV
```

---

## Available Commands

| キーワード | 内容 |
|-----------|------|
| `ステム抽出` | Step1 実行 |
| `突合チェック` | Step2 実行 |
| `webp変換` | Step3 実行 |
| `URL取得` | Step5 実行（要: 環境変数セット済み） |
| `全ステップ実行` | Step1→2→3 を順番に実行 |

---

## 技術スタック

- Python 3.x
- Pillow（webp変換）
- requests（Shopify API）
- csv, os, urllib（標準ライブラリ）

---

## 環境変数（Step5用）

```bash
export SHOPIFY_ACCESS_TOKEN="shpat_xxxxx"
export SHOPIFY_STORE_URL="your-store.myshopify.com"
```
