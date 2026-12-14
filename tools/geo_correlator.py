"""Flight tablo, fitness GPS run correlator, and social profile inspector."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

from tools.dropbin_scanner import match_masked_pattern
from tools.face_match import build_contact_sheet
from tools.miniweb_client import MiniWebClient


FITNESS_HOSTS = (
    "http://pacenotes.hahaton.cloudpark.site",
    "http://stridelog.hahaton.cloudpark.site",
)


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def discover_airports(client: MiniWebClient) -> list[str]:
    """Find airport departure-board subdomains via search."""
    airports: set[str] = set()
    for query in ("Табло", "Airport"):
        hits = client.search(query, max_pages=2 if query == "Табло" else 5)
        for item in hits:
            m = re.match(r"^(http://aeroport-[^.]+\.hahaton\.cloudpark\.site)", item.url)
            if m:
                airports.add(m.group(1))
        if len(airports) >= 12:
            break
    return sorted(airports)


def check_flight_tablos(
    client: MiniWebClient,
    flight_code: str,
    date_iso: str,
) -> list[dict[str, str]]:
    """Query airport departure boards on date_iso for a given flight code."""
    airports = discover_airports(client)
    normalized = flight_code.strip().lower()
    compact = normalized.replace(" ", "")
    matches: list[dict[str, str]] = []

    for ap in airports:
        tablo_url = f"{ap}/tablo/{date_iso}/"
        status, html_body = client.fetch_html(tablo_url)
        if status != 200:
            continue
        low = html_body.lower()
        if normalized not in low and compact not in low:
            continue
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html_body, re.S | re.I):
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", row)).strip()
            tlow = txt.lower()
            if normalized in tlow or compact in tlow:
                matches.append({"tablo_url": tablo_url, "row": txt})
    return matches


def scan_fitness_days(
    client: MiniWebClient,
    date_start: str,
    date_end: str,
    mask: str | None = None,
    download_dir: str | Path | None = None,
    sheet_path: str | Path | None = None,
) -> list[dict[str, str]]:
    """Scan PaceNotes and StrideLog daily logs across a YYYY-MM-DD range."""
    import datetime as dt

    d0 = dt.date.fromisoformat(date_start)
    d1 = dt.date.fromisoformat(date_end)
    hits: list[dict[str, str]] = []

    cur = d0
    while cur <= d1:
        iso = cur.isoformat()
        for host in FITNESS_HOSTS:
            url = f"{host}/day/{iso}/"
            status, body = client.fetch_html(url)
            if status != 200:
                continue
            for li in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S | re.I):
                name = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", li)).strip()
                m_href = re.search(r'href="(/activity/\d+/)"', li)
                if not m_href:
                    continue
                if mask and not match_masked_pattern(name, mask):
                    continue
                hits.append(
                    {
                        "date": iso,
                        "name": name,
                        "activity_url": f"{host}{m_href.group(1)}",
                    }
                )
        cur += dt.timedelta(days=1)

    if not download_dir and not sheet_path:
        return hits

    out_dir = Path(download_dir) if download_dir else Path(sheet_path).parent  # type: ignore[arg-type]
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet_imgs: list[Path] = []
    sheet_labels: list[str] = []
    for item in hits:
        ainfo = client.extract_page(item["activity_url"])
        ath_links = [str(u) for u in ainfo["links"] if "/athlete/" in str(u)]  # type: ignore[arg-type]
        item["athlete_url"] = ath_links[0] if ath_links else ""
        item["summary"] = str(ainfo.get("text", ""))
        imgs = [str(u) for u in ainfo["images"]]  # type: ignore[arg-type]
        if imgs:
            act_id = item["activity_url"].rstrip("/").split("/")[-1]
            fn = out_dir / f"fit_{item['date']}_{act_id}.jpg"
            client.download_image(imgs[0], fn)
            item["map_path"] = str(fn)
            sheet_imgs.append(fn)
            sheet_labels.append(f"{item['date']} | {item['name']} | {act_id}")

    if sheet_path and sheet_imgs:
        build_contact_sheet(sheet_imgs, sheet_labels, sheet_path)
    return hits


def inspect_athlete(
    client: MiniWebClient,
    athlete_url: str,
    download_dir: str | Path | None = None,
) -> dict[str, object]:
    """Fetch an athlete profile, activities, and optionally download GPS map images."""
    info = client.extract_page(athlete_url)
    base = re.match(r"^(http://[^/]+)", athlete_url).group(1)
    _, html_body = client.fetch_html(athlete_url)
    activities: list[dict[str, str]] = []
    out_dir = Path(download_dir) if download_dir else None

    for rel, title in re.findall(r'<li><a href="(/activity/\d+/)">(.*?)</a></li>', html_body):
        act_url = f"{base}{rel}"
        act_info = client.extract_page(act_url)
        imgs = [str(u) for u in act_info["images"]]  # type: ignore[arg-type]
        saved: list[str] = []
        if out_dir and imgs:
            out_dir.mkdir(parents=True, exist_ok=True)
            act_id = rel.strip("/").split("/")[-1]
            for idx, iu in enumerate(imgs):
                fn = out_dir / f"activity_{act_id}_{idx}.jpg"
                client.download_image(iu, fn)
                saved.append(str(fn))
        activities.append(
            {
                "url": act_url,
                "title": title,
                "images": imgs,
                "saved": saved,
            }
        )
    return {
        "url": athlete_url,
        "text": info["text"],
        "images": info["images"],
        "activities": activities,
    }


def inspect_social_profile(
    client: MiniWebClient,
    profile_url: str,
    download_dir: str | Path | None = None,
    sheet_path: str | Path | None = None,
) -> dict[str, object]:
    """Fetch a social profile, paginate all posts, and optionally build a photo sheet."""
    base = re.match(r"^(http://[^/]+)", profile_url).group(1)
    uid = profile_url.rstrip("/").split("/")[-1]
    profile_info = client.extract_page(profile_url)

    post_rels: list[tuple[str, str]] = []
    seen_rels: set[str] = set()
    for pg in range(1, 15):
        pu = profile_url if pg == 1 else f"{profile_url.rstrip('/')}/page/{pg}/"
        st, phtml = client.fetch_html(pu)
        if st != 200:
            break
        for rel, dt_label in re.findall(rf'<li><a href="(/{re.escape(uid)}/\d+/)">(.*?)</a></li>', phtml):
            if rel not in seen_rels:
                seen_rels.add(rel)
                post_rels.append((rel, dt_label))
        if f"/page/{pg + 1}/" not in phtml:
            break

    out_dir = Path(download_dir) if download_dir else None
    sheet_imgs: list[Path] = []
    sheet_labels: list[str] = []

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, iu in enumerate(profile_info["images"]):  # type: ignore[arg-type]
            fn = out_dir / f"{uid}_avatar_{idx}.jpg"
            client.download_image(str(iu), fn)
            sheet_imgs.append(fn)
            sheet_labels.append(f"{uid}_avatar")

    posts: list[dict[str, object]] = []
    for rel, dt_label in post_rels:
        purl = f"{base}{rel}"
        pinfo = client.extract_page(purl)
        imgs = [str(u) for u in pinfo["images"]]  # type: ignore[arg-type]
        if out_dir and imgs:
            pid = rel.strip("/").split("/")[-1]
            for idx, iu in enumerate(imgs):
                fn = out_dir / f"{uid}_post_{pid}_{idx}.jpg"
                client.download_image(iu, fn)
                sheet_imgs.append(fn)
                sheet_labels.append(f"{uid}/{pid} ({dt_label})")
        posts.append(
            {
                "url": purl,
                "date": dt_label,
                "text": pinfo["text"],
                "images": imgs,
            }
        )

    if sheet_path and sheet_imgs:
        build_contact_sheet(sheet_imgs, sheet_labels, sheet_path)

    return {
        "url": profile_url,
        "text": profile_info["text"],
        "images": profile_info["images"],
        "posts": posts,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for airport tablos, fitness GPS runs, and social profiles."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Flights, Fitness & Social Correlator CLI")
    parser.add_argument("--token", help="Bearer token (defaults to MINIW_API_KEY env var)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_fl = sub.add_parser("flight", help="Check all airport departure boards for a flight on a date")
    p_fl.add_argument("flight_code", help="e.g. 'AB 123'")
    p_fl.add_argument("date_iso", help="YYYY-MM-DD")

    p_fd = sub.add_parser("fitness-day", help="Scan PaceNotes/StrideLog days across a date range")
    p_fd.add_argument("date_start", help="YYYY-MM-DD")
    p_fd.add_argument("date_end", help="YYYY-MM-DD")
    p_fd.add_argument("--mask", help="Optional masked name filter (e.g. 'A**** B******')")
    p_fd.add_argument("--download-dir", help="Optional directory to download matched GPS maps")
    p_fd.add_argument("--sheet", help="Optional contact sheet path for matched GPS maps")

    p_ath = sub.add_parser("athlete", help="Inspect an athlete profile and download GPS maps")
    p_ath.add_argument("athlete_url")
    p_ath.add_argument("--download-dir")

    p_prof = sub.add_parser("profile", help="Inspect a full social profile and all its posts")
    p_prof.add_argument("profile_url")
    p_prof.add_argument("--download-dir")
    p_prof.add_argument("--sheet")

    args = parser.parse_args(argv)
    client = MiniWebClient(token=args.token)

    if args.cmd == "flight":
        hits = check_flight_tablos(client, args.flight_code, args.date_iso)
        print(f"Flight matches ({len(hits)}):")
        for h in hits:
            print(f"  {h['tablo_url']} -> {h['row']}")
        return 0 if hits else 1

    if args.cmd == "fitness-day":
        hits = scan_fitness_days(
            client,
            args.date_start,
            args.date_end,
            mask=args.mask,
            download_dir=args.download_dir,
            sheet_path=args.sheet,
        )
        print(f"Fitness matches ({len(hits)}):")
        for h in hits:
            extra = f" | athlete={h['athlete_url']}" if h.get("athlete_url") else ""
            mp = f" | map={h['map_path']}" if h.get("map_path") else ""
            print(f"  {h['date']} | {h['name']} | {h['activity_url']}{extra}{mp}")
        return 0

    if args.cmd == "athlete":
        data = inspect_athlete(client, args.athlete_url, download_dir=args.download_dir)
        print(f"ATHLETE: {data['text']}")
        for act in data["activities"]:  # type: ignore[attr-defined]
            print(f"  {act['url']} | {act['title']} | imgs={act['images']} | saved={act['saved']}")
        return 0

    data = inspect_social_profile(
        client,
        args.profile_url,
        download_dir=args.download_dir,
        sheet_path=args.sheet,
    )
    print(f"PROFILE: {data['text']}")
    for post in data["posts"]:  # type: ignore[attr-defined]
        print(f"  {post['url']} ({post['date']}) imgs={post['images']} | {post['text']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
