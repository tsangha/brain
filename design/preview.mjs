import { brainSvg, reticle, LOBES, DEEP, CENTERS } from './brain.mjs';
import { writeFileSync } from 'node:fs';
const BG = '#0B0C0F', BASE = '#3A3E46', ACC = '#E4B45F';
function variant(sel, cut) {
  const hosts = sel === 'hippocampus' || sel === 'amygdala' ? ['temporal'] : sel === 'thalamus' ? ['temporal','parietal'] : [];
  return brainSvg({
    bg: BG,
    svgStyle: 'width:940px; height:677px; display:block',
    style: id => {
      const isDeep = DEEP.includes(id);
      const selected = id === sel;
      let fill = isDeep ? '#6B7079' : BASE;
      if (selected) fill = ACC;
      let opacity = 1, pe = 'auto';
      if (isDeep) {
        const vis = hosts.length && (id === 'thalamus' ? hosts.includes('parietal') : hosts.includes('temporal'));
        opacity = vis ? (selected ? 1 : 0.55) : 0; pe = vis ? 'auto' : 'none';
      }
      const glow = selected ? `drop-shadow(0 0 16px rgba(228,180,95,0.5))` : 'none';
      return `fill:${fill}; opacity:${opacity}; filter:${glow}; pointer-events:${pe}; cursor:pointer`;
    },
    groupStyle: id => (hosts.includes(id) ? `opacity:${cut}` : ''),
    extras: sel ? reticle(...CENTERS[sel], '#F2F2EF') : reticle(...CENTERS.cerebellum, '#F2F2EF'),
  });
}
const html = `<!doctype html><meta charset="utf-8"><body style="margin:0; background:${BG}; display:flex; gap:40px; padding:40px">
<div>${variant(null, 1)}</div><div>${variant('hippocampus', 0.28)}</div></body>`;
writeFileSync('/private/tmp/claude-501/-Users-t-dev-brain/50ac5bae-4d88-473f-8716-6a457919ab3c/scratchpad/preview.html', html);
console.log('ok');
