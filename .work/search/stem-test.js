// The stemmer of _includes/words.js against the reference implementation (snowballstemmer, Python) on every distinct word of the pages.
// usage: node .work/search/stem-test.js <dir>   where <dir> holds vocab.txt (one word a line) and ref-stems.txt (its stem by the
// reference, same order). To make them: python3 -m venv v && v/bin/pip install snowballstemmer, then every word of the pages
// (lower case, ё as е) through snowballstemmer.stemmer('russian').stemWords. 2026-12-01: 52,996 words, 0 differ, and every stem
// is the beginning of its word (terms() relies on that).
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../../_includes/words.js', 'utf8');
const { stem } = new Function(src + '\nreturn { stem };')();
const ws = fs.readFileSync(process.argv[2] + '/vocab.txt', 'utf8').split('\n').slice(0, -1), ref = fs.readFileSync(process.argv[2] + '/ref-stems.txt', 'utf8').split('\n').slice(0, -1);
const bad = [], notPrefix = [];
ws.forEach((w, i) => { const s = stem(w); if (s !== ref[i]) bad.push([w, s, ref[i]]); if (!w.startsWith(s)) notPrefix.push([w, s]); });
console.log(ws.length, 'words;', bad.length, 'differ from the reference;', notPrefix.length, 'whose stem is not their beginning', notPrefix.slice(0, 5).join(' | '));
console.log(bad.slice(0, 10).map(x => x.join(' / ')).join('\n'));
