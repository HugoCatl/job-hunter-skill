// verify_text.js — check that text you just wrote really landed on the page, letter by letter.
// Some typing methods drop characters ("Vercel" → "ercel"). Run this after every save on LinkedIn,
// InfoJobs, GitHub… and fix anything it reports before moving on.
//
// Usage in javascript_tool: set window.__expect = ['text 1', 'text 2', ...] (optionally
// window.__scope = 'main' or another selector), then paste this file.
// Returns, for each expected text: OK, or the closest passage found on the page with the words that differ.

(() => {
  const expect = window.__expect || [];
  const scope = document.querySelector(window.__scope || 'body') || document.body;
  const norm = s => s.normalize('NFC').replace(/\s+/g, ' ').trim();
  const fields = [...scope.querySelectorAll('textarea, input[type=text], [contenteditable=true]')]
    .map(e => e.value ?? e.innerText);
  const page = norm(scope.innerText + ' ' + fields.join(' '));
  const pw = page.split(' ');

  const lev = (a, b) => {
    const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
    for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++)
      for (let j = 1; j <= b.length; j++)
        d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[a.length][b.length];
  };

  return expect.map(raw => {
    const t = norm(raw);
    if (page.includes(t)) return { ok: true, text: t.slice(0, 60) };
    const tw = t.split(' ');
    let best = { score: -1, at: 0 };
    for (let i = 0; i < pw.length; i++) {
      let s = 0;
      for (let k = 0; k < tw.length && i + k < pw.length; k++) if (pw[i + k] === tw[k]) s++;
      if (s > best.score) best = { score: s, at: i };
    }
    const found = pw.slice(best.at, best.at + tw.length + 2);
    const diffs = [];
    tw.forEach((w, k) => {
      const f = found[k];
      if (f !== w) diffs.push({ expected: w, found: f ?? '(missing)', distance: f ? lev(w, f) : w.length });
    });
    return { ok: false, text: t.slice(0, 60), matchedWords: `${best.score}/${tw.length}`, diffs: diffs.slice(0, 15) };
  });
})();
