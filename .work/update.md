# Updating the contents

For an agent asked to bring the pages up to date: new episodes, new recordings, a new lecturer. This file is the standing procedure; where each campaign stands is in its own files (see "Continuing a campaign").

## What there is

One page per lecturer, one `##` section per recording, one row per question, the answer in brief on the line under it (see "Row format" below). `top.md` is the FAQ across all pages.

`.work/sources.json` is the registry: for each page its lecturer, YouTube channels, where its state is kept, how it is made, and other places his answers live. Print it with `python3 -I .work/update.py sources`. On 2026-11-30:

| Page | Lecturer | Channel | Made by |
|---|---|---|---|
| `vrajendra.md` | Враджендра Кумар прабху | @vrajendraru | hand-kept; the owner's own page, his wording is final |
| `cccp.md` | Чайтанья Чандра Чаран прабху | @ahakimovlive | `.work/cccp/bin/md.py` from `.work/cccp/` (Q&A sessions) and slug `cccpl` (lectures) |
| `sadhu.md` | Бхактиведанта Садху Свами | @bvsadhuswami | `lec.py md sadhu` |
| `bvg.md` | Бхакти Вигьяна Госвами | @bhaktivijnana | `lec.py md bvg` |
| `sagara.md` | Бхакти Расаяна Сагара Свами | @sagara_swami, @sagara_maharaj | `lec.py md sagara` |
| `madana.md` | Мадана-мохан дас | @madanamohan | `lec.py md madana` |
| `dayavan.md` | Даяван Свами | @Dayavan_Swami | `lec.py md dayavan` |
| `vatsala.md` | Ватсала дас | @Vatsaladas | `lec.py md vatsala` |
| `lakshmi.md` | Лакшми Нараяна прабху | «Ведическое знание» (a followers' archive; only titles naming him) | `lec.py md lakshmi` |
| `radha.md` | Радха Говинда дас | @radhagovindadasa108 | `lec.py md radha` |
| `adi.md` | Ади Пуруша прабху | @iskcondnipro (the Dnipro temple's channel; only titles naming him; no captions, so audio and Whisper) | `lec.py md adi` |
| `sarvagya.md` | Сарвагья дас | @sarvajnadasa6254 and his playlist on STUDIO ISKCON (@RadheKrishna) | `lec.py md sarvagya` |
| `brijabasi.md` | Бриджабаси дас | his channel (UCyxGPiPBzhhuVZLvJRzDsqQ) and his playlist on STUDIO ISKCON | `lec.py md brijabasi` |
| `prabhupada.md` | Шрила Прабхупада | books, not recordings | `.work/prabhupada/md.py`; `check.py` proves every answer is his words verbatim |

The main page's search across lecturers reads the pages themselves when the visitor types, so there is no index to rebuild; a new page joins it, and the list of lecturers, by having `author:` in its front matter.

Never edit a generated page by hand: change the rows in its store (`.work/<slug>/rows/<id>.json`; for `cccp.md`, `.work/cccp/rows/`) and run its writer.

## The cycle

Set `S` to a working folder (the session scratchpad). Nothing in it is kept: captions and listings are fetched again when needed.

1. **What is new.** `S=… python3 -I .work/update.py list` queues one listing job per channel tab; start the worker (below); then `update.py new` merges the listings into `$S/yt/lists/<slug>.tsv` and prints, per page, the recordings its store does not know.
2. **Captions.** `update.py caps <slug> [count]` queues caption jobs (recordings of 20 minutes or more, newest first). A recording without Russian auto-captions is logged `NOCAPS`; for those, an `audio` job and Whisper (`.work/lectures/asr.py`, Apple hardware) give a transcript in the same shape.
3. **Rows and answers.** A lead (Opus) runs the page's pipeline with Sonnet scouts, batch after batch:
   - a lecture-pipeline page: `.work/lectures/runbook.md` (`tail.py`, then `lec.py plan / prep / check / apply / md`, `verify.py`). `lecturer.json`'s `listing` must name the merged listing, `yt/lists/<slug>.tsv`. Recordings titled as Q&A go to scouts whole, lectures only from where the questions begin.
   - `cccp.md`: lectures as above under slug `cccpl`, then `.work/cccpl/export.py N` and `.work/cccp/bin/md.py .`; recordings titled «Ответы на вопросы» by `.work/cccp/runbook.md`. Check with `.work/cccp/bin/verify-check.py . $S`.
   - `vrajendra.md`: see below.
4. **FAQ.** `python3 .work/top.py` rewrites `top.md`: the hundred questions of `.work/faq/questions.toml`, each with every row a reader judged to ask it (`.work/faq/judged.tsv`: question id, row key, `Y` or `N`) plus unjudged rows taken by the few patterns that proved precise. Nothing to install. For new recordings: `python3 .work/top.py new > $S/faq-new.txt` lists their rows that a question's patterns or wide net catch; a scout judges each against the title and its `means` (Y only if the answer to the title answers the row, as a visitor reading the title would expect), the lead reads the Y rows, appends `id<TAB>key<TAB>Y|N` lines to `judged.tsv`, runs `python3 .work/top.py seen`, then `python3 .work/top.py`. The nets caught 57% of the rows judged Y on 2026-11-30, so `new` misses some. A new page goes into `PAGES` in `top.py`; a book's rows (`prabhupada.md`) lead every question.
5. **Check.** The page's checker must print `problems: 0`. Read a few rows of every lead beside the captions yourself. `bundle exec jekyll build -d $S/site --disable-disk-cache`, then look at the page in a browser at desktop and phone width (`.work/perf/` has headless scripts: `snap.js`, `head.js`, `probe.js`; `measure.js` times a page).
6. **Hand over.** Leave the state in the store and a few lines under the lecturer's heading in `.work/lectures/runbook.md` (what was done, what is next, what went wrong). Commit and push only when the owner says so; he is the sole author of every commit.

## Row format

```
## [Выпуск 212](https://youtu.be/uHdd1VuOEQo) 27 ноября 2026

* [1:04:37](https://youtu.be/uHdd1VuOEQo?t=3877s) — _Дмитрий Читающий_: Вопрос одной-тремя фразами. [#Лекции](#Лекции) [#Гита](#Гита)
```

- The date goes after the heading link, outside it. The layout shows it beside the title and keeps the anchor `#выпуск-212`.
- A line `# Название` above a run of sections groups them (the books on `prabhupada.md`): the layout prints it as a heading, heads those sections with it in the sidebar and in the phone's section picker, and hides it when a search leaves none of them. `top.py` and the main page's search name a row of such a page by the group and its section.
- The time label is what the player uses; `?t=` must agree with it.
- The name under a question is a filter: a click shows every row that carries it (`@Имя` in the search, as `#Тег` is for a tag). The name is what stands before the first comma of the `_…_:` slot; on `top.md` that is the lecturer, so a click there shows all of his rows under every question.
- `_Name_:` is the asker, in the nominative, as the lecturer says it. Leave it out when he names nobody or the name is unclear. On `cccp.md`, where names are rarely said, the same slot holds the name when two recognizers agree, otherwise who is asking in their own words, at most four words (`_Из Владивостока_`, `_Детский психотерапевт_`, `_Записка_`); nothing inferred, empty when nothing was said.
- The question is condensed in the asker's voice: 1 to 3 sentences, the specifics kept, no answer. On `cccp.md` the owner asked for shorter: a median near 140 characters, nothing above 250.
- 1 to 3 tags from `.work/tags.md`. Recent Vrajendra rows also carry finer tags from earlier work; do not invent new ones.
- The answer in brief, when there is one, is the next line: two spaces, then the text in underscores (`  _Сначала научиться служить, тогда вкус придёт сам._`). The layout shows it in italics under the question, search covers it, `top.py` carries it into the FAQ. One or two sentences, the lecturer's point as a plain statement, nothing he did not say; no line when he did not answer. The owner's own notes about an answer («См. семинар …», «Враджендра Кумар пр. в ответе рекомендует …») sit on this line too, in his wording.
- `vrajendra.md` from episode 196 down keeps a non-breaking space after one- and two-letter words, before ли/же/бы and before a dash. The newest episodes do not; follow the episode you are editing.

## Continuing a campaign

A campaign over a channel runs for days and is handed from lead to lead. Its state is in files, not in anyone's memory:

- `.work/<slug>/progress.json`: every recording of the listing with its status (`waiting` for captions, `tail` ready to scout, `scouting`, `written`, `empty`, `none` no question section, `nocaps`, `duplicate`). `S=… python3 -I .work/lectures/lec.py status <slug>` prints the counts. For `cccp.md` the lecture slug is `cccpl`.
- `.work/<slug>/unsure.txt`: every dropped row and judgement call, by batch.
- `.work/lectures/runbook.md`: one section per lecturer, written by the leads; its last «Next» or «Hand-over» line says where to go on, and the section lists the recordings to leave out and what is particular to the channel.
- The caption queue is in the scratch folder and does not survive it: `update.py caps <slug>` queues again whatever has no captions on disk.

## Campaigns under way (2026-11-30, 16:40)

What the owner has decided, and where each channel stands. Update this list when a campaign ends or a decision changes.

The owner, 2026-11-30: commit and push intermediate progress as the leads produce it, not only at the end. So each time a lead reports or a page has grown: run its checker, and when it prints `problems: 0`, regenerate `top.md` if rows were judged, stage the page and its `.work/<slug>/` by name, commit, push.

- **Бхакти Расаяна Сагара Свами**: the whole channel (about 2,500 lectures; three in four end with questions; about 49K scout tokens each). 112 recordings on the page. Second lead, done 20:45: 146 recordings, 759 questions on the page; every captioned recording has a decision (198 captions; 2026: 103 of 129 lectures end with questions, 4.0 rows each in June-July). tail.py missed 9 of 20 new 'none' (a lone asker with no invitation; «вопросы, пожелания, жалобы, предложения, замечания»; «если ещё какие-то вопросы остались»): the phrases are in the runbook. 2,378 of his recordings wait in the halted queue.
- **Даяван Свами** (135 recordings on the page at 16:40), **Мадана-мохан дас** (142): the owner asked for at least 100 of each and, on 2026-11-30 at 18:00, said to go on through the rest of both channels (Dayavan 1,229 recordings waiting, three in four with a question section, about 36K scout tokens each; Madana-mohan 1,154, about half, 42K each). Dayavan: run his tail.py with `--turns`; his third lead is waiting for captions. Madana-mohan: a fourth lead started 18:10 from the runbook's «Next». State at 20:10, both leads done: Dayavan 146 recordings, 449 questions; Madana-mohan 179 recordings, 569 questions. Every recording of either with captions on disk has a decision; the rest wait in the halted queue (Dayavan 715, Madana-mohan 685).
- **Ватсала дас**: asked for by the owner without a number. 20 recordings on the page, 165 questions: every recording titled as Q&A, and 3 lectures. His lectures rarely end with questions (3 of the first 35), and tail.py's `turns` rule is wrong on him (the `>>` marks are the hall answering his own questions in class: 5 of 7 tails false), so the lead reads every tail before scouting it. Captions for the other 690 recordings are in the queue; a second lead when about 150 have arrived.
- **Лакшми Нараяна прабху**: a pilot, finished 2026-11-30 16:30; the page is published with 8 recordings, 33 questions. Recordings of 1999-2005 on a followers' archive channel; the hall had no microphone, so his answers survive without the question (28 of 38 in the lecture tails) and rows come mostly where he reads notes aloud. The first lead's estimate for the other 513 recordings: about 100 rows for about 3.4M scout tokens, and a lead reading every lecture that tail.py calls 'none' (it missed the question period in 9 of 22). The owner, 2026-11-30 18:00: go on at that yield. His caption jobs are back in their places in the queue; a second lead started 18:45 with 48 new captions; the 11 recordings titled as courses, seminars or a talk in a small circle were moved to the front of the queue, since notes read aloud are where his rows come from. Second lead, done 19:15: 11 recordings, 76 questions on the page. All 42 new rows from courses came from two recordings where he reads notes aloud («День 4 часть 2» 36, «День 2» 6); ten lecture tails in old captions gave nothing, not one asker is heard. So scout only public lectures and courses for newcomers: 37 of them were moved to the front of the queue (ids in the runbook's «Next»); the 141 Gita lectures are not worth scouting. A third lead when those captions are on disk. Third lead, done 20:35: 19 recordings, 170 questions. Of the 37 public lectures, 8 had notes read aloud or audible askers and gave 94 rows at 3.7K scout tokens a row; 2 were halves of a recording already written; 26 were read and left (reasons in `hand.json`). Nothing captioned is left to scout. Of the 378 still unfetched, only the 65 course titles (mostly «Лекции в Академии») are worth fetching, and then scouting only where notes are read aloud; the 136 Gita and Bhagavatam lectures are not. `lec.py` gained an optional hand-set end `to` for a notes stretch inside a talk.
- **Радха Говинда дас**: asked for by the owner on 2026-11-30 (Враджендра Кумар recommends him in выпуски 67 and 111); second line on the main page. 161 recordings of 20 minutes or more, captions queued; 13 recordings on the page, 166 questions (16:40), the first lead is waiting for captions. First lead done at 19:50: 28 recordings, 272 questions on the page; every recording with captions on disk has a decision. 45 of the 79 fetched have no Russian captions (152 hours, among them 14 Гопалатапани seminars and both long Q&A sessions): Whisper, when the worker runs again (ids in the runbook's section). The other 82 were never fetched. His 2024 series reach the captions through an interpreter's Russian. Profile fields (aka, site, support) are not filled.
- **Сарвагья дас, Бриджабаси дас**: asked for by the owner on 2026-11-30 13:05 (Враджендра Кумар names both in выпуск 111); second line on the main page. Sarvagya: 1,739 recordings of 20 minutes or more (48 titled as Q&A); 160 caption jobs queued, the other 1,579 not yet (`update.py caps sarvagya`). Brijabasi: 99 recordings, all queued; a third of the first twelve have no Russian captions (perhaps Ukrainian: audio and Whisper with `ASR_LANG=ru,uk`). First leads started 13:35. State at 18:45: Sarvagya 71 recordings, 471 questions, his first lead still working. Brijabasi published at 29 recordings, 73 questions; his first lead is done (questions come at the end, in the first minutes, inside seminars and after each lecture of four 11-hour compilations: see the runbook). His 36 recordings without captions (44 hours) are queued as audio; `ASR_LANG=ru,uk .work/lectures/asr-loop.sh brijabasi` is transcribing them as they arrive. A second lead when the transcripts are there. Sarvagya at 19:05: his first lead is done, 109 recordings and 611 questions on the page (124 scouted, 54K scout tokens each). In his Q&A-titled sessions and long classes a quarter of the questions come before tail.py's start: send those whole. The lead trimmed a third of the answers it read for clauses the captions do not carry, and read only samples of batches 4 and 5: the unread rows are not verified. His other 1,579 recordings are not queued (`update.py caps sarvagya`): the owner has not said how far to go.
- **Ади Пуруша прабху**: asked for the same day. 57 lectures on the Dnipro temple's channel, none with captions, so audio and Whisper (`ASR_LANG=ru,uk`, `$S/adi/asr-loop.sh`). 2016-2018 in Russian, 2021 in Ukrainian; the owner decided rows from Ukrainian are written in Russian, translated. First lead, 14:20: 13 recordings scouted, 18 rows on a page of 9 sections, every row read beside the transcript. Whisper loses the hall: 20 of 43 questions had no audible asker and were dropped (lifting the quiet audio was tried and does not help). Projection 60-80 rows in all. `adi.md` is not published until it has about 30 rows; 43 audio jobs are still in the queue, then a second lead (the runbook's section says where). Published 2026-11-30 18:25 at 9 recordings, 18 questions, when the owner asked for his picture: `adi.jpg` is a frame of the temple's recording of 30 May 2021 (no published portrait was found; newmayapur.org.ua shows him only from behind), credited in `photo`; `note:` in the front matter tells the reader which lectures are in Ukrainian.
- **Бхакти Вигьяна Госвами**: the whole channel, newest first; done back to mid-2020 (149 recordings). About one lecture in three ends with questions.
- **Чайтанья Чандра Чаран прабху's lectures**: the whole channel; done back to early 2025 (350 lectures). Five lectures lost their first question to a late start (listed in the runbook's cccpl section).
- **Шрила Прабхупада**: finished 2026-11-30. All five of his books of conversations that ahakimov.com has in Russian are on the page (37 бесед, 531 rows): «Совершенные вопросы, совершенные ответы», «Наука самоосознания», «Жизнь происходит из жизни», «Путешествие вглубь себя», «В поисках просветления». Chapters that are lectures or essays carry no rows. `python3 -I .work/prabhupada/check.py <src> [book]` proves each book; the pages are fetched once into `<src>/<book>/<n>.html` (`text.py`).
- **Questions without an answer** (the owner, 2026-11-30: fill the gaps with short answers). A second pass (`.work/answers/batch.py gaps`, `prep --gaps`, `brief-gaps.md`: no minimum length, a null must name its kind) went over all 305 such rows of thirteen pages and filled 72, 29 of them shorter than 80 characters; every kept answer was read beside the captions by the lead. 233 stay empty and are listed with their reason in `.work/answers/gaps.tsv`: he gave no answer (73), someone else answered (84), the captions cannot be read or are cut (68), the reader's doubt (8). No line is written for a non-answer: whether such rows should say so is the owner's decision. The 84 answered by someone else are mostly on `cccp.md`, in panel sessions (ImRKLyOxpJo, A9LTTiwhAe4, a-GTja5gmgU, wAAlSOfr7ok, Idv_0yi-Y5g, 8SZG6LPShDM): by the rule of the lecture pages they would not be rows of his page at all; not removed, the owner decides. The unreadable ones need audio and Whisper (the worker is stopped). `prabhupada.md`'s 6 are left: his answers are verbatim.
- **FAQ**: built for precision; about 10,000 candidate pairs are unread, so counts are lower bounds (`python3 .work/top.py new` lists candidates). Judged up to 2026-11-30 20:30: 7,185 verdicts, every recording then on the published pages and all five of Srila Prabhupada's books (87 of his rows under 32 questions). A page joins `PAGES` in `top.py` only when it is published: from 13:40 to 16:45 the live FAQ cited one row of the unpublished `adi.md`.
- **The worker is stopped (2026-11-30 19:39):** YouTube asked it to confirm it is not a bot, after about 2,860 requests that day at one every 18-24 seconds. It has not been restarted: that is the owner's decision (when, and at what pace). 6,732 jobs wait in the scratch queue: 12 audio for Adi Purusha, 36 audio for Brijabasi, then captions for bvg 709, dayavan 715, lakshmi 378, the cccp lectures 1,086, madana 685, radha 82, sagara 2,378, vatsala 651. The leads were told to finish from the captions on disk and hand over. If the scratch folder is gone: `update.py list`, the worker, `update.py caps <slug>`.

## The YouTube worker

One process, ever: `python3 -I .work/lectures/yt-worker.py $S/yt` (copy it to `$S/yt/worker.py` if you change it). It serves `$S/yt/queue/*.job` in name order, one request every 18-24 seconds, pauses on HTTP 429, and stops for good when YouTube asks to confirm it is not a bot (`$S/yt/STOP`). Then stop everything and tell the owner: no cookies, no logged-in browser, no proxies, no other front-ends. `touch $S/yt/QUIT` stops it between jobs. Job kinds: `list`, `caps` (the original Russian track only, `ru-orig`; a machine-translated `ru` is answered with 429), `audio`, `json` (a channel's own record: title, followers, picture). Nobody else calls yt-dlp.

## A new episode of Vrajendra's show

The page is his official list (`vrajendra.ru/youtube` redirects to it), kept by the owner. His show is numbered: «Выпуск N», newest on top. For a new episode:

1. Captions through the worker into `$S/vraj/subs`.
2. He reads each question aloud («Далее Инга спрашивает…») and then answers. Write the section by hand or with one scout per episode: the time he starts reading, the asker's name as he says it, the question condensed in the asker's voice, 1 to 3 tags from `.work/tags.md`. A name goes in only when it is clear in the captions and, where they garble it, confirmed by a second recognizer (Whisper on a 20-second clip); otherwise leave the row unnamed.
3. Put the section on top of `vrajendra.md` in the row format, the date after the heading link.
4. Answers: `.work/answers/batch.py` (`prep N vraj <id>`, one scout, `check`, read the flags, `apply`).

Episodes 210-212 were written this way on 2026-11-28. There is no one-command generator for this page.

To audit the page for questions that were skipped: `python3 -I .work/answers/missing.py $S` lists the places where he announces a question («Далее Инга спрашивает…») and no row of the episode is near or carries its words. On 2026-11-30 it found twelve, all added. It sees only announcements made in those words, and most of what it prints is his own narration: read each one.

The page must hold every numbered episode: compare the highest number with the count of sections. On 2026-11-30 the count was one short: episode 189 had been written over when 190 was added (2026-01-03). It was restored from history in the owner's wording, with its date, tags and answers.

## A new lecturer

1. Find his own channel (an official one, not re-uploads) and add him to `.work/sources.json`.
2. `update.py list <slug>`, then the worker, then `update.py new <slug>`.
3. `.work/<slug>/lecturer.json`: who he is, how he is addressed, `"listing": "yt/lists/<slug>.tsv"`, `strip` patterns that turn a title into a heading (no date, no his name), and the page's front matter (`title`, `author`, `avatar`, `youtube`, `site`). Copy one from `.work/bvg/` or `.work/sadhu/`.
4. His profile in the front matter: `aka` (civil name, only when a public source gives it), `site`, `support` (a page of his own that says how to give; the layout shows «Поддержать»), `ask` (where to send a question). Take them from his own site, channel description or video descriptions, open each link before adding it, and note the source in `.work/sources.json`. Civil names, looked for on 2026-11-30 at the owner's request: Бриджабаси дас is Константин Перун (the heading of veda.co.ua/avtors/bridjabasi-das; the same site lists «Мадана Мохан дас (Максим Осипов)»). None was found for Сарвагья дас (krishna.ru's encyclopedia, vl108.ru, bhakti-space.ru and gbc.iskcon.org/ministries give none), Радха Говинда дас (vedic-culture.in.ua gives none; one page that could not be opened, yester.pl, is said to name him: not used) or Ади Пуруша дас.
5. A picture `<slug>.jpg`, 320 px square: the channel's own picture (a `json` job gives its address). A picture under a licence that asks for credit gets `photo:` and `photo_url:` in the front matter; the layout links it.
6. `since:` in the front matter: the year of his first initiation, by which the main page orders each line of lecturers, the senior first (the owner, 2026-11-30: by seniority, not by number of questions). Where no source gives that year, the year he came to the devotees stands in, and the page moves when the initiation year is found. As of 2026-11-30: Бхакти Вигьяна Госвами 1983 and Чайтанья Чандра Чаран 1987 (ru.wikipedia; the English article says 1988 for the second), Враджендра Кумар 1990 (vrajendra.ru/about: 5 August 1990), Бхакти Расаяна Сагара Свами 1991 and Мадана-мохан 1996 (sadhu-sanga.ru), Радха Говинда 1993 (vedic-culture.in.ua), Ватсала 1994 (vasudeva.ru: began in 1993, initiated «через год»), Бриджабаси 2004 (vparampare.ru, seen only in a search summary). A year of coming, not of initiation: Бхактиведанта Садху Свами 1991 (krishna.ru's encyclopedia), Даяван Свами 1994 (sadhu-sanga.ru), Сарвагья 1995 (gbc.iskcon.org/ministries). No year found, so listed last: Лакшми Нараяна, Ади Пуруша.
6. Run the cycle. Before the first lecture batch read `tail.py`'s verdict beside five or six of his recordings: where the questions begin differs from channel to channel.

## What it costs

Measured on 2026-11-29/30 with Sonnet scouts and Opus leads: a lecture's ending 20-50K scout tokens, a whole Q&A recording about 60K, an episode of Vrajendra's show about 100K for answers alone; a lead uses about 300K Opus tokens for 40-70 recordings and then hands over. Captions arrive at about 170 an hour for all channels together. Tell the owner the projected total before a campaign over a whole channel.

## Rules that were learned the hard way

- An answer line states his point and nothing he did not say. What is about himself (what he knows, has seen, practises, believes) stays his, in the third person without a pronoun; never turn «не знаю» into «неизвестно», an opinion into a fact, a joke into a rule.
- A question is the asker's words. Drop a row whose question was reconstructed from the answer, and a row where nothing shows that he is the one answering (panels, co-presenters, hosts).
- No personal names from one recognizer alone. No em-dash in new text; the ` — ` after a time label is the row format.
- Never improve the owner's wording. A plain data error (a duplicated row, a link that disagrees with its label) may be fixed and reported.
- YouTube: on 2026-11-28, after about 90 caption downloads, 90 audio starts and 500 clip fetches inside an hour, it began answering with "Sign in to confirm you're not a bot". Hence one worker and its pace. The default audio track of recent videos is an automatic English dub: ask for the original (`-f 'worstaudio[language=ru]/worstaudio'`, as the `audio` job does). Captions from before about 2021 are lowercase, unpunctuated and garble names («она спрашивает» was «Анна спрашивает» about 30 times); row times in old episodes can be off by minutes, so match a row to the captions by its words first.
- Whisper: `mlx-community/whisper-large-v3-turbo` with `mlx-whisper` in a Python 3.12 venv (`uv venv --python 3.12`, `uv pip install mlx-whisper`), Apple hardware only. It keeps the lecturer's words but loses or garbles many askers' turns. `asr.py` writes Russian unless `ASR_LANG` says otherwise: a Ukrainian lecture forced into Russian comes out as garbage that looks like Russian, so for a channel outside Russia run it with `ASR_LANG=ru,uk`.
- A cloud session could not reach `youtube.com` at all on 2026-11-29 (the environment's proxy refused the host), so this work has only been run on the owner's machine.
- The browser tool (Playwright MCP) hung twice for half an hour; the scripts in `.work/perf/` drive a headless browser directly.
- Leads take batches in turn on separate files; at most 20 subagents at once in a session; every subagent gets its model named (`sonnet` scouts, `opus` leads), never lower.
