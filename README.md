# EEZO Shopify 画像移行

CS-Cart → Shopify移行に伴う商品画像のURL整合・フォーマット統一プロジェクト。

## セットアップ

```bash
pip install -r requirements.txt
```

## 使い方

### Step 1: CSVからファイル名ステム抽出
```bash
python scripts/step1_extract_stems.py
```

### Step 2: 手持ち画像との突合チェック
`images/` に画像を配置してから実行:
```bash
python scripts/step2_match_images.py
```

### Step 3: webp変換
```bash
python scripts/step3_convert_webp.py
```

### Step 4: （手動）Shopifyへアップロード
`outputs/webp/` のファイルをShopify管理画面からアップロード。

### Step 5: Shopify APIでURL取得＆CSV更新
```bash
export SHOPIFY_ACCESS_TOKEN="shpat_xxxxx"
export SHOPIFY_STORE_URL="your-store.myshopify.com"
python scripts/step5_fetch_and_update.py
```
