#!/usr/bin/env python3
"""Assemble Endwave site pages from shared shell + page bodies."""
import pathlib, sys, hashlib, json, datetime

SRC = pathlib.Path(__file__).parent / "pages"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent

# ---- site settings ------------------------------------------------------
SITE = "https://www.endwaveafrica.com"   # final domain, used for canonical URLs, previews and the sitemap
GA_ID = ""      # Google Analytics 4 measurement ID, e.g. "G-XXXXXXXXXX". Empty = no analytics.
                # If you set this, update sections 2 and 10 of _src/pages/privacy.html (they say no analytics is used).
GSC_TOKEN = ""  # Google Search Console HTML-tag verification token. Empty = not added.

BILLING = "https://demo.endwaveafrica.com/login"
PPPOE = "https://demo.endwaveafrica.com/pppoe"
CAPACITY = "https://capacity.endwaveafrica.com/"
CALLC = "https://callcenter.endwaveafrica.com/admin"

def I(name, cls="i"):
    return f'<svg class="{cls}"><use href="#i-{name}"/></svg>'

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="i-globe" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></symbol>
<symbol id="i-phone" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></symbol>
<symbol id="i-head" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/></symbol>
<symbol id="i-sms" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/></symbol>
<symbol id="i-bill" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/></symbol>
<symbol id="i-cart" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4h2l2.4 11h10.2L20 8H6.4"/><circle cx="9" cy="19" r="1.4"/><circle cx="17" cy="19" r="1.4"/></symbol>
<symbol id="i-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="i-ext" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7M9 7h8v8"/></symbol>
<symbol id="i-tower" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="6" r="1.6"/><path d="M8.5 3.5a5 5 0 0 0 0 5M15.5 3.5a5 5 0 0 1 0 5M12 8l-3.5 13M12 8l3.5 13M9.5 16h5"/></symbol>
<symbol id="i-build" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="3" y="7" width="8" height="13" rx="1"/><path d="M14 20v-7l3.5-3 3.5 3v7z"/><path d="M6 11h2M6 15h2"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="9" cy="8" r="3.2"/><circle cx="17" cy="9" r="2.6"/><path d="M3 20c.5-3.5 3-5.5 6-5.5s5.5 2 6 5.5M15 14.6c2.8-.2 5 1.6 5.6 4.9"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></symbol>
<symbol id="i-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-server" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="3.5" y="4" width="17" height="7" rx="2"/><rect x="3.5" y="13" width="17" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01M11 7.5h6M11 16.5h6"/></symbol>
<symbol id="i-plug" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/></symbol>
<symbol id="i-sat" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M13 7l4 4-3 3-4-4zM10 10l-4 4M14 14l-1 1M6 14l4 4-2 2-4-4zM16 3l5 5M15 16a5 5 0 0 0 3-3M17 20a9 9 0 0 0 5-5"/></symbol>
<symbol id="i-radio" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="2"/><path d="M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.4 5.4a9.3 9.3 0 0 0 0 13.2M18.6 5.4a9.3 9.3 0 0 1 0 13.2"/></symbol>
<symbol id="i-mail" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6 8.5-6"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
<symbol id="i-net" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="5" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="18" r="2"/><circle cx="12" cy="13" r="2"/><path d="M12 7v4M10.5 14.3l-4 2.6M13.5 14.3l4 2.6"/></symbol>
<symbol id="i-target" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></symbol>
<symbol id="i-eye" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></symbol>
<symbol id="i-wa" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.5-.3z"/></symbol>
<symbol id="i-shield" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></symbol>
<symbol id="i-gauge" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 17a8 8 0 1 1 16 0"/><path d="M12 17l4-5"/><circle cx="12" cy="17" r="1.3" fill="currentColor"/></symbol>
<symbol id="i-map-ug" viewBox="0 0 24 24"><path d="M18.31 21.19L17.89 21.19L17.2 21.19L16.52 21.19L15.83 21.19L15.14 21.19L14.46 21.19L13.76 21.19L13.08 21.19L12.4 21.19L11.7 21.19L11.02 21.19L10.32 21.19L9.64 21.19L8.96 21.19L8.26 21.19L7.58 21.19L6.9 21.19L6.48 21.19L6.09 21.21L5.83 21.38L5.54 21.46L5.23 21.42L4.81 21.43L4.46 21.62L4.3 21.87L4.02 22.17L3.8 22.42L3.61 22.61L3.18 22.91L2.84 22.99L2.63 22.54L1.71 22.68L1.54 21.65L1.53 21.09L1.64 20.74L1.69 20.34L1.71 19.99L1.86 19.39L1.81 19.03L2 17.76L2.13 16.94L2.36 16.68L2.5 16.3L2.78 15.7L2.97 15.39L2.93 14.71L2.96 14.26L3.41 13.98L3.93 13.56L4.14 13.05L4.46 12.74L5.06 12.53L6.87 10.81L7.71 9.89L8.07 9.42L8.15 9.02L7.83 8.68L7.62 8.47L7.26 8.37L7.11 8.16L6.43 8.04L6.04 7.83L6.04 7.54L6.2 6.97L6.5 6.31L6.47 5.98L6.26 5.71L6.23 5.09L6.43 4.62L6.58 4.4L6.73 4.14L6.47 3.83L6.82 3.27L7.27 2.92L7.68 2.68L7.94 2.68L8.47 2.87L8.95 3.09L9.21 3.1L9.52 3.01L10.17 2.62L10.52 2.98L10.73 3.37L11.14 3.55L11.48 3.71L11.71 3.37L11.9 3.2L12.26 2.99L13.02 2.82L13.57 2.77L14.19 2.63L14.8 2.32L15.42 2.72L16.07 2.81L16.71 2.8L17.02 2.58L17.69 1.91L18.59 1L19.2 2.28L19.37 2.47L19.72 2.89L20.2 3.05L20.4 3.38L20.23 4.13L20.41 5.09L20.71 5.26L20.97 6.01L21.48 6.33L21.68 6.79L21.83 7.19L22.18 7.73L22.1 7.97L22.22 8.7L22.42 9.34L22.46 10.12L22.47 10.46L22.42 10.97L22.15 11.3L21.97 11.56L21.82 11.84L21.79 12.4L21.5 12.62L21.19 12.74L20.76 13.06L20.55 13.29L20.27 13.97L19.81 14.49L19.31 14.98L19.12 15.36L18.99 15.84L18.83 16.18L18.46 16.64L18.38 17.38L18.4 18.86L18.3 20.53L18.31 21.19Z" fill="currentColor" stroke="currentColor" stroke-width=".6" stroke-linejoin="round"/></symbol>
<symbol id="i-map-tz" viewBox="0 0 24 24"><path d="M21.09 11.64L21.24 12.07L20.99 12.13L20.73 11.85L20.47 11.64L20.49 11.16L20.72 10.75L20.84 11.2L20.97 11.53ZM21.82 9.14L21.81 9.63L21.68 10.1L21.39 10.05L21.49 9.55L21.44 9.18L21.82 9.14ZM8.1 18.03L7.78 17.86L7.48 17.76L7.25 17.64L6.92 17.49L6.54 17.37L6.17 17.33L6.06 17.07L5.78 17.03L5.52 16.95L5.37 16.66L5 16.45L4.46 16.46L4.1 16.19L3.87 15.78L3.76 15.46L3.62 15.19L3.44 14.82L3.3 14.51L3.14 14.18L2.96 13.68L2.76 13.35L2.54 13.11L2.26 12.88L1.94 12.67L1.53 12.08L1.36 11.64L1.31 11.35L1.54 10.86L1.53 10.61L1.43 10.31L1.3 9.95L1.19 9.67L1.04 9.29L1 9L1.09 8.67L1.16 8.33L1.78 8.25L2.23 7.96L2.63 7.52L2.86 7.05L3.08 6.82L3.18 6.54L3.38 6.35L3.57 6.14L3.89 5.92L3.94 5.61L3.87 5.34L3.53 5.25L3.23 5.16L3.23 4.89L3.21 4.61L3.39 4.24L3.63 4.14L3.91 4.11L4.06 3.68L3.95 3.34L3.97 2.79L3.94 2.54L3.74 2.21L3.34 1.83L3.34 1.56L3.67 1.52L3.94 1.41L4.21 1.43L4.56 1.43L4.91 1.43L5.27 1.43L5.61 1.43L5.96 1.43L6.32 1.43L6.67 1.43L7.02 1.43L7.37 1.43L7.72 1.43L8.07 1.43L8.42 1.43L8.78 1.43L9.13 1.43L9.48 1.43L9.83 1.43L10.19 1.43L10.49 1.59L10.92 1.83L11.34 2.06L11.76 2.3L12.18 2.53L12.6 2.77L13.02 3L13.44 3.24L13.86 3.47L14.28 3.71L14.7 3.94L15.13 4.18L15.55 4.41L15.97 4.65L16.39 4.88L16.81 5.11L17.23 5.35L17.46 5.51L17.52 5.86L17.4 6.18L17.57 6.44L17.74 6.71L18.21 7.05L18.52 7.27L18.83 7.49L19.12 7.71L19.43 7.93L19.74 8.14L20.03 8.36L20.34 8.58L20.55 8.72L20.35 9.28L20.28 9.65L20.07 10.35L19.76 11.06L19.72 11.44L19.83 11.71L20.08 12.2L20.36 12.4L20.56 12.65L20.68 12.91L21.04 13.04L21.19 13.32L20.97 13.68L20.81 13.95L20.68 14.3L20.67 14.83L20.96 14.88L20.98 15.27L20.78 15.73L20.71 16.12L20.86 16.67L21.07 16.95L21.38 17.61L21.34 18.03L21.49 18.37L21.55 18.66L21.66 19.03L21.82 19.24L22.05 19.52L22.36 19.6L22.85 19.9L23 20.12L22.77 20.29L22.42 20.56L22.06 20.82L21.73 21L21.49 21.09L21.22 21.13L20.98 21.24L20.75 21.42L20.45 21.5L20.08 21.5L19.71 21.63L19.33 21.86L19.11 21.99L18.76 21.79L18.48 21.72L18.17 21.73L17.91 21.8L17.8 22.13L17.6 22.32L17.23 22.51L16.9 22.58L16.59 22.53L16.28 22.34L15.91 22.3L15.52 22.53L15.21 22.59L14.79 22.57L14.53 22.38L14.01 22.07L13.76 22.07L13.46 22.32L13.21 22.37L12.57 22.31L12.13 22.32L11.99 21.95L11.72 21.79L11.59 21.53L11.44 21.33L11.52 20.93L11.54 20.6L11.39 20.24L11.36 19.95L11.36 19.68L11.27 19.34L11.18 19.1L10.88 18.72L10.41 18.29L10.16 18.27L10.14 18.53L9.77 18.43L9.31 18.43L8.91 18.25L8.52 18.2L8.21 18ZM21.51 15.21L21.53 14.92L21.78 14.72L21.74 15.05L21.51 15.21Z" fill="currentColor" stroke="currentColor" stroke-width=".6" stroke-linejoin="round"/></symbol>
<symbol id="i-map-ke" viewBox="0 0 24 24"><path d="M3.38 15.03L3.37 14.66L3.43 13.73L3.42 12.9L3.47 12.49L3.67 12.23L3.83 11.77L4.18 11.38L4.48 10.99L4.63 10.61L4.89 10.36L5.16 10.24L5.29 9.88L5.43 9.65L5.62 9.41L5.7 9.15L5.7 8.84L5.68 8.41L5.57 8.05L5.5 7.64L5.46 7.27L5.26 6.98L5.16 6.72L4.87 6.55L4.72 6.12L4.47 5.61L4.55 5.07L4.17 4.8L3.95 4.63L3.54 3.75L3.97 3.32L4.41 2.88L4.98 2.33L5.49 1.83L5.93 1.39L6.33 1L6.45 1.27L6.77 1.16L7.36 1.32L7.46 1.61L7.39 2.17L7.4 2.48L7.58 2.7L7.86 3.13L8.09 3.25L8.5 3.26L9.11 3.28L9.69 3.29L10.41 3.67L10.9 3.98L11.32 4.25L11.72 4.51L12.12 4.77L12.42 4.98L12.72 5.05L13.21 5.08L13.55 5.09L13.86 5.17L14.33 5.26L14.67 5.3L15.46 5.4L15.81 5.13L16.1 4.75L16.58 4.33L17.23 4.05L17.69 3.84L18.21 3.63L18.44 3.81L18.76 4.1L19.02 4.3L19.4 4.35L19.75 4.3L20.31 4.27L20.63 4.27L20.36 4.65L20.04 5.11L19.45 5.95L19.01 6.39L18.67 6.72L18.64 7.15L18.64 8.07L18.65 9.88L18.66 11.71L18.67 13.53L18.67 14.44L18.67 14.75L18.96 15.13L19.26 15.5L19.64 15.99L19.84 16.26L19.86 16.53L19.55 16.9L19.3 17.07L18.95 17.15L18.7 17.08L18.53 17.28L18.55 17.6L18.32 17.91L17.94 18.35L17.43 18.39L17.16 18.54L16.94 18.95L16.98 19.39L16.83 19.72L16.53 20.1L16.33 20.5L16.16 21.04L16.04 21.32L15.88 21.65L15.45 22.54L15.2 22.86L14.89 22.94L14.64 22.85L14.31 22.61L13.98 22.37L13.65 22.14L13.31 21.9L12.99 21.66L12.65 21.42L12.32 21.18L11.99 20.94L11.71 20.72L11.52 20.46L11.42 20.22L11.56 19.88L11.49 19.5L11.25 19.32L10.79 19.06L10.32 18.81L9.86 18.55L9.4 18.29L8.94 18.03L8.48 17.78L8.02 17.52L7.56 17.27L7.1 17.01L6.64 16.75L6.17 16.49L5.72 16.23L5.26 15.98L4.8 15.72L4.34 15.47L3.87 15.21L3.55 15.03Z" fill="currentColor" stroke="currentColor" stroke-width=".6" stroke-linejoin="round"/></symbol>
</defs></svg>"""

def nav(active):
    def on(p): return ' class="on"' if p == active else ""
    return f"""<header class="nav" id="nav"><div class="wrap">
  <a class="brand" href="index.html" aria-label="Endwave home"><img src="assets/endwave-logo-light.png?v=2" alt="Endwave NextGen Worldwide" width="202" height="42"></a>
  <ul class="menu" id="menu">
    <li><a href="index.html"{on('home')}>Home</a></li>
    <li class="dd"><button type="button" aria-expanded="false">Products {I('chev','chev')}</button>
      <div class="drop mega">
        <h6>Platforms you can log in to</h6>
        <div class="grid">
          <a class="di" href="{BILLING}" target="_blank" rel="noopener"><span class="ic" style="--c:#1D4F9C;background:#1D4F9C">{I('bill')}</span><span><b>Endwave Billing <span class="tag-live">LIVE</span></b><small>ISP billing, M-Pesa collections &amp; CRM</small></span></a>
          <a class="di" href="{CAPACITY}" target="_blank" rel="noopener"><span class="ic" style="--c:#F86000;background:#F86000">{I('gauge')}</span><span><b>Wholesale Operations <span class="tag-live">LIVE</span></b><small>Capacity orders, links &amp; utilisation</small></span></a>
          <a class="di" href="{PPPOE}" target="_blank" rel="noopener"><span class="ic" style="--c:#5C7CCF;background:#5C7CCF">{I('net')}</span><span><b>PPPoE Manager</b><small>Subscriber sessions, plans &amp; routers</small></span></a>
          <a class="di" href="{CALLC}" target="_blank" rel="noopener"><span class="ic" style="--c:#2557B8;background:#2557B8">{I('head')}</span><span><b>Call Centre login <span class="tag-live">LIVE</span></b><small>Agent &amp; supervisor console</small></span></a>
        </div>
        <h6>Communications &amp; commerce</h6>
        <div class="grid">
          <a class="di" href="sms.html"><span class="ic" style="--c:#F86000;background:#F86000">{I('sms')}</span><span><b>Bulk SMS</b><small>Sender IDs, portal &amp; REST API</small></span></a>
          <a class="di" href="voice.html"><span class="ic" style="--c:#3E86F5;background:#3E86F5">{I('phone')}</span><span><b>VoIP, MMS &amp; voice</b><small>SIP trunks, hosted PBX &amp; numbers</small></span></a>
          <a class="di" href="callcentre.html"><span class="ic" style="--c:#2557B8;background:#2557B8">{I('head')}</span><span><b>Call Centre</b><small>IVR, queues, recording &amp; dashboards</small></span></a>
          <a class="di" href="ecommerce.html"><span class="ic" style="--c:#F86000;background:#F86000">{I('cart')}</span><span><b>Integrated e-commerce</b><small>Storefronts with mobile money &amp; cards</small></span></a>
        </div>
        <h6>Web hosting &amp; domains <span class="tag-new">NEW</span></h6>
        <div class="grid">
          <a class="di" href="hosting.html"><span class="ic" style="--c:#1D4F9C;background:#1D4F9C">{I('server')}</span><span><b>Web hosting</b><small>Websites, business email &amp; free SSL</small></span></a>
          <a class="di" href="domains.html"><span class="ic" style="--c:#F86000;background:#F86000">{I('globe')}</span><span><b>Domain registration</b><small>.co.ke, .com, .africa, .co.ug &amp; .co.tz</small></span></a>
        </div>
      </div></li>
    <li class="dd"><button type="button" aria-expanded="false">Services {I('chev','chev')}</button>
      <div class="drop list">
        <a class="di" href="capacity.html"><span><b>Wholesale internet capacity</b><small>Dedicated 50 Mbps – 100 Gbps, BGP &amp; IP transit</small></span></a>
        <a class="di" href="capacity.html#upstream"><span><b>Upstream &amp; transit</b><small>Multi-carrier, diverse subsea routes, BGP failover</small></span></a>
        <a class="di" href="capacity.html#delivery"><span><b>Fibre, Starlink &amp; point-to-point</b><small>Three ways to land capacity at your site</small></span></a>
        <a class="di" href="capacity.html#datacentres"><span><b>Data centres &amp; colocation</b><small>Five carrier-neutral sites in KE, UG &amp; TZ</small></span></a>
        <a class="di" href="capacity.html#pricing"><span><b>Capacity pricing</b><small>Per-Mbps rates in KES, UGX &amp; TZS</small></span></a>
        <a class="di" href="capacity.html#coverage"><span><b>Our network</b><small>Coverage, routes and AS329846</small></span></a>
      </div></li>
    <li><a href="about.html"{on('about')}>About</a></li>
    <li><a href="contact.html"{on('contact')}>Contact</a></li>
    <li class="nav-cta"><a class="btn btn-p btn-sm" href="contact.html">Talk to us</a></li>
  </ul>
  <button class="burger" id="burger" type="button" aria-label="Open menu"><span></span></button>
</div></header>"""

FOOTER = f"""<footer><div class="wrap">
  <div class="f-top">
    <div class="f-brand"><img src="assets/endwave-logo-light.png?v=2" alt="Endwave NextGen Worldwide" width="270" height="56">
      <p>Capacity, voice, call centres, bulk SMS, billing, e-commerce, web hosting and domains for operators and businesses across Kenya, Uganda and Tanzania.</p>
      <q>Six services. One network for Africa.</q></div>
    <div><h6>Platforms</h6><ul>
      <li><a class="ext" href="{BILLING}" target="_blank" rel="noopener">Endwave Billing</a></li>
      <li><a class="ext" href="{PPPOE}" target="_blank" rel="noopener">PPPoE Manager</a></li>
      <li><a class="ext" href="{CAPACITY}" target="_blank" rel="noopener">Wholesale Operations</a></li>
      <li><a class="ext" href="{CALLC}" target="_blank" rel="noopener">Call Centre</a></li></ul></div>
    <div><h6>Services</h6><ul>
      <li><a href="capacity.html">Internet capacity</a></li>
      <li><a href="voice.html">VoIP, MMS &amp; voice</a></li>
      <li><a href="callcentre.html">Call centres</a></li>
      <li><a href="sms.html">Bulk SMS</a></li>
      <li><a href="index.html#billing">Billing system</a></li>
      <li><a href="ecommerce.html">E-commerce</a></li>
      <li><a href="hosting.html">Web hosting</a></li>
      <li><a href="domains.html">Domain registration</a></li></ul></div>
    <div><h6>Network</h6><ul>
      <li><a href="capacity.html#coverage">Coverage</a></li>
      <li><a href="capacity.html#datacentres">Data centres</a></li>
      <li><a href="capacity.html#pricing">Capacity pricing</a></li>
      <li><a href="about.html">About us</a></li>
      <li><a href="contact.html#faq">FAQ</a></li></ul></div>
    <div><h6>Get in touch</h6><ul>
      <li><a href="mailto:kenya@endwaveafrica.com">kenya@endwaveafrica.com</a></li>
      <li><a href="mailto:uganda@endwaveafrica.com">uganda@endwaveafrica.com</a></li>
      <li><a href="mailto:tz@endwaveafrica.com">tz@endwaveafrica.com</a></li>
      <li><a href="tel:+254792000088">+254 792 000 088</a> · KE</li>
      <li><a href="tel:+256700617624">+256 700 617 624</a> · UG</li>
      <li><a href="tel:+256768850050">+256 768 850 050</a> · UG</li>
      <li>Kenya: Masuntan Boma, Third Floor, T1, Ngong Town</li>
      <li>Uganda: Opposite Namungona National Housing, Kampala</li>
      <li><a href="contact.html">Contact page</a></li></ul></div>
  </div>
  <div class="f-big" aria-hidden="true">ENDWAVE</div>
  <div class="f-bot"><span>© 2026 Endwave NextGen Worldwide. All rights reserved. · <a href="privacy.html">Privacy</a> · <a href="terms.html">Terms</a></span><span class="mono">AS329846 · Kenya · Uganda · Tanzania</span>
    <div class="f-soc"><a href="mailto:kenya@endwaveafrica.com" aria-label="Email">{I('mail')}</a><a href="https://wa.me/254792000088" target="_blank" rel="noopener" aria-label="WhatsApp">{I('wa')}</a></div></div>
</div></footer>"""

CM = ('<span class="cm">' + ''.join(f'<span title="{n}"><svg aria-hidden="true"><use href="#i-map-{c}"/></svg>{c.upper()}</span>' for c, n in [('ke', 'Kenya'), ('ug', 'Uganda'), ('tz', 'Tanzania')]) + '</span>')

BASE404 = """<meta name="robots" content="noindex">
<script>document.write('<base href="' + (location.pathname.indexOf('/endwave-website/') === 0 ? '/endwave-website/' : '/') + '">')</script>
"""

ORG = {
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "Organization", "@id": SITE + "/#org", "name": "Endwave NextGen Worldwide", "alternateName": "Endwave",
     "url": SITE + "/", "logo": SITE + "/assets/endwave-logo-stacked.png", "image": SITE + "/assets/og-image.png",
     "description": "Wholesale internet capacity, VoIP and voice, call centres, bulk SMS, billing systems, e-commerce, web hosting and domain registration across Kenya, Uganda and Tanzania.",
     "email": "kenya@endwaveafrica.com", "telephone": "+254792000088",
     "address": [{"@type": "PostalAddress", "streetAddress": "Masuntan Boma, Third Floor, T1", "addressLocality": "Ngong", "addressCountry": "KE"},
                 {"@type": "PostalAddress", "streetAddress": "Opposite Namungona National Housing", "addressLocality": "Kampala", "addressCountry": "UG"}],
     "areaServed": [{"@type": "Country", "name": n} for n in ("Kenya", "Uganda", "Tanzania")],
     "contactPoint": [
       {"@type": "ContactPoint", "contactType": "sales", "email": "kenya@endwaveafrica.com", "telephone": "+254792000088", "areaServed": "KE", "availableLanguage": ["English", "Swahili"]},
       {"@type": "ContactPoint", "contactType": "customer support", "email": "uganda@endwaveafrica.com", "telephone": ["+256700617624", "+256768850050"], "areaServed": "UG", "availableLanguage": "English"},
       {"@type": "ContactPoint", "contactType": "sales", "email": "tz@endwaveafrica.com", "areaServed": "TZ", "availableLanguage": ["English", "Swahili"]}],
     "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in
       ("Wholesale internet capacity", "VoIP, MMS & voice", "Call centres", "Bulk SMS", "ISP billing system", "Integrated e-commerce", "Web hosting", "Domain registration")]},
    {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Endwave", "publisher": {"@id": SITE + "/#org"}}]}

def head_extra(fn, active):
    url = SITE + "/" + ("" if fn == "index.html" else fn)
    h = ""
    if active != "404":
        h += f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
    if fn == "index.html":
        h += '<script type="application/ld+json">' + json.dumps(ORG, ensure_ascii=False) + '</script>\n'
    if GSC_TOKEN:
        h += f'<meta name="google-site-verification" content="{GSC_TOKEN}">\n'
    if GA_ID:
        h += f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA_ID}");</script>\n'
    return h

def page(title, desc, active, body, fn="index.html"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{BASE404 if active == "404" else ""}<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#04112B">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Endwave">
<meta property="og:image" content="{SITE}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Endwave: six services, one network for Africa">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/assets/og-image.png">
{head_extra(fn, active)}<link rel="icon" type="image/png" href="assets/favicon.png?v=2">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&amp;family=JetBrains+Mono:wght@400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css?v={VER}">
</head>
<body data-page="{active}">
{SPRITE}
{nav(active).replace("KE, UG &amp; TZ", CM)}
<main>
{body.replace(" · KE, UG &amp; TZ", " " + CM).replace("KE, UG &amp; TZ", CM)}
</main>
{FOOTER}
<script src="script.js?v={VER}"></script>
</body>
</html>
"""

PAGES = {
  "index.html": ("Endwave — Six services. One network for Africa.", "Wholesale internet capacity, VoIP, call centres, bulk SMS, billing and e-commerce across Kenya, Uganda and Tanzania — from one provider on one network.", "home"),
  "capacity.html": ("Wholesale Internet Capacity — Endwave", "Dedicated, uncontended capacity from 50 Mbps to 100 Gbps over fibre, Starlink or point-to-point in Kenya, Uganda and Tanzania. Per-Mbps pricing in KES, UGX and TZS.", "capacity"),
  "about.html": ("About Endwave NextGen Worldwide", "Endwave runs its own network (AS329846) and the platforms that operators and businesses across Kenya, Uganda and Tanzania build on.", "about"),
  "privacy.html": ("Privacy Policy — Endwave", "How Endwave NextGen Worldwide collects, uses and protects personal data, under the data protection laws of Kenya, Uganda and Tanzania.", "privacy"),
  "terms.html": ("Terms of Use — Endwave", "The terms that apply when you use the Endwave website.", "terms"),
  "404.html": ("Page not found — Endwave", "This page got lost in transit.", "404"),
  "contact.html": ("Contact Endwave — Request capacity, a demo or a quote", "Request wholesale capacity, a billing system demo or a quote for voice, call centres, bulk SMS and e-commerce in Kenya, Uganda and Tanzania.", "contact"),
}

VER = hashlib.md5((OUT / "styles.css").read_bytes() + (OUT / "script.js").read_bytes()).hexdigest()[:8]
ctx = dict(I=I, BILLING=BILLING, PPPOE=PPPOE, CAPACITY=CAPACITY, CALLC=CALLC)
for fn, (t, d, a) in PAGES.items():
    src = (SRC / fn).read_text()
    body = eval('f"""' + src.replace('"""', '\\"\\"\\"') + '"""', ctx)
    (OUT / fn).write_text(page(t, d, a, body, fn))
    print("built", fn, len(body))

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import products
for k in products.ORDER:
    pr = products.PRODUCTS[k]
    (OUT / pr["file"]).write_text(page(pr["title"], pr["desc"], k, products.render(k), pr["file"]))
    print("built", pr["file"])

# ---- sitemap & robots ---------------------------------------------------
today = datetime.date.today().isoformat()
prio = {"index.html": "1.0", "capacity.html": "0.9", "contact.html": "0.8", "privacy.html": "0.3", "terms.html": "0.3"}
files = [f for f in list(PAGES) + [products.PRODUCTS[k]["file"] for k in products.ORDER] if f != "404.html"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f'  <url><loc>{SITE}/{"" if f == "index.html" else f}</loc><lastmod>{today}</lastmod><priority>{prio.get(f, "0.7")}</priority></url>\n' for f in files) + "</urlset>\n")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /_src/\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n")
print("built sitemap.xml, robots.txt")
