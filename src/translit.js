// Roman (phonetic / Hinglish-style) -> Gujarati Unicode transliteration.
(function (root) {
  const C = { 'k':'ક','kh':'ખ','g':'ગ','gh':'ઘ','ch':'ચ','chh':'છ','j':'જ','jh':'ઝ','T':'ટ','Th':'ઠ','D':'ડ','Dh':'ઢ','N':'ણ',
    't':'ત','th':'થ','d':'દ','dh':'ધ','n':'ન','p':'પ','f':'ફ','ph':'ફ','b':'બ','bh':'ભ','m':'મ','y':'ય','r':'ર','l':'લ','L':'ળ',
    'v':'વ','w':'વ','s':'સ','sh':'શ','shh':'ષ','h':'હ','z':'ઝ','q':'ક','c':'ક','x':'ક્ષ','gn':'જ્ઞ','ksh':'ક્ષ','gy':'જ્ઞ','tr':'ત્ર','shr':'શ્ર' };
  const V = { 'a':['અ',''],'aa':['આ','ા'],'A':['આ','ા'],'i':['ઇ','િ'],'ee':['ઈ','ી'],'ii':['ઈ','ી'],'I':['ઈ','ી'],'u':['ઉ','ુ'],'oo':['ઊ','ૂ'],'uu':['ઊ','ૂ'],'U':['ઊ','ૂ'],
    'e':['એ','ે'],'ai':['ઐ','ૈ'],'o':['ઓ','ો'],'au':['ઔ','ૌ'],'ou':['ઔ','ૌ'],'ri':['ઋ','ૃ'],'ae':['ઍ','ૅ'],'ao':['ઑ','ૉ'] };
  const DIG = { '0':'૦','1':'૧','2':'૨','3':'૩','4':'૪','5':'૫','6':'૬','7':'૭','8':'૮','9':'૯' };
  const VIR = '\u0ACD';
  const cKeys = Object.keys(C).sort((a, b) => b.length - a.length);
  const vKeys = Object.keys(V).sort((a, b) => b.length - a.length);
  const isLetter = c => /[A-Za-z]/.test(c);
  function matchC(s, i) { for (const k of cKeys) if (s.startsWith(k, i)) return k; return null; }
  function matchV(s, i) { for (const k of vKeys) if (s.startsWith(k, i)) return k; return null; }
  const VOWELCH = new Set('aeiouAEIOU');

  function word(s) {
    let out = '', i = 0, prevCons = false; // prevCons: last emitted unit is a bare consonant (awaiting vowel)
    while (i < s.length) {
      const ch = s[i];
      if (DIG[ch] !== undefined) { out += DIG[ch]; i++; prevCons = false; continue; }
      if (ch === 'M' ) { out += '\u0A82'; i++; prevCons = false; continue; } // explicit anusvara
      if (ch === 'H') { out += '\u0A83'; i++; prevCons = false; continue; }
      // consonant
      const ck = matchC(s, i);
      // n/m before another consonant -> anusvara
      if (ck && (ck === 'n' || ck === 'm') && prevCons === false && out && i + 1 < s.length && /[bcdfghjklpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ]/.test(s[i + 1]) && !/^(n|m)(y|h)/.test(s.slice(i)) && /[\u0A80-\u0AFF]/.test(out[out.length - 1]) && out[out.length-1] !== VIR) {
        out += '\u0A82'; i++; prevCons = false; continue;
      }
      if (ck) {
        // conjunct: previous bare consonant gets virama
        if (prevCons) { const last = out[out.length - 1]; const prevIsR = last === 'ર'; if (prevIsR && /^(n|v|w|l|r|h)/.test(s.slice(i))) { /* no conjunct: karna, karva */ } else out += VIR; }
        out += C[ck]; i += ck.length; prevCons = true; continue;
      }
      const vk = matchV(s, i);
      if (vk) {
        if (prevCons) { out += V[vk][1]; } else { out += V[vk][0]; }
        i += vk.length; prevCons = false; continue;
      }
      out += ch; i++; prevCons = false;
    }
    return out;
  }
  const CG = '(?:chh|shh|kh|gh|ch|jh|th|dh|ph|bh|sh|Th|Dh|[bcdfgjklmnpqrstvwxyzDLNT])';
  // heuristic long vowels: final a/i after consonant -> aa/ee ; penultimate 'a' before single consonant + final vowel -> aa
  function normalize(w, opts) {
    opts = opts || {};
    let x = w;
    if (opts.final !== false) {
      if (/[^aeiouAEIOU]a$/.test(x)) x += 'a';
      else if (/[^aeiouAEIOU]i$/.test(x)) x = x.slice(0, -1) + 'ee';
    }
    if (opts.penult !== false) {
      x = x.replace(new RegExp('([^aeiouAEIOU])a(' + CG + ')(aa|ee|[iu])$'), (m, c, g, v) => c + 'aa' + g + v);
    }
    return x;
  }
  function suggest(w) {
    const set = [];
    const add = t => { if (t && !set.includes(t)) set.push(t); };
    add(word(normalize(w)));
    add(word(normalize(w, { penult: false })));
    add(word(normalize(w, { penult: false, final: false })));
    // toggle each single internal 'a' to long
    const idx = []; for (let i = 0; i < w.length; i++) if (w[i] === 'a' && w[i - 1] !== 'a' && w[i + 1] !== 'a' && i < w.length - 1) idx.push(i);
    idx.slice(0, 3).forEach(i => add(word(normalize(w.slice(0, i) + 'aa' + w.slice(i + 1), { penult: false }))));
    add(word(w));
    if (/ch(?!h)/.test(w)) { const w2 = w.replace(/ch(?!h)/g, 'chh'); add(word(normalize(w2))); }
    if (/sh(?!h)/.test(w)) { const w3 = w.replace(/sh(?!h)/g, 'shh'); add(word(normalize(w3))); }
    return set.slice(0, 6);
  }
  function candidates(w) { return suggest(w); }
  const api = { word, candidates, suggest };
  if (typeof module !== 'undefined') module.exports = api; else root.TRANSLIT = api;
})(typeof module !== 'undefined' ? module.exports : this);
