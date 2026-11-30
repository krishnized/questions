#!/bin/sh
# One paced worker: full low-bitrate audio of the seven recordings without Russian captions. Stops on a bot check or 429.
C="$1"; cd "$C/audio7" || exit 1
for v in 2cqwgtTaFmc VbVv5T7N_EQ q-OcYuqdZyg m5bg5KqAmmI 0qt9xT6z0bI dPJET640xlo BrfdUtzrGGk; do
  ls "$v".* >/dev/null 2>&1 && { echo "have $v"; continue; }
  yt-dlp --no-warnings -f 'worstaudio[language=ru]/worstaudio' -o '%(id)s.%(ext)s' "https://www.youtube.com/watch?v=$v" > "$v.log" 2>&1
  if grep -qiE 'not a bot|HTTP Error 429' "$v.log"; then echo "STOP $v: $(tail -1 "$v.log")"; exit 2; fi
  ls "$v".* | grep -v '\.log$' >/dev/null 2>&1 && echo "ok $v $(du -h "$v".* | grep -v log | cut -f1)" || echo "FAIL $v: $(tail -1 "$v.log" | cut -c1-200)"
  sleep $((18 + RANDOM % 6))
done
echo done
