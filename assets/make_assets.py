"""Banner and overview diagram, light and dark, for each image's README repository.

    python3 make_assets.py OUT_ROOT   ->  OUT_ROOT/<image>-image/assets/{banner,overview}-{light,dark}.svg
"""
import html
import os
import sys

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

IMAGES = {
    "oai-gnb": {"accent": ("#1f6feb", "#4c8dff"),
                "tagline": "The 5G gNB that is also an Ambient IoT Reader"},
    "oai-nr-ue": {"accent": ("#0f8a6a", "#2fc79a"),
                  "tagline": "The 5G UE that reads Ambient IoT Tags"},
    "oai-amber": {"accent": ("#b7791f", "#f0b43c"),
                  "tagline": "Battery-free Ambient IoT devices on real waveforms"},
}
CORE = ("#6e7781", "#8b949e")

THEME = {
    "light": {"bg0": "#f6f8fa", "bg1": "#ffffff", "fg": "#1f2328", "muted": "#59636e", "line": "#d1d9e0",
              "box": "#ffffff", "edge": "#8c959f", "tint": "1f"},
    "dark": {"bg0": "#0d1117", "bg1": "#161b22", "fg": "#e6edf3", "muted": "#9198a1", "line": "#3d444d",
             "box": "#151b23", "edge": "#6e7681", "tint": "33"},
}


def esc(s):
    return html.escape(s, quote=True)


def accent(name, theme):
    pair = IMAGES[name]["accent"] if name in IMAGES else CORE
    return pair[0] if theme == "light" else pair[1]


def banner(name, theme):
    t, a = THEME[theme], accent(name, theme)
    w, h = 1280, 300
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="{esc(name)}: {esc(IMAGES[name]["tagline"])}">',
           f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
           f'<stop offset="1" stop-color="{t["bg0"]}"/></linearGradient></defs>',
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#g)" stroke="{t["line"]}"/>']
    # the motif: a Reader's carrier going out, and Tags answering with small reflections
    cx, cy = 150, 150
    out.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{a}"/>')
    for i, r in enumerate((44, 74, 104)):
        out.append(f'<path d="M {cx + r * 0.62:.1f} {cy - r * 0.78:.1f} A {r} {r} 0 0 1 {cx + r * 0.62:.1f} '
                   f'{cy + r * 0.78:.1f}" fill="none" stroke="{a}" stroke-width="5" stroke-linecap="round" '
                   f'opacity="{0.95 - i * 0.25:.2f}"/>')
    for tx, ty in ((292, 98), (312, 156), (290, 212)):
        out.append(f'<rect x="{tx - 7}" y="{ty - 7}" width="14" height="14" rx="3" fill="{t["fg"]}" opacity="0.8"/>')
        out.append(f'<path d="M {tx - 14} {ty - 11} A 15 15 0 0 0 {tx - 14} {ty + 11}" fill="none" stroke="{a}" '
                   f'stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
    x = 380
    out += [f'<text x="{x}" y="88" font-family="{FONT}" font-size="19" font-weight="600" letter-spacing="2.5" '
            f'fill="{t["muted"]}">GHCR.IO/NAYREED</text>',
            f'<text x="{x}" y="158" font-family="{MONO}" font-size="72" font-weight="700" fill="{t["fg"]}">'
            f'{esc(name)}</text>',
            f'<text x="{x}" y="206" font-family="{FONT}" font-size="29" font-weight="600" fill="{a}">'
            f'{esc(IMAGES[name]["tagline"])}</text>',
            f'<text x="{x}" y="246" font-family="{FONT}" font-size="19" fill="{t["muted"]}">'
            '3GPP Rel-19 Ambient IoT  ·  built on OpenAirInterface  ·  tested end to end in CI</text>',
            '</svg>']
    return "\n".join(out) + "\n"


# The deployment, every container one box: (key, x, y, w, h, image that runs it, title, lines)
BOXES = [
    ("core", 40, 24, 360, 82, "core", "OAI 5G Core", ["AMF · SMF · UPF", "oaisoftwarealliance images"]),
    ("sink", 560, 24, 360, 82, "oai-amber", "amber.sink", ["receives the Tag data", "the UE delivers over 5G"]),
    ("gnb", 40, 156, 360, 96, "oai-gnb", "gNB  ·  nr-softmodem",
     ["A-IoT Reader: R2D in free DL PRBs,", "D2R decoded in reserved UL PRBs"]),
    ("ue", 560, 156, 360, 96, "oai-nr-ue", "UE  ·  nr-uesoftmodem",
     ["A-IoT Reader set up by the gNB,", "Tag data up its PDU session"]),
    ("hub", 300, 304, 360, 82, "oai-amber", "rfsim_hub", ["the shared air: every node's IQ samples,", "added up as each would hear them"]),
    ("tags", 40, 436, 280, 82, "oai-amber", "amber-tag  × N", ["harvest energy, decode R2D,", "answer by backscatter (D2R)"]),
    ("cw", 340, 436, 280, 82, "oai-amber", "CW node", ["the carrier the Tags reflect,", "always on, or between R2Ds"]),
    ("reader", 640, 436, 280, 82, "oai-amber", "amber-reader", ["a Reader of its own,", "with no 5G cell"]),
]
# (from, to, label, dashed): points are box edges, chosen per edge
EDGES = [
    ((220, 106), (220, 156), "NG", False),
    ((400, 65), (560, 65), "N6", False),
    ((740, 156), (740, 106), "Tag data", True),
    ((220, 252), (380, 304), "", False),
    ((740, 252), (580, 304), "", False),
    ((420, 386), (180, 436), "", False),
    ((480, 386), (480, 436), "", False),
    ((540, 386), (780, 436), "", False),
]


def overview(name, theme):
    t = THEME[theme]
    w, h = 960, 600
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
           'aria-label="An A-IoT deployment: the OAI 5G core, the gNB and the UE as Readers, rfsim_hub, '
           'Amber Tags, a CW node and amber.sink, with the image each container runs">',
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["bg1"]}" stroke="{t["line"]}"/>']
    for (x1, y1), (x2, y2), label, dashed in EDGES:
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["edge"]}" stroke-width="2"{dash}/>')
        if label:
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
            vertical = x1 == x2
            out.append(f'<text x="{lx + (10 if vertical else 0):.0f}" y="{ly + (5 if vertical else -8):.0f}" '
                       f'font-family="{FONT}" font-size="13" font-weight="600" fill="{t["muted"]}"'
                       f'{"" if vertical else " text-anchor=\"middle\""}>{esc(label)}</text>')
    for key, x, y, bw, bh, owner, title, lines in BOXES:
        a = accent(owner, theme)
        mine = owner == name
        fill = a + t["tint"] if mine else t["box"]
        stroke, sw = (a, 2.5) if mine else (t["line"], 1.2)
        dash = ' stroke-dasharray="5 4"' if owner == "core" else ""
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{fill}" stroke="{stroke}" '
                   f'stroke-width="{sw}"{dash}/>')
        out.append(f'<rect x="{x}" y="{y + 10}" width="5" height="{bh - 20}" rx="2.5" fill="{a}"/>')
        out.append(f'<text x="{x + 18}" y="{y + 28}" font-family="{FONT}" font-size="16.5" font-weight="700" '
                   f'fill="{t["fg"]}">{esc(title)}</text>')
        for i, line in enumerate(lines):
            out.append(f'<text x="{x + 18}" y="{y + 50 + i * 19}" font-family="{FONT}" font-size="13.5" '
                       f'fill="{t["muted"] if not mine else t["fg"]}">{esc(line)}</text>')
        if owner != "core":
            chip = owner
            cw_ = 9 + len(chip) * 7.6
            out.append(f'<rect x="{x + bw - cw_ - 10}" y="{y + 12}" width="{cw_:.0f}" height="20" rx="10" '
                       f'fill="{a}{"" if mine else t["tint"]}"/>')
            out.append(f'<text x="{x + bw - 10 - cw_ / 2:.0f}" y="{y + 26}" font-family="{MONO}" font-size="12" '
                       f'font-weight="600" fill="{t["bg1"] if mine else a}" text-anchor="middle">{esc(chip)}</text>')
    # legend
    lx = 40
    out.append(f'<text x="{lx}" y="560" font-family="{FONT}" font-size="13" font-weight="600" fill="{t["muted"]}">'
               'Runs in:</text>')
    lx += 70
    for owner, label in (("oai-gnb", "oai-gnb"), ("oai-nr-ue", "oai-nr-ue"), ("oai-amber", "oai-amber"),
                         ("core", "OAI's official core images")):
        a = accent(owner, theme)
        out.append(f'<rect x="{lx}" y="548" width="14" height="14" rx="4" fill="{a}"/>')
        out.append(f'<text x="{lx + 21}" y="560" font-family="{FONT}" font-size="13" fill="{t["fg"]}"'
                   f'{" font-weight=\"700\"" if owner == name else ""}>{esc(label)}</text>')
        lx += 34 + len(label) * 7.4
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(root):
    for name in IMAGES:
        d = os.path.join(root, name + "-image", "assets")
        os.makedirs(d, exist_ok=True)
        for theme in THEME:
            with open(os.path.join(d, f"banner-{theme}.svg"), "w") as f:
                f.write(banner(name, theme))
            with open(os.path.join(d, f"overview-{theme}.svg"), "w") as f:
                f.write(overview(name, theme))


if __name__ == "__main__":
    main(sys.argv[1])
