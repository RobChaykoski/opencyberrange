import { describe, expect, it } from 'vitest'

import { defaultRangeboxImageForLab, rangeboxImageForLab } from '../rangeboxImage'

const lab = (tools = [], extra = {}) => ({ tools, ...extra })

describe('RangeBox image selection', () => {
  it('maps advertised desktop tools to their image', () => {
    expect(rangeboxImageForLab(lab(['ghidra']))).toBe('remnux')
    expect(rangeboxImageForLab(lab(['volatility3']))).toBe('remnux')
    expect(rangeboxImageForLab(lab(['snap7']))).toBe('kali')
    expect(rangeboxImageForLab(lab(['mbpoll']))).toBe('kali')
    expect(rangeboxImageForLab(lab(['msfconsole']))).toBe('kali')
  })

  it('routes all Malware exercises to REMnux even when tools do not name it', () => {
    expect(rangeboxImageForLab(lab(['file', 'strings', 'clamscan']), 'malware')).toBe('remnux')
    expect(rangeboxImageForLab(lab(['wireshark', 'tshark']), 'malware')).toBe('remnux')
  })

  it('routes OT exercises to Kali RangeBox where mbpoll and snap7 live', () => {
    expect(rangeboxImageForLab(lab(['python3', 'mbpoll']), 'ot')).toBe('kali')
    expect(rangeboxImageForLab(lab(['python3', 'snap7']), 'ot')).toBe('kali')
  })

  it('always defaults to a browser desktop and allows an explicit VPN start elsewhere', () => {
    expect(rangeboxImageForLab(lab(['curl', 'python3']), 'detection')).toBeNull()
    expect(defaultRangeboxImageForLab(lab(['curl', 'python3']), 'detection')).toBe('kali')
  })
})
