"""Render World in One Day using only deterministic standard-library code.

Python 3.13 compatible. No fonts, images, network, clock, or random input.
"""

import os
from pathlib import Path
import struct
import zlib


WIDTH = HEIGHT = 1024
PAPER = (245, 240, 225)
INK = (30, 33, 31)
RED = (157, 43, 34)
FAINT = (207, 199, 178)
PALE = (231, 224, 205)

# Each glyph is a hand-defined, five-by-seven bitmap. Lowercase is rendered
# as small capitals by text(); every visible mark comes from these bitmaps.
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01111/10000/10000/10000/10000/10000/01111",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01111/10000/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "11111/00100/00100/00100/00100/00100/11111",
    "J": "00111/00010/00010/00010/10010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/11001/10101/10011/10011/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/10101/01010",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/10000/11110/00001/00001/11110",
    "6": "01110/10000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00001/01110",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/00110/00110",
    ",": "00000/00000/00000/00000/00110/00110/00100",
    ":": "00000/00110/00110/00000/00110/00110/00000",
    ";": "00000/00110/00110/00000/00110/00110/00100",
    "'": "00100/00100/00000/00000/00000/00000/00000",
    "-": "00000/00000/00000/11111/00000/00000/00000",
    "/": "00001/00001/00010/00100/01000/10000/10000",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "+": "00000/00100/00100/11111/00100/00100/00000",
}


class Canvas:
    def __init__(self):
        self.pixels = bytearray(bytes(PAPER) * WIDTH * HEIGHT)

    def rect(self, x, y, width, height, color=INK):
        """Paint an integer-aligned rectangle; reject accidental overflow."""
        if not (0 <= x <= x + width <= WIDTH and
                0 <= y <= y + height <= HEIGHT):
            raise ValueError(f"Rectangle outside canvas: {(x, y, width, height)}")
        row = bytes(color) * width
        for yy in range(y, y + height):
            offset = (yy * WIDTH + x) * 3
            self.pixels[offset:offset + len(row)] = row

    @staticmethod
    def measure(value, scale=1):
        return max(0, len(value) * 6 - 1) * scale

    def text(self, value, x, y, scale=1, color=INK):
        for character in value.upper():
            for yy, row in enumerate(FONT[character].split("/")):
                for xx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + xx * scale, y + yy * scale,
                                  scale, scale, color)
            x += 6 * scale

    def centered(self, value, x, y, width, scale=1, color=INK):
        self.text(value, x + (width - self.measure(value, scale)) // 2,
                  y, scale, color)

    def wrapped(self, value, x, y, width, scale=2, leading=16):
        """Word-wrap without system fonts; return the next free baseline."""
        line = ""
        for word in value.split():
            if self.measure(word, scale) > width:
                raise ValueError(f"Word too wide: {word}")
            candidate = f"{line} {word}" if line else word
            if self.measure(candidate, scale) > width:
                self.text(line, x, y, scale)
                y += leading
                line = word
            else:
                line = candidate
        if line:
            self.text(line, x, y, scale)
            y += leading
        return y

    def png(self):
        """Encode RGB scanlines with no metadata, timestamps, or platform data."""
        def chunk(kind, payload):
            crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
            return (struct.pack(">I", len(payload)) + kind + payload
                    + struct.pack(">I", crc))

        stride = WIDTH * 3
        scanlines = b"".join(
            b"\x00" + self.pixels[y * stride:(y + 1) * stride]
            for y in range(HEIGHT)
        )
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT,
                                            8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(scanlines, level=9))
                + chunk(b"IEND", b""))


def school_illustration(c):
    """A restrained, explicitly labelled editorial diagram, not a photo."""
    x, y = 690, 222
    c.rect(x, y, 298, 176, PALE)
    # Stepped mountain silhouettes and a shared ground line.
    for offset, top, width in [(0, 60, 44), (32, 43, 48), (68, 28, 40),
                               (100, 49, 52), (146, 35, 48),
                               (184, 57, 56), (230, 39, 68)]:
        c.rect(x + offset, y + top, width, 100 - top, FAINT)
    c.rect(x + 12, y + 139, 274, 2)
    # School to the left, explosives depot to the right.
    c.rect(x + 23, y + 86, 139, 53, PAPER)
    c.rect(x + 19, y + 79, 147, 8)
    c.rect(x + 81, y + 117, 18, 22)
    for wx in (34, 62, 110, 138):
        c.rect(x + wx, y + 96, 12, 13)
    c.rect(x + 204, y + 102, 71, 37, PAPER)
    c.rect(x + 200, y + 96, 79, 7, RED)
    for wx in (216, 242):
        c.rect(x + wx, y + 115, 13, 24, RED)
    c.centered("SCHOOL", x + 19, y + 153, 147)
    c.centered("DEPOT", x + 200, y + 153, 79, color=RED)
    c.text("EDITORIAL DIAGRAM / ASADABAD", x, y + 187)


def story(c, x, y, label, headline, body, source):
    width = 300
    c.text(label, x, y, color=RED)
    c.text(source, x + width - c.measure(source), y, color=RED)
    bottom = c.wrapped(headline, x, y + 18, width)
    bottom = c.wrapped(body, x, bottom + 8, width)
    if bottom > y + 186:
        raise ValueError(f"Story exceeds its column: {headline} ({bottom - y})")


def render():
    c = Canvas()
    c.rect(36, 28, 952, 1)
    c.text("SATURDAY 28 NOVEMBER 2026", 36, 39)
    edition = "WORLD IN ONE DAY"
    c.text(edition, 988 - c.measure(edition), 39)
    c.rect(36, 55, 952, 1)
    c.centered("WORLD IN ONE DAY", 36, 66, 952, scale=9)
    c.centered("A DAILY BRIEFING / WORLD AFFAIRS, ECONOMY & SPORT",
               36, 146, 740, scale=2)
    # A compact corner box keeps the illustrative weather out of the news grid.
    c.rect(806, 134, 182, 40, FAINT)
    c.rect(807, 135, 180, 38, PALE)
    c.text("WEATHER / 28 NOV", 814, 138, color=RED)
    for city, temperature, y in [("JAKARTA", "31C", 148),
                                  ("LONDON", "7C", 156),
                                  ("NEW YORK", "4C", 164)]:
        c.text(city, 814, y)
        c.text(temperature, 979 - c.measure(temperature), y)
    c.rect(36, 176, 952, 4)
    c.rect(36, 184, 952, 1)

    c.rect(36, 200, 104, 17, RED)
    c.text("LEAD STORY", 45, 205, color=PAPER)
    c.text("AFGHANISTAN / AP + REUTERS", 155, 205)
    c.rect(36, 222, 642, 3, RED)
    for line, y in [("BLAST BY AFGHAN", 231),
                    ("SCHOOL KILLS SEVEN", 277), ("STUDENTS", 323)]:
        if c.measure(line, scale=6) > 642:
            raise ValueError(f"Hero headline exceeds its column: {line}")
        c.text(line, 36, y, scale=6)
    c.wrapped(
        "An explosion at a mining-explosives depot beside a middle school "
        "in Asadabad, Kunar province, killed seven students and injured up to 99 "
        "people Saturday morning. Officials say negligence at the depot "
        "appears to have caused the blast.",
        36, 374, 618, leading=18,
    )
    school_illustration(c)
    c.rect(690, 430, 3, 46, RED)
    c.text("7", 706, 430, scale=5, color=RED)
    c.text("STUDENTS KILLED", 752, 433)
    c.text("UP TO 99 INJURED", 752, 452)
    c.rect(36, 494, 952, 3)

    for x in (348, 672):
        c.rect(x, 512, 1, 390, FAINT)
    story(c, 36, 512, "01 / ISRAEL", "NETANYAHU OFFERS UNITY "
          "GOVERNMENT TO RIVAL EISENKOT",
          "Israel's PM said he would be willing to temporarily relinquish power in a "
          "unity government led first by Gadi Eisenkot.", "REUTERS")
    story(c, 360, 512, "02 / COMMERCE", "BLACK FRIDAY ONLINE "
          "SPENDING HITS A RECORD 13.1 BILLION DOLLARS",
          "US online sales rose 11 percent to $13.1 billion, Adobe "
          "Analytics said. Shoppers snapped up toys and AI gadgets.", "REUTERS")
    story(c, 684, 512, "03 / WAR", "RECORD DRONE NIGHT OVER "
          "UKRAINE AND RUSSIA",
          "Russia says it downed 1,246 Ukrainian drones overnight. Ukraine says "
          "Russia launched 162 drones. Kyiv proposed a Black Sea ceasefire for food "
          "exports.", "REUTERS")

    for x in (36, 360, 684):
        c.rect(x, 704, 300, 1, FAINT)
    story(c, 36, 720, "04 / SAUDI ARABIA", "SAUDI DEFENCES DOWN "
          "HOUTHI MISSILE AIMED AT RIYADH",
          "Air defences intercepted a Houthi cruise missile aimed at "
          "Riyadh, the third weapon type fired at the kingdom in 72 hours.",
          "BRIEF")
    story(c, 360, 720, "05 / TAIWAN", "TAIWAN VOTES AS CHINA "
          "SENDS 33 WARPLANES OVERHEAD",
          "Local elections spanned 22 cities and counties, alongside a "
          "referendum on reversing the nuclear-free energy policy.", "REUTERS")
    story(c, 684, 720, "06 / GERMANY", "GERMANY PASSES RECORD "
          "556 BILLION EURO BUDGET",
          "The Bundestag passed a record 2027 budget of 556 billion "
          "euros, with 210.4 billion euros in new borrowing.", "BRIEF")

    c.rect(36, 918, 952, 61, INK)
    c.text("SPORT", 49, 931, scale=2, color=PAPER)
    c.text("4-0", 49, 953, scale=2, color=PAPER)
    c.text("BRENTFORD ROUT MANCHESTER UNITED 4-0", 136, 931,
           scale=3, color=PAPER)
    c.text("CALLUM WILSON SCORED TWICE IN THE FIRST HALF / PREMIER LEAGUE",
           136, 962, scale=2, color=PAPER)
    c.rect(36, 985, 952, 33, PALE)
    c.rect(36, 985, 952, 1)
    c.text("INSIDE: GLOBAL TRADE P02 / CLIMATE WATCH P03 / WEEKEND CULTURE P04",
           49, 992)
    c.text("WORLD IN ONE DAY - SATURDAY EDITION", 49, 1005)
    c.text("01", 975, 1005)
    return c.png()


def main():
    data = render()
    if len(data) > 1024 * 1024:
        raise ValueError("PNG exceeds the 1 MiB limit")
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output.mkdir(parents=True, exist_ok=True)
    destination = output / "entry.png"
    destination.write_bytes(data)
    print(f"Wrote {destination} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
