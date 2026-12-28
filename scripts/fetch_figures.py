#!/usr/bin/env python3
"""Fetch key architecture and experiment figures for papers in data/YYYY-MM-DD.json.

Sources:
1. Primary: https://alphaxiv.org/html/<arxiv_id> (extracts <figure> blocks with
   paper-assets.alphaxiv.org/paper-figures/ images and their <figcaption> text).
2. Fallback: paper's project page (links.project, e.g. *.github.io) for architecture/result images.

Downloaded images are saved locally under assets/figures/<arxiv_id>/ (resized if needed)
and recorded under paper["deep_read"]["figures"] keyed by section:
  - "motivation"
  - "method"
  - "experiments"
"""

from __future__ import annotations

import argparse
import concurrent.futures
import html as html_lib
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets" / "figures"

UA = "Mozilla/5.0"
DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def fetch_bytes(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        with DIRECT_OPENER.open(req, timeout=timeout) as resp:
            return resp.read()

METHOD_KEYWORDS = (
    "overview", "architecture", "framework", "pipeline", "method", "model",
    "system", "illustration", "diagram", "workflow", "design", "structure",
    "representation", "encoder", "decoder", "policy", "harness", "protocol",
    "training", "inference", "world model", "latent", "schematic", "paradigm",
)

EXP_KEYWORDS = (
    "result", "results", "benchmark", "success rate", "comparison", "ablation",
    "real-world", "real world", "evaluation", "performance", "scaling", "curve",
    "experiment", "quantitative", "qualitative", "rollout", "task", "latency",
    "speed", "robustness", "generalization", "libero", "robotwin", "robocasa",
    "rlbench", "calvin", "franka", "unitree", "wins", "ties", "accuracy",
    "throughput", "error", "trajectory", "deployment", "hardware",
)

SKIP_IMG_KEYWORDS = (
    "logo", "icon", "badge", "avatar", "brand", "favicon", "twitter", "github",
    "arxiv", "youtube", "bilibili", "wechat", "qrcode", "sponsor", "university",
    "school", "lab-logo", "org", "banner-bg", "hero-deep-space", "globe",
)


def clean_text(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw)
    txt = html_lib.unescape(txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def classify_figure(caption: str, url: str, idx: int, total: int) -> str:
    low = (caption + " " + url).lower()
    m_score = sum(1 for k in METHOD_KEYWORDS if k in low)
    e_score = sum(1 for k in EXP_KEYWORDS if k in low)
    if m_score > e_score:
        return "method"
    if e_score > m_score:
        return "experiments"
    # Positional heuristic if keywords tie
    if idx == 0:
        return "method"
    return "experiments"


def extract_alphaxiv_figures(arxiv_id: str) -> list[dict]:
    url = f"https://alphaxiv.org/html/{arxiv_id}"
    try:
        raw_html = fetch_bytes(url, timeout=15).decode("utf-8", "ignore")
    except Exception:
        return []

    results: list[dict] = []
    seen_urls: set[str] = set()

    # Match <figure>...</figure> blocks containing paper-assets.alphaxiv.org/paper-figures/
    for fig_match in re.finditer(r"<figure\b[^>]*>(.*?)</figure>", raw_html, re.S | re.I):
        block = fig_match.group(1)
        img_m = re.search(r"https://paper-assets\.alphaxiv\.org/paper-figures/[^\s\"'<>]+", block)
        if not img_m:
            continue
        img_url = img_m.group(0)
        if img_url in seen_urls:
            continue
        seen_urls.add(img_url)
        cap_m = re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>", block, re.S | re.I)
        caption = clean_text(cap_m.group(1)) if cap_m else ""
        results.append({"url": img_url, "caption": caption})

    # Fallback: if paper-figures exist outside <figure> tags
    if not results:
        for img_url in dict.fromkeys(
            re.findall(r"https://paper-assets\.alphaxiv\.org/paper-figures/[^\s\"'<>]+", raw_html)
        ):
            results.append({"url": img_url, "caption": ""})

    return results


def extract_project_figures(project_url: str) -> list[dict]:
    if not project_url or not project_url.startswith("http"):
        return []
    if "arxiv.org" in project_url or "huggingface.co" in project_url or "github.com/" in project_url:
        return []
    try:
        raw_html = fetch_bytes(project_url, timeout=12).decode("utf-8", "ignore")
    except Exception:
        return []

    candidates: list[dict] = []
    seen: set[str] = set()
    for m in re.finditer(r"<img\b([^>]+)>", raw_html, re.I):
        attrs = m.group(1)
        src_m = re.search(r'src=["\']([^"\']+)["\']', attrs, re.I)
        if not src_m:
            continue
        src = src_m.group(1).strip()
        if src.startswith("data:") or src.lower().endswith(".svg") or src.lower().endswith(".gif"):
            continue
        low = src.lower()
        if any(sk in low for sk in SKIP_IMG_KEYWORDS):
            continue
        abs_url = urllib.parse.urljoin(project_url, src)
        if abs_url in seen:
            continue
        seen.add(abs_url)
        alt_m = re.search(r'alt=["\']([^"\']*)["\']', attrs, re.I)
        alt = clean_text(alt_m.group(1)) if alt_m else ""
        # Prioritize meaningful figure filenames
        score = 0
        if any(k in low for k in ("pipeline", "arch", "method", "framework", "overview", "model")):
            score += 5
        if any(k in low for k in ("result", "real", "exp", "success", "latency", "benchmark", "teaser", "fig")):
            score += 4
        if score > 0:
            candidates.append({"url": abs_url, "caption": alt, "score": score})

    candidates.sort(key=lambda x: x["score"], reverse=True)
    return [{"url": c["url"], "caption": c["caption"]} for c in candidates[:4]]


def save_image(url: str, out_base: Path, max_width: int = 1400) -> Path | None:
    try:
        data = fetch_bytes(url, timeout=18)
    except Exception:
        return None
    if len(data) < 2048:
        return None

    out_base.parent.mkdir(parents=True, exist_ok=True)
    if Image is not None:
        try:
            im = Image.open(io.BytesIO(data))
            w, h = im.size
            if w < 180 or h < 100:
                return None
            if w > max_width:
                nh = int(h * (max_width / w))
                im = im.resize((max_width, nh), Image.Resampling.LANCZOS)
            # Save as optimized PNG or WebP/JPEG depending on alpha
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                # Composite onto white background so diagrams always look crisp
                bg = Image.new("RGB", im.size, (255, 255, 255))
                im_rgba = im.convert("RGBA")
                bg.paste(im_rgba, mask=im_rgba.split()[-1])
                im = bg
            else:
                im = im.convert("RGB")
            out_path = out_base.with_suffix(".jpg")
            im.save(out_path, format="JPEG", quality=86, optimize=True)
            return out_path
        except Exception:
            pass

    # Fallback raw write
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        ext = ".png"
    out_path = out_base.with_suffix(ext)
    out_path.write_bytes(data)
    return out_path


def pick_best_figures(raw_figs: list[dict], max_total: int = 3) -> list[tuple[str, dict]]:
    if not raw_figs:
        return []
    tagged = [
        (classify_figure(f.get("caption", ""), f["url"], i, len(raw_figs)), i, f)
        for i, f in enumerate(raw_figs)
    ]
    selected: list[tuple[str, dict]] = []
    used_idx: set[int] = set()

    # 1. Pick best method/architecture figure first
    for sec, i, f in tagged:
        if sec == "method":
            selected.append(("method", f))
            used_idx.add(i)
            break

    # 2. Pick up to 2 experiment figures
    exp_count = 0
    for sec, i, f in tagged:
        if i in used_idx:
            continue
        if sec == "experiments" and exp_count < 2:
            selected.append(("experiments", f))
            used_idx.add(i)
            exp_count += 1

    # 3. If still < 2 figures total, fill from remaining
    for sec, i, f in tagged:
        if len(selected) >= min(max_total, len(raw_figs)):
            break
        if i in used_idx:
            continue
        selected.append((sec, f))
        used_idx.add(i)

    return selected[:max_total]


def process_paper(paper: dict, force: bool = False) -> tuple[str, dict | None, str]:
    pid = paper["id"]
    dr = paper.setdefault("deep_read", {})
    if not force and dr.get("figures"):
        existing_cnt = sum(len(v) for v in dr["figures"].values() if isinstance(v, list))
        if existing_cnt > 0:
            return (pid, None, f"skip (already has {existing_cnt} fig)")

    raw_figs = extract_alphaxiv_figures(pid)
    source = "alphaxiv"
    if not raw_figs:
        proj_url = paper.get("links", {}).get("project", "")
        raw_figs = extract_project_figures(proj_url)
        source = "project"

    if not raw_figs:
        return (pid, None, "no figures found")

    picked = pick_best_figures(raw_figs, max_total=3)
    sec_map: dict[str, list[dict]] = {}
    paper_dir = ASSETS_DIR / pid

    fig_num = 0
    for sec, fig in picked:
        fig_num += 1
        saved = save_image(fig["url"], paper_dir / f"fig_{fig_num}")
        if not saved:
            continue
        rel_src = saved.relative_to(ROOT).as_posix()
        cap = fig.get("caption", "").strip()
        if not cap:
            cap = (
                f"{paper.get('short_title', paper['title'])} — 方法架构与流程示意图"
                if sec == "method"
                else f"{paper.get('short_title', paper['title'])} — 核心实验结果图"
            )
        elif len(cap) > 260:
            cap = cap[:257].rstrip() + "..."
        sec_map.setdefault(sec, []).append({
            "src": rel_src,
            "caption": cap,
            "alt": f"{paper['title']} ({sec} figure {fig_num})",
        })

    total_saved = sum(len(v) for v in sec_map.values())
    if total_saved == 0:
        return (pid, None, "download failed")
    return (pid, sec_map, f"ok ({total_saved} figs via {source})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch figures for embodied AI daily papers.")
    parser.add_argument("--date", help="Target date YYYY-MM-DD (e.g. 2026-12-28)")
    parser.add_argument("--all", action="store_true", help="Process all data/YYYY-MM-DD.json files")
    parser.add_argument("--force", action="store_true", help="Re-fetch even if figures already exist")
    parser.add_argument("--workers", type=int, default=6, help="Parallel fetch workers")
    args = parser.parse_args()

    if args.all:
        files = sorted(p for p in DATA_DIR.glob("*.json") if p.name != "index.json")
    elif args.date:
        target = DATA_DIR / f"{args.date}.json"
        if not target.exists():
            raise SystemExit(f"File not found: {target}")
        files = [target]
    else:
        raise SystemExit("Please specify --date YYYY-MM-DD or --all")

    total_papers = 0
    total_with_figs = 0
    missing_pids: list[str] = []

    for fpath in files:
        data = json.loads(fpath.read_text(encoding="utf-8"))
        papers = data.get("papers", [])
        changed = False
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(process_paper, p, args.force) for p in papers]
            for p, fut in zip(papers, futs):
                total_papers += 1
                pid, sec_map, msg = fut.result()
                print(f"[{data['date']}] {pid}: {msg}")
                if sec_map is not None:
                    p.setdefault("deep_read", {})["figures"] = sec_map
                    changed = True
                has_figs = bool(p.get("deep_read", {}).get("figures"))
                if has_figs:
                    total_with_figs += 1
                else:
                    missing_pids.append(f"{data['date']}/{pid}")
        if changed:
            fpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nDone: {total_with_figs}/{total_papers} papers have figures.")
    if missing_pids:
        print("Missing figures:", ", ".join(missing_pids))


if __name__ == "__main__":
    main()
