"""Step 1: CSVのProduct image URLからファイル名ステム（拡張子なし）を抽出する."""

import csv
import os
from urllib.parse import urlparse, unquote
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = BASE_DIR / "data" / "raw" / "shopify_products.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"


def extract_stem_from_url(url: str) -> str | None:
    """URLからファイル名のステム（拡張子なし）を取得."""
    if not url.strip():
        return None
    parsed = urlparse(url)
    filename = unquote(os.path.basename(parsed.path))
    stem = Path(filename).stem
    return stem if stem else None


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "csv_image_stems.txt"

    stems: list[str] = []
    skipped = 0

    with open(RAW_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            url = row.get("Product image URL", "")
            stem = extract_stem_from_url(url)
            if stem:
                stems.append(stem)
            else:
                skipped += 1

    unique_stems = sorted(set(stems))

    with open(output_path, "w", encoding="utf-8") as f:
        for s in unique_stems:
            f.write(s + "\n")

    print(f"✅ Step 1 完了")
    print(f"   URL総数: {len(stems) + skipped}")
    print(f"   ステム抽出: {len(stems)}件 (ユニーク: {len(unique_stems)}件)")
    print(f"   スキップ (URL空): {skipped}件")
    print(f"   出力: {output_path}")


if __name__ == "__main__":
    main()
