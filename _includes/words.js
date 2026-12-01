    // Search by words, shared by the lecturer pages and the main page. A query finds a row when every word of it is there,
    // in any order and in any form: «мантру» finds «мантра», «мантрой». Little words («как», «ли», «можно») are not asked for.
    const norm = s => s.toLowerCase().replace(/ё/g, 'е');

    // The Russian stemmer of Snowball (snowballstem.org/algorithms/russian/stemmer.html): a word without its ending.
    // An ending is cut only inside the part after the first vowel; «в», «ла», «ем»… go only after а or я, which stays
    const stem = (() => {
      const V = 'аеиоуыэюя', keep = (m, v) => v ?? '';
      const RV = new RegExp(`^(.*?[${V}])(.*)$`), R2 = new RegExp(`^.*?[${V}][^${V}].*?[${V}][^${V}]`);
      const GERUND = /(?:ив|ивши|ившись|ыв|ывши|ывшись)$|([ая])(?:в|вши|вшись)$/;
      const ADJECTIVE = /(?:ее|ие|ые|ое|ими|ыми|ей|ий|ый|ой|ем|им|ым|ом|его|ого|ему|ому|их|ых|ую|юю|ая|яя|ою|ею)$/;
      const PARTICIPLE = /(?:ивш|ывш|ующ)$|([ая])(?:ем|нн|вш|ющ|щ)$/;
      const VERB = /(?:ила|ыла|ена|ейте|уйте|ите|или|ыли|ей|уй|ил|ыл|им|ым|ен|ило|ыло|ено|ят|ует|уют|ит|ыт|ены|ить|ыть|ишь|ую|ю)$|([ая])(?:ла|на|ете|йте|ли|й|л|ем|н|ло|но|ет|ют|ны|ть|ешь|нно)$/;
      const NOUN = /(?:а|ев|ов|ие|ье|е|иями|ями|ами|еи|ии|и|ией|ей|ой|ий|й|иям|ям|ием|ем|ам|ом|о|у|ах|иях|ях|ы|ь|ию|ью|ю|ия|ья|я)$/;
      return word => {
        const m = RV.exec(word);
        if (!m) return word;
        let [, pre, rv] = m, t;
        if ((t = rv.replace(GERUND, keep)) !== rv) rv = t;
        else {
          rv = rv.replace(/с[яь]$/, '');
          if ((t = rv.replace(ADJECTIVE, '')) !== rv) rv = t.replace(PARTICIPLE, keep);
          else if ((t = rv.replace(VERB, keep)) !== rv) rv = t;
          else rv = rv.replace(NOUN, '');
        }
        rv = rv.replace(/и$/, '');
        const ost = /ость?$/.exec(rv);                           // «ость» goes only where it lies after the second vowel-consonant pair
        if (ost && pre.length + ost.index >= (R2.exec(word)?.[0].length ?? Infinity)) rv = rv.slice(0, ost.index);
        return pre + ((t = rv.replace(/ь$/, '')) !== rv ? t : rv.replace(/ейше?$/, '').replace(/нн$/, 'н'));
      };
    })();

    // Snowball's list of Russian stop words (snowballstem.org/algorithms/russian/stop.txt) without the words that carry a
    // subject («жизнь», «человек», «лучше», «никогда», numerals), with the question words it lacks
    const STOP = new Set(('и в во не что он на я с со как а то все она так его но да ты к у же вы за бы по только ее мне было вот от меня еще нет о из ему'
      + ' теперь когда даже ну вдруг ли если уже или ни быть был него до вас нибудь опять уж вам ведь там потом себя ничего ей может они тут где есть'
      + ' надо ней для мы тебя их чем была сам чтоб без будто чего тоже себе под будет ж тогда кто этот того потому этого какой совсем ним здесь этом'
      + ' почти мой тем чтобы нее сейчас были куда зачем всех можно при наконец об хоть после над тот через эти нас про всего них какая разве эту моя'
      + ' впрочем свою этой перед иногда чуть том нельзя такой им более конечно всю между почему сколько какие какое какую каких нужно это эта те').split(' '));

    const W = 'a-zа-я0-9\\u00c0-\\u024f\\u1e00-\\u1eff';            // a word's characters in a text through norm(): Latin with its diacritics, Cyrillic, digits
    const WORDS = new RegExp(`[${W}]+`, 'g');
    const vocab = new Set(), stemmed = new Map();                // every word of the rows; a word's stem, once asked
    const learn = text => { for (const w of text.match(WORDS) ?? []) vocab.add(w); };
    const stemOf = w => { let s = stemmed.get(w); if (s === undefined) stemmed.set(w, s = stem(w)); return s; };
    // What a query asks of a row's text (through norm()), as tests: { re } or { text }. A word the rows know is asked for
    // in any of its forms there (a stem is the beginning of every form); one they do not know is taken as the beginning
    // of a word (it is still being typed); a piece with a digit or a sign in it («4.30.8») is looked for as written
    const terms = q => {
      const all = norm(q).trim().split(/\s+/).filter(Boolean), kept = all.filter(c => !STOP.has(c));
      if (!kept.length) return [{ text: all.join(' ') }];        // little words only: the phrase as typed
      return kept.flatMap(c => !new RegExp(`^[${W}-]+$`).test(c) || /\d/.test(c) ? [{ text: c }] : c.split('-').filter(Boolean).map(w => {
        const s = stem(w), forms = [...vocab].filter(x => x.startsWith(s) && stemOf(x) === s);
        const src = forms.length ? `(^|[^${W}])(${forms.join('|')})(?![${W}])` : `(^|[^${W}])(${w}[${W}]*)`;
        return { src, re: new RegExp(src) };
      }));
    };
    const hit = (ts, hay) => ts.every(t => t.re ? t.re.test(hay) : hay.includes(t.text));
    // Where a query shows in a text: [from, to) of each word or passage found, in order
    const spots = (text, ts) => {
      const t = norm(text), out = [];
      if (t.length !== text.length) return out;
      for (const x of ts) {
        if (x.re) for (const m of t.matchAll(new RegExp(x.src, 'g'))) out.push([m.index + m[1].length, m.index + m[0].length]);
        else if (x.text) for (let i = t.indexOf(x.text); i >= 0; i = t.indexOf(x.text, i + x.text.length)) out.push([i, i + x.text.length]);
      }
      return out.sort((a, b) => a[0] - b[0]);
    };
