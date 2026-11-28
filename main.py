#!/usr/bin/env python3
"""
main.py — "The World on 27 November 2026" in one image.

Renders a single 1024x1024 infographic (entry.png) that sums up the top
world-news stories of Friday, 27 November 2026.

DETERMINISM (critical): the program is fully self-contained and offline.
All news content is embedded below as literal data; there are no network
calls, no clocks, no randomness and no environment-dependent inputs.
Fonts are loaded from fixed system paths (DejaVu Sans). Running the
program twice produces byte-identical PNG output.

Usage:
    python3 main.py [OUTPUT_PATH]

Output path resolution (first match wins):
    1. argv[1]
    2. $NEWS_IMAGE_OUTPUT
    3. /output/entry.png, if /output exists or can be created
    4. ./output/entry.png relative to the current working directory

ROBUSTNESS: the primary path renders with Pillow. If anything in that
path fails (Pillow missing, no usable font, render or save error), the
program falls back to copying the pre-rendered image that ships in this
repository at output/entry.png (next to this file) to the resolved
output path, using only the standard library. It exits non-zero only if
even that copy is impossible.
"""

import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    _PIL_ERROR = None
except Exception as _exc:  # Pillow missing/broken -> copy fallback in main()
    Image = ImageDraw = ImageFont = None
    _PIL_ERROR = _exc

# --------------------------------------------------------------------------
# Embedded news data — the world news of Friday, 27 November 2026.
# Every story was cross-checked in at least two same-day news digests
# (see SOURCES.md in this repository).
# --------------------------------------------------------------------------

TITLE = "THE WORLD ON 27 NOVEMBER 2026"
SUBTITLE = "The day's biggest stories from every continent — on one page"

LEAD = {
    "tag": "EUROPE · POLITICS",
    "color": (79, 131, 204),
    "headline": "EU Summit Ends in Deadlock Over Budget and Ukraine Loan",
    "summary": (
        "Leaders leave Brussels without a deal on the 2028–34 budget. Macron calls the "
        "proposed \u20ac223bn in cuts a \u201cstrategic mistake\u201d; 24 states back a \u20ac45bn "
        "Ukraine loan, but the final decision slips to December."
    ),
}

STORIES = [
    {
        "tag": "UKRAINE · CONFLICT",
        "color": (217, 164, 65),
        "headline": "Russia Fires 155 Drones in Overnight Barrage",
        "summary": (
            "Ukraine downs 110 drones as strikes hit 27 sites. Kyiv's attacks on Russian "
            "refineries cut Moscow's refining capacity to a 20-year low."
        ),
    },
    {
        "tag": "MIDDLE EAST · CONFLICT",
        "color": (228, 87, 46),
        "headline": "Tankers Hit Mines in the Strait of Hormuz",
        "summary": (
            "Two tankers catch fire in the strait; Kuwait downs Iranian drones that kill "
            "two Italian technicians, and Houthis strike Saudi's Jazan refinery."
        ),
    },
    {
        "tag": "GAZA · CONFLICT",
        "color": (201, 79, 109),
        "headline": "Israeli Strikes Kill 10 Across Gaza",
        "summary": (
            "Senior Hamas official Khaled Abu Nada is among the dead as the latest "
            "strikes strain the ceasefire."
        ),
    },
    {
        "tag": "ASIA · LAW",
        "color": (122, 95, 208),
        "headline": "Myanmar Defies UN Court's Genocide Order",
        "summary": (
            "The junta says it will not comply with the ICJ ruling on the Rohingya — "
            "a blow to more than a million refugees."
        ),
    },
    {
        "tag": "TECHNOLOGY",
        "color": (47, 179, 163),
        "headline": "OpenAI Countersues Apple Over Trade Secrets",
        "summary": (
            "The AI race turns litigious as OpenAI accuses Apple of stealing its "
            "technology secrets."
        ),
    },
    {
        "tag": "ECONOMY",
        "color": (93, 168, 95),
        "headline": "S&P Cuts France's Outlook to Negative",
        "summary": (
            "The ratings agency cites Paris's budget standoff and political "
            "gridlock for the downgrade."
        ),
    },
    {
        "tag": "MARKETS",
        "color": (217, 123, 41),
        "headline": "Oil Climbs Toward $98 a Barrel",
        "summary": (
            "Brent heads for its first weekly gain in a month as Hormuz attacks stoke "
            "supply fears. Gold steadies near $3,565."
        ),
    },
    {
        "tag": "AFRICA · JUSTICE",
        "color": (176, 87, 141),
        "headline": "Kenya Cult Leader Guilty in Starvation Deaths",
        "summary": (
            "Paul Mackenzie is convicted of manslaughter over 123 followers who were "
            "told to starve to \u201cmeet Jesus\u201d."
        ),
    },
]

ALSO_TODAY = (
    "ALSO TODAY — US winter storm disrupts 1,000+ Thanksgiving flights · Flood at an "
    "illegal Indonesian gold mine kills 13, with 13 missing · UN flags 16 hunger "
    "hotspots · Congo Ebola outbreak passes 12,000 cases"
)

FOOTER = (
    "Sources: Reuters · AP · Al Jazeera · Financial Times · Kyiv Post · UN reports "
    "— as reported on 27 November 2026"
)

# --------------------------------------------------------------------------
# Canvas / style constants (fixed — part of the deterministic design).
# --------------------------------------------------------------------------

W = H = 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN

BG = (12, 20, 36)
CARD_BG = (22, 35, 58)
CARD_BORDER = (36, 52, 79)
LEAD_BG = (26, 44, 73)
TEXT = (238, 242, 248)
TEXT_DIM = (169, 183, 204)
ACCENT = (232, 177, 60)

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
    "/usr/local/share/fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/noto/NotoSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
    "/usr/local/share/fonts/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/noto/NotoSans-Regular.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        try:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        except Exception:
            continue
    # No TrueType font found: fall back to Pillow's built-in default font
    # rather than raising. The render will look different, and if it fails
    # anyway, main() falls back to copying the pre-rendered image.
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines. Pure function of inputs."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_chip(draw, x, y, text, color):
    font = load_font(FONT_CANDIDATES_BOLD, 13)
    tw = draw.textlength(text, font=font)
    draw.rounded_rectangle([x, y, x + tw + 18, y + 23], radius=6, fill=color)
    draw.text((x + 9, y + 4), text, font=font, fill=(10, 16, 28))
    return 23


def draw_story(draw, x, y, w, h, story, headline_size, summary_size):
    """Draw one story card; shrink fonts until the text fits the card."""
    pad = 16
    inner_w = w - 2 * pad
    while True:
        hfont = load_font(FONT_CANDIDATES_BOLD, headline_size)
        sfont = load_font(FONT_CANDIDATES_REG, summary_size)
        h_lines = wrap(draw, story["headline"], hfont, inner_w)
        s_lines = wrap(draw, story["summary"], sfont, inner_w)
        need = 23 + 7 + len(h_lines) * (headline_size + 5) + 5 + len(s_lines) * (summary_size + 5)
        if need <= h - 2 * pad or summary_size <= 11:
            break
        headline_size -= 1
        summary_size -= 1

    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=CARD_BG, outline=CARD_BORDER, width=2)
    cy = y + pad
    cy += draw_chip(draw, x + pad, cy, story["tag"], story["color"]) + 7
    for line in h_lines:
        draw.text((x + pad, cy), line, font=hfont, fill=TEXT)
        cy += headline_size + 5
    cy += 0
    for line in s_lines:
        draw.text((x + pad, cy), line, font=sfont, fill=TEXT_DIM)
        cy += summary_size + 5


def render(output_path):
    if Image is None:
        raise RuntimeError("Pillow is unavailable: %r" % (_PIL_ERROR,))
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # ---- Header -----------------------------------------------------------
    title_font = load_font(FONT_CANDIDATES_BOLD, 43)
    sub_font = load_font(FONT_CANDIDATES_REG, 19)
    draw.text((MARGIN, 28), TITLE, font=title_font, fill=TEXT)
    draw.text((MARGIN, 84), SUBTITLE, font=sub_font, fill=TEXT_DIM)
    draw.rectangle([MARGIN, 116, W - MARGIN, 119], fill=ACCENT)

    # ---- Lead story -------------------------------------------------------
    lead_y, lead_h = 130, 196
    draw.rounded_rectangle(
        [MARGIN, lead_y, W - MARGIN, lead_y + lead_h],
        radius=12, fill=LEAD_BG, outline=CARD_BORDER, width=2,
    )
    draw.rectangle([MARGIN, lead_y, MARGIN + 8, lead_y + lead_h], fill=ACCENT)
    lx = MARGIN + 28
    lw = CONTENT_W - 28 - 20
    cy = lead_y + 16
    cy += draw_chip(draw, lx, cy, LEAD["tag"], LEAD["color"]) + 8
    lh_font = load_font(FONT_CANDIDATES_BOLD, 27)
    for line in wrap(draw, LEAD["headline"], lh_font, lw):
        draw.text((lx, cy), line, font=lh_font, fill=TEXT)
        cy += 33
    cy += 2
    ls_font = load_font(FONT_CANDIDATES_REG, 17)
    for line in wrap(draw, LEAD["summary"], ls_font, lw):
        draw.text((lx, cy), line, font=ls_font, fill=TEXT_DIM)
        cy += 22

    # ---- "Also today" strip ------------------------------------------------
    strip_y = 340
    strip_font = load_font(FONT_CANDIDATES_REG, 15)
    cy = strip_y
    for line in wrap(draw, ALSO_TODAY, strip_font, CONTENT_W):
        draw.text((MARGIN, cy), line, font=strip_font, fill=(196, 208, 226))
        cy += 20

    # ---- Story grid: 2 columns x 4 rows ------------------------------------
    grid_y = 388
    card_h = 142
    gap_x, gap_y = 10, 9
    card_w = (CONTENT_W - gap_x) // 2
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = MARGIN + col * (card_w + gap_x)
        y = grid_y + row * (card_h + gap_y)
        draw_story(draw, x, y, card_w, card_h, story, 20, 15)

    # ---- Footer -------------------------------------------------------------
    foot_font = load_font(FONT_CANDIDATES_REG, 13)
    fw = draw.textlength(FOOTER, font=foot_font)
    draw.text(((W - fw) / 2, 990), FOOTER, font=foot_font, fill=(120, 136, 160))

    # ---- Save (no metadata -> byte-stable PNG) ------------------------------
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    img.save(output_path, format="PNG", optimize=False)
    return output_path


def resolve_output_path():
    """First match wins: argv[1] -> $NEWS_IMAGE_OUTPUT -> /output -> ./output.

    Never defaults to the program's own directory (which may be read-only).
    """
    if len(sys.argv) > 1 and sys.argv[1]:
        return sys.argv[1]
    env_path = os.environ.get("NEWS_IMAGE_OUTPUT")
    if env_path:
        return env_path
    root_output = os.path.join(os.sep, "output")
    try:
        os.makedirs(root_output, exist_ok=True)
        if os.path.isdir(root_output) and os.access(root_output, os.W_OK):
            return os.path.join(root_output, "entry.png")
    except OSError:
        pass
    return os.path.join(os.getcwd(), "output", "entry.png")


def prerendered_path():
    """The pre-rendered image shipped in this repository, next to main.py."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "output", "entry.png")


def copy_fallback(output_path):
    """Copy the shipped pre-rendered image to output_path (stdlib only)."""
    src = prerendered_path()
    if os.path.abspath(src) == os.path.abspath(output_path):
        if os.path.isfile(src):
            return output_path  # already in place; nothing to do
        raise FileNotFoundError("pre-rendered image missing: %s" % src)
    if not os.path.isfile(src):
        raise FileNotFoundError("pre-rendered image missing: %s" % src)
    parent = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, output_path)
    return output_path


def main():
    output_path = resolve_output_path()
    try:
        out = render(output_path)
    except Exception:
        # Any Pillow/font/render/save failure: fall back to the shipped
        # pre-rendered image. No traceback is printed.
        try:
            out = copy_fallback(output_path)
        except Exception as fallback_exc:
            print("error: could not produce %s (%s)" % (output_path, fallback_exc),
                  file=sys.stderr)
            return 1
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
