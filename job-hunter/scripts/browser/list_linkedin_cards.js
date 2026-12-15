// list_linkedin_cards.js — list job cards on a LinkedIn jobs search page (new "search-results" UI).
// Returns "title | company | location [| flags]" per line. Flags kept: Solicitados/Applied, Visto, Solicitud sencilla.

(() => {
  const drop = /^(·|Promocionado|Promoted|hace |Publicado|Evaluando|Actively|Adelántate|Be an early|Figurarías|.*contacto.*trabaja|.*antiguo.*empleado)/i;
  const rows = [...document.querySelectorAll('main [role=button], main li')]
    .map(c => c.innerText.split('\n').map(x => x.trim()).filter(x => x && !drop.test(x)))
    .filter(parts => parts.length >= 3 && parts.join(' ').length < 260)
    .map(parts => parts.slice(0, 5).join(' | '));
  return [...new Set(rows)].slice(0, 40).join('\n');
})();

// To open a card by exact title and read its id:
//   const card=[...document.querySelectorAll('main [role=button]')].find(c=>c.innerText.split('\n').some(l=>l.trim()==='<TITLE>'));
//   card.click(); await new Promise(r=>setTimeout(r,3000)); (location.href.match(/currentJobId=(\d+)/)||[])[1]
// Then work on https://www.linkedin.com/jobs/view/<id>/
