// infojobs_helpers.js — paste once per page, then call the helpers from javascript_tool.
// (Helpers live on window, so they disappear after a navigation: paste again.)

window.IJ = {
  // Click a custom-dropdown option by its exact visible text (open the dropdown with a real click first).
  option(text) {
    const o = [...document.querySelectorAll('[role=option]')].find(x => x.innerText.trim().toLowerCase() === text.toLowerCase());
    if (!o) return 'NF: ' + [...document.querySelectorAll('[role=option]')].map(x => x.innerText.trim()).slice(0, 30).join(' | ');
    o.scrollIntoView(); o.click(); return 'ok ' + text;
  },

  // Tick a radio by its label text (company questionnaires).
  radio(label) {
    const r = [...document.querySelectorAll('input[type=radio]')].find(x => (x.labels?.[0]?.innerText || x.parentElement.innerText).trim() === label);
    if (r) r.click(); return r ? 'ok ' + label : 'NF ' + label;
  },

  // Fill the n-th visible textarea (questionnaire answers, cover letter).
  text(n, value) {
    const ta = [...document.querySelectorAll('textarea')].filter(t => t.offsetParent)[n];
    if (!ta) return 'no textarea ' + n;
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, value);
    ta.dispatchEvent(new Event('input', { bubbles: true }));
    return `textarea[${n}] = ${ta.value.length} chars`;
  },

  // Press a button by text without awaiting the navigation it causes.
  press(text) {
    const b = [...document.querySelectorAll('button')].find(x => x.innerText.trim().toLowerCase().includes(text.toLowerCase()));
    if (b) setTimeout(() => b.click(), 50); return b ? 'pressed ' + text : 'NF ' + text;
  },

  // Skills form (fragment=skills): after typing the name in the field with a real `type`, run:
  //   await IJ.skill('Python', 'Medio', ['<experienceId>'])
  async skill(name, level = 'Medio', experienceIds = []) {
    await new Promise(r => setTimeout(r, 1200));
    const exact = [...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim().toLowerCase() === name.toLowerCase());
    if (exact) { exact.click(); await new Promise(r => setTimeout(r, 500)); }
    const lv = [...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim() === level);
    if (lv) lv.click();
    for (const id of experienceIds) { const c = document.querySelector(`input[name="${id}"]`); if (c && !c.checked) c.click(); }
    this.press('Guardar');
    return `${name} (${exact ? 'suggestion' : 'free text'}, ${level})`;
  },

  // Experience ids for the skills form checkboxes.
  experienceIds() {
    return [...document.querySelectorAll('input[type=checkbox]')].filter(c => /^\d+$/.test(c.name))
      .map(c => `${c.name} = ${(c.labels?.[0]?.innerText || c.parentElement.innerText).trim()}`).join('\n');
  },

  // Search offers by fetch (no navigation). provinceIds: verify with the page title (49 = Valencia).
  async search(keyword, provinceId = 49, since = '_15_DAYS') {
    const h = await (await fetch(`/jobsearch/search-results/list.xhtml?keyword=${encodeURIComponent(keyword)}&provinceIds=${provinceId}&sinceDate=${since}`)).text();
    const d = new DOMParser().parseFromString(h, 'text/html');
    const rows = [...d.querySelectorAll('a[href*="/of-i"]')].map(a => {
      const card = a.closest('li') || a.parentElement;
      return (card.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 140) + ' || https:' + a.getAttribute('href').split('?')[0];
    });
    return [...new Set(rows)];
  },

  // Read the "Requisitos" block of an offer by fetch.
  async requirements(url) {
    const h = await (await fetch(url)).text();
    const t = new DOMParser().parseFromString(h, 'text/html').body.innerText.replace(/\s+/g, ' ');
    const i = t.search(/Requisitos/);
    return i >= 0 ? t.slice(i, i + 450) : t.slice(0, 300);
  },
};
'IJ helpers ready: option, radio, text, press, skill, experienceIds, search, requirements';
