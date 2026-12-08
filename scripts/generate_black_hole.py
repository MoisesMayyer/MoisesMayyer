#!/usr/bin/env python3
"""Generate a self-contained ASCII SVG using only Python's standard library.

Visual reference: https://github.com/kenny2077/astro-ascii (Kenny, MIT).
Independent geometric interpretation: no upstream code or textures copied.
See docs/black-hole.md for the model, options and browser limitations.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from math import atan2, cos, exp, hypot, isfinite, radians, sin, tau
from pathlib import Path
import random
import re
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class Config:
    width: int = 480
    height: int = 300
    particles: int = 28
    speed: float = 1.0
    inclination: float = 76.0
    density: int = 84
    duration: float = 24.0
    light: str = '#000000'
    dark: str = '#ffffff'
    palette_light: str = '#a13e1a,#bf650e,#856014'
    palette_dark: str = '#c95726,#ff9f43,#ffe4b5'
    seed: int = 2077


def rotate(x: float, y: float) -> tuple[float, float]:
    """Roll the projected disk upward toward the right by 13 degrees."""
    angle = radians(-13)
    return x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)


def intensity(x: float, y: float, config: Config) -> tuple[float, float]:
    """Sample an artistic disk, lensed arcs and photon ring, in normalized space."""
    # Undo the screen roll before evaluating the ellipse.
    angle = radians(13)
    u, v = x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)
    radius = hypot(u, v)
    shadow = 0.235
    if radius < shadow:
        return 0.0, 0.0
    flattening = cos(radians(config.inclination))
    disk_radius = hypot(u, v / flattening)
    azimuth = atan2(v / flattening, u)
    disk = exp(-((disk_radius - 0.64) / 0.34) ** 4)
    disk *= 0.48 + 0.22 * cos(azimuth + 0.7)
    # Thin radial striations and asymmetric brightness, rather than a solid ellipse.
    disk *= 0.62 + 0.38 * sin(105 * disk_radius + 2 * sin(azimuth)) ** 2
    # Apparent far-side disk wrapped above the shadow, plus a dimmer lower image.
    arc_radius = hypot(u, v / (1.0 if v < 0 else 0.76))
    arc = exp(-((arc_radius - 0.31) / 0.064) ** 2)
    arc *= (0.85 if v < 0 else 0.28) * (0.8 - 0.2 * u)
    ring = 0.86 * exp(-((radius - 0.248) / 0.012) ** 2)
    return min(1.0, disk + arc + ring), azimuth


def color_class(x: float, y: float, brightness: float) -> str:
    """Choose discrete warm ink colors without changing geometry or intensity."""
    if hypot(x, y) < 0.266:
        return 'ring'
    return 'tone2' if brightness > 0.85 else 'tone1' if brightness > 0.4 else 'tone0'


def texture(config: Config) -> str:
    """Keep the lensed silhouette while advecting disk glyphs along closed orbits."""
    rng = random.Random(config.seed)
    scale = min(config.width / 2.16, config.height / 1.38)
    spacing = config.width / config.density
    rows = round(config.height / (spacing * 1.35))
    glyphs = '.,:;=+*#@'
    buckets: dict[tuple[int, int], list[str]] = {}
    for row in range(rows):
        for column in range(config.density):
            px, py = (column + 0.5) * spacing, (row + 0.5) * spacing * 1.35
            x, y = (px - config.width / 2) / scale, (py - config.height / 2) / scale
            brightness, azimuth = intensity(x, y, config)
            brightness = min(1.0, brightness * rng.uniform(1.15, 1.45))
            if brightness < 0.095 or rng.random() > min(1.0, brightness * 4.0):
                continue
            glyph = glyphs[min(len(glyphs) - 1, int(brightness * len(glyphs)))]
            phase = int((azimuth % tau) / tau * 16) % 16
            level = min(3, int(brightness * 4))
            # Move disk glyphs, preserving the static ring and lensed arcs.
            angle = radians(13)
            u, v = x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)
            radius = hypot(u, v / cos(radians(config.inclination)))
            flowing = 0.40 < radius < 0.98 and hypot(u, v) > 0.28 and (column + row) % 2 == 0
            motion = orbital_animation(radius, azimuth, config) if flowing else ''
            tone = color_class(x, y, brightness)
            css_class = f' class="{tone}{" flow" if flowing else ""}"'
            buckets.setdefault((phase, level), []).append(
                f'<text{css_class} x="{px:.1f}" y="{py:.1f}">{escape(glyph)}{motion}</text>'
            )
            if flowing:
                buckets[(phase, level)].append(
                    f'<text class="{tone} still" x="{px:.1f}" y="{py:.1f}">{escape(glyph)}</text>'
                )
    return ''.join(
        f'<g class="gas p{phase}" opacity="{0.88 + level * 0.04:.2f}">' + ''.join(cells) + '</g>'
        for (phase, level), cells in sorted(buckets.items())
    )


def orbit(radius: float, angle: float, config: Config) -> tuple[float, float]:
    """Project a circular orbit onto the inclined disk and roll the camera."""
    scale = min(config.width / 2.16, config.height / 1.38)
    x, y = rotate(radius * cos(angle), radius * sin(angle) * cos(radians(config.inclination)))
    return config.width / 2 + scale * x, config.height / 2 + scale * y


def orbital_animation(radius: float, phase: float, config: Config) -> str:
    """Closed motion shared by disk glyphs and foreground particles."""
    # Kepler-inspired differential speeds, quantized for exact scene closure.
    turns = max(1, round(config.speed * (0.8 / radius) ** 1.5))
    period = config.duration / turns
    start_x, start_y = orbit(radius, phase, config)
    # Cubic Hermite approximation: C1-continuous at every join, including closure.
    segments = 8
    step = tau / segments
    points = [orbit(radius, phase + step * n, config) for n in range(segments)]
    tangents = []
    for n in range(segments):
        a = phase + n * step
        dx, dy = rotate(-radius * sin(a), radius * cos(a) * cos(radians(config.inclination)))
        scale = min(config.width / 2.16, config.height / 1.38)
        tangents.append((dx * scale * step / 3, dy * scale * step / 3))
    path = 'M0 0'
    for n in range(segments):
        p, q = points[n], points[(n + 1) % segments]
        a, b = tangents[n], tangents[(n + 1) % segments]
        values = (p[0] + a[0] - start_x, p[1] + a[1] - start_y,
                  q[0] - b[0] - start_x, q[1] - b[1] - start_y,
                  q[0] - start_x, q[1] - start_y)
        path += 'C' + ' '.join(f'{v:.2f}' for v in values)
    return (
        f'<animateMotion dur="{period:.9f}s" repeatCount="indefinite" '
        f'calcMode="linear" path="{path}"/>'
    )


def particles(config: Config) -> str:
    """Closed cubic ellipses; integer turns make the complete scene periodic."""
    rng = random.Random(config.seed + 1)
    elements = []
    for index in range(config.particles):
        radius, phase = rng.uniform(0.42, 0.94), rng.uniform(0, tau)
        start_x, start_y = orbit(radius, phase, config)
        elements.append(
            f'<text class="tone{index % 3}" x="{start_x:.2f}" y="{start_y:.2f}" opacity="1">'
            f'{escape(".:+*"[index % 4])}{orbital_animation(radius, phase, config)}</text>'
        )
    return ''.join(elements)


def generate(config: Config) -> str:
    """Build SVG with a visible static base and motion contained inside the image."""
    scale = min(config.width / 2.16, config.height / 1.38)
    hole = scale * 0.235
    period = config.duration / max(1, round(config.speed))
    warm_light = config.palette_light.split(',')
    warm_dark = config.palette_dark.split(',')
    palette_styles = ''.join(
        f'.tone{i}{{fill:{color}}}' for i, color in enumerate(warm_light)
    ) + '@media(prefers-color-scheme:dark){' + ''.join(
        f'.tone{i}{{fill:{color}}}' for i, color in enumerate(warm_dark)
    ) + '}'
    styles = (
        f':root{{--ink:{config.light}}}'
        '@media(prefers-color-scheme:dark){:root{--ink:' + config.dark + '}}'
        'text{fill:var(--ink);font-family:ui-monospace,"DejaVu Sans Mono",monospace;'
        f'font-size:{config.width / config.density * 1.45:.2f}px;text-anchor:middle;'
        'dominant-baseline:central;font-weight:900}'
        '.still{display:none}'
        f'.gas{{animation:drift {period:.9f}s ease-in-out infinite}}'
        '@keyframes drift{0%,100%{fill-opacity:.65}50%{fill-opacity:1}}'
        + ''.join(f'.p{i}{{animation-delay:{-period * i / 16:.9f}s}}' for i in range(16))
        + '@media(prefers-reduced-motion:reduce){.gas{animation:none}.orbit,.flow{display:none}.still{display:inline}}'
    )
    # Even-odd clipping removes the center without painting any background.
    clip = (f'M0 0H{config.width}V{config.height}H0Z '
            f'M{config.width / 2 - hole:.3f} {config.height / 2} '
            f'a{hole:.3f} {hole:.3f} 0 1 0 {hole * 2:.3f} 0 '
            f'a{hole:.3f} {hole:.3f} 0 1 0 {-hole * 2:.3f} 0Z')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{config.width}" height="{config.height}" '
        f'viewBox="0 0 {config.width} {config.height}" role="img" aria-labelledby="title desc">'
        '<title id="title">ASCII black hole</title>'
        '<desc id="desc">An inclined accretion disk, orbiting ASCII particles and lensed arcs '
        'around an empty shadow. Artistic geometry, not a physical simulation. '
        'Visual inspiration: Astro ASCII by Kenny (kenny2077), MIT; independently implemented.</desc>'
        f'<style>{styles}{palette_styles}</style><defs><clipPath id="outside"><path clip-rule="evenodd" '
        f'd="{clip}"/></clipPath></defs><g clip-path="url(#outside)">'
        + texture(config) + '<g class="orbit">' + particles(config) + '</g></g></svg>\n'
    )
    ET.fromstring(svg)
    return svg


def parse_args() -> tuple[Config, Path]:
    parser = argparse.ArgumentParser(description=__doc__)
    defaults = Config()
    for name in ('width', 'height', 'particles', 'density', 'seed'):
        parser.add_argument(f'--{name}', type=int, default=getattr(defaults, name))
    for name in ('speed', 'inclination', 'duration'):
        parser.add_argument(f'--{name}', type=float, default=getattr(defaults, name))
    for name in ('light', 'dark'):
        parser.add_argument('--' + name.replace('_', '-'), dest=name, default=getattr(defaults, name), help='Ink color: #RRGGBB')
    for name in ('palette_light', 'palette_dark'):
        parser.add_argument('--' + name.replace('_', '-'), dest=name, default=getattr(defaults, name),
                            help='Three #RRGGBB colors, comma-separated: copper, amber, highlight')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'assets/black-hole-color.svg')
    args = vars(parser.parse_args())
    output = args.pop('output')
    config = Config(**args)
    if not (64 <= config.width <= 4096 and 64 <= config.height <= 4096):
        parser.error('width and height must be between 64 and 4096')
    if not (16 <= config.density <= 200 and 0 <= config.particles <= 200):
        parser.error('density must be 16..200 and particles 0..200')
    if not (isfinite(config.inclination) and 0 <= config.inclination <= 85):
        parser.error('inclination must be 0..85 degrees (0 = face-on)')
    if not (isfinite(config.duration) and 1 <= config.duration <= 600
            and isfinite(config.speed) and 0 < config.speed <= 8):
        parser.error('duration must be 1..600 seconds and speed > 0 and <= 8')
    if any(not re.fullmatch(r'#[0-9a-fA-F]{6}', color) for color in (config.light, config.dark)):
        parser.error('palette colors must use #RRGGBB')
    for palette in (config.palette_light, config.palette_dark):
        colors = palette.split(',')
        if len(colors) != 3 or any(not re.fullmatch(r'#[0-9a-fA-F]{6}', color) for color in colors):
            parser.error('each palette must contain exactly three comma-separated #RRGGBB colors')
    return config, output


def main() -> None:
    config, output = parse_args()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(generate(config), encoding='utf-8')
    print(f'{output}: {output.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
