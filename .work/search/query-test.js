// The query rules of _includes/words.js on a handful of rows: node .work/search/query-test.js must print `0 failed`.
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../../_includes/words.js', 'utf8');
const { norm, learn, terms, hit, spots } = new Function(src + '\nreturn { norm, learn, terms, hit, spots };')();
const texts = ['Как повторять мантру внимательно?', 'Мантра и ум', 'Постоянно думаю о работе', 'Пост на экадаши', 'ШБ 4.30.8, Омск', 'Бхакти-йога для всех', 'Ещё о мантрах: всё о вкусе', 'Kṛṣṇa и YouTube'];
const rows = texts.map(t => norm(t)); rows.forEach(learn);
const find = q => rows.map((r, i) => hit(terms(q), r) ? i + 1 : 0).filter(Boolean).join(',');
const want = { 'мантра': '1,2,7', 'МАНТРУ': '1,2,7', 'ум': '2', 'пост': '4', 'мант': '1,2,7', 'как повторять мантру': '1', 'мантру повторять': '1', '4.30.8': '5', 'шб 4.30.8': '5', 'бхакти йога': '6', 'бхакти-йога': '6', 'как': '1', 'можно ли мантра': '1,2,7', 'все о вкусе': '7', 'ещё': '7', 'экадаши пост': '4', 'мантра экадаши': '', 'думать': '3', 'дума': '3', 'kṛṣṇa': '8', 'youtube': '8', 'you': '8', 'абракадабра': '', 'ум(': '' };
let bad = 0;
for (const [q, w] of Object.entries(want)) { let got; try { got = find(q); } catch (e) { got = 'THROWS ' + e.message; } if (got !== w) { bad++; console.log('FAIL', JSON.stringify(q), 'got', got, 'want', w); } }
console.log(Object.keys(want).length, 'cases,', bad, 'failed');
console.log('spots:', JSON.stringify(spots('Как повторять Мантру? О мантрах и уме.', terms('мантра ум'))), JSON.stringify(spots('ШБ 4.30.8, Омск', terms('шб 4.30.8'))), JSON.stringify(spots('мантра мантра', terms('мантра'))));
