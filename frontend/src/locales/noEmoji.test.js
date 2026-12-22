import { describe, it, expect } from 'vitest'
import { readFileSync, readdirSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import tr from './tr.json'
import en from './en.json'
import de from './de.json'

/**
 * Design-system conformance: no OS pictorial emojis in Lumos's own UI or
 * locale copy. Functional typographic marks (✓, ✕, →, ·, —), currency
 * symbols (₺, $, €, £, ₿), math symbols, and country codes (TR, US, DE)
 * remain allowed. All UI iconography belongs in components/Icon.jsx.
 */
const PICTORIAL_EMOJI_RE = /[\u{1F300}-\u{1FAFF}\u{1F1E6}-\u{1F1FF}\u{2600}-\u{26FF}\u{2700}-\u{270F}\u{2728}\u{2744}\u{2753}-\u{2755}\u{2764}\u{23F0}-\u{23FA}]/u

const here = dirname(fileURLToPath(import.meta.url))
const SRC = resolve(here, '..')
const LOCALES = { tr, en, de }

function flatten(value, prefix = '') {
  const out = {}
  for (const [key, inner] of Object.entries(value)) {
    const path = prefix ? `${prefix}.${key}` : key
    if (inner && typeof inner === 'object' && !Array.isArray(inner)) {
      Object.assign(out, flatten(inner, path))
    } else {
      out[path] = inner
    }
  }
  return out
}

function sourceFiles(dir) {
  const out = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name)
    if (entry.isDirectory()) {
      if (entry.name !== 'locales') out.push(...sourceFiles(full))
    } else if (/\.jsx?$/.test(entry.name) && !entry.name.includes('.test.')) {
      out.push(full)
    }
  }
  return out
}

describe('design system forbids OS pictorial emojis', () => {
  it('locale files contain no pictorial emojis', () => {
    const hits = []
    for (const [lang, tree] of Object.entries(LOCALES)) {
      for (const [key, val] of Object.entries(flatten(tree))) {
        if (typeof val === 'string' && PICTORIAL_EMOJI_RE.test(val)) {
          hits.push(`${lang}:${key} -> ${val.slice(0, 60)}`)
        }
      }
    }
    expect(hits).toEqual([])
  })

  it('UI source files contain no pictorial emojis', () => {
    const hits = []
    for (const file of sourceFiles(SRC)) {
      const lines = readFileSync(file, 'utf8').split('\n')
      lines.forEach((line, idx) => {
        if (PICTORIAL_EMOJI_RE.test(line)) {
          hits.push(`${relative(SRC, file)}:${idx + 1}`)
        }
      })
    }
    expect(hits).toEqual([])
  })

  it('functional typographic, currency, and country-code glyphs stay allowed', () => {
    for (const allowed of ['✓', '✕', '→', '·', '—', '₺', '$', '€', '£', '₿', 'TR', 'US', 'DE', '±', '%']) {
      expect(PICTORIAL_EMOJI_RE.test(allowed)).toBe(false)
    }
  })
})
