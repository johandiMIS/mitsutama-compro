"""Builds pages/*.json (import envelopes) for the Services and Solutions pages.

Run:  python docs/content/services-solutions/build_pages.py [path/to/Web_MIT_Services_Solutions.xlsx]
      (needs: pip install openpyxl when reading the spreadsheet)
With a spreadsheet path it first extracts the text into source.json; without one it rebuilds from
the source.json already here. Image URLs come from media-urls.json (written by upload_media.mjs).
Then: node docs/content/services-solutions/apply_pages.mjs

Layout of the spreadsheet (Sheet1): columns A/B are Service name/text, D/E are Solution name/text.
A row with a name but no text is a menu group heading. Text is kept exactly as the client wrote it.
Pages already exist (seeded), so slugs below must match the database, not the spreadsheet names.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

SERVICE_SLUGS = {
    "Dyno Testing": "dyno-testing",
    "Brake Testing": "brake-testing",
    "PV Testing and Certification": "pv-testing-and-certification",
    "Battery Testing and Certification": "battery-testing-and-certification",
    "Aero Dynamic Testing and Certification": "aero-dynamic-testing-and-certification",
    "Bridge Testing and Certification": "bridge-testing-and-certification",
    "EVSE Calibration": "evse-calibration",
    "Battery Test Calibration": "battery-test-calibration",
    "Caliper Calibration": "caliper-calibration",
    "Torque Wrench Calibration": "torque-wrench-calibration",
    "Environmental Chamber Calibration": "environmental-chamber-calibration",
    "Shaker Calibration": "shaker-calibration",
    "Sound Level Meter Calibration": "sound-level-meter-calibration",
    "Microphone Calibration": "microphone-calibration",
    "Audio Analyzer Calibration": "audio-analyzer-calibration",
    "Ocilloscope Calibration": "oscilloscope-calibration",  # sic in the spreadsheet
    "AC/DC Source and Load Calibration": "ac-dc-source-and-load-calibration",
}

# spreadsheet name -> (slug, page title as already published in the menu)
SOLUTION_PAGES = {
    "IEC 62133": ("iec-62133-battery-standard-solution", "IEC 62133 Battery Standard Solution"),
    "IEC 62619": ("iec-62619-battery-standard-solution", "IEC 62619 Battery Standard Solution"),
    "UN 38.3": ("un-38-3-battery-standard-solution", "UN 38.3 Battery Standard Solution"),
    "UNR 136": ("unr-136-battery-standard-solution", "UNR 136 Battery Standard Solution"),
    "UNR 100": ("unr-100-battery-standard-solution", "UNR 100 Battery Standard Solution"),
    "IEC 61215": ("iec-61215-photovoltaic-pv-standard-solution", "IEC 61215 Photovoltaic (PV) Standard Solution"),
    "IEC 61730": ("iec-61730-photovoltaic-pv-standard-solution", "IEC 61730 Photovoltaic (PV) Standard Solution"),
    "IEC 60335": (
        "iec-60335-home-appliance-and-similar-electrical-appliance-standard-solution",
        "IEC 60335 Home Appliance and Similar Electrical Appliance Standard Solution",
    ),
    "IEC 60598": ("iec-60598-luminaire-standard-solution", "IEC 60598 Luminaire Standard Solution"),
}

# Not published by apply_pages.mjs: imported as a draft only, for the client to fix first.
HOLD = {}


def extract(xlsx):
    import openpyxl

    ws = openpyxl.load_workbook(xlsx, data_only=True).active
    services, solutions = [], []
    svc_group = sol_group = None
    for row in ws.iter_rows(min_row=4, values_only=True):
        a, b, _, d, e = (list(row) + [None] * 5)[:5]
        if a and not b:
            svc_group = a.strip()
        elif a and b:
            services.append({"group": svc_group, "name": a.strip(), "text": b.strip()})
        if d and not e:
            sol_group = d.strip()
        elif d and e:
            solutions.append({"group": sol_group, "name": d.strip(), "text": e.strip()})
    src = {"services": services, "solutions": solutions}
    with open(os.path.join(HERE, "source.json"), "w", encoding="utf-8") as fh:
        json.dump(src, fh, ensure_ascii=False, indent=2)
    return src


def seo(text, limit=160):
    first = re.split(r"(?<=[.!?])\s", text.strip(), maxsplit=1)[0]
    if len(first) <= limit:
        return first
    cut = first[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def bullet_md(line):
    """'• Label: rest' -> '- **Label:** rest', '• Short Label. Rest' -> '- **Short Label.** Rest';
    plain bullets stay plain."""
    item = line.lstrip("•").strip()
    m = re.match(r"^([^:]{3,80}):\s+(.+)$", item)
    if m:
        return f"- **{m.group(1)}:** {m.group(2)}"
    m = re.match(r"^([A-Z][^.:]{2,40})\.\s+([A-Z].+)$", item)
    return f"- **{m.group(1)}.** {m.group(2)}" if m else f"- {item}"


def service_page(s, urls):
    slug = SERVICE_SLUGS[s["name"]]
    title = s["name"].replace("Ocilloscope", "Oscilloscope")
    intro = {"tagline": s["group"], "title": title, "paragraphs": paragraphs(s["text"]), "imageSide": "right"}
    if slug in urls:
        intro["image"] = {"url": urls[slug], "alt": title}
    else:
        print(f"  no image for {slug}")
    return slug, {
        "section": "services",
        "slug": slug,
        "title": title,
        "seoDescription": seo(s["text"]),
        "data": {
            "root": {"props": {}},
            "content": [{"type": "ProductIntro", "props": intro}, {"type": "ContactCta", "props": {}}],
        },
    }


def solution_page(s):
    slug, title = SOLUTION_PAGES[s["name"]]
    lines = [l.strip() for l in s["text"].splitlines() if l.strip()]
    paras = [l for l in lines if not l.startswith("•")]
    bullets = [bullet_md(l) for l in lines if l.startswith("•")]
    content = [{"type": "ProductIntro", "props": {"tagline": s["group"], "title": title, "paragraphs": paras, "imageSide": "right"}}]
    if bullets:
        content.append({"type": "RichText", "props": {"body": "\n".join(bullets)}})
    content.append({"type": "ContactCta", "props": {}})
    return slug, {
        "section": "solutions",
        "slug": slug,
        "title": title,
        "seoDescription": seo(paras[0]),
        "data": {"root": {"props": {}}, "content": content},
    }


def main():
    if len(sys.argv) > 1:
        src = extract(sys.argv[1])
    else:
        with open(os.path.join(HERE, "source.json"), encoding="utf-8") as fh:
            src = json.load(fh)
    try:
        with open(os.path.join(HERE, "media-urls.json"), encoding="utf-8") as fh:
            urls = json.load(fh)
    except FileNotFoundError:
        urls = {}

    out = os.path.join(HERE, "pages")
    os.makedirs(out, exist_ok=True)
    pages = [service_page(s, urls) for s in src["services"]] + [solution_page(s) for s in src["solutions"]]
    for slug, env in pages:
        if slug in HOLD:
            env["_hold"] = HOLD[slug]
        with open(os.path.join(out, slug + ".json"), "w", encoding="utf-8") as fh:
            json.dump(env, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    print(f"wrote {len(pages)} pages ({len(src['services'])} services, {len(src['solutions'])} solutions)")


if __name__ == "__main__":
    main()
