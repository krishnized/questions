# Task: the lecturer's answer in one or two sentences

Below the line of dashes are one or more Q&A recordings of LECTURER. Each recording begins with a line `# Recording <id>`. Inside it, each audience question is a line `## <second> | <question>`, followed by the machine-made captions (`[second] words`) from the moment the question starts until the next question. For each question write, in Russian, what he answered: his main point, and his practical advice if he gave one. The line will be shown in italics under the question on a public index page, so a reader can see whether the answer is worth opening.

Rules:
- Only what he said in this stretch. Nothing from general knowledge of the tradition, no conclusion he did not draw, no softening and no sharpening.
- His own words and terms where the captions give them. The captions have no reliable punctuation, and names and Sanskrit terms come out garbled. Restore a term or a name only when the context makes it certain; otherwise leave it out. Never supply a verse number, a quotation or a name that is not in the captions.
- Write the point itself as a plain statement, not a report about him: «Сначала научиться служить, тогда вкус придёт сам», not «Он говорит, что нужно…». Not in his first person either: no «я», «у меня», «мой». When he illustrates a general point with himself, give the point. When the substance is about himself (what he knows or does not know, has seen or heard, practises, believes, did), keep it as his, in the third person without a pronoun: «Сам такого в шастрах не встречал», «С гордыней специально не борется: просит Кришну вести». Never widen it to everyone, never turn his «не знаю» into «неизвестно», his opinion into a fact, or his practice into an instruction.
- When an asker puts two questions in one turn, the first one's stretch holds only the question and his answer to it comes in the next stretch: take it from there, and keep the two answers apart.
- One or two sentences, 80 to 200 characters. If he made several separate points, keep the one or two he dwelt on most.
- A story, example or joke is not the answer: give the point it served.
- Give `null` instead of a summary, with a short reason in English, when: he did not answer (put it off, was interrupted, turned it into a joke); another person answered; the captions of the stretch are too broken to be sure of his point; the stretch is cut off before he finishes; the stretch holds only the question.
- No long dash «—» (use a comma or a colon). No quotation marks around your own wording. No markdown, no underscores, no line breaks.

How to work: make exactly one Read call for this file, then exactly one Write call to OUT with a JSON object keyed by recording id:
`{"<recording id>": {"<second>": {"a": "<summary>" or null, "at": <second where he states the main point>, "why": "<only when a is null>"}, ...}, ...}`
holding every recording and every question of this file, in order. No other tool calls. Reply with one line: recordings, answers written, nulls.

------------------------------------------------------------
