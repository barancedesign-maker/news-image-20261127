#!/usr/bin/env python3
"""One-image summary of the world news for Friday 27 November 2026.

This program builds a single newspaper-style poster as a PNG
(1600 x 2400).  All of the stories it prints were reported on
27 November 2026 by wire services or major news outlets, and the
footer of the poster credits those sources.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# --- Page geometry and palette -------------------------------------------
# A tall portrait page with generous side margins.  The colours are
# the newspaper style chosen for this entry: warm cream paper, near
# black ink and a deep red used sparingly for accents and rules.

PAGE_W = 1600
PAGE_H = 2400
MARGIN = 90

PAPER = (250, 247, 240)
INK = (24, 24, 28)
ACCENT = (142, 26, 26)
RULE = (60, 60, 66)
FAINT = (110, 106, 98)
HAIRLINE = (196, 190, 178)
PANEL_BG = (243, 238, 228)

# --- Typefaces ------------------------------------------------------------
# DejaVu is present on the build machine; serif faces carry the
# headlines and body copy, sans faces carry the small labels.

FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# --- Editorial content ----------------------------------------------------

MASTHEAD = "THE WORLD TODAY"
DATELINE = "FRIDAY, NOVEMBER 27, 2026"
EDITION_NOTE = "ONE IMAGE - THE DAY IN NEWS"

LEAD_STORY = {
    "kicker": "SPACE",
    "headline": "US clears SpaceX to launch up to a million orbital data-centre satellites",
    "dek": (
        "Regulators in Washington gave SpaceX the nod for a constellation of "
        "as many as one million satellites carrying data centres into orbit, "
        "the largest space-infrastructure plan ever approved."
    ),
}

MAIN_STORIES = [
    {
        "kicker": "UNITED STATES",
        "headline": "Thanksgiving storm postpones New York parade for first time in a century",
        "dek": (
            "Heavy rain, wind and flooding plagued much of the United States "
            "on the Thanksgiving holiday, and the Macy's parade in New York "
            "was postponed for the first time in 100 years."
        ),
    },
    {
        "kicker": "SPACE",
        "headline": "Pakistani astronaut becomes first foreigner to fly on a Chinese space mission",
        "dek": (
            "China's Shenzhou-24 carried three astronauts to the Tiangong "
            "space station, among them a Pakistani astronaut — the first "
            "foreign national ever to join a Chinese crewed mission."
        ),
    },
    {
        "kicker": "EGYPT",
        "headline": "Fuel tanker crash and fire near Cairo kills at least 31",
        "dek": (
            "A fuel tanker crashed on a highway near Cairo and triggered a "
            "massive fire that killed at least 31 people. Police detained "
            "the driver suspected of causing the crash."
        ),
    },
    {
        "kicker": "THAILAND",
        "headline": "Fire at Bangkok oil refinery injures several; operator shuts all units",
        "dek": (
            "A major fire broke out at an oil refinery in Bangkok, leaving "
            "several people injured. Bangchak Corporation shut down all of "
            "the plant's units while residents near a depot were evacuated."
        ),
    },
    {
        "kicker": "EUROPE",
        "headline": "EU leaders weigh a near-1.6-trillion-euro budget and fresh support for Ukraine",
        "dek": (
            "European Union leaders discussed a proposed budget of nearly "
            "1.6 trillion euros for 2028-2034, alongside continued financial "
            "support for Ukraine."
        ),
    },
]

BRIEF_ITEMS = [
    "North Korea's Kim Jong Un vows to expand the country's nuclear arsenal despite a US diplomatic overture.",
    "Rescuers in Indonesia search for workers trapped in an illegal gold mine; 13 deaths are confirmed.",
    "Ebola cases in the Democratic Republic of Congo pass 12,000 confirmed, health authorities report.",
    "South Africa's President Ramaphosa wins a court bid to overturn an impeachment report.",
    "Chess: champion D. Gukesh draws his second World Championship game against Javokhir Sindarov.",
]

FOOTER_LINE = "The day's world news, in a single image - Friday, November 27, 2026"
SOURCES_LINE = "Sources: Associated Press, Agence France-Presse and same-day reports in The Economic Times, NDTV and EdexLive"
OUTPUT_NAME = "news-2026-11-27.png"


# --- Small drawing helpers -------------------------------------------------

def font(path, size):
    """Load a TrueType face at the requested size.

    Tries the requested path first so local rendering is unchanged,
    then representative alternative locations for the same families,
    and finally Pillow's default font as a last resort.
    """
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        pass
    filename = os.path.basename(path)
    alternatives = [
        os.path.join("/usr/share/fonts/truetype/dejavu", filename),
        os.path.join("/usr/share/fonts/dejavu", filename),
        os.path.join("/usr/share/fonts/truetype/dejavu-sans-fonts", filename),
        os.path.join("/usr/share/fonts/dejavu-sans-fonts", filename),
        os.path.join("/usr/share/fonts/TTF", filename),
        os.path.join("/usr/share/fonts/truetype/liberation", filename),
        os.path.join("/usr/share/fonts/liberation", filename),
        os.path.join("/usr/share/fonts/truetype/liberation2", filename),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    ]
    seen = {path}
    for candidate in alternatives:
        if candidate in seen:
            continue
        seen.add(candidate)
        try:
            return ImageFont.truetype(candidate, size)
        except (OSError, IOError):
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrap_text(draw, text, fnt, max_width):
    """Split *text* into lines that each fit inside *max_width* pixels."""
    lines = []
    pending = ""
    for word in text.split():
        candidate = word if pending == "" else pending + " " + word
        if draw.textlength(candidate, font=fnt) <= max_width:
            pending = candidate
            continue
        if pending:
            lines.append(pending)
        pending = word
    if pending:
        lines.append(pending)
    return lines


def draw_centered(draw, top, text, fnt, colour):
    """Draw *text* centred on the page; return the y below the line."""
    text_w = draw.textlength(text, font=fnt)
    draw.text(((PAGE_W - text_w) / 2, top), text, font=fnt, fill=colour)
    return top + fnt.size


def draw_story(draw, left, top, width, story, headline_size, dek_size):
    """Draw a kicker, a wrapped headline and a wrapped dek.

    Returns the vertical position immediately below the story so the
    caller can stack the next block underneath it.
    """
    kicker_font = font(FONT_SANS_BOLD, 26)
    headline_font = font(FONT_SERIF_BOLD, headline_size)
    dek_font = font(FONT_SERIF, dek_size)

    cursor = top
    draw.text((left, cursor), story["kicker"], font=kicker_font, fill=ACCENT)
    cursor += 40
    for line in wrap_text(draw, story["headline"], headline_font, width):
        draw.text((left, cursor), line, font=headline_font, fill=INK)
        cursor += int(headline_size * 1.22)
    cursor += 8
    for line in wrap_text(draw, story["dek"], dek_font, width):
        draw.text((left, cursor), line, font=dek_font, fill=INK)
        cursor += int(dek_size * 1.35)
    return cursor


# --- Page composition -------------------------------------------------------

def choose_brief_size(draw, panel_top, panel_bottom, column_width):
    """Pick the largest brief type size whose columns fit the panel.

    Briefs alternate between two columns, so the column heights are
    accumulated per column and the tallest one decides the fit.
    """
    for size in (25, 23, 21):
        trial = font(FONT_SERIF, size)
        column_heights = [0, 0]
        for index, brief in enumerate(BRIEF_ITEMS):
            line_count = len(wrap_text(draw, brief, trial, column_width - 30))
            column_heights[index % 2] += line_count * (size + 6) + 18
        if panel_top + 74 + max(column_heights) <= panel_bottom - 14:
            return size, size + 6
    return 21, 27


def draw_briefs_panel(draw, top, content_width):
    """Draw the tinted 'IN BRIEF' panel; it runs down to a fixed bottom."""
    panel_bottom = PAGE_H - 190
    gap_between_columns = 60
    column_width = (content_width - 56 - gap_between_columns) // 2

    brief_size, brief_step = choose_brief_size(
        draw, top, panel_bottom, column_width
    )

    draw.rectangle(
        [MARGIN, top, PAGE_W - MARGIN, panel_bottom], fill=PANEL_BG
    )
    # Finish the panel with a thin outline on the remaining three
    # sides so the tinted ground reads as one deliberate box, and keep
    # the heavier red rule across the top as its heading underline.
    draw.rectangle(
        [MARGIN, top, PAGE_W - MARGIN, panel_bottom], outline=RULE, width=1
    )
    draw.line(
        [(MARGIN, top), (PAGE_W - MARGIN, top)], fill=ACCENT, width=4
    )
    draw.line(
        [(MARGIN, panel_bottom), (PAGE_W - MARGIN, panel_bottom)],
        fill=ACCENT,
        width=2,
    )
    heading_font = font(FONT_SANS_BOLD, 30)
    draw.text((MARGIN + 28, top + 20), "IN BRIEF", font=heading_font, fill=ACCENT)

    body_font = font(FONT_SERIF, brief_size)
    column_left = [MARGIN + 28, MARGIN + 28 + column_width + gap_between_columns]
    column_cursor = [top + 74, top + 74]
    for index, brief in enumerate(BRIEF_ITEMS):
        column = index % 2
        x = column_left[column]
        y = column_cursor[column]
        # A small red bullet marks the start of each brief.
        draw.ellipse([x, y + 8, x + 11, y + 19], fill=ACCENT)
        for line in wrap_text(draw, brief, body_font, column_width - 30):
            draw.text((x + 30, y), line, font=body_font, fill=INK)
            y += brief_step
        column_cursor[column] = y + 18


def render_poster():
    """Compose the whole page and save it as a PNG."""
    image = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(image)
    content_width = PAGE_W - 2 * MARGIN
    right_edge = PAGE_W - MARGIN

    # A fine outer frame, inset well outside the text margins, gives
    # the sheet a finished printed-page edge without touching any of
    # the composed content inside it.
    draw.rectangle([30, 30, PAGE_W - 30, PAGE_H - 30], outline=HAIRLINE, width=2)

    # Running head: dateline on the left, edition note on the right,
    # held between two thin rules.
    small_font = font(FONT_SANS, 26)
    draw.line([(MARGIN, 46), (right_edge, 46)], fill=RULE, width=2)
    draw.text((MARGIN, 60), DATELINE, font=small_font, fill=FAINT)
    note_width = draw.textlength(EDITION_NOTE, font=small_font)
    draw.text((right_edge - note_width, 60), EDITION_NOTE, font=small_font, fill=FAINT)
    draw.line([(MARGIN, 104), (right_edge, 104)], fill=RULE, width=2)

    # Masthead, underlined with a thick red rule and a thin dark one.
    y = draw_centered(draw, 128, MASTHEAD, font(FONT_SERIF_BOLD, 108), INK)
    draw.line([(MARGIN, y + 22), (right_edge, y + 22)], fill=ACCENT, width=6)
    draw.line([(MARGIN, y + 36), (right_edge, y + 36)], fill=RULE, width=2)

    # The lead story spans the full width, followed by a heavier rule.
    y = draw_story(draw, MARGIN, y + 66, content_width, LEAD_STORY, 52, 32)
    y += 26
    draw.line([(MARGIN, y), (right_edge, y)], fill=RULE, width=3)

    # The remaining stories follow in a single column; a pale hairline
    # separates each one from the story above it.
    y += 32
    for position, story in enumerate(MAIN_STORIES):
        if position > 0:
            draw.line(
                [(MARGIN, y - 15), (right_edge, y - 15)], fill=HAIRLINE, width=1
            )
        y = draw_story(draw, MARGIN, y, content_width, story, 38, 28)
        y += 28

    draw_briefs_panel(draw, y + 6, content_width)

    # Colophon: a pair of rules, then the footer line and the sources.
    footer_top = PAGE_H - 150
    draw.line([(MARGIN, footer_top), (right_edge, footer_top)], fill=RULE, width=2)
    draw.line(
        [(MARGIN, footer_top + 8), (right_edge, footer_top + 8)],
        fill=ACCENT,
        width=6,
    )
    draw_centered(draw, footer_top + 28, FOOTER_LINE, font(FONT_SERIF, 28), INK)
    draw_centered(draw, footer_top + 72, SOURCES_LINE, font(FONT_SANS, 22), FAINT)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    output_path = os.path.join(output_dir, OUTPUT_NAME)
    image.save(output_path)
    print("wrote", output_path, image.size)


if __name__ == "__main__":
    render_poster()
