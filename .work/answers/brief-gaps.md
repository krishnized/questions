# Task: the lecturer's answer, for questions a first reading left without one

Below the line of dashes are questions put to LECTURER that a first reading left without an answer: some because his whole reply was a word or a phrase, some because the captions are hard, some because he did not answer at all. These are the hard cases. Each recording begins with a line `# Recording <id>`. Inside it, each question is a line `## <key> | <question>`, followed by the machine-made captions (`[second] words`) from just before the question until a little past the start of the next question on the page. Where a later question starts inside that stretch, a line `[second] >>> next question: <its text>` marks it. For each `##` question write, in Russian, what he answered: his main point, and his practical advice if he gave one. The line will be shown in italics under the question on a public index page, so a reader can see whether the answer is worth opening.

Rules:
- Only what he said here. Nothing from general knowledge of the tradition, no conclusion he did not draw, no softening and no sharpening. A short true answer is better than a long doubtful one; when you are not sure of his point, give null.
- His own words and terms where the captions give them. The captions have no reliable punctuation, and names and Sanskrit terms come out garbled. Restore a term or a name only when the context makes it certain; otherwise leave it out. Never supply a verse number, a quotation or a name that is not in the captions.
- Write the point itself as a plain statement, not a report about him: «Сначала научиться служить, тогда вкус придёт сам», not «Он говорит, что нужно…». Not in his first person either: no «я», «у меня», «мой». When he illustrates a general point with himself, give the point. When the substance is about himself (what he knows or does not know, has seen or heard, practises, believes, did), keep it as his, in the third person without a pronoun: «Сам такого в шастрах не встречал», «С гордыней специально не борется: просит Кришну вести». Never widen it to everyone, never turn his «не знаю» into «неизвестно», his opinion into a fact, his hedge («может быть», «я думаю») into certainty, or his practice into an instruction.
- No minimum length. When his whole reply is a word or a phrase, that is the answer: «К себе.», «Да, можно.», «Нет, не обязательно.» A bare «Да.» or «Нет.» only when the question asks yes or no and his reply plainly settles it. Up to 200 characters; if he made several separate points, keep the one or two he dwelt on most.
- A story, example or joke is not the answer: give the point it served, if he stated one. A joke with no point stated is no answer.
- Text after a `>>> next question` mark belongs to that question. Take an answer from there only when he plainly answers this question there: the asker put two questions in one turn and he answers the first after the second, or he says he returns to it. Keep the two answers apart.
- More than one person may speak: a host, a co-presenter, other guests of a panel, a translator. Write an answer only when the captions give a positive sign that the reply is his: the question is handed to him by name, he is addressed as he is, or the next speaker refers to what he just said by his name. Without such a sign, in a recording where others answer too, give null with `other:`.
- Give `null` instead of an answer, with a reason in English that starts with one of these words and a colon, then a few words:
  - `none:` he gave no answer: put it off, declined, only joked, turned the question back to the asker, moved on;
  - `other:` someone else answered, or with several speakers nothing shows that the reply is his;
  - `broken:` the captions at that place cannot be read well enough to be sure of his point;
  - `cut:` the recording or the stretch ends before he answers;
  - `misplaced:` the question is not asked at this place in the captions.
- No long dash «—» (use a comma or a colon). No quotation marks around your own wording. No markdown, no underscores, no line breaks.

How to work: make exactly one Read call for this file, then exactly one Write call to OUT with a JSON object keyed by recording id:
`{"<recording id>": {"<key>": {"a": "<answer>" or null, "at": <second where he states the main point>, "why": "<kind>: <reason>, only when a is null"}, ...}, ...}`
holding every recording and every question of this file, in order, each keyed exactly as its `##` line (a number, or a number and a letter). No other tool calls. Reply with one line: recordings, answers written, nulls.

------------------------------------------------------------
