async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)); await wait(800);
  const id = decodeURIComponent(location.hash.slice(1)), t = document.getElementById(id);
  return { hash: id.slice(0, 40), targetTop: t ? Math.round(t.getBoundingClientRect().top) : null, q: document.querySelector('input[type=search]').value, shown: [...document.querySelectorAll('.content li.row')].filter(l => !l.hidden).length, empty: !document.querySelector('.empty').hidden, active: document.querySelector('aside nav a.active')?.getAttribute('href')?.slice(0, 40) };
}
