#!/usr/bin/env python3
"""Render the front page for Friday, 27 November 2026 as a 1024x1024 PNG.

Six verified stories (Reuters, BBC, AP, NYT, Al Jazeera, The Guardian),
all reported 25-27 November 2026. Layout: navy masthead bar, full-width
lead, two side-by-side rows, one full-width story, an "also today" strip
and a sources footer. Run: python3 draw27.py  ->  writes entry.png here.
"""
from PIL import Image, ImageDraw, ImageFont

CANVAS_W, CANVAS_H = 1024, 1024
PAPER = (250, 246, 238)
INK = (24, 24, 24)
NAVY = (24, 52, 88)
CRIMSON = (158, 28, 28)
MUTED = (102, 102, 96)
DIVIDER = (74, 74, 74)
PALE = (226, 219, 202)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


class FrontPage:
    """A newspaper front page drawn onto a Pillow canvas."""

    def __init__(self):
        self.sheet = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
        self.pen = ImageDraw.Draw(self.sheet)
        self.margin = 36
        self.right = 988

    def typeface(self, path, size):
        return ImageFont.truetype(path, size)

    def fit_words(self, text, font, width):
        """Split text into lines that fit inside width (in pixels)."""
        lines, current = [], ""
        for word in text.split():
            trial = (current + " " + word).strip()
            if self.pen.textlength(trial, font=font) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def block(self, text, font, x, y, width, fill=INK, spacing=None):
        """Draw wrapped text; return the y just below the last line."""
        step = spacing if spacing is not None else int(font.size * 1.35)
        for line in self.fit_words(text, font, width):
            self.pen.text((x, y), line, font=font, fill=fill)
            y += step
        return y

    def rule(self, y, thick=2, x0=None, x1=None):
        self.pen.line(
            [(x0 if x0 is not None else self.margin, y),
             (x1 if x1 is not None else self.right, y)],
            fill=DIVIDER, width=thick)
        return y

    def flag(self, label, x, y):
        """A small red kicker line above a story."""
        self.pen.text((x, y), label, font=self.typeface(SANS_BOLD, 15),
                      fill=CRIMSON)
        return y + 21

    def story(self, x, y, width, label, headline, body,
              head_size=23, body_size=16):
        y = self.flag(label, x, y)
        y = self.block(headline, self.typeface(SERIF_BOLD, head_size),
                       x, y, width, spacing=head_size + 7)
        y += 4
        y = self.block(body, self.typeface(SANS, body_size),
                       x, y, width, spacing=int(body_size * 1.36))
        return y

    def masthead(self):
        self.pen.rectangle([(0, 0), (CANVAS_W, 96)], fill=NAVY)
        title = "THE WORLD IN ONE DAY"
        font = self.typeface(SERIF_BOLD, 48)
        self.pen.text(((CANVAS_W - self.pen.textlength(title, font=font)) / 2,
                       22), title, font=font, fill=(255, 255, 255))
        date = "FRIDAY, 27 NOVEMBER 2026"
        dfont = self.typeface(SANS_BOLD, 26)
        self.pen.text(((CANVAS_W - self.pen.textlength(date, font=dfont)) / 2,
                       110), date, font=dfont, fill=NAVY)
        tag = "Six stories that defined the day — from Washington to Honiara"
        tfont = self.typeface(SERIF_ITALIC, 17)
        self.pen.text(((CANVAS_W - self.pen.textlength(tag, font=tfont)) / 2,
                       146), tag, font=tfont, fill=MUTED)

    def save(self, path="entry.png"):
        self.sheet.save(path)
        print("saved", path, self.sheet.size)


def main():
    page = FrontPage()
    page.masthead()

    # ---------- lead: Trump and Putin ----------
    y = 182
    y = page.flag("DIPLOMACY  •  WASHINGTON", page.margin, y)
    y = page.block("Trump tells Putin to \u201cpull back\u201d aggression across Europe",
                   page.typeface(SERIF_BOLD, 35), page.margin, y,
                   page.right - page.margin, spacing=42)
    y += 5
    y = page.block(
        "The US president says he urged Vladimir Putin, in talks in China last "
        "week, to end military aggression across Europe so a deal to stop the "
        "Ukraine war can be struck quickly. Kyiv warns Russia is readying a new "
        "mass strike on its power grid, and President Zelensky tells the BBC "
        "Washington is too focused on the Middle East.",
        page.typeface(SANS, 18), page.margin, y,
        page.right - page.margin, spacing=24)
    page.rule(y + 12)

    # ---------- first pair ----------
    col = (page.right - page.margin - 28) // 2
    y = y + 26
    left_end = page.story(page.margin, y, col, "WEATHER  •  NEW YORK",
                          "Thanksgiving storm floods the East Coast",
                          "A major storm lashes the US East Coast on Thanksgiving, "
                          "flooding streets and grounding flights. New York postpones "
                          "the 100th Macy\u2019s parade for the first time, and more "
                          "than half a million homes lose power.")
    right_end = page.story(page.margin + col + 28, y, col,
                           "TECHNOLOGY  •  WASHINGTON",
                           "FCC clears SpaceX\u2019s million-satellite AI network",
                           "US regulators authorise SpaceX to launch up to one "
                           "million solar-powered satellites \u2014 the \u201cStarmind\u201d "
                           "constellation \u2014 to run AI data centres in orbit, a "
                           "first that scientists greet with scepticism.")
    y = max(left_end, right_end) + 10
    page.rule(y, thick=1)

    # ---------- second pair ----------
    y += 14
    left_end = page.story(page.margin, y, col, "AFRICA  •  BISSAU",
                          "Guinea-Bissau junta delays election by two years",
                          "Military leaders push the planned presidential election "
                          "back to November 2028, in the latest blow to the "
                          "country\u2019s return to civilian rule.")
    right_end = page.story(page.margin + col + 28, y, col,
                           "ASIA-PACIFIC  •  HONIARA",
                           "Solomon Islands signs security pact with Australia",
                           "Honiara signs a security treaty with Canberra that "
                           "bars foreign military bases, as Pacific island states "
                           "are courted by rival powers.")
    y = max(left_end, right_end) + 10
    page.rule(y, thick=1)

    # ---------- full width: Egypt ----------
    y += 14
    y = page.flag("MIDDLE EAST  •  CAIRO", page.margin, y)
    y = page.block("Egypt tanker crash kills 31; driver arrested",
                   page.typeface(SERIF_BOLD, 23), page.margin, y,
                   page.right - page.margin, spacing=29)
    y += 4
    y = page.block(
        "Egyptian authorities arrest a motorist after a highway collision sets a "
        "fuel tanker ablaze, killing 31 people \u2014 one of the deadliest road "
        "crashes in the country in years.",
        page.typeface(SANS, 16), page.margin, y,
        page.right - page.margin, spacing=22)
    page.rule(y + 10)

    # ---------- also today + sources ----------
    y += 24
    page.pen.text((page.margin, y), "ALSO TODAY",
                  font=page.typeface(SANS_BOLD, 15), fill=CRIMSON)
    y = page.block(
        "Diesel tanker capsizes off Ibiza, one dead  \u2022  Bangkok refinery blast "
        "injures nine  \u2022  Two Italians killed in drone strike on Kuwait  \u2022  "
        "Pope Leo XIV to vote in US midterms by mail",
        page.typeface(SANS, 15), page.margin + 108, y - 1,
        page.right - page.margin - 108, spacing=20)
    y += 12
    page.rule(y, thick=1)
    y += 10
    credit = ("Sources: Reuters  \u2022  BBC News  \u2022  Associated Press  \u2022  "
              "The New York Times  \u2022  Al Jazeera  \u2022  The Guardian")
    cfont = page.typeface(SANS, 13)
    page.pen.text(((CANVAS_W - page.pen.textlength(credit, font=cfont)) / 2, y),
                  credit, font=cfont, fill=MUTED)
    assert y + 20 <= CANVAS_H - 8, f"overflow: footer ends at {y + 20}"
    page.save("entry.png")


if __name__ == "__main__":
    main()
