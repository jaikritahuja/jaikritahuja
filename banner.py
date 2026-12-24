"""Draw the profile banner: simulated Variance Gamma price paths as animated SVG.

    X_t = theta * G_t + sigma * W(G_t),   G_t ~ Gamma(shape=t/nu, scale=nu)
    S_t = exp(omega * t + X_t),           so that E[S_t] = 1

Standard library only. Run:  python3 banner.py
"""

import math
import random
from pathlib import Path

THETA, SIGMA, NU = -0.12, 0.22, 0.04
SEED, PATHS, STEPS = 11, 30, 400

WIDTH, HEIGHT = 1200, 300
LEFT, RIGHT = 28, 1176
SECONDS = 5

THEMES = {
    "light": {"ink": "#000000", "green": "#008a22", "width": 5.5, "opacity": 0.34},
    "dark": {"ink": "#ffffff", "green": "#00ff66", "width": 4.5, "opacity": 0.38},
}


def vg_path(rng):
    """One price path on [0, 1], sampled exactly from gamma time increments."""
    dt = 1.0 / STEPS
    omega = math.log(1 - THETA * NU - 0.5 * SIGMA**2 * NU) / NU
    x, prices = 0.0, [1.0]
    for i in range(1, STEPS + 1):
        dg = rng.gammavariate(dt / NU, NU)
        x += THETA * dg + SIGMA * math.sqrt(dg) * rng.gauss(0, 1)
        prices.append(math.exp(omega * i * dt + x))
    return prices


def simulate():
    """All paths, and the index of the one drawn in green."""
    rng = random.Random(SEED)
    paths = [vg_path(rng) for _ in range(PATHS)]
    # among paths finishing in the upper middle, take the one with the widest range
    upper = sorted(range(PATHS), key=lambda i: paths[i][-1])[17:25]
    lead = max(upper, key=lambda i: max(paths[i]) - min(paths[i]))
    return paths, lead


def render(theme):
    paths, lead = simulate()
    lo = min(map(min, paths)) - 0.02
    hi = max(map(max, paths)) + 0.02

    def line(values, colour, width, opacity=1.0):
        points = "L".join(
            f"{LEFT + (RIGHT - LEFT) * i / STEPS:.1f} {272 - (v - lo) / (hi - lo) * 256:.1f}"
            for i, v in enumerate(values)
        )
        return (f'<path d="M{points}" fill="none" stroke="{colour}" stroke-width="{width}" '
                f'stroke-opacity="{opacity}" stroke-linejoin="round"/>')

    drawn = "".join(line(p, theme["ink"], 1.3, theme["opacity"])
                    for i, p in enumerate(paths) if i != lead)
    drawn += line(paths[lead], theme["green"], theme["width"])
    reveal = RIGHT - LEFT + 4

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<style>.r{{clip-path:url(#c)}}@media (prefers-reduced-motion:reduce){{.r{{clip-path:none}}}}</style>
<clipPath id="c"><rect x="{LEFT}" y="0" width="{reveal}" height="{HEIGHT}"><animate attributeName="width" from="0" to="{reveal}" dur="{SECONDS}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.35 0 0.35 1"/></rect></clipPath>
<path d="M{LEFT} 12V282H1180" fill="none" stroke="{theme["ink"]}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
<g class="r">{drawn}</g>
</svg>
"""


if __name__ == "__main__":
    assets = Path(__file__).resolve().parent / "assets"
    assets.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        target = assets / f"banner-{name}.svg"
        target.write_text(render(theme))
        print(f"{target.name}: {target.stat().st_size / 1024:.0f} KB")
