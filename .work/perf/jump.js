async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const ss = [...document.querySelectorAll('.content section')];
  const t = ss[Math.floor(ss.length / 2)], out = { H0: document.documentElement.scrollHeight };
  location.hash = t.id; await wait(1800);
  const act = () => document.querySelector('aside nav a.active')?.getAttribute('href') === '#' + t.id;
  out.afterJump = { top: Math.round(t.getBoundingClientRect().top), active: act() };
  scrollBy({ top: -1500, behavior: 'instant' }); await wait(500);
  out.afterUp = { top: Math.round(t.getBoundingClientRect().top) };
  scrollBy({ top: 1500, behavior: 'instant' }); await wait(500);
  out.afterBack = { top: Math.round(t.getBoundingClientRect().top), active: act() };
  const last = ss.at(-1); location.hash = last.id; await wait(1800);
  out.last = { top: Math.round(last.getBoundingClientRect().top), bottomGap: Math.round(document.documentElement.scrollHeight - scrollY - innerHeight) };
  location.hash = ss[1].id; await wait(1800);
  out.second = { top: Math.round(ss[1].getBoundingClientRect().top) };
  out.H1 = document.documentElement.scrollHeight;
  return out;
}
