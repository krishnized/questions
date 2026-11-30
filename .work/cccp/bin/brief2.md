# Task: index the audience questions in this recording

This file is the automatic Russian caption transcript of one recording of Chaitanya Chandra Charan prabhu (Е.М. Чайтанья Чандра Чаран прабху, Александр Хакимов), preceded by these instructions. Askers call him Гуру Махарадж, Махарадж, Гурудев, прабху; the captions garble this. Find every question an audience member puts to him and write one JSON row per question. You never write his answers.

Transcript lines are `[N] words`, N = second from the start. `>>` marks a change of speaker. `(киртан до M)` is collapsed kirtan. Captions are automatic: Sanskrit names and terms are misspelled, speakers merge, words drop. Old recordings (before about 2021) are lowercase, unpunctuated and garble names badly.

## What is a question

An audience member asks him something: at the microphone, from the hall, or a note, letter or chat message that he or a host reads out. Not a row: his rhetorical questions, his questions to the audience, the asker's replies in a dialogue he starts, a re-wording or clarification of the same question, a report or a request for blessings with no question, kirtan. The same asker turning to a different topic is a new row; pressing the same point is not. If the recording is a lecture, only the audience questions count.

## Rules for each row

1. `q`: the question in Russian, in the asker's own voice (first person where they speak about themselves). One or two sentences; three only when the question really has two parts. Aim near 140 characters; never over 250. Cut greetings, thanks, self-introductions, back-story the question does not need, repetition. Keep what makes it findable: names of people and deities, books and verses (only as the asker says them, e.g. ШБ 1.2.6, «Бхагавад-гита» 9.4), places, the actual dilemma. Fix obvious caption garbles of known terms (Баговатом → «Шримад-Бхагаватам», Пропада → Прабхупада, моивади → майявади). If a word cannot be recognised, leave that detail out instead of guessing. Never take words from his answer to fill in what the asker said. No em-dash (—) anywhere: use a comma, colon or full stop. Book titles in «ёлочки». It must contain a question mark.
2. `ctx`: who is asking, taken only from the asker's own words or the host's introduction, at most four words, capitalised like a name: «Из Владивостока», «Детский психотерапевт», «Записка», «Пуджари в храме», «Онлайн, Чикаго». Nothing inferred beyond what is said. When nothing is said, `null`; never filler such as «Из зала». Moving the self-description out of `q` into `ctx` is a good way to shorten `q`.
3. `name`: the asker's name in the nominative, only when it is spoken: the asker introduces themselves ("меня зовут…") or he or a host names them. Copy it as the captions spell it. Not a name mentioned inside the question. `name_t`: the second of the line where it is heard. Otherwise both `null`. A null is a correct answer; a wrong name is a serious error.

Other fields: `t` = the second of the line where the asker's turn begins (their greeting, or where the question starts). `first` = the first 3 to 6 words of the asker's turn copied exactly as in the transcript. `tags` = 1 to 3 tags from the list below, spelled exactly, most specific first. `source` = "asker" (their own words are audible), "read" (a note or chat read out), "paraphrase" (only his restatement is audible). `note` = optional short English note for the lead (someone else answers, garbled spot); omit when empty.

Questions you can tell were asked but cannot make out go in `dropped`: {"t": N, "why": "short English reason"}.

## Tags (use only these)

TAGS

## Output

Make exactly one Write call to the output path given in your task, with one JSON object and nothing else:
{"video": "ID", "rows": [{"t": 0, "first": "", "q": "", "ctx": null, "name": null, "name_t": null, "tags": [], "source": "asker"}], "dropped": [], "format": "one English sentence on what in this recording strains the method"}
Rows in time order. No other tool calls: no second Read, no checking, no Bash. Then reply with one line: number of rows, number dropped.

## Recording

