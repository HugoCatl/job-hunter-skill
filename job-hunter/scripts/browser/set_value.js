// set_value.js — fill a textarea/input so React/Vue/Angular registers it, without dropping characters.
// Usage in javascript_tool: set window.__fill = {selector: 'textarea', index: 0, text: '...'} then paste this file.
// Selector picks among VISIBLE elements. Returns the resulting length so you can verify.

(() => {
  const { selector = 'textarea', index = 0, text = '' } = window.__fill || {};
  const els = [...document.querySelectorAll(selector)].filter(e => e.offsetParent);
  const el = els[index];
  if (!el) return `no visible element for ${selector}[${index}] (found ${els.length})`;
  const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, text);
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.dispatchEvent(new Event('change', { bubbles: true }));
  el.dispatchEvent(new Event('blur', { bubbles: true }));
  return `set ${selector}[${index}] → ${el.value.length} chars`;
})();
