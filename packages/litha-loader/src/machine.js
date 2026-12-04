/**
 * Dessin SVG de la machine expresso Litha et du verre.
 * Les identifiants internes (dégradés, découpe) sont préfixés par instance
 * pour pouvoir afficher plusieurs loaders sur la même page.
 */

export const DRINKS = {
  espresso: { label: 'Espresso', top: 296, rx: 40, x1: 142, x2: 218, coffeeShare: 1, milkShare: 0 },
  long: { label: 'Café long', top: 246, rx: 48, x1: 132, x2: 228, coffeeShare: 1, milkShare: 0 },
  cappuccino: { label: 'Cappuccino', top: 246, rx: 48, x1: 132, x2: 228, coffeeShare: 0.42, milkShare: 0.52 },
};

export const GLASS_BOTTOM = 346;

export function machineSvg(id) {
  return `
<svg class="litha-machine" viewBox="0 0 360 390" role="img" aria-hidden="true" focusable="false">
<defs>
<linearGradient id="${id}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--litha-bg-top)"/><stop offset="1" stop-color="var(--litha-bg-bottom)"/></linearGradient>
<linearGradient id="${id}-body" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="var(--litha-body-dark)"/><stop offset=".25" stop-color="var(--litha-body-light)"/><stop offset=".55" stop-color="var(--litha-primary)"/><stop offset="1" stop-color="var(--litha-body-dark)"/></linearGradient>
<linearGradient id="${id}-inox" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8F959B"/><stop offset=".3" stop-color="#F1F3F5"/><stop offset=".55" stop-color="#C3C8CD"/><stop offset=".8" stop-color="#E6E9EC"/><stop offset="1" stop-color="#7C8288"/></linearGradient>
<linearGradient id="${id}-coffee" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#140904"/><stop offset=".55" stop-color="#341707"/><stop offset="1" stop-color="#5C2F12"/></linearGradient>
<linearGradient id="${id}-milk" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#B8865A"/><stop offset="1" stop-color="#EFDCC2"/></linearGradient>
<radialGradient id="${id}-crema" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#F0C48A"/><stop offset=".5" stop-color="#D6995A"/><stop offset="1" stop-color="#9A5A28"/></radialGradient>
<radialGradient id="${id}-foam" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#FFFBF4"/><stop offset="1" stop-color="#E9D7BC"/></radialGradient>
<linearGradient id="${id}-stream" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2A1305"/><stop offset=".45" stop-color="#9A5A28"/><stop offset="1" stop-color="#2A1305"/></linearGradient>
<linearGradient id="${id}-glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".2" stop-color="#fff" stop-opacity=".06"/><stop offset=".85" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".45"/></linearGradient>
<clipPath id="${id}-clip"><rect data-part="clip" x="133" y="250" width="94" height="96"/></clipPath>
</defs>
<rect width="360" height="390" rx="14" fill="url(#${id}-bg)"/>
<rect x="0" y="352" width="360" height="38" fill="#D2B48C"/><rect x="0" y="352" width="360" height="4" fill="#E2C8A2"/>
<rect x="46" y="12" width="268" height="14" rx="4" fill="url(#${id}-inox)"/>
<path d="M70 12 h26 l-3 -9 h-20z M104 12 h26 l-3 -9 h-20z M232 12 h26 l-3 -9 h-20z" fill="#F4EFE6"/>
<rect x="50" y="26" width="260" height="290" rx="14" fill="url(#${id}-body)"/>
<rect x="74" y="40" width="212" height="96" rx="10" fill="url(#${id}-inox)"/>
<text x="96" y="82" class="litha-brand">litha</text>
<rect x="94" y="90" width="78" height="16" rx="2" fill="none" stroke="var(--litha-primary)" stroke-width="1.5"/>
<text x="133" y="102" text-anchor="middle" class="litha-brand-sub">ESPRESSO</text>
<circle cx="242" cy="86" r="30" fill="url(#${id}-inox)"/>
<circle cx="242" cy="86" r="24" fill="#FBF8F2" stroke="#6E747A" stroke-width="1.5"/>
<path d="M223 98 A22 22 0 0 1 261 98" fill="none" stroke="#C9BFAE" stroke-width="3"/>
<path d="M252 74 A22 22 0 0 1 261 98" fill="none" stroke="#B83A2B" stroke-width="3"/>
<text x="242" y="106" text-anchor="middle" class="litha-gauge-label">BAR</text>
<line data-part="needle" class="litha-needle" x1="242" y1="86" x2="242" y2="68"/>
<circle cx="242" cy="86" r="3" fill="#1E1E1E"/>
<rect x="86" y="150" width="34" height="14" rx="7" fill="url(#${id}-inox)"/>
<circle data-part="led" cx="103" cy="157" r="4" fill="#3B3B3B"/>
<rect x="240" y="150" width="34" height="14" rx="7" fill="url(#${id}-inox)"/>
<circle cx="257" cy="157" r="4" fill="#3B3B3B"/>
<rect x="138" y="148" width="84" height="18" rx="4" fill="url(#${id}-inox)"/>
<rect x="146" y="166" width="68" height="34" rx="8" fill="url(#${id}-inox)"/>
<rect x="140" y="200" width="80" height="14" rx="4" fill="#6E747A"/>
<path d="M140 203 H72 a8 8 0 0 0 0 16 H140Z" fill="#1F1915"/>
<path d="M158 214 h12 l-2 10 h-8z M190 214 h12 l-2 10 h-8z" fill="#8E949A"/>
<path d="M284 150 h10 v20 l-3 64 a4 4 0 0 1 -8 0 l3 -64z" fill="url(#${id}-inox)"/>
<g data-part="wand" class="litha-hidden"><ellipse class="litha-vapor" cx="288" cy="238" rx="7" ry="11"/><ellipse class="litha-vapor litha-delay-2" cx="293" cy="232" rx="6" ry="10"/></g>
<rect x="70" y="316" width="220" height="36" rx="6" fill="url(#${id}-inox)"/>
<path d="M84 324 H276 M84 332 H276 M84 340 H276" stroke="#80868C" stroke-width="2.5"/>
<ellipse cx="180" cy="348" rx="56" ry="7" fill="#000" opacity=".18"/>
<g data-part="streams" class="litha-hidden">
<path class="litha-stream" d="M164 224 C164 260 166 300 168 340" stroke="url(#${id}-stream)"/>
<path class="litha-stream litha-delay-1" d="M196 224 C196 260 194 300 192 340" stroke="url(#${id}-stream)"/>
</g>
<g data-part="drops" class="litha-hidden"><circle class="litha-drop" cx="164" cy="226" r="2.5"/><circle class="litha-drop litha-delay-1" cx="196" cy="226" r="2.5"/></g>
<g clip-path="url(#${id}-clip)">
<rect data-part="coffee" x="133" y="346" width="94" height="0" fill="url(#${id}-coffee)"/>
<rect data-part="milk" x="133" y="346" width="94" height="0" fill="url(#${id}-milk)"/>
</g>
<g data-part="surface" class="litha-hidden">
<ellipse data-part="top" cx="180" cy="0" rx="46" ry="9" fill="url(#${id}-crema)" data-crema="url(#${id}-crema)" data-foam="url(#${id}-foam)"/>
<g data-part="tiger" class="litha-tiger"><path d="M150 -2 q12 -5 26 1 M168 3 q14 -4 28 2 M188 -4 q10 -2 18 2 M146 3 q8 2 14 0"/></g>
<ellipse cx="166" cy="-3" rx="12" ry="2.5" fill="#fff" opacity=".35"/>
<path data-part="heart" class="litha-hidden" d="M180 2 c-6 -7 -16 -1 -10 5 l10 7 l10 -7 c6 -6 -4 -12 -10 -5z" fill="#FFFBF4" stroke="#C9A27A" stroke-width=".8"/>
</g>
<path data-part="glass" d="M132 246 L136 344 Q180 354 224 344 L228 246" fill="url(#${id}-glass)" stroke="#BCD1DD" stroke-width="3"/>
<ellipse data-part="rim" cx="180" cy="246" rx="48" ry="9" fill="none" stroke="#CFE0EA" stroke-width="2.5"/>
<path data-part="highlight" d="M140 256 L143 334" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".5"/>
<g data-part="vapor" class="litha-hidden"><ellipse class="litha-vapor" cx="160" cy="226" rx="11" ry="17"/><ellipse class="litha-vapor litha-delay-2" cx="182" cy="220" rx="13" ry="19"/><ellipse class="litha-vapor litha-delay-3" cx="202" cy="228" rx="10" ry="15"/></g>
</svg>`;
}
