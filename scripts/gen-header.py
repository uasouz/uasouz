#!/usr/bin/env python3
"""Generate the animated terminal header SVGs (dark + light) for the profile README.

Usage: python3 scripts/gen-header.py   -> writes assets/terminal-dark.svg and assets/terminal-light.svg

Each command is "typed" by growing a clip rect one character at a time (SMIL,
which GitHub's image proxy passes through), then its output fades in.
Edit SCRIPT below to change the content.
"""
from pathlib import Path
from xml.sax.saxutils import escape

FONT = 15
CW = FONT * 0.602          # monospace advance width
LH = 24                    # line height
PAD_X, TOP = 28, 66        # text origin inside the window
W = 860
TYPE = 0.055               # seconds per typed char
PAUSE = 0.45               # pause after a command before output
GAP = 0.7                  # pause after output before next prompt

THEMES = {
    "dark": dict(win="#0d1117", bar="#161b22", border="#30363d", fg="#e6edf3", dim="#8b949e",
                 prompt="#7ee787", path="#79c0ff", accent="#d2a8ff", warn="#ffa657",
                 go="#00ADD8", c="#A8B9CC", kotlin="#B191FF", ts="#4F9BE8", py="#FFD43B", gql="#F06BC1"),
    "light": dict(win="#ffffff", bar="#f6f8fa", border="#d0d7de", fg="#1f2328", dim="#59636e",
                  prompt="#1a7f37", path="#0969da", accent="#8250df", warn="#bc4c00",
                  go="#007D9C", c="#39457E", kotlin="#7F52FF", ts="#3178C6", py="#3572A5", gql="#C2177F"),
}

# (command, [output lines]); an output line is a list of (text, color-key, bold)
SCRIPT = [
    ("whoami", [
        [("Vinícius Lopes", "fg", True), (" · software developer · mobile → backend", "dim", False)],
        [("# code more, talk less.", "dim", False)],
    ]),
    ("cat stack.txt", [
        [("go", "go", True), ("  ·  ", "dim", False), ("c", "c", True), ("  ·  ", "dim", False),
         ("kotlin", "kotlin", True), ("  ·  ", "dim", False), ("typescript", "ts", True),
         ("  ·  ", "dim", False), ("python", "py", True), ("  ·  ", "dim", False), ("graphql", "gql", True)],
    ]),
    ("ls ~/projects --featured", [
        [("tms/", "path", True), ("   node-cnab-toolkit/", "path", True),
         ("   rinha-backend-go/", "path", True), ("   brazil-banks-validators/", "path", True)],
    ]),
    ("open https://vinicius.signa.dev.br", [
        [("→ ", "warn", True), ("portfolio, posts and contact — say hi!", "accent", False)],
    ]),
]

PROMPT = [("vinicius", "prompt", True), ("@", "dim", False), ("signa", "prompt", True),
          (" ~ ", "path", True), ("$ ", "fg", False)]


BOLD = ' font-weight="700"'


def spans(parts, t):
    return "".join(
        f'<tspan fill="{t[c]}"{BOLD if b else ""}>{escape(s).replace(" ", "\u00a0")}</tspan>'
        for s, c, b in parts)


def plen(parts):
    return sum(len(s) for s, _, _ in parts)


def build(theme):
    t = THEMES[theme]
    out, defs = [], []
    y, clock, n = TOP, 0.6, 0
    px = PAD_X + plen(PROMPT) * CW

    for cmd, lines in SCRIPT:
        n += 1
        # prompt appears, then command is typed
        out.append(f'<text x="{PAD_X}" y="{y}" opacity="0">{spans(PROMPT, t)}'
                   f'<set attributeName="opacity" to="1" begin="{clock:.2f}s" fill="freeze"/></text>')
        steps = ";".join(f"{i * CW:.1f}" for i in range(len(cmd) + 1)) + f";{W}"
        dur = (len(cmd) + 1) * TYPE
        defs.append(f'<clipPath id="c{n}"><rect x="{px:.1f}" y="{y - LH + 6}" height="{LH}" width="0">'
                    f'<animate attributeName="width" values="{steps}" calcMode="discrete" '
                    f'begin="{clock + 0.25:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>')
        out.append(f'<text x="{px:.1f}" y="{y}" fill="{t["fg"]}" clip-path="url(#c{n})">{escape(cmd)}</text>')
        clock += 0.25 + dur + PAUSE
        y += LH
        for i, parts in enumerate(lines):
            out.append(f'<text x="{PAD_X}" y="{y}" opacity="0">{spans(parts, t)}'
                       f'<animate attributeName="opacity" from="0" to="1" begin="{clock + i * 0.12:.2f}s" '
                       f'dur="0.35s" fill="freeze"/></text>')
            y += LH
        clock += GAP
        y += 8

    # final prompt with blinking block cursor
    out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{clock:.2f}s" fill="freeze"/>'
               f'<text x="{PAD_X}" y="{y}">{spans(PROMPT, t)}</text>'
               f'<rect x="{px + 1:.1f}" y="{y - FONT + 2}" width="{CW:.1f}" height="{FONT + 3}" fill="{t["prompt"]}">'
               f'<animate attributeName="opacity" values="1;0" dur="1.06s" calcMode="discrete" '
               f'repeatCount="indefinite"/></rect></g>')

    H = y + 26
    title = "vinicius@signa: ~"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal: Vinícius Lopes, software developer. Stack: Go, C, Kotlin, TypeScript, Python, GraphQL.">
<defs>{"".join(defs)}
<linearGradient id="glow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["path"]}" stop-opacity=".18"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity=".18"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{t["win"]}" stroke="url(#glow)" stroke-width="2"/>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="11.5" fill="none" stroke="{t["border"]}"/>
<path d="M1.5 13a11.5 11.5 0 0 1 11.5-11.5h{W - 27}a11.5 11.5 0 0 1 11.5 11.5v25h-{W - 3}z" fill="{t["bar"]}"/>
<line x1="1.5" y1="38.5" x2="{W - 1.5}" y2="38.5" stroke="{t["border"]}"/>
<circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
<text x="{W / 2}" y="25" text-anchor="middle" fill="{t["dim"]}" font-size="13" font-family="ui-monospace,Menlo,Consolas,monospace">{title}</text>
<g font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace" font-size="{FONT}" xml:space="preserve">
{chr(10).join(out)}
</g>
</svg>
'''


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent / "assets"
    for name in THEMES:
        (root / f"terminal-{name}.svg").write_text(build(name), encoding="utf-8")
        print("wrote", root / f"terminal-{name}.svg")
