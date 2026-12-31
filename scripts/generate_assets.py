"""
Obsidian Liquid Glass GitHub Profile SVG Generator for Salik Kazi (@salik-kazi).

Zero external dependencies (Python 3.10+ stdlib only).
Produces razor-sharp, GitHub-safe animated SVGs (no <script>, no foreignObject,
no external font/image URLs — avatars & banners are base64-inlined so GitHub's
camo image proxy renders every asset cleanly at 100% fidelity).
"""

from __future__ import annotations

import base64
import datetime as dt
import math
import os
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
FONT_MONO = "'SF Mono', 'JetBrains Mono', 'Cascadia Code', Consolas, ui-monospace, Menlo, monospace"


def b64_jpeg(path: Path) -> str:
    data = path.read_bytes()
    return f"data:image/jpeg;base64,{base64.b64encode(data).decode('ascii')}"


def esc(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_common_defs() -> str:
    """Shared obsidian liquid glass gradients, filters & subtle specular strokes."""
    return """
    <linearGradient id="obsidianBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#05070D"/>
      <stop offset="48%" stop-color="#070A12"/>
      <stop offset="100%" stop-color="#04050A"/>
    </linearGradient>

    <linearGradient id="glassPane" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.062"/>
      <stop offset="35%" stop-color="#C8DCF8" stop-opacity="0.028"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.012"/>
    </linearGradient>

    <linearGradient id="glassPaneStrong" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.105"/>
      <stop offset="30%" stop-color="#BAE6FD" stop-opacity="0.042"/>
      <stop offset="70%" stop-color="#94A3B8" stop-opacity="0.018"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.045"/>
    </linearGradient>

    <linearGradient id="specularBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.34"/>
      <stop offset="28%" stop-color="#BAE6FD" stop-opacity="0.14"/>
      <stop offset="62%" stop-color="#FFFFFF" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.14"/>
    </linearGradient>

    <linearGradient id="specularBorderSoft" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="40%" stop-color="#CBD5E1" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.05"/>
    </linearGradient>

    <linearGradient id="chromeText" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="62%" stop-color="#DCE4F0"/>
      <stop offset="100%" stop-color="#97A6BC"/>
    </linearGradient>

    <linearGradient id="topSheen" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="holoFoil" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.0"/>
      <stop offset="22%" stop-color="#7DD3FC" stop-opacity="0.20"/>
      <stop offset="40%" stop-color="#E0E7FF" stop-opacity="0.24"/>
      <stop offset="56%" stop-color="#A7F3D0" stop-opacity="0.17"/>
      <stop offset="74%" stop-color="#FDE68A" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#93C5FD" stop-opacity="0.0"/>
    </linearGradient>

    <linearGradient id="holoRing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E2E8F0" stop-opacity="0.9"/>
      <stop offset="38%" stop-color="#7DD3FC" stop-opacity="0.85"/>
      <stop offset="70%" stop-color="#C4B5FD" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#6EE7B7" stop-opacity="0.85"/>
    </linearGradient>

    <pattern id="microGrid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#FFFFFF" stroke-opacity="0.024" stroke-width="1"/>
    </pattern>

    <pattern id="dotMatrix" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.8" fill="#CBD5E1" fill-opacity="0.055"/>
    </pattern>

    <filter id="glowSoft" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="24" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>

    <filter id="glowOrb" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="48"/>
    </filter>

    <filter id="glowTiny" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    """


def calibration_marks(w: int, h: int, pad: int = 18) -> str:
    """Delicate hardware/silicon studio corner reticle marks."""
    pts = [(pad, pad), (w - pad, pad), (pad, h - pad), (w - pad, h - pad)]
    lines = []
    for x, y in pts:
        lines.append(
            f'<path d="M {x-5} {y} H {x+5} M {x} {y-5} V {y+5}" '
            f'stroke="#E2E8F0" stroke-opacity="0.22" stroke-width="1"/>'
        )
    return "\n  ".join(lines)


def build_hero_svg(avatar_uri: str, stats: Dict) -> str:
    """1200x450 Obsidian Liquid Glass Hero + Tilted Holographic Developer ID Card."""
    w, h = 1200, 450
    repos = stats.get("public_repos", 5)
    contribs = stats.get("contributions_year", 33)

    # Barcode lines inside holo ID card
    rng = random.Random(42)
    bc_bars = []
    bx = 0
    while bx < 164:
        bw = rng.choice([1.4, 2.2, 3.4, 1.2])
        if bx + bw > 164:
            break
        op = rng.uniform(0.32, 0.72)
        bc_bars.append(
            f'<rect x="{bx:.1f}" y="0" width="{bw:.1f}" height="15" rx="0.5" fill="#DCE8F8" fill-opacity="{op:.2f}"/>'
        )
        bx += bw + rng.choice([2.0, 2.8, 4.0])
    barcode_svg = "".join(bc_bars)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Salik Kazi — Founder of Aletheia and Sesus Labs">
  <defs>
    {build_common_defs()}
    <clipPath id="heroFrameClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <clipPath id="cardClip">
      <rect x="0" y="0" width="332" height="366" rx="22"/>
    </clipPath>
    <clipPath id="avatarClip">
      <circle cx="166" cy="140" r="56"/>
    </clipPath>
    <radialGradient id="ambLeft" cx="18%" cy="22%" r="48%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#1E3A8A" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#05070D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ambRight" cx="82%" cy="48%" r="42%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.15"/>
      <stop offset="45%" stop-color="#6366F1" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#05070D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ambBottom" cx="50%" cy="108%" r="55%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#05070D" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentPill" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="cardEdgeGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.52"/>
      <stop offset="28%" stop-color="#7DD3FC" stop-opacity="0.34"/>
      <stop offset="58%" stop-color="#C4B5FD" stop-opacity="0.14"/>
      <stop offset="82%" stop-color="#6EE7B7" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.28"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#heroFrameClip)">
    <!-- Deep obsidian canvas & liquid glass atmospheric refractions -->
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#ambLeft)"/>
    <rect width="{w}" height="{h}" fill="url(#ambRight)"/>
    <rect width="{w}" height="{h}" fill="url(#ambBottom)"/>
    <rect width="{w}" height="{h}" fill="url(#microGrid)"/>

    <!-- Floating refracted ambient orbs (subtle slow drift) -->
    <g filter="url(#glowOrb)" opacity="0.55">
      <circle cx="880" cy="115" r="95" fill="#38BDF8" fill-opacity="0.24">
        <animate attributeName="cx" values="880;920;880" dur="12s" repeatCount="indefinite"/>
        <animate attributeName="cy" values="115;140;115" dur="12s" repeatCount="indefinite"/>
      </circle>
      <circle cx="1060" cy="340" r="105" fill="#6366F1" fill-opacity="0.18">
        <animate attributeName="cy" values="340;305;340" dur="14s" repeatCount="indefinite"/>
      </circle>
      <circle cx="210" cy="390" r="85" fill="#34D399" fill-opacity="0.09"/>
    </g>

    <!-- Delicate top specular glass reflection -->
    <rect x="0" y="0" width="{w}" height="68" fill="url(#topSheen)" opacity="0.4"/>

    <!-- Subtle circular architectural arc behind holo card -->
    <circle cx="966" cy="225" r="215" fill="none" stroke="#E2E8F0" stroke-opacity="0.045" stroke-width="1" stroke-dasharray="3 8"/>
    <circle cx="966" cy="225" r="258" fill="none" stroke="#7DD3FC" stroke-opacity="0.04" stroke-width="1"/>

    <!-- Corner calibration marks -->
    {calibration_marks(w, h, 22)}

    <!-- LEFT EDITORIAL COLUMN -->
    <g transform="translate(64, 54)">
      <!-- Status pill -->
      <rect x="0" y="0" width="276" height="28" rx="14" fill="url(#accentPill)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
      <circle cx="16" cy="14" r="3.6" fill="#34D399" filter="url(#glowTiny)">
        <animate attributeName="opacity" values="1;0.42;1" dur="2.6s" repeatCount="indefinite"/>
      </circle>
      <text x="29" y="18" font-family="{FONT_MONO}" font-size="10.2" letter-spacing="1.4" fill="#CBD5E1">FOUNDER MODE · EST. 2026</text>

      <!-- Display Name -->
      <text x="-2" y="106" font-family="{FONT_SANS}" font-size="68" font-weight="600" letter-spacing="-2.4" fill="url(#chromeText)">Salik Kazi</text>

      <!-- Role subtitle -->
      <text x="2" y="140" font-family="{FONT_MONO}" font-size="12.5" letter-spacing="0.9" fill="#94A3B8">
        18  <tspan fill="#475569">·</tspan>  CSE (AI &amp; ML)  <tspan fill="#475569">·</tspan>  AI SYSTEMS &amp; SILICON ARCHITECT
      </text>

      <!-- Thin specular rule -->
      <line x1="0" y1="164" x2="632" y2="164" stroke="url(#specularBorderSoft)" stroke-width="1"/>

      <!-- Signature Manifesto Quote -->
      <text x="2" y="198" font-family="{FONT_SANS}" font-size="20.5" font-weight="400" letter-spacing="-0.3" fill="#E8EEF7">
        “Intelligence begins in code. Sovereignty ends in silicon.”
      </text>
      <text x="2" y="226" font-family="{FONT_SANS}" font-size="14" font-weight="400" fill="#8C99AE">
        Building intelligent software today — engineering the compute layer beneath it tomorrow.
      </text>

      <!-- Venture Glass Chips -->
      <g transform="translate(0, 256)">
        <!-- Aletheia Chip -->
        <rect x="0" y="0" width="246" height="54" rx="14" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
        <polygon points="24,18 33,34 15,34" fill="none" stroke="#7DD3FC" stroke-width="1.5"/>
        <circle cx="24" cy="29" r="1.8" fill="#7DD3FC"/>
        <text x="46" y="24" font-family="{FONT_SANS}" font-size="14.5" font-weight="600" fill="#F1F5F9" letter-spacing="-0.2">Aletheia</text>
        <rect x="115" y="12" width="60" height="15" rx="7.5" fill="#38BDF8" fill-opacity="0.12" stroke="#7DD3FC" stroke-opacity="0.32" stroke-width="0.7"/>
        <text x="145" y="22.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" letter-spacing="0.8" fill="#BAE6FD">PARENT</text>
        <text x="46" y="42" font-family="{FONT_MONO}" font-size="9.6" fill="#8292A8">AI Chips &amp; GPUs · Building</text>

        <!-- Sesus Labs Chip -->
        <rect x="262" y="0" width="258" height="54" rx="14" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
        <circle cx="286" cy="27" r="8" fill="none" stroke="#34D399" stroke-width="1.4"/>
        <circle cx="286" cy="27" r="2.6" fill="#34D399"/>
        <text x="306" y="24" font-family="{FONT_SANS}" font-size="14.5" font-weight="600" fill="#F1F5F9" letter-spacing="-0.2">Sesus Labs</text>
        <rect x="392" y="12" width="54" height="15" rx="7.5" fill="#34D399" fill-opacity="0.12" stroke="#34D399" stroke-opacity="0.34" stroke-width="0.7"/>
        <text x="419" y="22.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" letter-spacing="0.8" fill="#A7F3D0">ACTIVE</text>
        <text x="306" y="42" font-family="{FONT_MONO}" font-size="9.6" fill="#8292A8">Applied AI · GPR Connect</text>
      </g>

      <!-- Bottom metadata coordinates -->
      <text x="2" y="346" font-family="{FONT_MONO}" font-size="9.8" letter-spacing="1.5" fill="#5E6B80">
        @SALIK-KAZI   /   AI · ML · MLOPS · MERN   /   OPEN TO COLLAB
      </text>
    </g>

    <!-- RIGHT: HOLOGRAPHIC LIQUID GLASS DEVELOPER ID CARD -->
    <g transform="translate(800, 42)">
      <!-- Subtle soft drop shadow / aura behind card -->
      <rect x="10" y="14" width="332" height="366" rx="22" fill="#000000" fill-opacity="0.55" filter="url(#glowSoft)"/>

      <!-- Card glass surface -->
      <g clip-path="url(#cardClip)">
        <rect x="0" y="0" width="332" height="366" rx="22" fill="#0B101B" fill-opacity="0.78"/>
        <rect x="0" y="0" width="332" height="366" rx="22" fill="url(#glassPaneStrong)"/>
        <rect x="0" y="0" width="332" height="366" fill="url(#dotMatrix)"/>

        <!-- Animated holographic foil sheen sweep -->
        <g opacity="0.92">
          <rect x="-260" y="-60" width="220" height="520" fill="url(#holoFoil)" transform="rotate(24 166 183)">
            <animate attributeName="x" values="-300;430;430" keyTimes="0;0.58;1" dur="7.2s" repeatCount="indefinite"/>
          </rect>
        </g>

        <!-- Secondary ultra-fine specular gleam -->
        <rect x="-180" y="-60" width="44" height="520" fill="#FFFFFF" fill-opacity="0.065" transform="rotate(24 166 183)">
          <animate attributeName="x" values="-220;480;480" keyTimes="0;0.58;1" dur="7.2s" repeatCount="indefinite"/>
        </rect>

        <!-- Top glass header strip -->
        <rect x="0" y="0" width="332" height="46" fill="#FFFFFF" fill-opacity="0.032"/>
        <line x1="0" y1="46" x2="332" y2="46" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

        <text x="20" y="28" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.6" fill="#94A3B8">DEV // ID-001</text>

        <!-- Silicon chip icon on top right of card -->
        <g transform="translate(284, 13)">
          <rect x="0" y="0" width="26" height="20" rx="4" fill="#FFFFFF" fill-opacity="0.06" stroke="#BAE6FD" stroke-opacity="0.4" stroke-width="0.9"/>
          <line x1="8" y1="0" x2="8" y2="20" stroke="#BAE6FD" stroke-opacity="0.28" stroke-width="0.7"/>
          <line x1="18" y1="0" x2="18" y2="20" stroke="#BAE6FD" stroke-opacity="0.28" stroke-width="0.7"/>
          <line x1="0" y1="10" x2="26" y2="10" stroke="#BAE6FD" stroke-opacity="0.28" stroke-width="0.7"/>
          <rect x="9.5" y="6.5" width="7" height="7" rx="1.2" fill="#7DD3FC" fill-opacity="0.25"/>
        </g>

        <!-- Rotating dashed holo seal around avatar -->
        <g transform="translate(166, 140)">
          <circle r="68" fill="none" stroke="url(#holoRing)" stroke-opacity="0.32" stroke-width="1" stroke-dasharray="4 7">
            <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
          </circle>
          <circle r="61" fill="none" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>
        </g>

        <!-- User's Real Uploaded Avatar (base64-inlined) -->
        <image x="110" y="84" width="112" height="112" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)" xlink:href="{avatar_uri}" href="{avatar_uri}"/>
        <circle cx="166" cy="140" r="56" fill="none" stroke="url(#holoRing)" stroke-width="1.8"/>
        <circle cx="206" cy="179" r="7" fill="#0B101B" stroke="#FFFFFF" stroke-opacity="0.25" stroke-width="1"/>
        <circle cx="206" cy="179" r="3.4" fill="#34D399"/>

        <!-- Identity on Card -->
        <text x="166" y="232" text-anchor="middle" font-family="{FONT_SANS}" font-size="21" font-weight="600" letter-spacing="-0.4" fill="#F8FAFC">Salik Kazi</text>
        <text x="166" y="252" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" letter-spacing="0.8" fill="#7DD3FC">@salik-kazi</text>

        <!-- Divider -->
        <line x1="22" y1="268" x2="310" y2="268" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

        <!-- 3-Column Card Telemetry Strip -->
        <g transform="translate(0, 282)">
          <text x="64" y="13" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="600" fill="#F1F5F9">02</text>
          <text x="64" y="27" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" letter-spacing="1.1" fill="#6E7C91">VENTURES</text>

          <line x1="114" y1="0" x2="114" y2="31" stroke="#FFFFFF" stroke-opacity="0.08"/>

          <text x="166" y="13" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="600" fill="#F1F5F9">{repos:02d}</text>
          <text x="166" y="27" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" letter-spacing="1.1" fill="#6E7C91">REPOS</text>

          <line x1="218" y1="0" x2="218" y2="31" stroke="#FFFFFF" stroke-opacity="0.08"/>

          <text x="268" y="13" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="600" fill="#7DD3FC">{contribs}</text>
          <text x="268" y="27" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" letter-spacing="1.1" fill="#6E7C91">COMMITS ’26</text>
        </g>

        <!-- Bottom Holo Micro Barcode -->
        <line x1="0" y1="326" x2="332" y2="326" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>
        <g transform="translate(22, 338)">{barcode_svg}</g>
        <text x="310" y="349" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#7A879C">AL-01 · VERIFIED</text>
      </g>

      <!-- Iridescent glass bevel border -->
      <rect x="0.5" y="0.5" width="331" height="365" rx="22" fill="none" stroke="url(#cardEdgeGlow)" stroke-width="1.2"/>
    </g>
  </g>

  <!-- Outer frame specular hairline -->
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def build_manifesto_frame_svg() -> str:
    """1200x286 Bespoke Obsidian Liquid Glass Thesis & Full-Stack-to-Silicon Blueprint."""
    w, h = 1200, 286
    # Subtle circuit trace pins under the Silicon Layer (Layer 01)
    pins_h = []
    for i in range(9):
        px = 16 + i * 28
        pins_h.append(f'<line x1="{px}" y1="0" x2="{px}" y2="7" stroke="#7DD3FC" stroke-opacity="0.32" stroke-width="1"/>')
    pins_svg = "".join(pins_h)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="The Thesis — From Models to Metal: Intelligence, Infrastructure, and Silicon">
  <defs>
    {build_common_defs()}
    <clipPath id="mfClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <radialGradient id="mfAmbLeft" cx="14%" cy="58%" r="46%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#05070D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mfAmbRight" cx="80%" cy="62%" r="42%">
      <stop offset="0%" stop-color="#6366F1" stop-opacity="0.14"/>
      <stop offset="48%" stop-color="#38BDF8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#05070D" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="layer03" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="layer02" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#E2E8F0" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="layer01" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.18"/>
      <stop offset="65%" stop-color="#6366F1" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.03"/>
    </linearGradient>
    <linearGradient id="scanLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7DD3FC" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="busPulse" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0.5"/>
      <stop offset="50%" stop-color="#E2E8F0" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0.65"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#mfClip)">
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#mfAmbLeft)"/>
    <rect width="{w}" height="{h}" fill="url(#mfAmbRight)"/>
    <rect width="{w}" height="{h}" fill="url(#microGrid)"/>

    <!-- Window chrome header -->
    <rect x="0" y="0" width="{w}" height="46" fill="#FFFFFF" fill-opacity="0.022"/>
    <line x1="0" y1="46" x2="{w}" y2="46" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>
    <circle cx="28" cy="23" r="3.4" fill="#FFFFFF" fill-opacity="0.22"/>
    <circle cx="43" cy="23" r="3.4" fill="#FFFFFF" fill-opacity="0.13"/>
    <circle cx="58" cy="23" r="3.4" fill="#FFFFFF" fill-opacity="0.08"/>
    <text x="80" y="27" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.7" fill="#CBD5E1">FIG. 01  —  THE THESIS</text>
    <text x="1166" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.5" fill="#64748B">ALETHEIA  ·  FULL-STACK TO SILICON</text>

    <!-- Delicate animated horizontal scan gleam -->
    <rect x="-260" y="47" width="260" height="239" fill="url(#scanLine)" opacity="0.14">
      <animate attributeName="x" values="-280;1420;1420" keyTimes="0;0.48;1" dur="9s" repeatCount="indefinite"/>
    </rect>

    <!-- LEFT: Editorial Thesis -->
    <g transform="translate(64, 78)">
      <text x="0" y="10" font-family="{FONT_MONO}" font-size="9.8" letter-spacing="2.0" fill="#7DD3FC">COMPUTE SOVEREIGNTY</text>
      <text x="-1" y="58" font-family="{FONT_SANS}" font-size="42" font-weight="600" letter-spacing="-1.6" fill="url(#chromeText)">From models to metal.</text>

      <text x="1" y="92" font-family="{FONT_SANS}" font-size="14.5" fill="#9BA7BA">
        Most engineers stop at the API. I am building down the entire stack —
      </text>
      <text x="1" y="114" font-family="{FONT_SANS}" font-size="14.5" fill="#9BA7BA">
        shipping applied AI software today, architecting custom silicon tomorrow.
      </text>

      <!-- Minimal glass discipline pills -->
      <line x1="0" y1="138" x2="544" y2="138" stroke="#FFFFFF" stroke-opacity="0.08"/>
      <text x="0" y="164" font-family="{FONT_MONO}" font-size="10.0" letter-spacing="1.5" fill="#CBD5E1">
        AI / ML  <tspan fill="#475569">·</tspan>  DATA SCIENCE  <tspan fill="#475569">·</tspan>  MLOPS  <tspan fill="#475569">·</tspan>  MERN  <tspan fill="#475569">·</tspan>  PYTHON  <tspan fill="#475569">·</tspan>  SILICON
      </text>
      <text x="0" y="182" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.3" fill="#546277">
        BUILD  ·  INNOVATE  ·  AUTOMATE
      </text>
    </g>

    <!-- Subtle vertical divider -->
    <line x1="652" y1="70" x2="652" y2="260" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>

    <!-- RIGHT: Layered Liquid-Glass Stack Blueprint (Intelligence → Infra → Silicon) -->
    <g transform="translate(692, 68)">
      <!-- Vertical signal bus connecting all 3 layers -->
      <line x1="418" y1="28" x2="418" y2="176" stroke="url(#busPulse)" stroke-width="1.4" stroke-dasharray="3 4"/>
      <circle cx="418" cy="28" r="3" fill="#34D399" filter="url(#glowTiny)">
        <animate attributeName="cy" values="28;176;28" dur="4.8s" repeatCount="indefinite"/>
        <animate attributeName="fill" values="#34D399;#E2E8F0;#7DD3FC;#E2E8F0;#34D399" dur="4.8s" repeatCount="indefinite"/>
      </circle>

      <!-- LAYER 03: INTELLIGENCE -->
      <g transform="translate(0, 0)">
        <rect x="0" y="0" width="444" height="54" rx="14" fill="url(#layer03)" stroke="#34D399" stroke-opacity="0.28" stroke-width="1"/>
        <rect x="14" y="14" width="26" height="26" rx="7" fill="#34D399" fill-opacity="0.12" stroke="#34D399" stroke-opacity="0.4" stroke-width="0.8"/>
        <circle cx="27" cy="27" r="4.5" fill="none" stroke="#6EE7B7" stroke-width="1.2"/>
        <circle cx="27" cy="27" r="1.6" fill="#A7F3D0"/>
        <text x="52" y="23" font-family="{FONT_MONO}" font-size="9.0" letter-spacing="1.4" fill="#6EE7B7">LAYER 03  ·  INTELLIGENCE</text>
        <text x="52" y="40" font-family="{FONT_SANS}" font-size="12.2" fill="#E2E8F0">Applied AI, ML Models &amp; Agents  <tspan fill="#6E7C91">· Sesus Labs</tspan></text>
      </g>

      <!-- LAYER 02: INFRASTRUCTURE -->
      <g transform="translate(0, 72)">
        <rect x="0" y="0" width="444" height="54" rx="14" fill="url(#layer02)" stroke="#E2E8F0" stroke-opacity="0.22" stroke-width="1"/>
        <rect x="14" y="14" width="26" height="26" rx="7" fill="#FFFFFF" fill-opacity="0.06" stroke="#CBD5E1" stroke-opacity="0.34" stroke-width="0.8"/>
        <line x1="21" y1="22" x2="33" y2="22" stroke="#E2E8F0" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="21" y1="27" x2="33" y2="27" stroke="#94A3B8" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="21" y1="32" x2="29" y2="32" stroke="#E2E8F0" stroke-width="1.2" stroke-linecap="round"/>
        <text x="52" y="23" font-family="{FONT_MONO}" font-size="9.0" letter-spacing="1.4" fill="#CBD5E1">LAYER 02  ·  INFRASTRUCTURE</text>
        <text x="52" y="40" font-family="{FONT_SANS}" font-size="12.2" fill="#E2E8F0">MLOps, Pipelines &amp; Full-Stack  <tspan fill="#6E7C91">· Python · MERN · Docker</tspan></text>
      </g>

      <!-- LAYER 01: SILICON (ALETHEIA) -->
      <g transform="translate(0, 144)">
        <rect x="0" y="0" width="444" height="54" rx="14" fill="url(#layer01)" stroke="#7DD3FC" stroke-opacity="0.38" stroke-width="1.1"/>
        <rect x="14" y="14" width="26" height="26" rx="7" fill="#38BDF8" fill-opacity="0.14" stroke="#7DD3FC" stroke-opacity="0.52" stroke-width="0.9"/>
        <!-- Mini silicon die icon -->
        <rect x="21" y="21" width="12" height="12" rx="2" fill="none" stroke="#BAE6FD" stroke-width="1.1"/>
        <rect x="24.5" y="24.5" width="5" height="5" rx="0.8" fill="#7DD3FC">
          <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
        </rect>
        <text x="52" y="23" font-family="{FONT_MONO}" font-size="9.0" letter-spacing="1.4" fill="#7DD3FC">LAYER 01  ·  SILICON (HORIZON)</text>
        <text x="52" y="40" font-family="{FONT_SANS}" font-size="12.2" fill="#E2E8F0">AI Chips, GPUs &amp; Compute  <tspan fill="#6E7C91">· Aletheia R&amp;D</tspan></text>
        <!-- Subtle substrate chip pins under Layer 01 -->
        <g transform="translate(92, 54)">{pins_svg}</g>
      </g>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def build_solar_system_svg() -> str:
    """1200x600 Animated Orbital Project Map (Solar System) + Frosted Glass Telemetry Index."""
    w, h = 1200, 600
    cx, cy = 385, 316

    # Deterministic starfield
    rng = random.Random(2026)
    stars = []
    for i in range(96):
        sx = rng.randint(18, 760)
        sy = rng.randint(58, 578)
        # avoid overlapping very center label
        if math.hypot(sx - cx, sy - cy) < 52:
            continue
        sr = rng.choice([0.6, 0.8, 1.0, 1.25, 1.5])
        op = rng.uniform(0.16, 0.72)
        color = rng.choice(["#E2E8F0", "#E2E8F0", "#BAE6FD", "#CBD5E1", "#FDE68A"])
        if i % 9 == 0:
            dur = rng.uniform(2.8, 6.0)
            stars.append(
                f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{color}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op:.2f};{op*0.2:.2f};{op:.2f}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                f'</circle>'
            )
        else:
            stars.append(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{color}" opacity="{op:.2f}"/>')

    # Define planets (orbit_radius, period_sec, start_angle, radius, color1, color2, id, name, sub, status, status_color, has_ring, has_moon)
    planets = [
        (76, 22, -32, 12.5, "#E0F2FE", "#38BDF8", "P-01", "Aletheia", "AI Chips & GPUs · Parent Co", "HORIZON", "#7DD3FC", True, True),
        (118, 30, 118, 10.2, "#A7F3D0", "#10B981", "P-02", "Sesus Labs", "Applied AI R&D · Subsidiary", "ACTIVE", "#34D399", False, True),
        (158, 38, 220, 9.2, "#6EE7B7", "#0F766E", "P-03", "GPR Connect", "Delivered by Sesus Labs", "SHIPPED", "#34D399", False, False),
        (198, 48, 42, 9.8, "#FDE68A", "#B45309", "P-04", "ML & Data Lab", "FinAdvisor · Marks Analyzer", "PUBLIC", "#E6C27A", True, False),
        (236, 60, 165, 8.2, "#BAE6FD", "#2563EB", "P-05", "DSA Lab", "Algorithms & LeetCode · Python", "PUBLIC", "#7DD3FC", False, False),
        (268, 72, 292, 6.8, "#DDD6FE", "#6366F1", "P-06", "NeetCode Sync", "Automated Submission Engine", "SYNCED", "#C4B5FD", False, False),
    ]

    orbit_rings = []
    planet_nodes = []
    legend_cards = []

    for idx, (r_orb, dur, ang, pr, c1, c2, pid, name, sub, status, scol, has_ring, has_moon) in enumerate(planets):
        dash = ' stroke-dasharray="2 6"' if pid == "P-06" else ''
        orbit_rings.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r_orb}" fill="none" stroke="#DCE8F8" '
            f'stroke-opacity="{0.13 - idx*0.012:.3f}" stroke-width="1"{dash}/>'
        )
        grad_id = f"pgrad_{idx}"
        ring_svg = ""
        if has_ring:
            ring_svg = (
                f'<ellipse cx="0" cy="0" rx="{pr*1.95:.1f}" ry="{pr*0.62:.1f}" '
                f'transform="rotate(-22)" fill="none" stroke="{c1}" stroke-opacity="0.62" stroke-width="1.4"/>'
            )
        moon_svg = ""
        if has_moon:
            moon_svg = (
                f'<g><circle cx="{pr+8:.1f}" cy="-4" r="2.2" fill="#E2E8F0" opacity="0.9"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="6s" repeatCount="indefinite"/></g>'
            )

        # Planet rotates smoothly along its circular orbit
        planet_nodes.append(f'''
        <g transform="translate({cx}, {cy})">
          <g>
            <animateTransform attributeName="transform" type="rotate" from="{ang}" to="{ang+360}" dur="{dur}s" repeatCount="indefinite"/>
            <!-- Subtle orbital wake arc -->
            <path d="M {r_orb*math.cos(-0.28):.2f} {r_orb*math.sin(-0.28):.2f} A {r_orb} {r_orb} 0 0 1 {r_orb} 0"
                  fill="none" stroke="{c1}" stroke-opacity="0.28" stroke-width="1.6" stroke-linecap="round"/>
            <g transform="translate({r_orb}, 0)">
              <circle r="{pr+5:.1f}" fill="{c2}" fill-opacity="0.20" filter="url(#glowTiny)"/>
              {ring_svg}
              <circle r="{pr:.1f}" fill="url(#{grad_id})" stroke="#FFFFFF" stroke-opacity="0.32" stroke-width="0.6"/>
              {moon_svg}
            </g>
          </g>
        </g>''')

        # Right-side frosted glass legend card (zero rotation overlap!)
        ly = 98 + idx * 72
        legend_cards.append(f'''
        <g transform="translate(794, {ly})">
          <rect x="0" y="0" width="370" height="60" rx="14" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
          <circle cx="24" cy="30" r="9.5" fill="{c2}" fill-opacity="0.22"/>
          <circle cx="24" cy="30" r="5.5" fill="url(#{grad_id})"/>
          <text x="44" y="25" font-family="{FONT_MONO}" font-size="9" letter-spacing="1.2" fill="#64748B">{pid}</text>
          <text x="76" y="25" font-family="{FONT_SANS}" font-size="13.8" font-weight="600" fill="#F1F5F9">{esc(name)}</text>
          <text x="44" y="44" font-family="{FONT_MONO}" font-size="9.6" fill="#8C99AE">{esc(sub)}</text>
          <rect x="288" y="19" width="66" height="20" rx="10" fill="{scol}" fill-opacity="0.12" stroke="{scol}" stroke-opacity="0.36" stroke-width="0.7"/>
          <text x="321" y="32" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" letter-spacing="0.9" fill="{scol}">{status}</text>
        </g>''')

    pgrads = []
    for idx, (_, _, _, _, c1, c2, *_) in enumerate(planets):
        pgrads.append(
            f'<radialGradient id="pgrad_{idx}" cx="32%" cy="28%" r="72%">'
            f'<stop offset="0%" stop-color="#FFFFFF"/>'
            f'<stop offset="32%" stop-color="{c1}"/>'
            f'<stop offset="100%" stop-color="{c2}"/>'
            f'</radialGradient>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Orbital Architecture — Projects and Ventures Solar System">
  <defs>
    {build_common_defs()}
    {"".join(pgrads)}
    <clipPath id="solarClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <radialGradient id="spaceCore" cx="32%" cy="52%" r="54%">
      <stop offset="0%" stop-color="#0D1930" stop-opacity="0.92"/>
      <stop offset="48%" stop-color="#070B15" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#04050A" stop-opacity="1"/>
    </radialGradient>
    <radialGradient id="sunCore" cx="35%" cy="32%" r="70%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="42%" stop-color="#E0F2FE"/>
      <stop offset="78%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#1D4ED8"/>
    </radialGradient>
    <radialGradient id="sunHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.38"/>
      <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#04050A" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#solarClip)">
    <rect width="{w}" height="{h}" fill="url(#spaceCore)"/>

    <!-- Subtle top glass header bar -->
    <rect x="0" y="0" width="{w}" height="52" fill="#FFFFFF" fill-opacity="0.024"/>
    <line x1="0" y1="52" x2="{w}" y2="52" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>
    <circle cx="28" cy="26" r="3.4" fill="#7DD3FC"/>
    <text x="42" y="30" font-family="{FONT_MONO}" font-size="10.4" letter-spacing="1.7" fill="#CBD5E1">ORBITAL ARCHITECTURE  ·  ECOSYSTEM MAP</text>
    <text x="1164" y="30" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.5" fill="#64748B">CORE: SALIK KAZI  ·  6 ACTIVE ORBITS</text>

    <!-- Polar axis crosshairs -->
    <line x1="{cx-292}" y1="{cy}" x2="{cx+292}" y2="{cy}" stroke="#FFFFFF" stroke-opacity="0.04" stroke-width="1"/>
    <line x1="{cx}" y1="{cy-252}" x2="{cx}" y2="{cy+252}" stroke="#FFFFFF" stroke-opacity="0.04" stroke-width="1"/>
    <text x="{cx+282}" y="{cy-6}" font-family="{FONT_MONO}" font-size="8.2" fill="#475569">000°</text>
    <text x="{cx+6}" y="{cy-242}" font-family="{FONT_MONO}" font-size="8.2" fill="#475569">090°</text>
    <text x="{cx-300}" y="{cy-6}" font-family="{FONT_MONO}" font-size="8.2" fill="#475569">180°</text>
    <text x="{cx+6}" y="{cy+248}" font-family="{FONT_MONO}" font-size="8.2" fill="#475569">270°</text>

    <!-- Twinkling starfield -->
    {"".join(stars)}

    <!-- Concentric glass orbits -->
    {"".join(orbit_rings)}

    <!-- Subtle outer Kuiper dashed ring -->
    <circle cx="{cx}" cy="{cy}" r="286" fill="none" stroke="#94A3B8" stroke-opacity="0.07" stroke-width="1" stroke-dasharray="1 10"/>

    <!-- Center Star / Core (Salik Kazi) -->
    <circle cx="{cx}" cy="{cy}" r="88" fill="url(#sunHalo)">
      <animate attributeName="r" values="84;96;84" dur="5.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="#BAE6FD" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="3 5">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="32s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx}" cy="{cy}" r="26" fill="url(#sunCore)" filter="url(#glowTiny)"/>
    <text x="{cx}" y="{cy+4}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="#04101D">SK</text>

    <!-- Orbiting Project Planets -->
    {"".join(planet_nodes)}

    <!-- Subtle vertical divider between star map & glass legend -->
    <line x1="766" y1="74" x2="766" y2="572" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>

    <!-- Right-side telemetry panel header -->
    <text x="794" y="84" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.6" fill="#64748B">ORBITAL INDEX  ·  LIVE TELEMETRY</text>

    <!-- Planet Index Cards -->
    {"".join(legend_cards)}

    <!-- Footer whisper inside legend -->
    <text x="794" y="556" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="0.8" fill="#64748B">
      PLUS · <tspan fill="#94A3B8">salik-kazi.github.io</tspan> (in outer orbit)
    </text>
    <text x="794" y="573" font-family="{FONT_MONO}" font-size="9.0" fill="#4E5B70">
      SESUS LABS: 1 SHIPPED · 3 IN ACTIVE DEVELOPMENT
    </text>

    <!-- Left-bottom coordinate footer -->
    <text x="34" y="573" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="1.3" fill="#505E73">
      RA 20H 26M  ·  DEC +18°  ·  KEPLERIAN VIEW
    </text>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def build_telemetry_svg(stats: Dict) -> str:
    """1200x268 3-Panel Frosted Liquid Glass Telemetry (auto-updated daily by GitHub Action)."""
    w, h = 1200, 268
    repos = stats.get("public_repos", 5)
    stars = stats.get("total_stars", 3)
    contribs = stats.get("contributions_year", 33)
    streak = stats.get("longest_streak", 3)
    top_lang = stats.get("top_language", "Python")
    updated = stats.get("updated_at", "2026-12-31")

    bars = [
        ("AI / ML & Deep Learning", 92, "#7DD3FC"),
        ("Applied Systems & MLOps", 78, "#34D399"),
        ("Full-Stack (MERN / Flask)", 74, "#CBD5E1"),
        ("Silicon & Hardware R&D", 62, "#C4B5FD"),
        ("DSA & Algorithmic Core", 70, "#E6C27A"),
    ]
    bar_svgs = []
    for i, (label, pct, col) in enumerate(bars):
        by = 68 + i * 32
        bw = 2.9 * pct  # max ~290px
        bar_svgs.append(f'''
        <text x="0" y="{by}" font-family="{FONT_SANS}" font-size="11.5" fill="#CBD5E1">{esc(label)}</text>
        <text x="316" y="{by}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="#8C99AE">{pct}%</text>
        <rect x="0" y="{by+6}" width="316" height="4.5" rx="2.25" fill="#FFFFFF" fill-opacity="0.065"/>
        <rect x="0" y="{by+6}" width="{bw:.1f}" height="4.5" rx="2.25" fill="{col}" fill-opacity="0.88">
          <animate attributeName="width" from="0" to="{bw:.1f}" dur="1.1s" fill="freeze"/>
        </rect>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="GitHub Telemetry and Engineering Focus">
  <defs>
    {build_common_defs()}
    <clipPath id="telClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <radialGradient id="telAmb" cx="50%" cy="0%" r="70%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#04050A" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#telClip)">
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#telAmb)"/>
    <rect width="{w}" height="{h}" fill="url(#microGrid)"/>

    <!-- Card 1: Profile Signal -->
    <g transform="translate(22, 22)">
      <rect x="0" y="0" width="372" height="224" rx="18" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
      <text x="26" y="34" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.6" fill="#64748B">01  ·  PROFILE SIGNAL</text>
      <line x1="26" y1="48" x2="346" y2="48" stroke="#FFFFFF" stroke-opacity="0.06"/>

      <g font-family="{FONT_MONO}" font-size="11.2">
        <text x="26" y="80" fill="#6E7C91">name</text>
        <text x="128" y="80" fill="#F1F5F9" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">Salik Kazi (18)</text>

        <text x="26" y="109" fill="#6E7C91">degree</text>
        <text x="128" y="109" fill="#DCE4F0">CSE (AI &amp; ML) Student</text>

        <text x="26" y="138" fill="#6E7C91">ventures</text>
        <text x="128" y="138" fill="#7DD3FC">Aletheia · Sesus Labs</text>

        <text x="26" y="167" fill="#6E7C91">delivered</text>
        <text x="128" y="167" fill="#34D399">GPR Connect (Sesus Labs)</text>

        <text x="26" y="196" fill="#6E7C91">horizon</text>
        <text x="128" y="196" fill="#CBD5E1">AI Chips · GPUs · Agents</text>
      </g>
    </g>

    <!-- Card 2: Live GitHub Telemetry -->
    <g transform="translate(414, 22)">
      <rect x="0" y="0" width="372" height="224" rx="18" fill="url(#glassPaneStrong)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
      <text x="26" y="34" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.6" fill="#64748B">02  ·  GITHUB TELEMETRY</text>
      <circle cx="342" cy="30" r="3" fill="#34D399">
        <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
      </circle>
      <line x1="26" y1="48" x2="346" y2="48" stroke="#FFFFFF" stroke-opacity="0.06"/>

      <!-- 2x2 numeric grid -->
      <g transform="translate(26, 66)">
        <rect x="0" y="0" width="154" height="62" rx="12" fill="#FFFFFF" fill-opacity="0.025" stroke="#FFFFFF" stroke-opacity="0.06"/>
        <text x="16" y="29" font-family="{FONT_MONO}" font-size="25" font-weight="600" fill="#F8FAFC">{contribs}</text>
        <text x="16" y="48" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#7A879C">CONTRIBUTIONS</text>

        <rect x="166" y="0" width="154" height="62" rx="12" fill="#FFFFFF" fill-opacity="0.025" stroke="#FFFFFF" stroke-opacity="0.06"/>
        <text x="182" y="29" font-family="{FONT_MONO}" font-size="25" font-weight="600" fill="#7DD3FC">{repos}</text>
        <text x="182" y="48" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#7A879C">PUBLIC REPOS</text>

        <rect x="0" y="72" width="154" height="62" rx="12" fill="#FFFFFF" fill-opacity="0.025" stroke="#FFFFFF" stroke-opacity="0.06"/>
        <text x="16" y="101" font-family="{FONT_MONO}" font-size="25" font-weight="600" fill="#34D399">{stars}</text>
        <text x="16" y="120" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#7A879C">STARS EARNED</text>

        <rect x="166" y="72" width="154" height="62" rx="12" fill="#FFFFFF" fill-opacity="0.025" stroke="#FFFFFF" stroke-opacity="0.06"/>
        <text x="182" y="99" font-family="{FONT_MONO}" font-size="18" font-weight="600" fill="#E6C27A">{esc(top_lang)}</text>
        <text x="182" y="120" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#7A879C">TOP LANGUAGE</text>
      </g>
      <text x="26" y="210" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.0" fill="#4E5B70">STREAK: {streak}D  ·  AUTO-SYNCED {esc(updated)}</text>
    </g>

    <!-- Card 3: Focus Allocation -->
    <g transform="translate(806, 22)">
      <rect x="0" y="0" width="372" height="224" rx="18" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
      <text x="26" y="34" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.6" fill="#64748B">03  ·  DOMAIN ALLOCATION</text>
      <line x1="26" y1="48" x2="346" y2="48" stroke="#FFFFFF" stroke-opacity="0.06"/>
      <g transform="translate(26, 0)">
        {"".join(bar_svgs)}
      </g>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def default_contribution_matrix() -> List[List[int]]:
    """
    Faithful 53x7 initial snapshot reflecting Salik's verified 33 contributions in 2026
    (active peaks matching Aug 7, Aug 24, Nov 27-28, Dec 26 repo timestamps).
    Live GitHub Action replaces this automatically with the exact daily GraphQL calendar.
    """
    rng = random.Random(202612)
    grid = [[0 for _ in range(7)] for _ in range(53)]
    # Distribute ~33 commits realistically around Aug (weeks 31-35) and Nov-Dec (weeks 46-52)
    hot_points = [
        (31, 5, 3), (32, 2, 2), (34, 1, 2), (34, 4, 1),
        (42, 3, 1), (45, 2, 1), (46, 5, 2),
        (47, 4, 3), (47, 5, 4), (48, 2, 2), (49, 0, 1),
        (50, 3, 2), (51, 5, 4), (51, 6, 2), (52, 1, 2), (52, 2, 1),
    ]
    for col, row, lvl in hot_points:
        grid[col][row] = lvl
    # A couple light ambient study commits
    for col in [18, 24, 28, 36, 39, 44]:
        grid[col][rng.randint(1, 5)] = 1
    return grid


def build_contribution_trail_svg(
    avatar_uri: str,
    grid: Optional[List[List[int]]] = None,
    total_contribs: int = 33,
    updated_at: str = "2026-12-31",
) -> str:
    """1200x246 Obsidian Glass Contribution Graph with Animated Avatar Sweeper."""
    w, h = 1200, 246
    if grid is None:
        grid = default_contribution_matrix()

    cols = 53
    rows = 7
    cell = 15.5
    gap = 5.4
    grid_w = cols * cell + (cols - 1) * gap  # ~1102
    start_x = (w - grid_w) / 2
    start_y = 68

    # Obsidian glass → glacial cyan → luminous emerald palette (honors the uploaded trail aesthetic!)
    levels = {
        0: ("#0B101A", "0.95", "#FFFFFF", "0.035"),
        1: ("#0E3A4A", "0.95", "#38BDF8", "0.18"),
        2: ("#15667E", "0.98", "#7DD3FC", "0.28"),
        3: ("#1E98A8", "1.0",  "#A5F3FC", "0.42"),
        4: ("#34D399", "1.0",  "#D1FAE5", "0.60"),
    }

    cells_svg = []
    for c in range(cols):
        cx = start_x + c * (cell + gap)
        for r in range(rows):
            cy = start_y + r * (cell + gap)
            lvl = max(0, min(4, grid[c][r] if c < len(grid) and r < len(grid[c]) else 0))
            fill, fop, stroke, sop = levels[lvl]
            cells_svg.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="4" '
                f'fill="{fill}" fill-opacity="{fop}" stroke="{stroke}" stroke-opacity="{sop}" stroke-width="0.7"/>'
            )

    # Month labels aligned across 53 weeks
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    month_svg = []
    for idx, m in enumerate(months):
        mx = start_x + (idx * (cols / 12.0)) * (cell + gap)
        month_svg.append(
            f'<text x="{mx:.1f}" y="{start_y - 11}" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.1" fill="#5D6B80">{m}</text>'
        )

    sweep_y = start_y + 3 * (cell + gap) + cell / 2.0
    sweep_end = start_x + grid_w - 18

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Animated Contribution Trail for Salik Kazi">
  <defs>
    {build_common_defs()}
    <clipPath id="trailClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <clipPath id="trailAvatarClip">
      <circle cx="0" cy="0" r="19"/>
    </clipPath>
    <linearGradient id="beamTrail" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="65%" stop-color="#38BDF8" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#34D399" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="sweepMask" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7DD3FC" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#34D399" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#trailClip)">
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#glassPane)"/>

    <!-- Header bar -->
    <text x="48" y="34" font-family="{FONT_MONO}" font-size="10.2" letter-spacing="1.7" fill="#CBD5E1">
      CONTRIBUTION TRAIL  ·  <tspan fill="#7DD3FC">{total_contribs} IN 2026</tspan>
    </text>
    <text x="1152" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="1.3" fill="#5D6B80">
      LIVE GRAPH · UPDATED {esc(updated_at)}
    </text>
    <line x1="48" y1="45" x2="1152" y2="45" stroke="#FFFFFF" stroke-opacity="0.06"/>

    <!-- Month markers -->
    {"".join(month_svg)}

    <!-- Heatmap tiles -->
    {"".join(cells_svg)}

    <!-- Sweeping luminous column aura (locked in sync with avatar ship) -->
    <rect x="{start_x - 35:.1f}" y="{start_y-6:.1f}" width="110" height="{7*cell+6*gap+12:.1f}" fill="url(#sweepMask)">
      <animate attributeName="x" values="{start_x - 35:.1f};{sweep_end - 55:.1f};{sweep_end - 55:.1f}" keyTimes="0;0.78;1" dur="9.5s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0.9;0" keyTimes="0;0.76;1" dur="9.5s" repeatCount="indefinite"/>
    </rect>

    <!-- Animated Avatar Sweeper Ship (matches user's uploaded inspiration!) -->
    <g transform="translate({start_x:.1f}, {sweep_y:.1f})">
      <animateTransform attributeName="transform" type="translate"
        values="{start_x+20:.1f},{sweep_y:.1f}; {sweep_end:.1f},{sweep_y:.1f}; {sweep_end:.1f},{sweep_y:.1f}"
        keyTimes="0;0.78;1" dur="9.5s" repeatCount="indefinite"/>

      <!-- Twin laser trails -->
      <rect x="-126" y="-8" width="104" height="3.2" rx="1.6" fill="url(#beamTrail)" opacity="0.88"/>
      <rect x="-92" y="4" width="70" height="2.8" rx="1.4" fill="url(#beamTrail)" opacity="0.68"/>

      <!-- Ship Chevron Halo -->
      <polygon points="-28,0 -10,-22 28,0 -10,22" fill="#38BDF8" fill-opacity="0.22" stroke="#7DD3FC" stroke-opacity="0.65" stroke-width="1.2" filter="url(#glowTiny)"/>

      <!-- Circular Avatar Badge -->
      <circle cx="0" cy="0" r="22" fill="#060911" stroke="url(#holoRing)" stroke-width="2"/>
      <image x="-19" y="-19" width="38" height="38" preserveAspectRatio="xMidYMid slice" clip-path="url(#trailAvatarClip)" xlink:href="{avatar_uri}" href="{avatar_uri}"/>
      <circle cx="0" cy="0" r="19" fill="none" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="0.9"/>
    </g>

    <!-- Minimalist intensity legend -->
    <g transform="translate(996, 224)">
      <text x="-8" y="8" text-anchor="end" font-family="{FONT_MONO}" font-size="8.4" letter-spacing="1.0" fill="#5D6B80">LESS</text>
      <rect x="0" y="0" width="10" height="10" rx="2.5" fill="#0B101A" stroke="#FFFFFF" stroke-opacity="0.08"/>
      <rect x="15" y="0" width="10" height="10" rx="2.5" fill="#0E3A4A" stroke="#38BDF8" stroke-opacity="0.22"/>
      <rect x="30" y="0" width="10" height="10" rx="2.5" fill="#15667E" stroke="#7DD3FC" stroke-opacity="0.3"/>
      <rect x="45" y="0" width="10" height="10" rx="2.5" fill="#1E98A8" stroke="#A5F3FC" stroke-opacity="0.45"/>
      <rect x="60" y="0" width="10" height="10" rx="2.5" fill="#34D399" stroke="#D1FAE5" stroke-opacity="0.65"/>
      <text x="79" y="8" font-family="{FONT_MONO}" font-size="8.4" letter-spacing="1.0" fill="#5D6B80">MORE</text>
    </g>

    <text x="48" y="232" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.2" fill="#4E5B70">
      AUTOMATED VIA GITHUB ACTIONS  ·  SCRIPTS/UPDATE_PROFILE.PY
    </text>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def build_stack_svg() -> str:
    """1200x294 Refined Engineering Stack Matrix — 4 Frosted Glass Columns."""
    w, h = 1200, 294
    columns = [
        ("AI / ML & DEEP LEARNING", "#7DD3FC", [
            "Python", "PyTorch", "TensorFlow",
            "Scikit-learn", "NumPy", "Pandas",
            "Hugging Face", "OpenCV", "LangChain",
            "Matplotlib", "Seaborn", "SciPy",
        ]),
        ("MLOPS & INFRASTRUCTURE", "#34D399", [
            "Docker", "Linux", "Git",
            "GitHub Actions", "FastAPI", "Flask",
            "MLflow", "W&B", "Jupyter",
            "CI/CD", "REST APIs", "SQL",
        ]),
        ("FULL-STACK (MERN & WEB)", "#CBD5E1", [
            "TypeScript", "JavaScript", "React",
            "Next.js", "Node.js", "Express",
            "MongoDB", "Tailwind", "HTML5",
            "CSS3",
        ]),
        ("SILICON & SYSTEMS TRACK", "#C4B5FD", [
            "C", "C++", "DSA",
            "Comp Arch", "Digital Logic", "CUDA*",
            "Linear Alg", "Probability", "Stats",
        ]),
    ]

    col_svgs = []
    card_w = 272
    gap = 20
    start_x = 26

    for idx, (title, accent, items) in enumerate(columns):
        gx = start_x + idx * (card_w + gap)
        chips = []
        cx, cy = 18, 66
        row_h = 33
        for item in items:
            pw = max(62, int(len(item) * 6.9 + 20))
            if cx + pw > card_w - 14:
                cx = 18
                cy += row_h
            chips.append(
                f'<rect x="{cx}" y="{cy}" width="{pw}" height="24" rx="12" '
                f'fill="#FFFFFF" fill-opacity="0.036" stroke="{accent}" stroke-opacity="0.24" stroke-width="0.8"/>'
                f'<text x="{cx + pw/2:.1f}" y="{cy + 15.5}" text-anchor="middle" '
                f'font-family="{FONT_MONO}" font-size="9.6" fill="#E2E8F0">{esc(item)}</text>'
            )
            cx += pw + 8

        col_svgs.append(f'''
        <g transform="translate({gx}, 22)">
          <rect x="0" y="0" width="{card_w}" height="248" rx="18" fill="url(#glassPane)" stroke="url(#specularBorderSoft)" stroke-width="1"/>
          <circle cx="22" cy="28" r="3" fill="{accent}"/>
          <text x="33" y="31.5" font-family="{FONT_MONO}" font-size="9.1" letter-spacing="1.25" fill="#CBD5E1">{esc(title)}</text>
          <line x1="18" y1="46" x2="{card_w-18}" y2="46" stroke="#FFFFFF" stroke-opacity="0.06"/>
          {"".join(chips)}
        </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Technical Stack — AI, ML, MLOps, MERN, and Silicon Systems">
  <defs>
    {build_common_defs()}
    <clipPath id="stackClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22"/>
    </clipPath>
    <radialGradient id="stackAmb" cx="85%" cy="100%" r="60%">
      <stop offset="0%" stop-color="#6366F1" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#04050A" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#stackClip)">
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#stackAmb)"/>
    {"".join(col_svgs)}
    <text x="1172" y="283" text-anchor="end" font-family="{FONT_MONO}" font-size="8.0" letter-spacing="1.1" fill="#4E5B70">*ACTIVE R&amp;D ROADMAP — ALETHEIA</text>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#specularBorder)" stroke-width="1"/>
</svg>'''


def build_footer_svg() -> str:
    """1200x92 Minimalist Closing Specular Rule."""
    w, h = 1200, 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Salik Kazi Footer">
  <defs>
    {build_common_defs()}
    <clipPath id="footClip">
      <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20"/>
    </clipPath>
    <linearGradient id="footLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7DD3FC" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#footClip)">
    <rect width="{w}" height="{h}" fill="url(#obsidianBg)"/>
    <rect width="{w}" height="{h}" fill="url(#glassPane)"/>
    <line x1="220" y1="1" x2="980" y2="1" stroke="url(#footLine)" stroke-width="1.5"/>

    <polygon points="600,22 606,32 594,32" fill="none" stroke="#7DD3FC" stroke-width="1.2"/>
    <text x="600" y="53" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" letter-spacing="2.6" fill="#CBD5E1">SALIK KAZI  ·  ALETHEIA  ·  SESUS LABS</text>
    <text x="600" y="72" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="1.8" fill="#5D6B80">PRECISION OVER NOISE  ·  BUILT FOR THE LONG HORIZON</text>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="none" stroke="url(#specularBorderSoft)" stroke-width="1"/>
</svg>'''


def generate_all(stats: Optional[Dict] = None, grid: Optional[List[List[int]]] = None) -> None:
    if stats is None:
        stats = {
            "public_repos": 5,
            "total_stars": 3,
            "contributions_year": 33,
            "longest_streak": 3,
            "top_language": "Python",
            "updated_at": dt.date.today().isoformat(),
        }

    avatar_card_uri = b64_jpeg(ASSETS / "avatar-card.jpg")
    avatar_trail_uri = b64_jpeg(ASSETS / "avatar-trail.jpg")

    files = {
        "hero-banner.svg": build_hero_svg(avatar_card_uri, stats),
        "manifesto-frame.svg": build_manifesto_frame_svg(),
        "solar-system.svg": build_solar_system_svg(),
        "telemetry-glass.svg": build_telemetry_svg(stats),
        "contribution-trail.svg": build_contribution_trail_svg(
            avatar_trail_uri,
            grid=grid,
            total_contribs=stats["contributions_year"],
            updated_at=stats["updated_at"],
        ),
        "stack-glass.svg": build_stack_svg(),
        "footer-glass.svg": build_footer_svg(),
    }

    for name, content in files.items():
        out = ASSETS / name
        out.write_text(content, encoding="utf-8")
        print(f"wrote {out.name:<26} {len(content.encode('utf-8')):>8,} bytes")


if __name__ == "__main__":
    generate_all()
