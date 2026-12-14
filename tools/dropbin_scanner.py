"""Darknet booking leak finder, Dropbin zoom helper, and masked-name matcher."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

from PIL import Image

from tools.miniweb_client import MiniWebClient


RU_TO_LAT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "i", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "iu", "я": "ia",
}


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def translit_ru_to_latin(text: str) -> str:
    """Transliterate Cyrillic names into Mini-Web Latin ASCII format."""
    out: list[str] = []
    for ch in text:
        low = ch.lower()
        if low in RU_TO_LAT:
            rep = RU_TO_LAT[low]
            out.append(rep.capitalize() if ch.isupper() else rep)
        else:
            out.append(ch)
    return "".join(out)


def match_masked_pattern(full_name: str, masked_pattern: str) -> bool:
    """Check whether full_name matches a hotel leak mask such as 'A**** B******'."""
    latin_name = full_name if full_name.isascii() else translit_ru_to_latin(full_name)
    name_parts = [p for p in re.split(r"\s+", latin_name.strip()) if p]
    mask_parts = [p for p in re.split(r"\s+", masked_pattern.strip()) if p]
    if len(name_parts) != len(mask_parts):
        return False

    for word, mask in zip(name_parts, mask_parts):
        if len(word) != len(mask):
            return False
        if word[0].upper() != mask[0].upper():
            return False
    return True


def find_city_hotels(client: MiniWebClient, city_query: str) -> list[dict[str, object]]:
    """Search for hotels in a city and inspect their /contacts/ pages."""
    hotel_prefixes = ("hotel-", "inn-", "suites-", "residence-", "pousada-", "residencial-")
    hotel_roots: list[str] = []
    seen: set[str] = set()

    queries = (
        [city_query]
        if any(k in city_query.lower() for k in ("hotel", "отель", "гостиниц"))
        else [f"hotel {city_query}", f"отель {city_query}", city_query]
    )
    for query in queries:
        hits = client.search(query, max_pages=3)
        for item in hits:
            m = re.match(r"^(http://([^./]+)\.hahaton\.cloudpark\.site)", item.url)
            if m and m.group(2).startswith(hotel_prefixes):
                root = m.group(1) + "/"
                if root not in seen:
                    seen.add(root)
                    hotel_roots.append(root)
        if hotel_roots:
            break

    hotels: list[dict[str, object]] = []
    ascii_tokens = [
        tok.lower()
        for tok in re.split(r"\s+", city_query.strip())
        if tok.isascii() and len(tok) >= 3 and tok.lower() != "hotel"
    ]
    for root in hotel_roots:
        cinfo = client.extract_page(root + "contacts/")
        rinfo = client.extract_page(root)
        haystack = f"{rinfo.get('title', '')} {rinfo.get('text', '')}".lower()
        if ascii_tokens and not all(tok in haystack for tok in ascii_tokens):
            continue
        hotels.append(
            {
                "url": root,
                "title": rinfo.get("title", ""),
                "contacts_text": cinfo.get("text", ""),
                "contacts_images": cinfo.get("images", []),
            }
        )
    return hotels


def find_darknet_leaks(
    client: MiniWebClient,
    property_id: str,
    download_dir: str | Path | None = None,
) -> list[dict[str, object]]:
    """Find darknet forum leak posts, teaser images, and Dropbin links for a property ID."""
    hits = client.search(property_id, max_pages=3)
    leaks: list[dict[str, object]] = []
    out_dir = Path(download_dir) if download_dir else None

    for item in hits:
        if not any(host in item.url for host in ("podval.", "chernyi-khod.")):
            continue
        info = client.extract_page(item.url)
        if info["status"] != 200:
            continue
        _, body = client.fetch_html(item.url)
        teaser_imgs = [str(u) for u in info["images"]]  # type: ignore[arg-type]
        dropbin_links = re.findall(r'href="(http://dropbin[^"]+)"', body, re.I)

        resolved_dropbin_imgs: list[str] = []
        for durl in dropbin_links:
            dinfo = client.extract_page(durl)
            if dinfo["status"] == 200:
                resolved_dropbin_imgs.extend(str(u) for u in dinfo["images"])  # type: ignore[arg-type]

        saved_paths: list[str] = []
        if out_dir:
            out_dir.mkdir(parents=True, exist_ok=True)
            tid = item.url.rstrip("/").split("/")[-1]
            for idx, iurl in enumerate(teaser_imgs):
                fname = out_dir / f"{property_id}_teaser_{tid}_{idx}.jpg"
                client.download_image(iurl, fname)
                saved_paths.append(str(fname))
            for idx, iurl in enumerate(dict.fromkeys(resolved_dropbin_imgs)):
                fname = out_dir / f"{property_id}_dropbin_{tid}_{idx}.jpg"
                client.download_image(iurl, fname)
                saved_paths.append(str(fname))

        leaks.append(
            {
                "forum_url": item.url,
                "title": item.title,
                "teaser_images": teaser_imgs,
                "dropbin_pages": dropbin_links,
                "image_urls": list(dict.fromkeys(resolved_dropbin_imgs)),
                "saved_paths": saved_paths,
            }
        )
    return leaks


def fetch_dropbin_image(
    client: MiniWebClient,
    fid_or_url: str,
    out_path: str | Path,
) -> Path:
    """Download the full export image from a Dropbin share ID, .example link, or URL."""
    cleaned = fid_or_url.strip()
    m_fid = re.search(r"/f/([A-Za-z0-9_-]+)", cleaned)
    if m_fid:
        url = f"http://dropbin.hahaton.cloudpark.site/f/{m_fid.group(1)}/"
    elif cleaned.startswith("http"):
        url = cleaned.replace("dropbin.example", "dropbin.hahaton.cloudpark.site")
    else:
        url = f"http://dropbin.hahaton.cloudpark.site/f/{cleaned.strip('/')}/"
    info = client.extract_page(url)
    images = [str(u) for u in info["images"]]  # type: ignore[arg-type]
    if info["status"] != 200 or not images:
        raise RuntimeError(f"No image found on Dropbin page {url} (HTTP {info['status']})")
    return client.download_image(images[0], out_path)


def zoom_table_crop(
    image_path: str | Path,
    y_start_pct: float,
    y_end_pct: float,
    out_path: str | Path,
    scale: int = 2,
) -> Path:
    """Create a zoomed horizontal band crop of a Dropbin table for exact inspection."""
    im = Image.open(image_path)
    w, h = im.size
    y0 = max(0, min(h - 1, int(h * y_start_pct)))
    y1 = max(y0 + 1, min(h, int(h * y_end_pct)))
    crop = im.crop((0, y0, w, y1))
    if scale > 1:
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    crop.save(target)
    return target


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for darknet leak scanning and masked name verification."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Hotel & Darknet Dropbin Leak Scanner CLI")
    parser.add_argument("--token", help="Bearer token (defaults to MINIW_API_KEY env var)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_hotels = sub.add_parser("hotels", help="Discover hotels by city and inspect /contacts/")
    p_hotels.add_argument("city", help="City query, e.g. 'Lisbon'")

    p_leaks = sub.add_parser("leaks", help="Find darknet leaks and teaser/Dropbin images for a property ID")
    p_leaks.add_argument("property_id", help="Booking property ID (e.g. AA1234)")
    p_leaks.add_argument("--download-dir", help="Optional directory to download teaser/table images")

    p_fdb = sub.add_parser("fetch-dropbin", help="Download full export image from Dropbin share ID or URL")
    p_fdb.add_argument("fid_or_url", help="Dropbin share ID (e.g. abc1234) or http://dropbin.../f/<fid>/ URL")
    p_fdb.add_argument("out_path", help="Destination image path")

    p_zoom = sub.add_parser("zoom", help="Create zoomed crop of a Dropbin table image")
    p_zoom.add_argument("image_path")
    p_zoom.add_argument("y_start_pct", type=float)
    p_zoom.add_argument("y_end_pct", type=float)
    p_zoom.add_argument("out_path")
    p_zoom.add_argument("--scale", type=int, default=2)

    p_mask = sub.add_parser("match-mask", help="Verify if a name matches a masked leak entry")
    p_mask.add_argument("full_name", help="Full name (Latin or Cyrillic)")
    p_mask.add_argument("masked_pattern", help="Masked name (e.g. 'A**** B******')")

    args = parser.parse_args(argv)

    if args.cmd == "match-mask":
        latin = args.full_name if args.full_name.isascii() else translit_ru_to_latin(args.full_name)
        ok = match_masked_pattern(args.full_name, args.masked_pattern)
        lengths = [len(p) for p in latin.split()]
        mask_lengths = [len(p) for p in args.masked_pattern.split()]
        print(f"NAME: {args.full_name} -> {latin} {lengths}")
        print(f"MASK: {args.masked_pattern} {mask_lengths}")
        print(f"MATCH: {ok}")
        return 0

    if args.cmd == "zoom":
        out = zoom_table_crop(
            args.image_path, args.y_start_pct, args.y_end_pct, args.out_path, scale=args.scale
        )
        print(f"Saved zoom crop: {out}")
        return 0

    client = MiniWebClient(token=args.token)
    if args.cmd == "hotels":
        hotels = find_city_hotels(client, args.city)
        for h in hotels:
            print(f"{h['title']} | {h['url']}")
            print(f"  contacts: {h['contacts_text']}")
            print(f"  images:   {h['contacts_images']}")
        return 0

    if args.cmd == "fetch-dropbin":
        out = fetch_dropbin_image(client, args.fid_or_url, args.out_path)
        print(f"Saved Dropbin export: {out}")
        return 0

    leaks = find_darknet_leaks(client, args.property_id, download_dir=args.download_dir)
    print(f"Found {len(leaks)} forum threads for {args.property_id}:")
    for lk in leaks:
        print(f"  {lk['forum_url']} | {lk['title']}")
        print(
            f"    teasers={lk['teaser_images']} dropbin={lk['dropbin_pages']} "
            f"imgs={lk['image_urls']} saved={lk['saved_paths']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
