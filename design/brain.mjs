// Lateral view of the left hemisphere, viewBox 0 0 1000 720.
// Shared by every artboard so the geometry is drawn once.

export const PATHS = {
  frontal:    'M 140,330 C 146,196 292,92 490,96 C 470,170 455,250 440,320 C 405,335 365,345 325,352 C 290,358 250,372 200,384 C 170,388 146,372 140,330 Z',
  parietal:   'M 490,96 C 590,98 680,116 720,150 C 705,215 688,280 668,345 C 660,325 650,308 640,290 C 590,292 510,305 440,320 C 455,250 470,170 490,96 Z',
  occipital:  'M 720,150 C 780,180 825,260 830,340 C 832,380 800,420 760,428 C 735,432 715,432 695,428 C 686,400 677,372 668,345 C 688,280 705,215 720,150 Z',
  temporal:   'M 325,352 C 365,345 405,335 440,320 C 510,305 590,292 640,290 C 650,308 660,325 668,345 C 677,372 686,400 695,428 C 670,440 620,450 560,455 C 450,462 330,440 285,400 C 280,380 300,360 325,352 Z',
  cerebellum: 'M 615,470 C 640,440 720,432 790,445 C 825,460 830,510 800,545 C 760,575 680,575 635,555 C 605,535 598,495 615,470 Z',
  brainstem:  'M 548,428 C 522,450 515,492 532,520 C 542,560 545,610 546,655 L 592,655 C 591,610 597,560 604,522 C 614,490 606,452 586,430 Z',
  thalamus:   'M 468,300 a 52,26 0 1,0 104,0 a 52,26 0 1,0 -104,0 Z',
  hippocampus:'M 405,395 C 440,412 500,408 545,378 C 570,362 588,342 592,322 C 594,312 586,306 578,312 C 566,338 548,358 522,372 C 490,388 450,388 418,376 C 408,378 400,386 405,395 Z',
  amygdala:   'M 377,386 a 15,12 0 1,0 30,0 a 15,12 0 1,0 -30,0 Z',
};

export const SULCI = {
  frontal:   ['M 215,196 C 260,168 300,150 345,146 C 385,142 420,134 462,138', 'M 180,262 C 230,236 270,222 310,222 C 355,222 395,214 445,224', 'M 196,322 C 240,300 285,290 330,292 C 360,294 385,288 405,292'],
  parietal:  ['M 515,152 C 560,150 605,158 640,176 C 660,186 676,200 690,216', 'M 498,236 C 545,230 590,236 625,254 C 645,264 656,276 666,290'],
  temporal:  ['M 316,384 C 370,366 430,354 500,350 C 560,346 610,342 656,344', 'M 336,422 C 400,408 470,398 540,395 C 590,393 630,394 668,396'],
  occipital: ['M 744,198 C 776,232 800,270 802,312 C 803,338 800,356 794,374', 'M 722,262 C 752,292 768,326 764,362 C 762,380 758,394 752,404'],
  cerebellum:['M 622,486 C 660,478 700,474 740,476 C 770,478 795,481 816,486', 'M 616,510 C 660,502 710,498 760,500 C 790,502 810,506 822,512', 'M 626,534 C 665,526 710,522 755,524 C 785,526 802,531 812,538', 'M 646,556 C 680,550 715,546 750,548 C 775,550 790,553 796,558'],
  brainstem: ['M 528,500 C 560,505 590,505 606,498'],
};

export const LOBES = ['frontal', 'parietal', 'occipital', 'temporal'];
export const DEEP = ['thalamus', 'hippocampus', 'amygdala'];
export const CENTERS = {
  frontal: [300, 240], parietal: [580, 210], occipital: [760, 300], temporal: [500, 400],
  cerebellum: [715, 505], brainstem: [568, 540], thalamus: [520, 300], hippocampus: [500, 372], amygdala: [392, 386],
};

/**
 * opts.bg           background color (sulcus gaps are painted with it)
 * opts.style(id)    inline style string for a region path (fill, opacity, filter, cursor...)
 * opts.groupStyle(id) inline style for the group wrapping a lobe/cerebellum/brainstem (opacity) — may return ''
 * opts.attrs(id)    extra attributes for a region path (e.g. onClick binding) — may return ''
 * opts.sulcus       stroke color for sulci (defaults to bg)
 * opts.lightStops   [inner, mid, outer] as [color, opacity]
 * opts.extras       extra markup appended above everything (crosshair etc.)
 * opts.svgStyle     inline style for the <svg>
 * opts.viewBox      defaults to '0 0 1000 720'
 */
export function brainSvg(opts) {
  const bg = opts.bg;
  const sulcus = opts.sulcus || bg;
  const style = opts.style;
  const gstyle = opts.groupStyle || (() => '');
  const attrs = opts.attrs || (() => '');
  const [s0, s1, s2] = opts.lightStops || [['#FFFFFF', 0.18], ['#FFFFFF', 0.02], ['#000000', 0.55]];
  const viewBox = opts.viewBox || '0 0 1000 720';

  const gapW = opts.gap ?? 2;
  const sulciFor = (id, w) => (SULCI[id] || []).map(d =>
    `<path d="${d}" style="fill:none; stroke:${sulcus}; stroke-width:${w}; stroke-linecap:round; opacity:0.75"></path>
      <path d="${d}" transform="translate(1.5 -1.5)" style="fill:none; stroke:#FFFFFF; stroke-width:1.2; stroke-linecap:round; opacity:0.07"></path>`).join('\n      ');

  const region = (id, w) => {
    const gs = gstyle(id);
    const inner = `<path d="${PATHS[id]}" style="stroke:${bg}; stroke-width:${gapW}; stroke-linejoin:round; ${style(id)}" ${attrs(id)}></path>
      ${sulciFor(id, w)}`;
    return gs ? `<g style="${gs}">\n      ${inner}\n    </g>` : inner;
  };

  const lightCopy = (id) => {
    const gs = gstyle(id);
    const p = `<path d="${PATHS[id]}" style="fill:url(#lt); stroke:url(#rim); stroke-width:1.5; stroke-linejoin:round"></path>`;
    return gs ? `<g style="${gs}">${p}</g>` : p;
  };

  return `<svg viewBox="${viewBox}" xmlns="http://www.w3.org/2000/svg" style="${opts.svgStyle || ''}">
  <defs>
    <radialGradient id="lt" gradientUnits="userSpaceOnUse" cx="380" cy="170" r="560">
      <stop offset="0" style="stop-color:${s0[0]}; stop-opacity:${s0[1]}"></stop>
      <stop offset="0.5" style="stop-color:${s1[0]}; stop-opacity:${s1[1]}"></stop>
      <stop offset="1" style="stop-color:${s2[0]}; stop-opacity:${s2[1]}"></stop>
    </radialGradient>
    <linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="140" y1="96" x2="830" y2="655">
      <stop offset="0" style="stop-color:#FFFFFF; stop-opacity:0.30"></stop>
      <stop offset="0.55" style="stop-color:#FFFFFF; stop-opacity:0"></stop>
    </linearGradient>
    <radialGradient id="stage" gradientUnits="userSpaceOnUse" cx="480" cy="380" r="460">
      <stop offset="0" style="stop-color:#FFFFFF; stop-opacity:0.045"></stop>
      <stop offset="1" style="stop-color:#FFFFFF; stop-opacity:0"></stop>
    </radialGradient>
  </defs>
  <ellipse cx="480" cy="380" rx="470" ry="330" style="fill:url(#stage)"></ellipse>
  <g id="stem-cb">
    ${region('brainstem', 2)}
    ${region('cerebellum', 2)}
  </g>
  <g id="lobes">
    ${LOBES.map(id => region(id, 3)).join('\n    ')}
  </g>
  <g id="deep">
    ${DEEP.map(id => `<path d="${PATHS[id]}" style="${style(id)}" ${attrs(id)}></path>`).join('\n    ')}
  </g>
  <g id="light" style="pointer-events:none">
    ${['brainstem', 'cerebellum', ...LOBES].map(lightCopy).join('\n    ')}
  </g>
  ${opts.extras || ''}
</svg>`;
}

/** A precise crosshair reticle centred on (x, y) in viewBox units. */
export function reticle(x, y, color, opts = {}) {
  const r = opts.r ?? 11, gap = opts.gap ?? 5, len = opts.len ?? 9, w = opts.w ?? 1;
  const line = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:${color}; stroke-width:${w}"></line>`;
  return `<g style="pointer-events:none" transform="translate(${x} ${y})">
    <circle cx="0" cy="0" r="${r}" style="fill:none; stroke:${color}; stroke-width:${w}"></circle>
    ${line(-(r + gap + len), 0, -(r + gap), 0)}
    ${line(r + gap, 0, r + gap + len, 0)}
    ${line(0, -(r + gap + len), 0, -(r + gap))}
    ${line(0, r + gap, 0, r + gap + len)}
    <circle cx="0" cy="0" r="1.4" style="fill:${color}"></circle>
  </g>`;
}
