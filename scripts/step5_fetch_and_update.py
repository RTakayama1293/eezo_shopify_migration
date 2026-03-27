"""Step 5: Shopify Admin GraphQL APIでファイルURLを取得し、CSVのProduct image URLを差し替える."""

import csv
import json
import os
from pathlib import Path
from urllib.parse import urlparse, unquote

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = BASE_DIR / "data" / "raw" / "shopify_products.csv"
OUTPUT_CSV = BASE_DIR / "outputs" / "shopify_products_final.csv"

# 環境変数から取得（ハードコード禁止）
SHOPIFY_ACCESS_TOKEN = os.environ.get("SHOPIFY_ACCESS_TOKEN", "")
SHOPIFY_STORE_URL = os.environ.get("SHOPIFY_STORE_URL", "")

GRAPHQL_QUERY = """
{
  files(first: 250, after: CURSOR) {
    edges {
      node {
        ... on MediaImage {
          image {
            url
            altText
          }
        }
      }
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
"""


def fetch_all_files() -> list[dict]:
    """ページネーションで全ファイルURLを取得."""
    if not SHOPIFY_ACCESS_TOKEN or not SHOPIFY_STORE_URL:
        raise EnvironmentError(
            "環境変数 SHOPIFY_ACCESS_TOKEN と SHOPIFY_STORE_URL を設定してください。\n"
            "  export SHOPIFY_ACCESS_TOKEN='shpat_xxxxx'\n"
            "  export SHOPIFY_STORE_URL='your-store.myshopify.com'"
        )

    endpoint = f"https://{SHOPIFY_STORE_URL}/admin/api/2024-01/graphql.json"
    headers = {
        "Content-Type": "application/json",
        "X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN,
    }

    all_files: list[dict] = []
    cursor = "null"
    page = 0

    while True:
        page += 1
        query = GRAPHQL_QUERY.replace("CURSOR", cursor)
        resp = requests.post(endpoint, headers=headers, json={"query": query})
        resp.raise_for_status()
        data = resp.json()

        if "errors" in data:
            raise RuntimeError(f"GraphQLエラー: {data['errors']}")

        files_data = data.get("data", {}).get("files", {})
        edges = files_data.get("edges", [])

        for edge in edges:
            node = edge.get("node", {})
            image = node.get("image")
            if image and image.get("url"):
                all_files.append(image)

        page_info = files_data.get("pageInfo", {})
        print(f"  ページ {page}: {len(edges)}件取得 (累計: {len(all_files)}件)")

        if page_info.get("hasNextPage"):
            cursor = f'"{page_info["endCursor"]}"'
        else:
            break

    return all_files


def build_shopify_url_map(files: list[dict]) -> dict[str, str]:
    """Shopifyファイル一覧から stem → URL のマッピングを構築."""
    url_map: dict[str, str] = {}
    for f in files:
        url = f["url"]
        parsed = urlparse(url)
        filename = unquote(os.path.basename(parsed.path))
        # Shopify CDNはクエリパラメータ付きの場合があるので、?以前を取得
        filename = filename.split("?")[0]
        stem = Path(filename).stem
        url_map[stem] = url
    return url_map


def extract_stem_from_url(url: str) -> str:
    """CSVのURLからステムを取得."""
    parsed = urlparse(url)
    filename = unquote(os.path.basename(parsed.path))
    return Path(filename).stem


def main() -> None:
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    print("📡 Shopify APIからファイル一覧を取得中...")
    files = fetch_all_files()
    print(f"   取得完了: {len(files)}件\n")

    shopify_map = build_shopify_url_map(files)

    # CSVを読み込み、URLを差し替え
    with open(RAW_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    updated = 0
    not_found = 0

    for row in rows:
        old_url = row.get("Product image URL", "")
        if not old_url.strip():
            continue

        stem = extract_stem_from_url(old_url)
        if stem in shopify_map:
            row["Product image URL"] = shopify_map[stem]
            updated += 1
        else:
            not_found += 1
            print(f"  ⚠️  未一致: {stem} (元URL: {old_url[:80]}...)")

    with open(OUTPUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # マッピング結果もJSONで保存（デバッグ用）
    map_path = BASE_DIR / "data" / "processed" / "shopify_url_map.json"
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump(shopify_map, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Step 5 完了")
    print(f"   URL更新: {updated}件")
    print(f"   未一致: {not_found}件")
    print(f"   出力CSV: {OUTPUT_CSV}")
    print(f"   URLマップ: {map_path}")


if __name__ == "__main__":
    main()
