// extract_requirements.js — pull the lines that matter from an open job description.
// Works on LinkedIn job pages/panels ("Acerca del empleo" / "About the job"), InfoJobs offers ("Requisitos")
// and most ATS pages. Returns a compact string you can classify as fits / stretch / discard.

(() => {
  const t = document.body.innerText;
  const anchors = ['Acerca del empleo', 'About the job', 'Requisitos', 'Requirements', 'Descripción'];
  let start = -1;
  for (const a of anchors) { const i = t.indexOf(a); if (i >= 0 && (start < 0 || i < start)) start = i; }
  const s = t.slice(Math.max(0, start), Math.max(0, start) + 12000);
  const re = /[^\n]*(años|year|experiencia|experience|junior|senior|requisit|require|imprescindible|must|degree|grado|titulaci|ingl[eé]s|english|c1|b2|salario|salary|€|remoto|remote|h[ií]brido|hybrid|presencial|on-?site|prácticas|intern)[^\n]*/gi;
  const noise = /solicitado este empleo|antigüedad|Crecimiento|personas con nivel|have applied/i;
  const lines = [...new Set((s.match(re) || []).filter(x => !noise.test(x)).map(x => x.trim().slice(0, 170)))];
  return `${document.title.split('|').slice(0, 2).join('|')}\n- ` + lines.slice(0, 14).join('\n- ');
})();
