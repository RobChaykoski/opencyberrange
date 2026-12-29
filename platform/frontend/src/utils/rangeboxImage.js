// Choose the browser desktop image for a lab.
//
// Explicit tools win, then the track's declared desktop convention. Every lab
// defaults to a browser desktop so the Launch button matches the panel label;
// learners can still choose the explicit VPN launch from the panel.

const RANGEBOX_IMAGE_BY_TOOL = {
  ghidra: 'remnux',
  remnux: 'remnux',
  volatility: 'remnux',
  volatility3: 'remnux',
  oletools: 'remnux',
  kali: 'kali',
  rangebox: 'kali',
  msfconsole: 'kali',
  mbpoll: 'kali',
  snap7: 'kali',
}

const RANGEBOX_IMAGE_BY_TRACK = {
  malware: 'remnux',
  ot: 'kali',
}

const TOOL_IMAGE_ALIASES = {
  exiftool: 'kali',
  exiv2: 'kali',
  zsteg: 'kali',
}

export function rangeboxImageForLab(lab, trackSlug = '') {
  const tools = Array.isArray(lab?.tools) ? lab.tools : []
  for (const tool of tools) {
    const key = String(tool || '').toLowerCase()
    const image = RANGEBOX_IMAGE_BY_TOOL[key] || TOOL_IMAGE_ALIASES[key]
    if (image) return image
  }
  const track = String(trackSlug || lab?.track_slug || lab?.trackSlug || '').toLowerCase()
  return RANGEBOX_IMAGE_BY_TRACK[track] || null
}

export function defaultRangeboxImageForLab(lab, trackSlug = '') {
  return rangeboxImageForLab(lab, trackSlug) || 'kali'
}
