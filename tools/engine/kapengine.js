// Unicode Gujarati  ->  KAP legacy encoding converter engine.
// Works in Node (require) and in the browser (window.KAPENGINE).
(function (root) {
  const D = (typeof require !== 'undefined') ? require('./kapdata.js').KAPDATA : root.KAPDATA;
  let G = null; // glyph geometry (decimal code -> {adv,bb,top,bot,low})
  const K = c => String.fromCodePoint(c);

  const isCons = ch => ch && /[\u0A95-\u0AB9]/.test(ch);
  const VIRAMA = '\u0ACD', ZWNJ = '\u200C', ZWJ = '\u200D';
  const adv = c => (G[c] ? G[c].adv : 500);

  // ---------- stem-type glyphs (vertical bars from the aa / ii / o matras)
  const STEMS = new Set([0x46, 0x4C, 0x4D]);

  // ---------- ligatures: cluster -> {full, half}
  // full = used when it ends the cluster, half = used when more consonants follow
  const LIG = D.LIG || {};

  function glyphWidth(list) { return list.reduce((s, c) => s + adv(c), 0); }
  const lastBase = list => { for (let i = list.length - 1; i >= 0; i--) { if (adv(list[i]) > 0) return list[i]; } return list[list.length - 1]; };

  // ---------- choose a zero-advance mark variant for base glyph `b`
  // variants: [{code, lo, hi}] with lo/hi = mark ink extent relative to pen (end of base)
  function pickMark(variants, base, anchorFn) {
    const gb = G[base] || { adv: 500 };
    const W = gb.adv;
    const target = anchorFn(gb);
    let best = null, bd = 1e9;
    for (const v of variants) {
      const cx = W + (v.lo + v.hi) / 2;
      const d = Math.abs(cx - target);
      if (d < bd) { bd = d; best = v; }
    }
    return best.code;
  }
  const topCenter = g => g.top ? (g.top[0] + g.top[1]) / 2 : g.adv * 0.5;
  const topRight = g => g.top ? g.top[1] : g.adv * 0.9;
  const botRight = g => g.bot ? (g.bot[0] + 3 * g.bot[1]) / 4 : g.adv * 0.7;

  const M = D.MARKS;

  function convertText(text, geom, opts) {
    G = geom; opts = opts || {};
    const chars = Array.from(text.normalize('NFC').replace(/\u200D/g, ''));
    let out = '';
    let i = 0;
    while (i < chars.length) {
      const ch = chars[i];
      if (isCons(ch)) { const r = syllable(chars, i); out += r.s; i = r.i; continue; }
      if (D.VOWEL[ch]) { const r = vowelSyl(chars, i); out += r.s; i = r.i; continue; }
      if (/[0-9]/.test(ch)) { out += K(D.DIGIT['૦૧૨૩૪૫૬૭૮૯'[+ch]]); i++; continue; }
      if (D.DIGIT[ch] !== undefined) { out += K(D.DIGIT[ch]); i++; continue; }
      if (ch === '"' || ch === "'") {
        const pv = i > 0 ? chars[i - 1] : ((opts && opts.prev) || '');
        const open = pv === '' || /[\s(\[{<\u2018\u201C\u2013\u2014\-\/]/.test(pv);
        const g = open ? 0xEF : 0xF0;
        out += (ch === '"' ? [g, g] : [g]).map(K).join(''); i++; continue;
      }
      if (D.PUNCT[ch] !== undefined) { out += D.PUNCT[ch].map(K).join(''); i++; continue; }
      if (ch === ZWNJ) { i++; continue; }
      out += ch; i++;
    }
    return out;
  }

  function vowelSyl(chars, i) {
    const ch = chars[i]; i++;
    const g = D.VOWEL[ch].slice();
    return finishSyl(chars, i, g, false, []);
  }

  function syllable(chars, i) {
    const cons = [];
    let trailing = false;
    for (;;) {
      cons.push(chars[i]); i++;
      if (chars[i] === VIRAMA && isCons(chars[i + 1])) { i++; continue; }
      break;
    }
    if (chars[i] === VIRAMA) { trailing = true; i++; if (chars[i] === ZWNJ) i++; }
    let reph = false;
    let list = cons.slice();
    if (list.length > 1 && list[0] === 'ર') { reph = true; list = list.slice(1); }
    const g = buildCluster(list);
    if (trailing) g.push(M.VIRAMA_BELOW);
    return finishSyl(chars, i, g, reph, list);
  }

  // build glyph sequence for consonant list
  function buildCluster(list) {
    const g = [];
    const n = list.length;
    let i = 0;
    while (i < n) {
      let done = false;
      for (let len = Math.min(4, n - i); len >= 2 && !done; len--) {
        const key = list.slice(i, i + len).join('');
        const L = LIG[key];
        if (!L) continue;
        const last = (i + len === n);
        if (last && L.full) { g.push(L.full); i += len; done = true; }
        else if (!last && L.half) { g.push(L.half); i += len; done = true; }
        else if (!last && L.full && L.fullMid) { g.push(L.full); i += len; done = true; }
      }
      if (done) continue;
      const c = list[i];
      if (D.FULL[c] === undefined) { g.push(c.codePointAt(0) + 0x100000); i++; continue; } // unknown: passthrough
      if (i === n - 1) { g.push(D.FULL[c]); i++; continue; }
      const nx = list[i + 1];
      if (nx === 'ર') { // rakar on consonant c
        g.push(D.FULL[c]);
        g.push(pickRakar(D.FULL[c]));
        i += 2; continue;
      }
      if (D.HALF[c] !== undefined) { g.push(D.HALF[c]); i++; continue; }
      g.push(D.FULL[c]); g.push(M.VIRAMA_BELOW); i++;
    }
    return g;
  }

  function pickRakar(base) { return pickMark(M.RAKAR, base, botRight); }

  function finishSyl(chars, i, g, reph, list) {
    let pre = [];
    const post = [];
    const signs = [];
    while (i < chars.length && /[\u0A81-\u0A83\u0ABC\u0ABE-\u0AC5\u0AC7-\u0AC9\u0ACB\u0ACC]/.test(chars[i])) { signs.push(chars[i]); i++; }
    const has = s => signs.includes(s);
    const anu = has('\u0A82'), cb = has('\u0A81'), vis = has('\u0A83');
    const base = () => lastBase(g);
    let widthBefore = glyphWidth(g);

    // precomposed consonant + vowel-sign glyphs
    if (list.length === 1 && g.length === 1) {
      const key = list[0] + (has('\u0AC1') ? '\u0AC1' : has('\u0AC2') ? '\u0AC2' : '');
      if (D.CV[key]) { g[0] = D.CV[key]; signs.splice(signs.indexOf(key.slice(-1)), 1); }
    }

    // compact precomposed forms: જા (2022), જી (5F)
    if (list.length === 1 && list[0] === '\u0A9C' && g.length === 1 && g[0] === 0x48) {
      const k = signs.indexOf('\u0ABE'), l = signs.indexOf('\u0AC0');
      if (k >= 0) { g[0] = 0x2022; signs.splice(k, 1); }
      else if (l >= 0) { g[0] = 0x5F; signs.splice(l, 1); }
    }
    for (const s of signs) {
      switch (s) {
        case '\u0ABF': // i
          pre = [pickI(widthBefore, anu)]; break;
        case '\u0ABE': g.push(0x46); break;
        case '\u0AC0': g.push(0x4C); break;
        case '\u0AC1': g.push(pickMark(M.U, base(), botRight)); break;
        case '\u0AC2': g.push(pickMark(M.UU, base(), botRight)); break;
        case '\u0AC3': g.push(pickMark(M.R, base(), botRight)); break;
        case '\u0AC4': g.push(M.RR[0].code); break;
        case '\u0AC5': g.push(pickMark(M.CANDRA, base(), topCenter)); break;
        case '\u0AC7': if (!reph) g.push(pickMark(M.E, base(), topCenter)); break;
        case '\u0AC8': if (!reph) g.push(pickMark(M.AI, base(), topCenter)); break;
        case '\u0AC9': g.push(0x46); g.push(pickMark(M.CANDRA, g.length > 1 ? g[g.length - 2] : base(), topCenter)); break;
        case '\u0ACB': g.push(0x4D); break;
        case '\u0ACC': { const b = base(); g.push(0x46); g.push(pickMark(M.AI, b, topCenter)); break; }
        default: break;
      }
    }
    let anuDone = false;
    if (reph) {
      const withE = has('\u0AC7'), withAI = has('\u0AC8'), hasII = has('\u0AC0');
      if (withE) { g.push(anu ? M.REPH_E_ANU : M.REPH_E); anuDone = anu; }
      else if (withAI) { g.push(anu ? M.REPH_AI_ANU : M.REPH_AI); anuDone = anu; }
      else if (hasII && !anu) { g.push(M.REPH_II); }
      else { g.push(anu ? M.REPH_ANU : M.REPH); anuDone = anu; }
    }
    if (anu && !anuDone) {
      const b = lastBase(g);
      if (STEMS.has(b)) g.push(M.ANU_STEM); else g.push(pickMark(M.ANU, b, topRight));
    }
    if (cb) g.push(M.CHANDRA_BINDU);
    if (vis) g.push(M.VISARGA);
    return { s: pre.concat(g).map(c => c >= 0x100000 ? String.fromCodePoint(c - 0x100000) : K(c)).join(''), i };
  }

  function pickI(w, anu) {
    const V = anu ? M.I_ANU : M.I;
    let best = V[0];
    for (const v of V) { if (v.reach <= w + 60) best = v; }
    return best.code;
  }

  function pickReph(b, anu) {
    const W = adv(b);
    const set = anu ? M.REPH_ANU : M.REPH;
    if (STEMS.has(b)) return set[0].code;
    let best = set[0];
    for (const v of set) { if (v.minW <= W) best = v; }
    return best.code;
  }

  const api = { convertText, setGeometry: g => { G = g; } };
  if (typeof module !== 'undefined') module.exports = api; else root.KAPENGINE = api;
})(typeof module !== 'undefined' ? module.exports : this);
