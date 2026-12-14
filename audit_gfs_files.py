"""Failure audit: walk the GRIB2 messages inside archive files, without any server or index.

A GRIB2 message starts with 'GRIB', states its own total length in bytes 9-16, and ends with '7777'.
For each file this reports how many complete messages exist, where the chain breaks, and whether a
complete 2 m temperature message (discipline 0, category 0, parameter 0, surface type 103, 2 m) is
present. Read-only. Standard library only.

  python audit_gfs_files.py FILE [FILE ...]
"""
import csv
import mmap
import re
import sys
from pathlib import Path


def is_t2m(msg, discipline):
    """True if any field in this complete message is 2 m temperature."""
    pos = 16
    while pos < len(msg) - 4:
        n = int.from_bytes(msg[pos:pos + 4], "big")
        if n < 5:
            raise ValueError(f"bad section length {n} at {pos}")
        if msg[pos + 4] == 4:  # product definition section
            cat, par, surf, scale = msg[pos + 9], msg[pos + 10], msg[pos + 22], msg[pos + 23]
            value = int.from_bytes(msg[pos + 24:pos + 28], "big")
            # GRIB2 scale factors are sign-and-magnitude
            scale = -(scale & 0x7F) if scale & 0x80 else scale
            if (discipline, cat, par, surf) == (0, 0, 0, 103) and value / 10 ** scale == 2:
                return True
        pos += n
    return False


def audit(path):
    size = path.stat().st_size
    with open(path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        pos, n, gaps, t2m, problem = 0, 0, [], [], ""
        while pos < size:
            if m[pos:pos + 4] != b"GRIB":
                # Find the next credible header: 'GRIB', edition 2, whose stated end is '7777'.
                nxt = -1
                for hit in re.compile(rb"GRIB...\x02", re.S).finditer(m, pos):
                    s = hit.start()
                    length = int.from_bytes(m[s + 8:s + 16], "big")
                    if m[s + 7] == 2 and s + length <= size and m[s + length - 4:s + length] == b"7777":
                        nxt = s
                        break
                end = nxt if nxt >= 0 else size
                zero = m[pos:end].count(0)
                gaps.append(f"{pos}-{end} ({end - pos} bytes, {100 * zero / (end - pos):.1f}% zero)")
                if nxt < 0:
                    break
                pos = nxt
            length = int.from_bytes(m[pos + 8:pos + 16], "big")
            if pos + length > size:
                problem = f"last message at {pos} needs {length} bytes, only {size - pos} present"
                break
            if m[pos + length - 4:pos + length] != b"7777":
                problem += f"message at {pos} (length {length}) has no end marker; "
                gaps.append(f"damaged message at {pos}")
                pos += 4
                continue
            n += 1
            if is_t2m(m[pos:pos + length], m[pos + 6]):
                t2m.append((n, pos, length))
            pos += length
    return {"file": path.name, "bytes": size, "complete_messages": n,
            "t2m_complete": bool(t2m), "t2m_message_offset_length": t2m,
            "unreadable_ranges": "; ".join(gaps[:5]), "n_unreadable_ranges": len(gaps),
            "structure_problem": problem or "none"}


if __name__ == "__main__":
    rows = [audit(Path(p)) for p in sys.argv[1:]]
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
