"""Row parser shared by prep and apply: a question row = head (time link, separator, optional _name_:) + text + tail (tags, spaces)."""
import re
ROW = re.compile(r'^(\* \[[^\]]*\]\([^)]*\)\s*(?:[—–−-]\s*)?(?:_[^_\n]*_\s*:\s*)?)(.*?)((?:\s*\[#[^\]]*\]\(#[^)]*\))*\s*)$')
vis = lambda s: re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)          # text as shown: links reduced to their labels
def parse(line):
    m = ROW.match(line)
    return m.groups() if m else None
