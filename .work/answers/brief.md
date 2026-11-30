# Task: the lecturer's answer in one or two sentences

Below the line of dashes are the audience questions from one Q&A recording of LECTURER. Each question is a line `## <second> | <question>`, followed by the machine-made captions (`[second] words`) from the moment the question starts until the next question. For each question write, in Russian, what he answered: his main point, and his practical advice if he gave one. The line will be shown in italics under the question on a public index page, so a reader can see whether the answer is worth opening.

Rules:
- Only what he said in this stretch. Nothing from general knowledge of the tradition, no conclusion he did not draw, no softening and no sharpening.
- His own words and terms where the captions give them. The captions have no reliable punctuation, and names and Sanskrit terms come out garbled. Restore a term or a name only when the context makes it certain; otherwise leave it out. Never supply a verse number, a quotation or a name that is not in the captions.
- Write the point itself as a plain statement, not a report about him: «Сначала научиться служить, тогда вкус придёт сам», not «Он говорит, что нужно…».
- One or two sentences, 80 to 200 characters. If he made several separate points, keep the one or two he dwelt on most.
- A story, example or joke is not the answer: give the point it served.
- Give `null` instead of a summary, with a short reason in English, when: he did not answer (put it off, was interrupted, turned it into a joke); another person answered; the captions of the stretch are too broken to be sure of his point; the stretch is cut off before he finishes.
- No long dash «—» (use a comma or a colon). No quotation marks around your own wording. No markdown, no line breaks.

How to work: make exactly one Read call for this file, then exactly one Write call to OUT with a JSON object
`{"<second>": {"a": "<summary>" or null, "at": <second where he states the main point>, "why": "<only when a is null>"}, ...}`
holding every question of this file, in order. No other tool calls. Reply with one line: answers written, nulls.

------------------------------------------------------------
