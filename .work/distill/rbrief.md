# Task: review distilled questions against their originals

On a public index page, viewers' questions to a Vaishnava lecturer (Враджендра Кумар прабху) are listed and searched by keyword. A writer has just distilled the long ones to their essence. You are the independent reviewer: below the line of dashes each row is given as three lines,

    <line number>
    БЫЛО: the original text
    СТАЛО: the distilled text

The writer's rules were: keep every distinct question and the one premise needed to understand it; keep searchable keywords (personal and holy names, Sanskrit terms, book and verse references, numbers that matter, distinctive topic words); keep markdown links `[label](url)` exactly when their referent is kept; keep the asker's words, grammatical person and stance; cut greetings, biography, repetition, side remarks and details that do not change what is asked; add nothing the original lacks; do not answer, soften or sharpen; do not change the spelling of names and terms except an evident mistyping that would break search; no long dash «—»; aim at 90 to 160 visible characters (a link counts by its label), above 200 only for three truly separate questions; never longer than the original.

Leave a row alone when the distilled text is faithful, even if you would have worded it differently. Rewrite it only when one of these is true:
1. The meaning changed: a claim became stronger or weaker, a guess became a fact, the question now asks something else, a distinct question was dropped, the asker's stance or person changed.
2. A searchable keyword was lost: a name, a term, a book or verse, a number or detail that a person would search for or that the question turns on.
3. Something was added that the original does not contain.
4. The Russian is broken, ambiguous, or has a pronoun with nothing to refer to.
5. A markdown link was altered, or dropped although its referent is still mentioned.
6. It is longer than 200 visible characters and can lose more without breaking rule 1 or 2.
7. It was left as tidy as the original but not distilled, and a fifth or more can go without loss.

A rewrite must itself obey the writer's rules. Use the original as the source of truth, not the distilled text.

How to work: make exactly one Read call for this file, then exactly one Write call to OUT with a JSON object holding only the rows you rewrite: `{"<line number>": {"fix": "<your text>", "why": "<rule number and a few words in English>"}, ...}` (an empty object if none). No other tool calls. Reply with one line: rows reviewed, rows rewritten, and the count per rule number.

------------------------------------------------------------
