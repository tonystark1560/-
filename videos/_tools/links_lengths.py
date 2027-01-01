"""Put the real length of every video into channels/LINKS.md (run after a re-render)."""
import re, subprocess

P = "/home/user/-/channels/LINKS.md"


def row(m):
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/home/user/-/" + m[3]], capture_output=True, text=True, check=True).stdout
    return f"| {round(float(d))} с |{m[2]}{m[3]})"


s = open(P).read()
t = re.sub(r"\| (\d+) с \|( \[скачать\]\(https://github\.com/tonystark1560/-/raw/claude/youtube-channels/)([^)]+)\)", row, s)
open(P, "w").write(t)
print(sum(a != b for a, b in zip(s.split("\n"), t.split("\n"))), "rows changed")
