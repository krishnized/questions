#!/bin/zsh
# asr-loop.sh <slug> ...   Whisper for the recordings that have no captions.
# Transcribes every audio file the worker has fetched into $S/<slug>/audio that has no transcript of Whisper's in $S/<slug>/subs
# (a file of YouTube captions under the same name is replaced: its audio was asked for because they would not do), and goes on
# until the queue holds no audio job for these slugs. Run from the repository root with S exported, in the background.
# ASR_LANG is passed to asr.py (`ru,uk` chooses by ear). One line per recording goes to $S/<slug>/asr.log.
R=$PWD
while :; do
  left=0
  for slug in "$@"; do left=$((left + $(grep -rlF "\"$S/$slug/audio\"" $S/yt/queue | wc -l))); done
  for slug in "$@"; do
    mkdir -p $S/$slug/audio $S/$slug/subs
    for f in $(ls $S/$slug/audio | grep -v -E '\.(part|ytdl|wav|log)$|\.temp\.'); do
      v=${f%%.*}
      # audio was fetched because the captions were missing or too poor: only a transcript of Whisper's own counts as done,
      # and the text cut from the old captions goes with them
      head -c 300 $S/$slug/subs/$v.ru-orig.json3 2>/dev/null | grep -q '"source": "mlx-whisper' && continue
      HF_HUB_OFFLINE=1 $S/asr/.venv/bin/python $R/.work/lectures/asr.py $S/$slug/audio $S/$slug/subs $v 2>&1 | grep -E "^$v|Error|Traceback" >> $S/$slug/asr.log
      rm -f $S/$slug/tx2/$v.txt
    done
  done
  [ $left -eq 0 ] && break          # counted before the pass: every job was served, so the pass saw every file
  sleep 30
done
for slug in "$@"; do echo "$slug: $(ls $S/$slug/subs | grep -c json3) transcripts and captions, $(grep -c . $S/$slug/asr.log 2>/dev/null) lines in asr.log"; done
