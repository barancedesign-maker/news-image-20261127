#!/usr/bin/env python3
"""Sum up Friday 27 November 2026's world news in a single image.

Renders a one-page newspaper-style poster (1600x2400 PNG) from the day's
verified headlines. Every story below was reported by wire services or
major outlets on 27 November 2026; sources are credited in the footer.
"""

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1600
HEIGHT = 2400
MARGIN = 90

PAPER = (250, 247, 240)
INK = (24, 24, 28)
ACCENT = (142, 26, 26)
RULE = (60, 60, 66)
FAINT = (110, 106, 98)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

MASTHEAD = "THE WORLD TODAY"
DATELINE = "FRIDAY, NOVEMBER 27, 2026"

LEAD = {
    "kicker": "SPACE",
    "headline": "US clears SpaceX to launch up to a million orbital data-centre satellites",
    "dek": (
        "Regulators in Washington gave SpaceX the nod for a constellation of "
        "as many as one million satellites carrying data centres into orbit, "
        "the largest space-infrastructure plan ever approved."
    ),
}

STORIES = [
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

BRIEFS = [
    "North Korea's Kim Jong Un vows to expand the country's nuclear arsenal despite a US diplomatic overture.",
    "Rescuers in Indonesia search for workers trapped in an illegal gold mine; 13 deaths are confirmed.",
    "Ebola cases in the Democratic Republic of Congo pass 12,000 confirmed, health authorities report.",
    "South Africa's President Ramaphosa wins a court bid to overturn an impeachment report.",
    "Chess: champion D. Gukesh draws his second World Championship game against Javokhir Sindarov.",
]

FOOTER = "The day's world news, in a single image - Friday, November 27, 2026"
SOURCES = "Sources: Associated Press, Agence France-Presse and same-day reports in The Economic Times, NDTV and EdexLive"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap against pixel width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centered(draw, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text(((WIDTH - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def story_block(draw, x, y, width, story, headline_size, dek_size):
    """Draw one story; return the y just below it."""
    kicker_f = load(SANS_BOLD, 26)
    head_f = load(SERIF_BOLD, headline_size)
    dek_f = load(SERIF, dek_size)
    draw.text((x, y), story["kicker"], font=kicker_f, fill=ACCENT)
    y += 40
    for line in wrap(draw, story["headline"], head_f, width):
        draw.text((x, y), line, font=head_f, fill=INK)
        y += int(headline_size * 1.22)
    y += 8
    for line in wrap(draw, story["dek"], dek_f, width):
        draw.text((x, y), line, font=dek_f, fill=INK)
        y += int(dek_size * 1.35)
    return y


def render():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    inner = WIDTH - 2 * MARGIN

    # Top bar with dateline and edition note.
    bar_f = load(SANS, 26)
    draw.line([(MARGIN, 46), (WIDTH - MARGIN, 46)], fill=RULE, width=2)
    draw.text((MARGIN, 60), DATELINE, font=bar_f, fill=FAINT)
    note = "ONE IMAGE - THE DAY IN NEWS"
    draw.text((WIDTH - MARGIN - draw.textlength(note, font=bar_f), 60), note, font=bar_f, fill=FAINT)
    draw.line([(MARGIN, 104), (WIDTH - MARGIN, 104)], fill=RULE, width=2)

    # Masthead.
    y = centered(draw, 128, MASTHEAD, load(SERIF_BOLD, 108), INK)
    draw.line([(MARGIN, y + 22), (WIDTH - MARGIN, y + 22)], fill=ACCENT, width=6)
    draw.line([(MARGIN, y + 36), (WIDTH - MARGIN, y + 36)], fill=RULE, width=2)

    # Lead story, full width.
    y = story_block(draw, MARGIN, y + 66, inner, LEAD, 52, 32)
    y += 26
    draw.line([(MARGIN, y), (WIDTH - MARGIN, y)], fill=RULE, width=3)

    # Remaining stories stacked, with hairline rules between them.
    y += 32
    for i, story in enumerate(STORIES):
        if i:
            draw.line([(MARGIN, y - 15), (WIDTH - MARGIN, y - 15)], fill=(196, 190, 178), width=1)
        y = story_block(draw, MARGIN, y, inner, story, 38, 28)
        y += 28

    # "In brief" panel: short items in two columns over a tinted ground.
    # Pick the largest brief font whose two columns still fit the panel.
    panel_top = y + 6
    panel_bottom = HEIGHT - 190
    col_gap = 60
    col_w = (inner - 56 - col_gap) // 2
    brief_size, brief_step = 21, 27
    for size in (25, 23, 21):
        trial_f = load(SERIF, size)
        heights = [0, 0]
        for idx, brief in enumerate(BRIEFS):
            heights[idx % 2] += len(wrap(draw, brief, trial_f, col_w - 30)) * (size + 6) + 18
        if panel_top + 74 + max(heights) <= panel_bottom - 14:
            brief_size, brief_step = size, size + 6
            break
    draw.rectangle([MARGIN, panel_top, WIDTH - MARGIN, panel_bottom], fill=(243, 238, 228))
    draw.line([(MARGIN, panel_top), (WIDTH - MARGIN, panel_top)], fill=ACCENT, width=4)
    brief_head_f = load(SANS_BOLD, 30)
    draw.text((MARGIN + 28, panel_top + 20), "IN BRIEF", font=brief_head_f, fill=ACCENT)
    brief_f = load(SERIF, brief_size)
    col_x = [MARGIN + 28, MARGIN + 28 + col_w + col_gap]
    col_y = [panel_top + 74, panel_top + 74]
    for idx, brief in enumerate(BRIEFS):
        c = idx % 2
        x, yy = col_x[c], col_y[c]
        draw.ellipse([x, yy + 8, x + 11, yy + 19], fill=ACCENT)
        for line in wrap(draw, brief, brief_f, col_w - 30):
            draw.text((x + 30, yy), line, font=brief_f, fill=INK)
            yy += brief_step
        col_y[c] = yy + 18

    # Footer.
    fy = HEIGHT - 150
    draw.line([(MARGIN, fy), (WIDTH - MARGIN, fy)], fill=RULE, width=2)
    draw.line([(MARGIN, fy + 8), (WIDTH - MARGIN, fy + 8)], fill=ACCENT, width=6)
    centered(draw, fy + 28, FOOTER, load(SERIF, 28), INK)
    centered(draw, fy + 72, SOURCES, load(SANS, 22), FAINT)

    img.save("news-2026-11-27.png")
    print("wrote news-2026-11-27.png", img.size)


if __name__ == "__main__":
    render()
