// Krabbel-avatars: samengesteld uit onderdelen, getekend als SVG in de huisstijl (inktlijnen, stiftkleuren).
// Een avatar is een lijst van 9 getallen, één per categorie in CATS.
(function () {
  const INK = '#1D1B1A';
  const SKIN = ['#FFE3CC', '#F6C9A2', '#E6AA7C', '#C68757', '#9A603C', '#6B4128', '#A6E39A', '#9CCFFF'];
  const HAIRC = ['#1D1B1A', '#5B3824', '#EDBE4E', '#D9652B', '#BDB7AE', '#FF7EB9', '#4F7DFF', '#25C29A'];
  const SHIRT = ['#EF4B2A', '#FFC531', '#3FA7F5', '#22C39B', '#8C6CF2', '#FF7EB9', '#2B2833', '#FFFDF8'];
  const BG = ['#FFC531', '#3FA7F5', '#22C39B', '#FF8A6B', '#FFB3D6', '#BBA9FF', '#FFE7A8', '#A8E6CF'];

  const CATS = [
    { k: 'huid', label: 'Huid', colors: SKIN, names: ['Licht', 'Perzik', 'Honing', 'Karamel', 'Bruin', 'Donker', 'Alien', 'Smurf'] },
    { k: 'haar', label: 'Haar', names: ['Kaal', 'Kort', 'Stekels', 'Krullen', 'Lang', 'Bob', 'Knot', 'Hanenkam', 'Afro', 'Staartjes'] },
    { k: 'haarkleur', label: 'Haarkleur', colors: HAIRC, names: ['Zwart', 'Bruin', 'Blond', 'Rood', 'Grijs', 'Roze', 'Blauw', 'Groen'] },
    { k: 'ogen', label: 'Ogen', names: ['Stipjes', 'Rond', 'Blij', 'Knipoog', 'Slaperig', 'Sterren', 'Boos', 'Groot'] },
    { k: 'mond', label: 'Mond', names: ['Lach', 'Tanden', 'Oh!', 'Tong', 'Recht', 'Grijns', 'Sip', 'Gieren'] },
    { k: 'gezicht', label: 'Gezicht', names: ['Niets', 'Blosjes', 'Sproeten', 'Bril', 'Zonnebril', 'Snor', 'Baard', 'Ooglapje'] },
    { k: 'hoofd', label: 'Hoofd', names: ['Niets', 'Pet', 'Muts', 'Kroon', 'Feesthoed', 'Koptelefoon', 'Strik', 'Bloem'] },
    { k: 'shirt', label: 'Shirt', colors: SHIRT, names: ['Tomaat', 'Zon', 'Hemel', 'Munt', 'Druif', 'Roze', 'Nacht', 'Wit'] },
    { k: 'achtergrond', label: 'Achtergrond', colors: BG, names: ['Zon', 'Hemel', 'Munt', 'Koraal', 'Roze', 'Lila', 'Room', 'Mint'] }
  ];
  CATS.forEach(c => { c.n = c.names.length; });

  const S = `stroke="${INK}" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"`;
  const p = (d, fill) => `<path d="${d}" fill="${fill || 'none'}" ${S}/>`;
  const c = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill || 'none'}" ${S}/>`;
  const e = (x, y, rx, ry, fill) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill || 'none'}" ${S}/>`;
  const dot = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill || INK}"/>`;

  // Wolkvorm (afro): eerst alle cirkels met rand, dan zonder rand eroverheen, zodat alleen de buitenrand zichtbaar blijft.
  function cloud(cx, cy, R, r, n, col) {
    const pts = [];
    for (let k = 0; k < n; k++) { const a = 2 * Math.PI * k / n; pts.push([(cx + R * Math.cos(a)).toFixed(1), (cy + R * Math.sin(a)).toFixed(1)]); }
    return pts.map(([x, y]) => c(x, y, r, col)).join('') + `<circle cx="${cx}" cy="${cy}" r="${R}" fill="${col}"/>` +
      pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r - 1.7}" fill="${col}"/>`).join('');
  }
  // Haar: [achterkant, voorkant]
  function hair(i, col) {
    switch (i) {
      case 1: return ['', p('M33 58 C30 36 44 25 60 25 C77 25 91 36 87 58 C82 46 72 41 60 42 C48 41 38 46 33 58 Z', col)];
      case 2: return ['', p('M33 57 L29 39 L40 41 L41 25 L51 35 L57 20 L64 34 L74 23 L76 39 L89 37 L87 57 C80 45 70 41 60 41 C50 41 40 45 33 57 Z', col)];
      case 3: return ['', [[35, 47, 8], [41, 35, 9], [52, 28, 9.5], [64, 27, 9.5], [76, 32, 9], [84, 44, 8]].map(([x, y, r]) => c(x, y, r, col)).join('') +
        p('M35 50 C36 38 46 33 60 33 C74 33 84 38 85 50 C76 44 66 42 60 42 C54 42 44 44 35 50 Z', col)];
      case 4: return [p('M29 60 C25 30 43 22 60 22 C77 22 95 30 91 60 L95 106 L74 102 L73 74 L47 74 L46 102 L25 106 Z', col),
        p('M33 58 C31 36 45 26 60 26 C75 26 89 36 87 58 C81 46 68 40 57 42 C47 44 39 50 33 58 Z', col)];
      case 5: return [p('M29 58 C27 32 44 23 60 23 C76 23 93 32 91 58 L93 86 L77 86 L75 64 L45 64 L43 86 L27 86 Z', col),
        p('M32 52 C32 33 46 26 60 26 C74 26 88 33 88 52 C78 46 42 46 32 52 Z', col)];
      case 6: return [c(60, 21, 12, col), p('M33 57 C31 37 45 28 60 28 C75 28 89 37 87 57 C80 45 70 41 60 41 C50 41 40 45 33 57 Z', col)];
      case 7: return ['', p('M51 43 L47 13 L56 21 L60 7 L65 21 L74 14 L69 43 C64 40 56 40 51 43 Z', col)];
      case 8: return [cloud(60, 46, 31, 13, 12, col), p('M35 47 C44 38 76 38 85 47 C76 43 44 43 35 47 Z', col)];
      case 9: return [e(25, 66, 9, 17, col) + e(95, 66, 9, 17, col) + dot(31, 53, 4.5, '#FF5A8A') + dot(89, 53, 4.5, '#FF5A8A'),
        p('M33 57 C31 35 45 26 60 26 C75 26 89 35 87 57 C82 43 70 37 60 39 C50 37 38 43 33 57 Z', col) + p('M60 27 L60 39')];
      default: return ['', ''];
    }
  }
  function eyes(i) {
    const L = 49, R = 71, Y = 56;
    switch (i) {
      case 1: return c(L, Y, 6, '#fff') + c(R, Y, 6, '#fff') + dot(L + 1, Y + 1, 2.8) + dot(R + 1, Y + 1, 2.8);
      case 2: return p(`M${L - 5} ${Y + 1} Q${L} ${Y - 6} ${L + 5} ${Y + 1}`) + p(`M${R - 5} ${Y + 1} Q${R} ${Y - 6} ${R + 5} ${Y + 1}`);
      case 3: return dot(L, Y, 3.6) + p(`M${R - 5} ${Y} Q${R} ${Y - 4} ${R + 5} ${Y}`);
      case 4: return p(`M${L - 6} ${Y - 1} L${L + 6} ${Y - 1}`) + p(`M${R - 6} ${Y - 1} L${R + 6} ${Y - 1}`) +
        `<path d="M${L - 5} ${Y - 1} Q${L} ${Y + 5} ${L + 5} ${Y - 1} Z" fill="${INK}"/><path d="M${R - 5} ${Y - 1} Q${R} ${Y + 5} ${R + 5} ${Y - 1} Z" fill="${INK}"/>`;
      case 5: {
        const star = (x, y) => { let d = ''; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 3.2 : 7.5; d += (k ? 'L' : 'M') + (x + r * Math.cos(a)).toFixed(1) + ' ' + (y + r * Math.sin(a)).toFixed(1) + ' '; } return p(d + 'Z', '#FFC531'); };
        return star(L, Y) + star(R, Y);
      }
      case 6: return dot(L, Y + 1, 3.6) + dot(R, Y + 1, 3.6) + p(`M${L - 7} ${Y - 9} L${L + 5} ${Y - 5}`) + p(`M${R + 7} ${Y - 9} L${R - 5} ${Y - 5}`);
      case 7: return c(L, Y, 8, '#fff') + c(R, Y, 8, '#fff') + dot(L + 1, Y + 1, 4.6) + dot(R + 1, Y + 1, 4.6) + dot(L + 2.5, Y - 1, 1.6, '#fff') + dot(R + 2.5, Y - 1, 1.6, '#fff');
      default: return dot(L, Y, 3.6) + dot(R, Y, 3.6);
    }
  }
  function mouth(i) {
    switch (i) {
      case 1: return p('M49 69 Q60 83 71 69 Z', '#fff') + p('M51 71.5 L69 71.5');
      case 2: return e(60, 74, 4.6, 5.6, INK);
      case 3: return p('M50 69 Q60 80 70 69 Z', INK) + p('M56 74 Q56 82 61 82 Q66 82 65 74 Z', '#FF7E9E');
      case 4: return p('M52 72 L68 72');
      case 5: return p('M51 72 Q62 77 70 67');
      case 6: return p('M51 76 Q60 68 69 76');
      case 7: return p('M48 67 L72 67 Q72 83 60 83 Q48 83 48 67 Z', INK) + p('M54 78 Q60 74 66 78 Q64 82 60 82 Q56 82 54 78 Z', '#FF7E9E');
      default: return p('M51 70 Q60 79 69 70');
    }
  }
  function face(i, hc) {
    switch (i) {
      case 1: return `<ellipse cx="41" cy="66" rx="6" ry="3.6" fill="#FF6F91" opacity=".55"/><ellipse cx="79" cy="66" rx="6" ry="3.6" fill="#FF6F91" opacity=".55"/>`;
      case 2: return [[44, 63], [40, 66], [47, 67], [76, 63], [80, 66], [73, 67]].map(([x, y]) => dot(x, y, 1.4, '#9A5A34')).join('');
      case 3: return c(49, 56, 9, 'rgba(255,255,255,.25)') + c(71, 56, 9, 'rgba(255,255,255,.25)') + p('M58 55 Q60 53 62 55') + p('M40 54 L34 52') + p('M80 54 L86 52');
      case 4: return p('M38 51 L59 51 Q59 63 49 63 Q39 63 38 51 Z', INK) + p('M61 51 L82 51 Q81 63 71 63 Q61 63 61 51 Z', INK) + p('M59 52 L61 52') + p('M38 51 L33 50') + p('M82 51 L87 50') +
        `<path d="M42 54 L47 54" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".8"/><path d="M65 54 L70 54" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".8"/>`;
      case 5: return p('M47 68 C51 63 57 64 60 67 C63 64 69 63 73 68 C69 71 64 70 60 69 C56 70 51 71 47 68 Z', hc);
      case 7: return p('M33 45 L87 64') + e(71, 57, 8, 7, INK);
      default: return '';
    }
  }
  const beard = (hc) => p('M33 60 C34 82 46 93 60 93 C74 93 86 82 87 60 C84 71 77 78 70 77 C66 76 64 74 60 74 C56 74 54 76 50 77 C43 78 36 71 33 60 Z', hc);
  function hat(i, sc) {
    switch (i) {
      case 1: return p('M32 40 C31 18 89 18 88 40 Z', sc) + p('M28 40 Q60 50 92 40 Q94 47 60 52 Q26 47 28 40 Z', sc) + dot(60, 21, 3.4);
      case 2: return p('M33 41 C30 14 90 14 87 41 Z', sc) + `<rect x="30" y="35" width="60" height="11" rx="5.5" fill="#FFFDF8" ${S}/>` + c(60, 12, 7, '#FFFDF8');
      case 3: return p('M37 40 L35 16 L48 28 L60 11 L72 28 L85 16 L83 40 Z', '#FFC531') + dot(48, 35, 2.8, '#EF4B2A') + dot(60, 33, 3.2, '#3FA7F5') + dot(72, 35, 2.8, '#22C39B');
      case 4: return p('M47 33 L63 3 L79 31 Q63 38 47 33 Z', sc) + p('M53 22 L71 18') + p('M57 13 L67 11') + c(63, 4, 4.5, '#FFC531');
      case 5: return `<path d="M31 58 C28 17 92 17 89 58" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>` +
        `<rect x="22" y="48" width="14" height="22" rx="6" fill="${sc}" ${S}/><rect x="84" y="48" width="14" height="22" rx="6" fill="${sc}" ${S}/>`;
      case 6: return p('M80 29 L66 20 L67 38 Z', '#FF7EB9') + p('M80 29 L94 20 L93 38 Z', '#FF7EB9') + c(80, 29, 4.5, '#FF7EB9');
      case 7: return [0, 72, 144, 216, 288].map(a => { const r = a * Math.PI / 180; return c((83 + 7 * Math.cos(r)).toFixed(1), (31 + 7 * Math.sin(r)).toFixed(1), 5.5, '#FFFDF8'); }).join('') + c(83, 31, 4, '#FFC531');
      default: return '';
    }
  }

  let uid = 0;
  function sanitize(av) {
    if (!Array.isArray(av)) return null;
    const out = CATS.map((cat, i) => { const v = Math.floor(Number(av[i])); return Number.isFinite(v) && v >= 0 && v < cat.n ? v : 0; });
    return out;
  }
  function random() {
    const r = n => Math.floor(Math.random() * n);
    const opt = (n, none) => (Math.random() < none ? 0 : 1 + r(n - 1));
    return [r(6), r(10), r(5), r(8), r(8), opt(8, .45), opt(8, .5), r(8), r(8)].map((v, i) => Math.min(v, CATS[i].n - 1));
  }
  function svg(av, size) {
    av = sanitize(av) || [0, 1, 0, 0, 0, 0, 0, 0, 0];
    const [sk, hs, hci, ey, mo, fa, ha, sh, bg] = av;
    const skin = SKIN[sk], hc = HAIRC[hci], sc = SHIRT[sh];
    const id = 'kav' + (++uid);
    const [hb, hf] = hair(hs, hc);
    const parts = [
      `<circle cx="60" cy="60" r="57" fill="${BG[bg]}"/>`,
      `<g clip-path="url(#${id})"><g transform="translate(0 4)">`,
      hb,
      p('M50 76 L50 92 Q60 98 70 92 L70 76 Z', skin),
      p('M14 128 C16 99 36 88 60 88 C84 88 104 99 106 128 Z', sc),
      p('M50 89 Q60 99 70 89'),
      c(33.5, 60, 6, skin) + c(86.5, 60, 6, skin),
      e(60, 58, 27, 29, skin),
      fa === 6 ? beard(hc) : '',
      eyes(ey),
      p('M58 63 Q60 66 62 63'),
      mouth(mo),
      fa !== 6 ? face(fa, hc) : '',
      hf,
      hat(ha, sc),
      '</g></g>',
      `<circle cx="60" cy="60" r="57" fill="none" stroke="${INK}" stroke-width="3.4"/>`
    ];
    const s = size ? ` width="${size}" height="${size}"` : '';
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"${s} role="img" aria-label="Avatar"><defs><clipPath id="${id}"><circle cx="60" cy="60" r="56"/></clipPath></defs>${parts.join('')}</svg>`;
  }
  window.KrabbelAvatar = { CATS, svg, random, sanitize };
})();
