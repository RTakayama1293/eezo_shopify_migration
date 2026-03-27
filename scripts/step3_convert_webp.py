"""Step 3: images/ 配下のwebp以外の画像をwebpに変換する."""

from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = BASE_DIR / "images"
OUTPUT_DIR = BASE_DIR / "outputs" / "webp"

CONVERT_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".gif"}
WEBP_QUALITY = 85


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not IMAGES_DIR.exists():
        print("⚠️  images/ ディレクトリが見つかりません。")
        return

    converted = 0
    already_webp = 0
    skipped = 0

    for p in sorted(IMAGES_DIR.iterdir()):
        if not p.is_file():
            continue

        ext = p.suffix.lower()

        # 既にwebpならそのままコピー
        if ext == ".webp":
            out = OUTPUT_DIR / p.name
            if not out.exists():
                import shutil
                shutil.copy2(p, out)
            already_webp += 1
            continue

        # 変換対象外はスキップ
        if ext not in CONVERT_EXTENSIONS:
            skipped += 1
            continue

        # webpに変換
        out = OUTPUT_DIR / (p.stem + ".webp")
        try:
            with Image.open(p) as img:
                # RGBA → RGB (webp supports RGBA but safer for compatibility)
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGBA")
                img.save(out, "WEBP", quality=WEBP_QUALITY)
            converted += 1
            print(f"  変換: {p.name} → {out.name}")
        except Exception as e:
            print(f"  ❌ エラー: {p.name} - {e}")
            skipped += 1

    print(f"\n✅ Step 3 完了")
    print(f"   変換: {converted}件")
    print(f"   既にwebp: {already_webp}件")
    print(f"   スキップ: {skipped}件")
    print(f"   出力先: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
