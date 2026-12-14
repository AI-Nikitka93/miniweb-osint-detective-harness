"""Calibrated OpenCV portrait matcher, repost comparator, and social date scanner."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import tempfile
import urllib.parse

import cv2
import numpy as np
from PIL import Image, ImageDraw

from tools.miniweb_client import MiniWebClient


DEFAULT_SCALES = (0.85, 0.95, 1.05, 1.15, 1.28, 1.42)
WIDE_SCALES = (0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.05, 1.15, 1.28, 1.42)
SOCIAL_ORIGINS = (
    "http://krug-druzei.hahaton.cloudpark.site",
    "http://okoshko.hahaton.cloudpark.site",
    "http://druzia-riadom.hahaton.cloudpark.site",
)


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def extract_face_template(
    avatar_path: str | Path,
    crop_box: tuple[int, int, int, int] = (65, 170, 105, 225),
) -> np.ndarray:
    """Load a portrait image and return its inner-face template crop (y1:y2, x1:x2)."""
    img = cv2.imread(str(avatar_path))
    if img is None:
        raise FileNotFoundError(f"Could not read avatar image: {avatar_path}")
    h, w = img.shape[:2]
    y1, y2, x1, x2 = crop_box
    if y2 > h or x2 > w:
        # Scale proportionally if portrait dimensions differ from 320x320.
        y1, y2 = int(h * 0.20), int(h * 0.55)
        x1, x2 = int(w * 0.30), int(w * 0.70)
    return img[y1:y2, x1:x2]


def match_template_multiscale(
    template: np.ndarray,
    scene_path: str | Path,
    scales: tuple[float, ...] = DEFAULT_SCALES,
) -> float:
    """Compute max normalized cross-correlation across foreground scales."""
    scene = cv2.imread(str(scene_path))
    if scene is None:
        return -1.0
    sh, sw = scene.shape[:2]
    th, tw = template.shape[:2]
    best = -1.0
    for sc in scales:
        nh, nw = int(th * sc), int(tw * sc)
        if nh < 18 or nw < 18 or nh >= sh or nw >= sw:
            continue
        resized = cv2.resize(template, (nw, nh))
        score = float(cv2.matchTemplate(scene, resized, cv2.TM_CCOEFF_NORMED).max())
        if score > best:
            best = score
    return best


def compare_images(path_a: str | Path, path_b: str | Path) -> dict[str, float]:
    """Compare two images of same scene (e.g. reposted photo) via MAE and NCC."""
    a = cv2.imread(str(path_a))
    b = cv2.imread(str(path_b))
    if a is None or b is None:
        raise FileNotFoundError(f"Unable to load both images: {path_a}, {path_b}")
    if a.shape != b.shape:
        b = cv2.resize(b, (a.shape[1], a.shape[0]))
    mae = float(np.abs(a.astype(np.float64) - b.astype(np.float64)).mean())
    ncc = float(cv2.matchTemplate(b, a, cv2.TM_CCOEFF_NORMED).max())
    return {"mae": mae, "ncc": ncc, "width": float(a.shape[1]), "height": float(a.shape[0])}


def build_contact_sheet(
    image_paths: list[str | Path],
    labels: list[str],
    out_path: str | Path,
    cols: int = 2,
    cell_size: tuple[int, int] = (480, 360),
) -> Path:
    """Stitch candidate images with text captions into a single review sheet."""
    if not image_paths:
        raise ValueError("No images provided for contact sheet")
    cw, ch = cell_size
    rows = (len(image_paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (img_path, label) in enumerate(zip(image_paths, labels)):
        im = Image.open(img_path).convert("RGB")
        im.thumbnail((cw - 12, ch - 32))
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * cw + 6, r * ch + 26))
        draw.text((c * cw + 8, r * ch + 5), label[:68], fill=(0, 0, 0))

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target, quality=92)
    return target


def scan_social_date(
    client: MiniWebClient,
    social_origin: str,
    date_iso: str,
    avatar_path: str | Path,
    threshold: float = 0.72,
    out_sheet: str | Path | None = None,
) -> list[dict[str, object]]:
    """Scan all posts on /den/YYYY-MM-DD/ of one or all ('all') social networks."""
    origins = (
        list(SOCIAL_ORIGINS)
        if social_origin.strip().lower() == "all"
        else [social_origin.rstrip("/")]
    )
    tpl = extract_face_template(avatar_path)

    # Collect all post links across paginated /den/YYYY-MM-DD/ pages.
    post_urls: list[str] = []
    seen_posts: set[str] = set()
    for origin in origins:
        for page in range(1, 20):
            day_url = (
                f"{origin}/den/{date_iso}/"
                if page == 1
                else f"{origin}/den/{date_iso}/page/{page}/"
            )
            status, day_html = client.fetch_html(day_url)
            if status != 200:
                break
            for rel in re.findall(r'href="(/id\d+/\d+/)"', day_html):
                full = urllib.parse.urljoin(origin, rel)
                if full not in seen_posts:
                    seen_posts.add(full)
                    post_urls.append(full)
            if f"/page/{page + 1}/" not in day_html:
                break

    hits: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        def _check_post(post_url: str) -> list[dict[str, object]]:
            info = client.extract_page(post_url)
            found: list[dict[str, object]] = []
            for idx, img_url in enumerate(info["images"]):  # type: ignore[arg-type]
                fname = tmp / f"{abs(hash(img_url))}_{idx}.jpg"
                client.download_image(str(img_url), fname)
                score = match_template_multiscale(tpl, fname, scales=DEFAULT_SCALES)
                if score >= threshold:
                    found.append(
                        {
                            "score": round(score, 4),
                            "post_url": post_url,
                            "image_url": str(img_url),
                            "title": info.get("title", ""),
                            "text": info.get("text", ""),
                            "local_bytes": fname.read_bytes(),
                        }
                    )
            return found

        with ThreadPoolExecutor(max_workers=client.max_workers) as pool:
            for sub in pool.map(_check_post, post_urls):
                hits.extend(sub)

        hits.sort(key=lambda x: float(x["score"]), reverse=True)
        if out_sheet and hits:
            img_paths: list[Path] = []
            labels: list[str] = []
            for idx, item in enumerate(hits):
                p = tmp / f"hit_{idx}.jpg"
                p.write_bytes(item.pop("local_bytes"))  # type: ignore[arg-type]
                img_paths.append(p)
                labels.append(f"{item['score']:.3f} | {item['post_url']}")
            build_contact_sheet(img_paths, labels, out_sheet)
        else:
            for item in hits:
                item.pop("local_bytes", None)
    return hits


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for portrait matching, repost comparison, and social date scans."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Calibrated Face & Image Matcher CLI")
    parser.add_argument("--token", help="Bearer token (defaults to MINIW_API_KEY env var)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_match = sub.add_parser("match", help="Score a reference portrait against candidate images")
    p_match.add_argument("avatar", help="Reference portrait path (320x320 or similar)")
    p_match.add_argument("images", nargs="+", help="Target image paths")
    p_match.add_argument("--wide-scales", action="store_true", help="Include smaller distant scales")

    p_cmp = sub.add_parser("compare", help="Compare two images (detect reposts / twins)")
    p_cmp.add_argument("image_a")
    p_cmp.add_argument("image_b")

    p_sheet = sub.add_parser("sheet", help="Create labeled contact sheet from images")
    p_sheet.add_argument("out_path")
    p_sheet.add_argument("images", nargs="+")
    p_sheet.add_argument("--cols", type=int, default=2)

    p_scan = sub.add_parser("scan-date", help="Scan all posts on a social network date for a face")
    p_scan.add_argument("social_origin", help="'all' or e.g. http://okoshko.hahaton.cloudpark.site")
    p_scan.add_argument("date_iso", help="YYYY-MM-DD")
    p_scan.add_argument("avatar", help="Reference portrait image path")
    p_scan.add_argument("--threshold", type=float, default=0.72)
    p_scan.add_argument("--out-sheet", help="Optional contact sheet output path")

    args = parser.parse_args(argv)

    if args.cmd == "match":
        tpl = extract_face_template(args.avatar)
        scales = WIDE_SCALES if args.wide_scales else DEFAULT_SCALES
        for p in args.images:
            sc = match_template_multiscale(tpl, p, scales=scales)
            print(f"{sc:.4f} | {p}")
        return 0

    if args.cmd == "compare":
        res = compare_images(args.image_a, args.image_b)
        print(f"MAE={res['mae']:.2f} NCC={res['ncc']:.4f} ({int(res['width'])}x{int(res['height'])})")
        return 0

    if args.cmd == "sheet":
        labels = [Path(p).name for p in args.images]
        out = build_contact_sheet(args.images, labels, args.out_path, cols=args.cols)
        print(f"Saved contact sheet: {out}")
        return 0

    client = MiniWebClient(token=args.token)
    hits = scan_social_date(
        client,
        args.social_origin,
        args.date_iso,
        args.avatar,
        threshold=args.threshold,
        out_sheet=args.out_sheet,
    )
    print(f"Matches >= {args.threshold} ({len(hits)}):")
    for h in hits:
        print(f"  {h['score']:.4f} | {h['post_url']} | {h['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
