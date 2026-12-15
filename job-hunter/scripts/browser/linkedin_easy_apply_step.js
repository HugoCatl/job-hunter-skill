// linkedin_easy_apply_step.js — advance an open Easy Apply dialog until it needs you.
// Stops and reports when it reaches: QUESTIONS (screening questions), REVIEW ("Enviar solicitud" visible),
// STUCK (validation error / required field), or NO-NEXT. Also reports which CV radio is selected.
// It never presses "Enviar solicitud" — do that yourself after checking the review page.

(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const B = t => [...document.querySelectorAll('button')].find(b => b.innerText.trim() === t);
  const page = () => (document.body.innerText.match(/(\d+)\/(\d+) páginas|(\d+)\/(\d+) pages/) || [''])[0];
  const log = [];
  const cv = [...document.querySelectorAll('input[type=radio]')].find(x => x.checked && /\.pdf|\.docx?/i.test(x.getAttribute('aria-label') || ''));
  if (cv) log.push('CV=' + cv.getAttribute('aria-label'));

  for (let k = 0; k < 8; k++) {
    if (B('Enviar solicitud') || B('Submit application')) { log.push('REVIEW'); break; }
    const body = document.body.innerText;
    if (/Preguntas adicionales|Additional Questions|Additional questions/.test(body) && k > 0) { log.push('QUESTIONS'); break; }
    const next = B('Siguiente') || B('Revisar') || B('Next') || B('Review');
    if (!next) { log.push('NO-NEXT'); break; }
    const before = page();
    next.click(); await wait(2200);
    const after = page();
    log.push(`${before}→${after}`);
    if (before && before === after) {
      const err = [...document.querySelectorAll('[role=alert], .artdeco-inline-feedback')].map(e => e.innerText.trim()).filter(Boolean);
      log.push('STUCK: ' + (err.join(' / ') || 'required fields on this page'));
      break;
    }
    if (/Preguntas adicionales|Additional Questions/.test(document.body.innerText)) { log.push('QUESTIONS'); break; }
  }
  return log.join(' > ');
})();

// After submitting:  document.body.innerText.includes('Se ha enviado tu solicitud') || document.body.innerText.includes('Your application was sent')
