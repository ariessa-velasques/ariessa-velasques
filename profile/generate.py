#!/usr/bin/env python3
"""Generates the SVG cards used by the profile README (light + dark variants).

Run:  python3 profile/generate.py
Icons for the stack tiles come from Simple Icons (CC0), stored in profile/icons/.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
ICONS = OUT / "icons"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Mono',Consolas,Menlo,monospace"
RM = "@media (prefers-reduced-motion: no-preference)"

# Night-city purple + frog green palette, taken from the banner.
THEMES = {
    "dark": dict(
        border="#2e2a45", text="#efeefa", muted="#a6a3bf", dim="#6c6888",
        frog="#9fe07f", frog_bg="#1c2a1c", frog_mid="#4b6e42",
        violet="#b8a4ff", violet_bg="#231d3d", violet_mid="#584a8f",
        sky="#83cdf7", sky_bg="#16263a", sky_mid="#3c6286",
        pink="#ff9fcf", pink_bg="#3a1c2e", pink_mid="#8a4a6c",
    ),
    "light": dict(
        border="#dcd8ec", text="#1d1a2e", muted="#5d5975", dim="#9a96b0",
        frog="#2f7d1f", frog_bg="#eaf6e3", frog_mid="#a9d496",
        violet="#5b3fd1", violet_bg="#efebff", violet_mid="#bdb0f2",
        sky="#1667a3", sky_bg="#e5f2fc", sky_mid="#9cc7e8",
        pink="#b8327a", pink_bg="#fdeaf4", pink_mid="#eba9cb",
    ),
}


def t(x, y, s, size, weight=400, fill="#000", anchor="start", font=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra} '
            f'xml:space="preserve">{escape(s)}</text>')


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
            f'height="{h}" role="img">\n<title>{escape(title)}</title>\n{body}\n</svg>\n')


def frame(w, h, c):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{c["border"]}"/>'


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


def both(name, fn):
    for mode, c in THEMES.items():
        write(f"{name}-{mode}.svg", fn(c))


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > max_chars and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- headers
def section(num, cmd, label):
    """Terminal prompt where the command 'types' itself, with a blinking cursor."""
    cw = 10.84  # approx monospace advance at 18px
    prompt = f"{num} ariessa@frogpond:~$ "
    w = int(len(prompt + cmd) * cw + 30)

    def fn(c):
        px = len(prompt) * cw
        cmdw = len(cmd) * cw
        n = len(cmd)
        style = (f"<style>{RM}{{.cmd{{animation:type 8s steps({n}) infinite}}"
                 f".cur{{animation:move 8s steps({n}) infinite,blink .9s steps(1) infinite}}}}"
                 "@keyframes type{0%,8%{clip-path:inset(0 100% 0 0)}30%,88%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 100% 0 0)}}"
                 f"@keyframes move{{0%,8%{{transform:translateX(-{cmdw:.1f}px)}}30%,88%{{transform:none}}100%{{transform:translateX(-{cmdw:.1f}px)}}}}"
                 "@keyframes blink{50%{opacity:0}}</style>")
        head = (f'<text x="0" y="22" font-family="{MONO}" font-size="18" xml:space="preserve">'
                f'<tspan fill="{c["dim"]}">{num} </tspan>'
                f'<tspan fill="{c["frog"]}" font-weight="700">ariessa</tspan>'
                f'<tspan fill="{c["dim"]}">@</tspan>'
                f'<tspan fill="{c["violet"]}">frogpond</tspan>'
                f'<tspan fill="{c["dim"]}">:</tspan><tspan fill="{c["sky"]}">~</tspan>'
                f'<tspan fill="{c["dim"]}">$ </tspan></text>')
        body = (style + head +
                t(f"{px:.1f}", 22, cmd, 18, 700, c["text"], font=MONO, extra='class="cmd"') +
                f'<rect class="cur" x="{px + cmdw + 2:.1f}" y="6" width="9" height="20" rx="2" fill="{c["pink"]}"/>')
        return svg(w, 32, f"{label}", body)
    return fn, w


# ---------------------------------------------------------------- link buttons
LINK_ICONS = {
    "linkedin": '<rect x="2.5" y="2.5" width="15" height="15" rx="3.5"/><path d="M6.5 9v5M6.5 6.2v.1M9.8 14V9M9.8 11.3c0-1.5.8-2.3 2-2.3s1.8.8 1.8 2.3V14"/>',
    "github": '<path d="M7.5 16.5c-3 1-3-1.5-4.2-1.8M12.5 18v-2.7c0-.8.1-1.2-.4-1.7 2.2-.3 4.4-1.1 4.4-4.8a3.7 3.7 0 0 0-1-2.6 3.5 3.5 0 0 0-.1-2.6s-.8-.3-2.7 1a9.2 9.2 0 0 0-4.9 0c-1.9-1.3-2.7-1-2.7-1a3.5 3.5 0 0 0-.1 2.6 3.7 3.7 0 0 0-1 2.6c0 3.7 2.2 4.5 4.4 4.8-.5.5-.5 1-.4 1.7V18"/>',
}


def link(label, sub, icon, accent):
    def fn(c):
        a, bg = c[accent], c[f"{accent}_bg"]
        body = (frame(412, 58, c) +
                f'<rect x="10" y="10" width="38" height="38" rx="10" fill="{bg}"/>'
                f'<g transform="translate(19 19)" fill="none" stroke="{a}" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round">{LINK_ICONS[icon]}</g>' +
                t(62, 27, label, 15, 600, c["text"]) +
                t(62, 45, sub, 12.5, 400, c["muted"]) +
                f'<path d="M382 34l10-10m-8 0h8v8" fill="none" stroke="{c["muted"]}" stroke-width="1.6" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
        return svg(412, 58, label, body)
    return fn


# ---------------------------------------------------------------- about cards
def art_cap(c, a, m):  # graduation cap, gently bobbing
    return (f"<style>{RM}{{.bob{{animation:bob 3.2s ease-in-out infinite}}}}"
            "@keyframes bob{50%{transform:translateY(-4px)}}</style>"
            f'<g class="bob"><path d="M18 46l30-14 30 14-30 14z" fill="none" stroke="{a}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M30 52v12c0 4 8 8 18 8s18-4 18-8V52" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<path d="M78 46v16" stroke="{m}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="78" cy="65" r="3" fill="{a}"/></g>')


def art_nodes(c, a, m):  # branching story graph, edges drawing in
    return (f"<style>{RM}{{.e{{stroke-dasharray:40;animation:draw 3.6s ease-in-out infinite}}}}"
            "@keyframes draw{0%{stroke-dashoffset:40}45%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-40}}</style>"
            f'<path class="e" d="M28 56C40 56 40 38 56 38M28 56c12 0 12 18 28 18M64 38h12" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<rect x="14" y="48" width="16" height="16" rx="4" fill="{a}"/>'
            f'<rect x="56" y="30" width="16" height="16" rx="4" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<rect x="56" y="66" width="16" height="16" rx="4" fill="none" stroke="{m}" stroke-width="2"/>'
            f'<circle cx="80" cy="38" r="4" fill="{m}"/>')


def art_beats(c, a, m):  # rhythm-game notes falling onto a judgement line
    lanes = ""
    for i, (x, d) in enumerate([(26, 0), (42, .5), (58, 1.0), (74, .25)]):
        lanes += (f'<rect class="n" style="animation-delay:{d}s" x="{x-6}" y="18" width="12" height="6" rx="3" '
                  f'fill="{a if i % 2 == 0 else m}"/>')
    return (f"<style>{RM}{{.n{{animation:fall 1.6s linear infinite}}}}"
            "@keyframes fall{0%{transform:translateY(0);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateY(54px);opacity:0}}</style>"
            f'<path d="M18 16v66M34 16v66M50 16v66M66 16v66M82 16v66" stroke="{m}" stroke-width="1" opacity=".6"/>'
            + lanes +
            f'<path d="M16 76h68" stroke="{a}" stroke-width="2.5" stroke-linecap="round"/>')


def art_frog(c, a, m):  # tiny frog that blinks
    return (f"<style>{RM}{{.lid{{animation:lid 4s infinite;transform-box:fill-box;transform-origin:center}}}}"
            "@keyframes lid{0%,90%,100%{transform:scaleY(0)}94%{transform:scaleY(1)}}</style>"
            f'<ellipse cx="48" cy="64" rx="28" ry="18" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<circle cx="36" cy="42" r="9" fill="{c[ "frog_bg"]}" stroke="{a}" stroke-width="2"/>'
            f'<circle cx="60" cy="42" r="9" fill="{c[ "frog_bg"]}" stroke="{a}" stroke-width="2"/>'
            f'<circle cx="37" cy="43" r="3.2" fill="{a}"/><circle cx="61" cy="43" r="3.2" fill="{a}"/>'
            f'<rect class="lid" x="27" y="33" width="18" height="18" rx="9" fill="{m}"/>'
            f'<rect class="lid" x="51" y="33" width="18" height="18" rx="9" fill="{m}"/>'
            f'<path d="M40 64q8 6 16 0" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round"/>')


def about(kicker, title, sub, accent, art):
    def fn(c):
        a, bg, m = c[accent], c[f"{accent}_bg"], c[f"{accent}_mid"]
        body = ('<clipPath id="c"><rect x=".5" y=".5" width="411" height="111" rx="14"/></clipPath>'
                f'<g clip-path="url(#c)"><rect width="96" height="112" fill="{bg}"/>{art(c, a, m)}</g>' +
                frame(412, 112, c) +
                t(116, 35, kicker, 13, 600, a, extra='letter-spacing="0.6"') +
                t(116, 62, title, 17, 600, c["text"]) +
                t(116, 85, sub, 14, 400, c["muted"]))
        return svg(412, 118, f"{kicker}: {title} ({sub})", body)
    return fn


# ---------------------------------------------------------------- featured project
def project_vn():
    title = "No-Code Visual Novel Engine"
    desc = ("A desktop tool that lets writers build entire visual novels without code: "
            "scene editor, character roster with expressions and a node-graph editor for "
            "branching stories. Exports a standalone game for Windows, Linux and macOS.")
    tags = ["Electron", "React", "TypeScript", "React Flow"]

    def fn(c):
        W, H = 828, 352
        v, vb, vm = c["violet"], c["violet_bg"], c["violet_mid"]
        f, p = c["frog"], c["pink"]
        line = "Will you take the left path... or the right one?"
        n = len(line)
        style = (f"<style>{RM}{{.ty{{animation:ty 7s steps({n}) infinite}}.ch{{animation:ch 7s ease-out infinite}}"
                 ".ed{stroke-dasharray:120;animation:ed 7s ease-in-out infinite}.pulse{animation:pl 1.4s ease-in-out infinite}}"
                 "@keyframes ty{0%,4%{clip-path:inset(0 100% 0 0)}40%,100%{clip-path:inset(0 0 0 0)}}"
                 "@keyframes ch{0%,44%{opacity:0;transform:translateY(6px)}52%,92%{opacity:1;transform:none}100%{opacity:0}}"
                 "@keyframes ed{0%,48%{stroke-dashoffset:120}70%,100%{stroke-dashoffset:0}}"
                 "@keyframes pl{50%{opacity:.35}}</style>")
        # left: game window with dialogue box
        game = (f'<rect x="36" y="26" width="400" height="124" rx="10" fill="{c["violet_bg"]}" stroke="{vm}" stroke-width="1.5"/>'
                f'<circle cx="52" cy="40" r="3.5" fill="{p}"/><circle cx="64" cy="40" r="3.5" fill="{vm}"/><circle cx="76" cy="40" r="3.5" fill="{vm}"/>'
                # character silhouette
                f'<circle cx="352" cy="74" r="16" fill="none" stroke="{f}" stroke-width="2"/>'
                f'<path d="M322 120c4-18 16-26 30-26s26 8 30 26" fill="none" stroke="{f}" stroke-width="2"/>'
                f'<circle cx="346" cy="72" r="2.2" fill="{f}"/><circle cx="358" cy="72" r="2.2" fill="{f}"/>'
                # dialogue box
                f'<rect x="50" y="98" width="372" height="42" rx="8" fill="{c["violet_bg"]}" stroke="{v}" stroke-width="1.5"/>'
                f'<rect x="60" y="91" width="58" height="16" rx="5" fill="{v}"/>' +
                t(89, 103, "Ari", 11, 700, vb, "middle", MONO) +
                t(62, 124, line, 12, 400, c["text"], font=MONO, extra='class="ty"') +
                f'<path class="pulse" d="M406 128l5 5 5-5" fill="none" stroke="{v}" stroke-width="1.6"/>'
                # choices
                f'<g class="ch"><rect x="120" y="56" width="92" height="22" rx="6" fill="{vb}" stroke="{v}"/>' +
                t(166, 71, "← left", 11, 600, v, "middle", MONO) +
                f'<rect x="220" y="56" width="92" height="22" rx="6" fill="{vb}" stroke="{p}"/>' +
                t(266, 71, "right →", 11, 600, p, "middle", MONO) + '</g>')
        # right: node graph
        graph = (f'<path class="ed" d="M520 88C560 88 560 52 600 52M520 88c40 0 40 36 80 36M672 52c40 0 40 36 80 36M672 124c40 0 40-36 80-36" '
                 f'fill="none" stroke="{vm}" stroke-width="2"/>'
                 f'<rect x="462" y="72" width="58" height="32" rx="8" fill="{vb}" stroke="{v}" stroke-width="1.5"/>' +
                 t(491, 92, "start", 11, 600, v, "middle", MONO) +
                 f'<rect x="600" y="36" width="72" height="32" rx="8" fill="{vb}" stroke="{v}" stroke-width="1.5"/>' +
                 t(636, 56, "forest", 11, 600, v, "middle", MONO) +
                 f'<rect x="600" y="108" width="72" height="32" rx="8" fill="{vb}" stroke="{p}" stroke-width="1.5"/>' +
                 t(636, 128, "city", 11, 600, p, "middle", MONO) +
                 f'<rect x="752" y="72" width="52" height="32" rx="8" fill="{f}"/>' +
                 t(778, 92, "end", 11, 700, c["frog_bg"], "middle", MONO))
        body = (style +
                f'<clipPath id="c"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14"/></clipPath>'
                f'<g clip-path="url(#c)"><rect width="{W}" height="172" fill="{vb}" opacity=".55"/>{game}{graph}</g>' +
                frame(W, H, c) +
                t(28, 206, title, 21, 600, c["text"], extra='letter-spacing="-0.2"') +
                t(W - 28, 206, "Capstone · UNIPAMPA", 13, 600, v, "end"))
        y = 234
        for ln in wrap(desc, 104):
            body += t(28, y, ln, 14.5, 400, c["muted"])
            y += 22
        x = 28
        for tag in tags:
            w = len(tag) * 7.6 + 22
            body += (f'<rect x="{x}" y="{H-50}" width="{w:.0f}" height="26" rx="13" fill="{vb}" stroke="{vm}"/>' +
                     t(f"{x + w/2:.1f}", H - 32, tag, 12.5, 500, v, "middle"))
            x += w + 8
        return svg(W, H, f"{title}. {desc} {' · '.join(tags)}", body)
    return fn


# ---------------------------------------------------------------- stack tiles
def icon_path(slug):
    raw = (ICONS / f"{slug}.svg").read_text()
    return " ".join(re.findall(r'\sd="([^"]+)"', raw))


GENERIC = {  # hand-drawn glyphs for tools without a Simple Icons entry
    "playwright": '<path d="M4 7l8-4 8 4v6c0 4-4 7-8 8-4-1-8-4-8-8z" fill="none" stroke-width="1.8"/><path d="M8.5 12l2.5 2.5 4.5-5" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "openai": '<circle cx="12" cy="12" r="8.5" fill="none" stroke-width="1.8"/><path d="M12 6.5v11M7.2 9.2l9.6 5.6M16.8 9.2l-9.6 5.6" stroke-width="1.6" stroke-linecap="round"/>',
}


def tile(slug, label, accent, delay):
    def fn(c):
        a = c[accent]
        style = (f"<style>{RM}{{.l{{animation:hop 9s ease-in-out {delay:.2f}s infinite}}}}"
                 "@keyframes hop{0%,10%,100%{transform:none}5%{transform:translateY(-5px)}}</style>")
        if slug in GENERIC:
            logo = f'<g class="l" transform="translate(34 16) scale(1.333)" stroke="{a}">{GENERIC[slug]}</g>'
        else:
            logo = f'<g class="l"><path transform="translate(34 16) scale(1.333)" fill="{a}" d="{icon_path(slug)}"/></g>'
        body = (style + f'<rect x=".5" y=".5" width="99" height="91" rx="14" fill="none" stroke="{c["border"]}"/>' +
                logo + t(50, 74, label, 12.5, 500, c["muted"], "middle"))
        return svg(100, 98, label, body)
    return fn


STACK = {
    "dev": [("typescript", "TypeScript"), ("react", "React"), ("nodedotjs", "Node.js"),
            ("electron", "Electron"), ("supabase", "Supabase"), ("postgresql", "PostgreSQL"),
            ("docker", "Docker"), ("redis", "Redis"), ("python", "Python"), ("openjdk", "Java")],
    "qa": [("selenium", "Selenium"), ("playwright", "Playwright"), ("junit5", "JUnit")],
    "game": [("unity", "Unity"), ("robloxstudio", "Roblox"), ("lua", "Lua"), ("renpy", "Ren'Py")],
    "ai": [("claude", "Claude"), ("openai", "OpenAI")],
}
GROUP_ACCENT = {"dev": "sky", "qa": "frog", "game": "pink", "ai": "violet"}


def main():
    sections = {
        "about": ("01", "whoami", "About"),
        "project": ("02", "cat featured.md", "Featured project"),
        "stack": ("03", "ls ~/stack", "Stack"),
        "contact": ("04", "ping ariessa", "Contact"),
    }
    widths = {}
    for key, (num, cmd, label) in sections.items():
        fn, w = section(num, cmd, label)
        widths[key] = w
        both(f"section-{key}", fn)

    both("link-linkedin", link("LinkedIn", "Let's connect", "linkedin", "sky"))
    both("link-github", link("VN Engine", "Featured repository", "github", "violet"))

    both("about-studying", about("STUDYING", "Software Engineering", "UNIPAMPA · Brazil", "violet", art_cap))
    both("about-building", about("BUILDING", "No-code VN engine", "Capstone project · Electron + React", "sky", art_nodes))
    both("about-playing", about("POWERED BY", "Rhythm games", "and way too many notes per second", "pink", art_beats))
    both("about-loving", about("ALSO", "Cats & frogs", "the official office mascots", "frog", art_frog))

    both("project-vn-engine", project_vn())

    i = 0
    for group, items in STACK.items():
        for slug, label in items:
            both(f"stack-{slug}", tile(slug, label, GROUP_ACCENT[group], i * 0.45))
            i += 1
    print("section widths:", widths)


if __name__ == "__main__":
    main()
