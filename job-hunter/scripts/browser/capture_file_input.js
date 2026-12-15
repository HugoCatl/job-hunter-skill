// capture_file_input.js — make a file input reachable by `file_upload` WITHOUT opening the native picker.
// Paste into javascript_tool on the page that has the upload button, then:
//   find("cv-file-input") → file_upload(ref, paths=[...])
//
// Optional: set window.__openUpload = true before running to also press the usual buttons
// ("Solicitud sencilla" → "Siguiente" → "Cargar currículum" on LinkedIn; "Subir un nuevo CV" on InfoJobs).

(async () => {
  const LABELS_OPEN = ['Solicitud sencilla', 'Easy Apply'];
  const LABELS_NEXT = ['Siguiente', 'Next'];
  const LABELS_UPLOAD = ['Cargar currículum', 'Upload resume', 'Subir un nuevo CV', 'Subir CV'];
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const btn = labels => [...document.querySelectorAll('button')].find(b => labels.includes(b.innerText.trim()));

  // 1) Patch: any code that calls input.click() on a file input gets the input attached + labelled instead of a dialog.
  if (!window.__cvPatched) {
    const orig = HTMLInputElement.prototype.click;
    HTMLInputElement.prototype.click = function () {
      if (this.type === 'file') {
        this.setAttribute('aria-label', 'cv-file-input');
        if (!this.isConnected) { this.style.display = 'none'; document.body.appendChild(this); }
        window.__cvInput = this;
        return;
      }
      return orig.call(this);
    };
    HTMLInputElement.prototype.showPicker = function () {
      if (this.type === 'file') {
        this.setAttribute('aria-label', 'cv-file-input');
        if (!this.isConnected) document.body.appendChild(this);
        window.__cvInput = this;
      }
    };
    window.__cvPatched = true;
  }

  // 2) Label file inputs that already exist in the DOM.
  document.querySelectorAll('input[type=file]').forEach(i => { i.setAttribute('aria-label', 'cv-file-input'); window.__cvInput = i; });

  // 3) Optionally walk to the upload step and trigger the site's own click() on its hidden input.
  const log = [];
  if (window.__openUpload) {
    const o = btn(LABELS_OPEN); if (o) { o.click(); log.push('opened'); await wait(2500); }
    const n = btn(LABELS_NEXT); if (n) { n.click(); log.push('next'); await wait(2000); }
  }
  const u = btn(LABELS_UPLOAD);
  if (u && !window.__cvInput) { u.click(); log.push('upload-button'); await wait(800); }

  return `${log.join(' > ')} | file input ready: ${!!window.__cvInput} → find("cv-file-input")`;
})();
