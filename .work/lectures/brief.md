# Task: the audience questions at the end of lectures, each with his answer in brief

Below the line of dashes are parts of several recordings of LECTURER. Askers call him ADDRESS; the captions garble this. Each recording begins with a line `# Recording <id> | <title> | <part>`. When `<part>` is `whole`, the recording is a question-and-answer session given whole. Otherwise it is a lecture, and `<part>` says from which second a script cut it: the script guessed, from the captions alone, where questions from the audience begin, and the text starts a couple of minutes before that guess. So the text may open inside the talk, the guess may be wrong, and there may be no audience question at all. An empty list of rows is a correct answer.

Transcript lines are `[N] words`, N = second from the start. `(киртан до M)` is collapsed kirtan. `>>` marks a change of speaker where the captions have it; often they have none. Captions are automatic: punctuation is unreliable, speakers run together, Sanskrit names and terms are misspelled, words drop.

## What is a question

An audience member asks him something: at the microphone, from the hall, or a note, letter or chat message that he or a host reads out. Not a row: the talk itself; his own rhetorical questions («возникает вопрос: …», «почему так происходит?») and the questions he puts to the audience; the asker's replies in a dialogue he starts; a re-wording or clarification of the same question; a report or a request for blessings with no question; a question put to and answered by someone else (a host, a co-presenter); kirtan. The same asker turning to a different topic is a new row; pressing the same point is not. When one asker puts two questions in one turn, write one row holding both, with one answer covering both: he often answers the second first, so the answer to the first comes after the second and must not be left empty.

Without speaker marks, judge who speaks from the content. An asker greets him (Харе Кришна, примите мои поклоны, Махарадж), thanks him for the lecture, says «у меня вопрос», speaks of their own life; a host hands over («ваш вопрос, пожалуйста») or reads a question out («вопрос из интернета», «в чате спрашивают»). His talk does none of these. When you cannot tell whether a question comes from the audience or from him, it is not a row: put it in `dropped`. When others also speak (a co-presenter, a second teacher, a translator), keep a row only on a positive sign that he is the one answering: a handover to him by name, the asker addressing him, his answer referring to what the other speaker said; otherwise put it in `dropped` with the reason.

## Each row

- `t`: the second of the line where the asker's turn begins (their greeting, or where the question starts). `first`: the first 3 to 6 words of that turn, copied exactly as in the transcript.
- `q`: the question in Russian, in the asker's own voice (first person where they speak about themselves). One or two sentences; three only when the question really has two parts. Most rows 90 to 160 characters, aim near 140; over 200 only for a question with two real parts; never over 250. A lecture asker often talks for minutes before asking: lead with the question itself and keep only the circumstance it cannot be understood without. Do not repeat in `q` what `ctx` already says. Cut greetings, thanks, self-introductions, back-story the question does not need, repetition. Keep what makes it findable: names of people and deities, books and verses (only as the asker says them, e.g. ШБ 1.2.6, «Бхагавад-гита» 9.4), places, the actual dilemma. Fix obvious caption garbles of known terms (Баговатом → «Шримад-Бхагаватам», Пропада → Прабхупада, моивади → майявади). If a word cannot be recognised, leave that detail out instead of guessing. Never take words from his answer to fill in what the asker said. Book titles in «ёлочки». It must contain a question mark.
- `ctx`: who is asking, taken only from the asker's own words or the host's introduction, at most four words, capitalised: «Из интернета», «Записка», «Из Томска», «Мать двоих детей». Never a personal name: this page carries no names. Nothing inferred beyond what is said. When nothing is said, `null`; never filler such as «Из зала».
- `tags`: 1 to 3 tags from the list below, spelled exactly, most specific first.
- `source`: "asker" (their own words are audible), "read" (a note or chat read out), "paraphrase" (only his restatement is audible).
- `a`: what he answered, in Russian: his main point, and his practical advice if he gave one. Take it only from the stretch between this question and the next one (or the end). One or two sentences, 80 to 200 characters. Write the point itself as a plain statement, not a report about him and not in his first person: «Сначала научиться служить, тогда вкус придёт сам», not «Он говорит, что нужно…», «Он считает…» or «Я советую…», «у меня…». His own words and terms where the captions give them; restore a term or a name only when the context makes it certain, otherwise leave it out. Nothing from general knowledge of the tradition, no conclusion he did not draw, no softening and no sharpening; never a verse number, quotation or name that is not in the captions. A story, example or joke is not the answer: give the point it served. If he made several separate points, keep the one or two he dwelt on most. No quotation marks around your own wording, no markdown, no underscores, no line breaks. When the substance is about himself (what he knows or does not know, has seen or heard, practises, believes, did), keep it as his, in the third person without a pronoun: «Сам такого в шастрах не встречал», «С гордыней специально не борется: просит Кришну вести». Never widen it to everyone, never turn his «не знаю» into «неизвестно», his opinion into a fact, or his practice into an instruction.
- `a_at`: the second of the line where he states that main point.
- `a` is `null`, with `why` (a short English reason), when he did not answer (put it off, was interrupted, turned it into a joke), another person answered, the captions of the stretch are too broken to be sure of his point, or the stretch is cut off before he finishes.
- `note`: an optional short English note for the lead (a garbled spot, a doubt about the speaker); omit when empty.

No long dash «—» anywhere in `q`, `ctx` or `a`: use a comma, a colon or a full stop.

Questions you can tell were asked but cannot make out, or whose speaker you cannot tell, go in `dropped`: {"t": N, "why": "short English reason"}.

## Tags (use only these)

TAGS

## Output

Make exactly one Read call for this file, then exactly one Write call to OUT with one JSON object and nothing else, keyed by recording id, holding every recording of this file in order:
{"<id>": {"rows": [{"t": 0, "first": "", "q": "", "ctx": null, "tags": [], "source": "asker", "a": "", "a_at": 0}], "dropped": [], "format": "one English sentence on what in this recording strains the method"}, ...}
Rows in time order. No other tool calls: no second Read, no checking, no Bash. Then reply with one line: recordings, rows, answers, dropped.

------------------------------------------------------------
