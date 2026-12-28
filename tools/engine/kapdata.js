// KAP (Kap Multimedia) Gujarati legacy encoding data. Derived from KAP127 glyph inspection.
// All codes are the Unicode code point of the legacy character (cp1252 view of the byte).
// The same encoding is shared by the whole KAP043..KAP129 family (verified visually).
(function (root) {
  const D = {};

  // ---- full consonants -------------------------------------------------
  D.FULL = {
    'ક': 0x53, 'ખ': 0x42, 'ગ': 0x55, 'ઘ': 0x33, 'ઙ': 0x2D, 'ચ': 0x52, 'છ': 0x4B, 'જ': 0x48, 'ઝ': 0x68, 'ઞ': 0x2026,
    'ટ': 0x38, 'ઠ': 0x39, 'ડ': 0x30, 'ઢ': 0x2D, 'ણ': 0x36,
    'ત': 0x54, 'થ': 0x59, 'દ': 0x4E, 'ધ': 0x57, 'ન': 0x47,
    'પ': 0x35, 'ફ': 0x4F, 'બ': 0x41, 'ભ': 0x45, 'મ': 0x44,
    'ય': 0x49, 'ર': 0x5A, 'લ': 0x2C, 'વ': 0x4A, 'શ': 0x58, 'ષ': 0x51, 'સ': 0x3B, 'હ': 0x43, 'ળ': 0x2F,
  };
  delete D.FULL['ઙ'];

  // ---- half forms (consonant + virama, used before the next consonant) --
  D.HALF = {
    'ક': 0x40,    'ખ': 0x62, 'ગ': 0x75, 'ઘ': 0xE3, 'ચ': 0x72, 'જ': 0xFE, 'ણ': 0x63,
    'ત': 0x74, 'થ': 0x79, 'ધ': 0x77, 'ન': 0x67,
    'પ': 0x25, 'બ': 0x61, 'ભ': 0x65, 'મ': 0x64,
    'ય': 0x69, 'લ': 0xFF, 'વ': 0x6A, 'શ': 0x78, 'ષ': 0x71, 'સ': 0x3A, 'હ': 0xCD, 'ળ': 0x3F, 'ઞ': 0x201E,
  };

  // ---- independent vowels ----------------------------------------------
  D.VOWEL = {
    'અ': [0x56], 'આ': [0x56, 0x46], 'ઇ': [0x2E], 'ઈ': [0x3E], 'ઉ': [0x70], 'ઊ': [0xF7],
    'ઋ': [0x6B], 'ૠ': [0xC4], 'ૐ': [0xF8],
    'એ': [0x56, 0x5B], 'ઐ': [0x56, 0x7B], 'ઓ': [0x56, 0x46, 0x5B], 'ઔ': [0x56, 0x46, 0x7B],
    'ઍ': [0x56, 0xAA], 'ઑ': [0x56, 0x46, 0xAA],
  };

  D.DIGIT = { '૧': 0x21, '૨': 0x72, '૩': 0x23, '૪': 0x24, '૫': 0x35, '૬': 0x5E, '૭': 0x26, '૮': 0x2A, '૯': 0x28, '૦': 0x29 };

  // ---- punctuation / symbols -------------------------------------------
  D.PUNCT = {
    '.': [0x50], ',': [0x34], '!': [0xF2], '?': [0x6D], ':': [0x6F], ';': [0xEE],
    '(': [0x73], ')': [0x66], '-': [0x3C], '\u2013': [0x3C], '\u2014': [0xE7],
    '/': [0xED], '%': [0xE9], '+': [0xEC], '=': [0xEA], '*': [0xF1], '\u00D7': [0xE8], '\u00F7': [0xEB],
    '\u2018': [0xEF], '\u2019': [0xF0], '\u201C': [0xEF, 0xEF], '\u201D': [0xF0, 0xF0], '"': [0xF0, 0xF0], "'": [0xF0],
    '\u0964': [0x50], '\u0965': [0x50, 0x50], '\u0AF0': [0xFC], '\u0AD0': [0xF8],
  };

  // ---- zero-advance marks. lo/hi = ink extent relative to pen (end of base glyph) ---
  D.MARKS = {
    VIRAMA_BELOW: 0xAE,
    RAKAR: [{ code: 0xB1, lo: -430, hi: 0 }, { code: 0x7C, lo: -548, hi: -118 }],
    U: [{ code: 0x5D, lo: -458, hi: 17 }, { code: 0xB2, lo: -468, hi: -18 }],
    UU: [{ code: 0x7D, lo: -278, hi: 212 }, { code: 0xB4, lo: -369, hi: 311 }],
    R: [{ code: 0x27, lo: -308, hi: -23 }],
    RR: [{ code: 0xA7, lo: -308, hi: -23 }],
    CANDRA: [{ code: 0xAA, lo: -323, hi: 87 }],
    E: [{ code: 0x5B, lo: -438, hi: -63 }, { code: 0xAC, lo: -433, hi: 22 }],
    AI: [{ code: 0x7B, lo: -593, hi: -88 }],
    ANU: [{ code: 0xFB, lo: -129, hi: 11 }, { code: 0x5C, lo: -188, hi: -48 }],
    ANU_STEM: 0x5C,
    CHANDRA_BINDU: 0xAB,
    VISARGA: 0x6F,
    I: [{ code: 0x6C, reach: 207 }, { code: 0x2014, reach: 392 }, { code: 0x2DC, reach: 732 }],
    I_ANU: [{ code: 0x2122, reach: 522 }],
    REPH: 0x22, REPH_II: 0xAA, REPH_ANU: 0xA9, REPH_E: 0xA2, REPH_E_ANU: 0xA3, REPH_AI: 0xA5, REPH_AI_ANU: 0xA6,
  };

  // ---- precomposed consonant + ુ / ૂ ----------------------------------
  D.CV = { 'રુ': 0xDA, 'રૂ': 0xDB, 'ણુ': 0xDE };

  // ---- conjunct ligatures: key = consonants joined (virama implied) ------
  // full = glyph when it ends the cluster; half = glyph when more consonants follow
  D.LIG = {};
  [
    ['ક્ષ', 0x31, 0xE4], ['જ્ઞ', 0x37, 0xDC], ['ત્ર', 0x2B, 0xE1], ['શ્ર', 0x7A, null], ['દ્ર', 0x32, null],
    ['સ્ત્ર', 0xD9, null], ['ષ્ઠ', 0xD6, null], ['ષ્ટ', 0xD7, null], ['પ્ર', 0xD4, null],
    ['ચ્ચ', 0xBB, null], ['જ્જ', 0xBD, null], ['દ્ધ', 0xBE, null],
    ['ઙ્ક', 0xB5, null], ['ઙ્ખ', 0xB6, null], ['ઙ્ગ', 0xB7, null], ['ઙ્ઘ', 0xB8, null], ['ઙ્મ', 0xB9, null], ['ઙ્ક્ષ', 0xBA, null],
    ['હ્મ', 0xD0, null], ['હ્ય', 0xD1, null], ['ટ્ટ', 0xBF, null], ['ટ્ઠ', 0xC1, null], ['ઠ્ઠ', 0xC3, null], ['ડ્ડ', 0x160, null],
    ['દ્મ', 0xD2, null], ['પ્ત', 0xD3, null], ['ક્ક', 0x201A, null], ['ન્ન', 0xC0, null], ['ત્ત', 0xC5, null],
    ['શ્વ', 0xC6, null], ['શ્ન', 0xC7, null], ['શ્ચ', 0xC8, null], ['ચ્ય', 0xD5, null], ['સ્ન', 0xD8, null],
    ['ખ્ર', 0x192, null], ['ફ્ર', 0x152, null],
  ].forEach(([k, f, h]) => { const e = { full: f }; if (h) e.half = h; D.LIG[k.replace(/\u0ACD/g, '')] = e; });

  root.KAPDATA = D;
})(typeof module !== 'undefined' ? module.exports : this);
