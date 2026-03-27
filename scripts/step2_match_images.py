"""Step 2: images/ 配下のファイルとCSVステム一覧を突合し、不足を特定する."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = BASE_DIR / "images"
STEMS_FILE = BASE_DIR / "data" / "processed" / "csv_image_stems.txt"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff", ".svg"}


def load_csv_stems() -> set[str]:
    """csv_image_stems.txt からステム一覧を読み込み."""
    if not STEMS_FILE.exists():
        raise FileNotFoundError(f"{STEMS_FILE} が見つかりません。先に Step 1 を実行してください。")
    with open(STEMS_FILE, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def scan_image_stems() -> dict[str, str]:
    """images/ 配下の画像ファイルをスキャンし、stem → 実ファイル名のマッピングを返す."""
    mapping: dict[str, str] = {}
    if not IMAGES_DIR.exists():
        print(f"⚠️  {IMAGES_DIR} が存在しません。imagesディレクトリに画像を配置してください。")
        return mapping
    for p in IMAGES_DIR.iterdir():
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS:
            mapping[p.stem] = p.name
    return mapping


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    csv_stems = load_csv_stems()
    image_map = scan_image_stems()
    image_stems = set(image_map.keys())

    matched = csv_stems & image_stems
    missing = csv_stems - image_stems
    extra = image_stems - csv_stems

    # missing_images.txt
    missing_path = OUTPUT_DIR / "missing_images.txt"
    with open(missing_path, "w", encoding="utf-8") as f:
        for s in sorted(missing):
            f.write(s + "\n")

    # match_report.md
    report_path = OUTPUT_DIR / "match_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 画像突合レポート\n\n")
        f.write(f"| 項目 | 件数 |\n")
        f.write(f"|------|------|\n")
        f.write(f"| CSVステム数 | {len(csv_stems)} |\n")
        f.write(f"| images/ ファイル数 | {len(image_stems)} |\n")
        f.write(f"| 一致 | {len(matched)} |\n")
        f.write(f"| **不足（CSVにあるが画像なし）** | **{len(missing)}** |\n")
        f.write(f"| 余剰（画像あるがCSVになし） | {len(extra)} |\n\n")

        if missing:
            f.write("## 不足ファイル一覧\n\n")
            for s in sorted(missing):
                f.write(f"- {s}\n")
            f.write("\n")

        if extra:
            f.write("## 余剰ファイル一覧\n\n")
            for s in sorted(extra):
                f.write(f"- {s} ({image_map[s]})\n")
            f.write("\n")

        if matched:
            f.write("## 一致ファイル一覧\n\n")
            f.write("| ステム | 実ファイル名 | 拡張子 |\n")
            f.write("|--------|-------------|--------|\n")
            for s in sorted(matched):
                fname = image_map[s]
                ext = Path(fname).suffix
                f.write(f"| {s} | {fname} | {ext} |\n")

    print(f"✅ Step 2 完了")
    print(f"   CSVステム: {len(csv_stems)}件")
    print(f"   images/: {len(image_stems)}件")
    print(f"   一致: {len(matched)}件")
    print(f"   不足: {len(missing)}件 → {missing_path}")
    print(f"   余剰: {len(extra)}件")
    print(f"   レポート: {report_path}")


if __name__ == "__main__":
    main()
