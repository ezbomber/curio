// Curio Studios Interactive: the emblem (a blackletter c inside a ring of thorn fire) and the lockup, as SVG strings.
// Deterministic: the same thorns every time. Used by the site (inline) and by brand/logo.html (PNG exports).
(function (root) {
  function thorns(cx, cy, r, n, seed, maxLen) {
    let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    let d = "", hi = "";
    for (let k = 0; k < n; k++) {
      const a = (k + rnd() * .6) / n * Math.PI * 2 - Math.PI / 2;
      const top = Math.max(0, -Math.sin(a));                 // heavier at the crown
      const len = maxLen * (.3 + rnd() ** 1.4 * .6 + top * .7), w = (.035 + rnd() * .045);
      const bend = (rnd() - .5) * .9;
      const p = (ang, rad) => [(cx + Math.cos(ang) * rad).toFixed(1), (cy + Math.sin(ang) * rad).toFixed(1)];
      const b1 = p(a - w, r), b2 = p(a + w, r), tip = p(a + bend * .35, r + len);
      const c1 = p(a - w * .2 + bend * .25, r + len * .55), c2 = p(a + w * .9 + bend * .15, r + len * .45);
      d += `M${b1}Q${c1} ${tip}Q${c2} ${b2}Z`;
      if (len > maxLen * .75 && rnd() < .6) { const h1 = p(a - w * .1, r + len * .15), h2 = p(a + bend * .25, r + len * .7); hi += `M${h1}L${h2}`; }
    }
    return { d, hi };
  }
  function emblem(size = 512, opts = {}) {
    const c = 256, t = thorns(c, c, 170, 40, 11, 60), t2 = thorns(c, c, 168, 56, 23, 36);
    const glow = opts.glow !== false;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="${size}" height="${size}" role="img" aria-label="Curio Studios Interactive">
<defs><radialGradient id="cg" cx="50%" cy="46%" r="55%"><stop offset="0" stop-color="#1b1b1b"/><stop offset="1" stop-color="#000"/></radialGradient>
<filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
${opts.bg ? `<rect width="512" height="512" fill="#000"/>` : ""}
<path d="${t2.d}" fill="#5a5a58"/>
<path d="${t.d}" fill="#ecece9"/>
<path d="${t.hi}" stroke="#000" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".55"/>
<circle cx="256" cy="256" r="174" fill="url(#cg)" stroke="#000" stroke-width="6"/><circle cx="256" cy="256" r="170" fill="none" stroke="#fff" stroke-width="1.5"/>
<circle cx="256" cy="256" r="160" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1"/>
<text x="250" y="330" text-anchor="middle" font-family="UnifrakturMaguntia, Pirata One, serif" font-size="250" fill="#f4f4f2" ${glow ? 'filter="url(#gl)"' : ""}>C</text>
<g transform="translate(372 148)"${glow ? ' filter="url(#gl)"' : ""}><path d="M0 -22L4 -4L22 0L4 4L0 22L-4 4L-22 0L-4 -4Z" fill="#fff"/></g>
<text x="256" y="402" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="15" letter-spacing="6" fill="rgba(255,255,255,.6)">STUDIOS</text>
</svg>`;
  }
  function lockup(width = 900) {
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300" width="${width}" height="${width / 3}" role="img" aria-label="Curio Studios Interactive">
<g transform="translate(0 6) scale(.56)">${emblem(512, { glow: true }).replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g>
<text x="318" y="178" font-family="Pirata One, UnifrakturCook, serif" font-size="160" fill="#f4f4f2">curio</text>
<line x1="322" y1="208" x2="868" y2="208" stroke="rgba(255,255,255,.35)" stroke-width="1"/>
<text x="322" y="240" font-family="JetBrains Mono, monospace" font-size="21" letter-spacing="9" fill="rgba(255,255,255,.72)">STUDIOS · INTERACTIVE</text>
</svg>`;
  }
  root.CurioLogo = { emblem, lockup };
})(typeof window !== "undefined" ? window : globalThis);
