// Offline SVG drive catalog matched against reported model strings.
// Uses original vector silhouettes and color palettes (no third-party photos or logos).
const DISK_ART_CATALOG = [
  // Crucial
  { id: 'crucial-t7',   match: /\bT70[05]\b|CT\d+T70[05]/i,                shape: 'm2-heatsink', label: 'GEN5 PRO',   body: '#1e2733', top: '#435368', accent: '#60a5fa', stripe: '#cbd5e1' },
  { id: 'crucial-t5',   match: /\bT500\b|CT\d+T500/i,                      shape: 'm2-label',    label: 'T500',       body: '#1c2430', top: '#303b4d', accent: '#38bdf8', stripe: '#cbd5e1' },
  { id: 'crucial-p5',   match: /\bP5\s*PLUS\b|CT\d+P5P/i,                  shape: 'm2-label',    label: 'P5 PLUS',    body: '#17202c', top: '#273447', accent: '#3b82f6', stripe: '#93c5fd' },
  { id: 'crucial-p3',   match: /\bP3(\s*PLUS)?\b|CT\d+P3P?/i,              shape: 'm2-bare',     label: 'P3 SERIES',  body: '#162133', top: '#23344e', accent: '#60a5fa', stripe: '#e2e8f0' },
  { id: 'crucial-mx',   match: /MX500|CT\d+MX500/i,                        shape: 'sata',        label: 'MX500',      body: '#d8e3ee', top: '#edf3f8', accent: '#2563eb', stripe: '#0284c7' },
  { id: 'crucial-bx',   match: /BX500|CT\d+BX500/i,                        shape: 'sata',        label: 'BX500',      body: '#262f3b', top: '#394657', accent: '#60a5fa', stripe: '#93c5fd' },
  // Samsung
  { id: 'samsung-pro',  match: /SAMSUNG.*9[189]0\s*PRO|MZ-V[89]P|MZ-VAP/i, shape: 'm2-label',    label: 'NVME PRO',   body: '#171a20', top: '#252a34', accent: '#ef4444', stripe: '#f59e0b' },
  { id: 'samsung-evo',  match: /SAMSUNG.*9[789]0\s*EVO|MZ-V[789][ES]/i,    shape: 'm2-label',    label: 'NVME EVO',   body: '#1d222b', top: '#2c3340', accent: '#f97316', stripe: '#fb923c' },
  { id: 'samsung-sata', match: /SAMSUNG.*8[567]0\s*(PRO|EVO|QVO)|MZ-7/i,   shape: 'sata',        label: 'SATA SSD',   body: '#2a303a', top: '#3e4654', accent: '#e2e8f0', stripe: '#60a5fa' },
  { id: 'samsung-pssd', match: /PSSD\s*T[579]|SAMSUNG.*T[79]\b/i,          shape: 'usb',         label: 'PORTABLE',   body: '#27303f', top: '#3c495e', accent: '#60a5fa', stripe: '#e2e8f0' },
  // WD / SanDisk
  { id: 'wd-black',     match: /WD_?BLACK|WDS\d+T[1248]X0E|SN8[15]0X?/i,   shape: 'm2-heatsink', label: 'BLACK',      body: '#111318', top: '#242933', accent: '#f97316', stripe: '#f8fafc' },
  { id: 'wd-sn770',     match: /SN7[57]0|SN5[78]0|SN5000|WDS\d+T[124]B0E/i, shape: 'm2-bare',    label: 'NVME',       body: '#1b2638', top: '#26354d', accent: '#38bdf8', stripe: '#e2e8f0' },
  { id: 'wd-red-nvme',  match: /WD\s*RED\s*SN700|WDS\d+G1R0C/i,            shape: 'm2-label',    label: 'NAS NVME',   body: '#241b1e', top: '#3b262c', accent: '#ef4444', stripe: '#fca5a5' },
  { id: 'wd-blue-sata', match: /WD\s*BLUE\s*SA510|WDS\d+G3B0A/i,           shape: 'sata',        label: 'SATA SSD',   body: '#d4e4f4', top: '#eaf2fa', accent: '#2563eb', stripe: '#1d4ed8' },
  { id: 'wd-red-sata',  match: /WD\s*RED\s*SA500/i,                        shape: 'sata',        label: 'NAS SSD',    body: '#e5e7eb', top: '#f3f4f6', accent: '#dc2626', stripe: '#ef4444' },
  { id: 'sandisk-usb',  match: /EXTREME.*PORTABLE|SDSSDE/i,                shape: 'usb',         label: 'PORTABLE',   body: '#2b2d34', top: '#3f434e', accent: '#f97316', stripe: '#fdba74' },
  // Kingston
  { id: 'kingston-kc',  match: /KC3000|SKC3000|FURY\s*RENEGADE|SFYR/i,     shape: 'm2-label',    label: 'GRAPHENE',   body: '#18181b', top: '#2b2d35', accent: '#38bdf8', stripe: '#d1d5db' },
  { id: 'kingston-nv',  match: /KINGSTON.*SNV[23]|\bNV[23]S?\b/i,          shape: 'm2-bare',     label: 'NVME',       body: '#1b2738', top: '#2a3c54', accent: '#60a5fa', stripe: '#cbd5e1' },
  { id: 'kingston-a400',match: /SA400S37|KINGSTON.*A400/i,                 shape: 'sata',        label: 'SATA SSD',   body: '#33373f', top: '#4a505c', accent: '#94a3b8', stripe: '#e2e8f0' },
  // Lexar
  { id: 'lexar-nm790',  match: /NM790|NM800|NQ790/i,                       shape: 'm2-bare',     label: 'NM790',      body: '#162436', top: '#22364f', accent: '#2dd4bf', stripe: '#99f6e4' },
  { id: 'lexar-nm620',  match: /NM620|NM710/i,                             shape: 'm2-label',    label: 'NM SERIES',  body: '#1d2430', top: '#2e384b', accent: '#38bdf8', stripe: '#94a3b8' },
  // Seagate / Corsair / Sabrent / SK hynix / Solidigm / Kioxia / ADATA / TeamGroup / MSI / Gigabyte
  { id: 'seagate-fc',   match: /FIRECUDA|ZP\d+GM3/i,                       shape: 'm2-heatsink', label: 'FIRECUDA',   body: '#17191e', top: '#2f333d', accent: '#fb923c', stripe: '#fdba74' },
  { id: 'corsair-mp',   match: /CORSAIR.*MP[67]00|CSSD-F\d+MP/i,           shape: 'm2-heatsink', label: 'MP SERIES',  body: '#1a1d24', top: '#333946', accent: '#eab308', stripe: '#fef08a' },
  { id: 'sabrent',      match: /SABRENT|ROCKET\s*(5|4\s*PLUS|4)/i,         shape: 'm2-heatsink', label: 'ROCKET',     body: '#1e2028', top: '#363a47', accent: '#60a5fa', stripe: '#cbd5e1' },
  { id: 'hynix-solid',  match: /SHPP41|P44\s*PRO|P41\s*PLUS|SHGP31|SOLIDIGM/i, shape: 'm2-label', label: 'NVME PRO',   body: '#1c2432', top: '#2e3a50', accent: '#93c5fd', stripe: '#e2e8f0' },
  { id: 'kioxia',       match: /KIOXIA|EXCERIA/i,                          shape: 'm2-bare',     label: 'EXCERIA',    body: '#1a2230', top: '#27344a', accent: '#f97316', stripe: '#cbd5e1' },
  { id: 'adata-xpg',    match: /XPG|GAMMIX\s*S70|LEGEND\s*960|AGAMMIXS70/i, shape: 'm2-label',  label: 'XPG',        body: '#191b22', top: '#2c303c', accent: '#ef4444', stripe: '#cbd5e1' },
  { id: 'teamgroup',    match: /TM8FP|MP44L?|CARDEA\s*A440/i,              shape: 'm2-label',    label: 'MP44',       body: '#1a1e26', top: '#2b3240', accent: '#38bdf8', stripe: '#e2e8f0' },
  { id: 'msi-spatium',  match: /SPATIUM\s*M[45]\d0/i,                      shape: 'm2-heatsink', label: 'SPATIUM',    body: '#17191f', top: '#2d313d', accent: '#ef4444', stripe: '#f8fafc' },
  { id: 'aorus-giga',   match: /AORUS.*GEN\s*[45]|GP-AG[45]/i,             shape: 'm2-heatsink', label: 'AORUS',      body: '#1b1d24', top: '#313644', accent: '#f97316', stripe: '#cbd5e1' },
];

function resolveDiskArt(d) {
  const model = String((d && d.model) || '');
  const bus = String((d && d.bus_type) || '').toUpperCase();
  const media = String((d && d.media_type) || '').toUpperCase();
  const gen = Number((d && d.pcie_cur_gen) || 0);

  const hit = DISK_ART_CATALOG.find(item => {
    if (media === 'HDD') return false;
    if (item.shape === 'sata' && bus === 'NVME') return false;
    if (item.shape === 'usb' && bus && !bus.includes('USB')) return false;
    if (item.shape.startsWith('m2') && bus && bus !== 'NVME') return false;
    return item.match.test(model);
  });
  if (hit) return hit;

  if (media === 'HDD') {
    return { id: 'fallback-hdd', shape: 'hdd', label: bus.includes('USB') ? 'USB HDD' : 'SATA HDD', body: '#cbd5e1', top: '#e2e8f0', accent: '#475569', stripe: '#64748b' };
  }
  if (bus.includes('USB')) {
    return { id: 'fallback-usb', shape: 'usb', label: 'USB SSD', body: '#334155', top: '#475569', accent: '#38bdf8', stripe: '#94a3b8' };
  }
  if (bus === 'NVME') {
    if (gen >= 5) return { id: 'fallback-nvme5', shape: 'm2-heatsink', label: 'NVME G5', body: '#232c3b', top: '#3a4961', accent: '#818cf8', stripe: '#c7d2fe' };
    if (gen === 4) return { id: 'fallback-nvme4', shape: 'm2-label', label: 'NVME G4', body: '#243041', top: '#33445b', accent: '#0ea5e9', stripe: '#7dd3fc' };
    return { id: 'fallback-nvme', shape: 'm2-bare', label: gen > 0 ? 'NVME G' + gen : 'NVME', body: '#1f2d40', top: '#2b3e57', accent: '#64748b', stripe: '#94a3b8' };
  }
  return { id: 'fallback-sata', shape: 'sata', label: 'SATA SSD', body: '#cbd5e1', top: '#e8eff5', accent: '#0ea5e9', stripe: '#475569' };
}
