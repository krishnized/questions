"""wnote.py N [--zoom]: after `lec.py prep radha N`, put the Whisper paragraph into batch N's scout files (lec.py's brief.md is shared
and says nothing of Whisper). --zoom adds the line for his English Zoom seminars with a Russian interpreter (Гопалатапани 2025-2026).
Run only on a batch of Whisper transcripts; running it twice changes nothing."""
import glob, os, sys
N, zoom = sys.argv[1], '--zoom' in sys.argv
W = ("\n\nThe recordings below are not YouTube captions but Whisper transcripts made from the audio: punctuated, no `>>` marks, and over silence, "
     "music or crosstalk Whisper invents text (one word or line repeated many times, «Субтитры …», «Продолжение следует», «Добавляйте субтитры», "
     "«Спасибо за просмотр»). No row and no answer may rest on such text: only on speech that reads as speech.")
Z = (" He speaks English on these Zoom seminars and a woman interpreter gives his words in Russian; English sentences, his or an asker's, may stand "
     "beside her Russian. He calls the askers by name from a list (no names in rows).")
for f in sorted(glob.glob(f"{os.environ['S']}/radha/scout/b{N}-*.txt")):
    s = open(f, encoding='utf-8').read(); k = s.index('often they have none.') + len('often they have none.')
    if 'Whisper transcripts' in s[:6000]: continue
    open(f, 'w', encoding='utf-8').write(s[:k] + W + (Z if zoom else '') + s[k:]); print(os.path.basename(f))
