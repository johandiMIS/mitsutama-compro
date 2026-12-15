"""Converts the client's service photos to WebP for the Services pages.

Run:  python docs/content/services-solutions/prepare_media.py <folder with the .jpg/.jpeg photos>
      e.g. python docs/content/services-solutions/prepare_media.py "C:/Users/you/Downloads/MIT_Services_Solutions/Services"
      (needs: pip install pillow)
Output: docs/content/services-solutions/media/<slug>.webp  -- the site only accepts WebP.
Then:   node docs/content/services-solutions/upload_media.mjs

Source: the "Services" folder delivered with Web_MIT_Services_Solutions.xlsx. File names are
mapped to page slugs in PHOTOS below.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "media")
MAX_SIDE = 1600

# client file name (without extension) -> page slug
PHOTOS = {
    "Dyno_Testing": "dyno-testing",
    "Brake_Testing": "brake-testing",
    "PV_Testing": "pv-testing-and-certification",
    "Battery_Test_Cal": "battery-test-calibration",
    "Aero_Dynamic_Testing": "aero-dynamic-testing-and-certification",
    "Bridge_Testing": "bridge-testing-and-certification",
    "EVSE_Cal": "evse-calibration",
    "Caliper_Cal": "caliper-calibration",
    "Torque_Wrench_Cal": "torque-wrench-calibration",
    "Environmental_Chamber_Cal": "environmental-chamber-calibration",
    "Shaker_Cal": "shaker-calibration",
    "Sound_Level_Meter_Cal": "sound-level-meter-calibration",
    "Microphone_Cal": "microphone-calibration",
    "Audio_Analyzer_Cal": "audio-analyzer-calibration",
    "Ocilloscope_Cal": "oscilloscope-calibration",
    "ACDC_Source_Load_Cal": "ac-dc-source-and-load-calibration",
}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    found = {os.path.splitext(f)[0]: f for f in os.listdir(src) if f.lower().endswith((".jpg", ".jpeg", ".png"))}
    for stem, slug in PHOTOS.items():
        if stem not in found:
            print(f"{stem:28s} MISSING")
            continue
        im = Image.open(os.path.join(src, found[stem])).convert("RGB")
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        im.save(os.path.join(OUT, slug + ".webp"), "WEBP", quality=85, method=6)
        print(f"{stem:28s} -> {slug}.webp {im.width}x{im.height}")
    for stem in sorted(set(found) - set(PHOTOS)):
        print(f"{stem:28s} not mapped, skipped")


if __name__ == "__main__":
    main()
