# Runbook: CCCP Task B, batch 6 onward

S = /private/tmp/claude-501/-Users-div-projects--krishnized-questions/1ab19f00-ed2c-4aef-be08-f4b9275be76b/scratchpad, C = $S/cccp, R = the repo.
The scratchpad is temporary. The scripts this runbook uses are saved in `.work/cccp/bin/` (with `brief2.md` and the coordinator's checker as `verify-check.py`) and the event list in `.work/cccp/events.json`: if `$C` is gone, recreate it, copy them to `$C/bin/`, `$C/brief2.md`, `$C/verify/check.py` and `$C/events.json`, and fetch captions again.
State: `.work/cccp/progress.json` (`next`: batch 6 = events 75-89 of `$C/events.json`), `rows/<id>.json`, `unsure.txt`.

## One batch (N, first event index I, count 15)
1. Backup: `cp $R/cccp.md $C/cccp.before-BN.md; cp $R/.work/cccp/progress.json $C/progress.before-BN.json`.
2. Captions: the only YouTube worker is `rm -f $C/q/QUIT; nohup python3 -I $C/bin/fetchd.py $C &`. It works through events.json newest first, ru-orig only (stream, then its ЗАПИСЬ copy), writes `$C/subs/<id>.ru-orig.json3` and `subs/meta.tsv`, and logs to `subs/fetchd.log` (NOCAPS, 429, BOT-CHECK). Clip jobs in `$C/q/*.job` are served first. Stop it with `touch $C/q/QUIT`. If `q/STOP` exists (bot check), stop everything.
3. Prepare: `python3 -I $C/bin/prep.py $C $R N I 15`. It picks captions (stream, else alt), skips NOCAPS and same-date duplicates (over 50% shared text) into `progress.skipped`, and builds `$C/scout/<id>.txt` (brief2.md + tags + compact transcript from tx2.py). It adds recordings to progress.json with status `scouting`, `batch` N and a drafted heading. Read the printed headings and fix bad ones in progress.json by hand.
4. Scouts: one Agent per recording, parallel, `model: 'sonnet'`, `subagent_type: general-purpose`, prompt exactly: "Make exactly one Read call: file_path $C/scout/<id>.txt with allow_large: true. Follow the instructions at the top of that file. Then make exactly one Write call to $C/out2/<id>.json. No other tool calls. Reply with one line: rows, dropped." Copy each result's `subagent_tokens` into `$C/bedits/tokens-bN.json` ({id: n}) at once.
5. Validate: `python3 -I $C/bin/check2.py $C $R N` writes `$C/checked2/<id>.json` and prints flags (t, q length, ?, em-dash, tags, ctx against the captions, name near name_t, low key words, "answer words").
6. Review: `python3 -I $C/bin/win2.py $C <id> <a> <b> ...` on every "answer words" or "keywords 0.0x" row, plus one or two sample rows per recording. Look above all for words taken from his answer; rewrite from the asker's words, or drop.
7. Names: per recording at most 3 spans, about 20 s around name_t, as one job: `{"vid": id, "spans": [[a, b], ...]}` saved to `$C/q/bN-<id>.job`. Wait until they reach `q/done/`, then `HF_HUB_OFFLINE=1 $S/asr/.venv/bin/python -I $C/bin/asr3.py $C 'bN-*'` (Whisper next to the captions). Accept only when both recognizers give the same name. An unstressed-vowel difference is fine; if the surnames differ, use the first name only. Reject names from a host's queue list, names inferred from call order, and anything garbled.
8. Edits: write `$C/bedits/acc-bN.json` = {"accept": [[id, sec, why]], "rows": {id: {sec: {"q"|"ctx"|"name"|"drop": ...}}}, "notes": [...]}, then `python3 -I $C/bin/autoedit.py $C N $C/bedits/acc-bN.json $C/bedits/bN.json`. That sets ctx to null where it failed the caption check (keeping «Записка» on read rows) and rejects every name not accepted.
9. Finish: `python3 -I $C/bin/finalize.py $C $R N $C/bedits/bN.json`. It writes rows/<id>.json, sets progress status `written`/`empty` with counts and tokens, and appends the batch's drops and name verdicts to unsure.txt. Then `python3 -I $C/bin/md.py $R` (in place, keeps existing headings) and `python3 -I $C/verify/check.py $R $S`, which must print `problems: 0`. Update `progress.next`.
10. At the very end: `cd $R && bundle exec jekyll build -d $S/site --disable-disk-cache`.

## Do not use
- `bin/render.py`: it rebuilds cccp.md from git HEAD and wipes the coordinator's headings and front matter.
- `bin/subs.sh`, `bin/subs2.sh`, `bin/clips.sh`: second workers, and they request `ru`.
- `bin/asr.py`, `bin/asr_sub.py`, `bin/check.py`, `bin/ctx.py`, `bin/revise.py`: pilot or Task A only.
- `$S/bin/`: the other lecturer.
- `bin/j3.py` is a library, not a step.

## Pitfalls
- A video without ru-orig has only a machine-translated `ru`, and YouTube answers it with HTTP 429. fetchd.py never asks for `ru`, and on any 429 it pauses 10 min and widens the gap to 30-40 s. These videos are skipped and listed.
- ЗАПИСЬ copies: events.json pairs each with the longest same-date stream as `alt`. The progress `id` is whichever one had captions (13/04/2024 used the ЗАПИСЬ copy). "ЧАСТЬ N" parts are separate recordings.
- Some recordings have no audience question (a mid-answer fragment, a farewell, a lecture). finalize marks them `empty` and md.py writes no section.
- Headings I set by hand: «Служение садху и святым местам»; "Вриндаван Парк, Казахстан, часть 1"; "день N" lowercase; "Вриндаван парк" becomes "Вриндаван Парк". VkMhEPUS4EA has no date in its title (prep uses its upload date from meta.tsv) and needs a heading by hand.
- Rows put to and answered by someone else (a hostess, a co-host): drop and list.
- check2's "answer words" is noisy on long preambles. Check the window before rewriting.
- Scouts sometimes add a context inferred from the question ("Мама…" from "my son"); autoedit nulls these.

## What ate context
- 15 Agent calls per batch plus 15 hand-back messages. Ask for one-line replies only.
- Printing whole checked files or full Whisper output. Pipe through `cut -c1-200` and print flagged rows only.
- Reading long transcript windows. Keep them to 40-60 s, at 260 characters per line.

## Recordings without captions (Whisper)
Batch 11 (2026-11-29) ran the 7 recordings that had no `ru-orig`: 26 rows from 6 recordings, 20 drops, q-OcYuqdZyg empty, 461K scout tokens.
- Input: the owner's mlx-whisper large-v3-turbo transcripts as `$C/subs/<id>.ru-orig.json3` in the caption shape, with a top-level `"source"` naming Whisper. tx2.py, check2.py, win2.py and verify/check.py read them unchanged.
- Prepare: remove the ids from `progress.skipped` (prep skips known ids), write the events to `$C/events-bN.json` in events.json order, copy `bin/whisper.md` to `$C/whisper.md`, then `prep.py $C $R N 0 <count> $C/events-bN.json` (the optional sixth argument; events.json stays untouched). prep sees the `source` key, marks the recording `"source": "whisper"` and puts whisper.md after the scout file's header: no speaker marks, judge the speaker from content, drop as "speaker unclear" when in doubt, Whisper's invented filler is noise.
- Skip steps 2 and 7. Names: one recognizer only, so `"accept": []`; after autoedit, replace the name reasons in `bN.json` (autoedit's text assumes captions plus a clip).
- Review every row beside the transcript, not a sample: check2 tests ctx and words against the Whisper text only, and without `>>` its flags do not catch his words in a row.

What went wrong:
- Whisper keeps his words but loses or garbles many askers' turns: 18 of the 20 drops are such a turn or an unclear speaker, the other 2 are recordings that open mid-answer. Expect fewer rows per hour than from captions.
- Scouts still put his words into rows: an opening question that was his (m5bg5KqAmmI 3720), an ask taken from his answer (m5bg5KqAmmI 2742), and a continuation that may be his (m5bg5KqAmmI 4553). The lead rewrote or dropped 8 of 28 rows.
- tx2.py's kirtan collapse misses Whisper's spellings («Рамы», «Ари», «Аре Krishna») and its credit lines («Субтитры создавал DimaTorzok», «Редактор субтитров А. Семкин»): by a rough count 13-30% of the characters in six of the seven transcripts is filler, left in and covered by whisper.md. Five recordings have no speech before minute 22 to 81, taken as kirtan without listening.

After the batch the coordinator read seven rows beside the Whisper text and dropped one more (m5bg5KqAmmI 1:00:04, its question was inferred from garbled words): 25 rows remain, 21 drops.
