"""Edit FSX's config file (fsx.CFG or fsx_se.CFG) in place (CRLF ini; keeps everything else as it is).

  python3 -I fsxcfg.py FILE set SECTION KEY VALUE   set KEY=VALUE in [SECTION] (adds the section or key if missing)
  python3 -I fsxcfg.py FILE unset SECTION KEY       remove KEY from [SECTION] (and the section if that empties it)
  python3 -I fsxcfg.py FILE trust PREFIX            set every [Trusted] entry starting with PREFIX to 1
                                                     (FSX's "trust this add-on?" prompt can be dismissed unseen in Wine)
  python3 -I fsxcfg.py FILE offscreen               remove [MAIN] Location (the saved window position) if it is
                                                     off every screen (winemac-offscreen-clamp.diff has the story)
"""
import os
import sys


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding='latin-1', newline='') as f:
        return f.read().replace('\r\n', '\n').split('\n')


def save(path, lines):
    while lines and lines[-1] == '':
        lines.pop()
    with open(path, 'w', encoding='latin-1', newline='') as f:
        f.write('\r\n'.join(lines) + '\r\n')


def section_range(lines, name):
    """(start, end) of [name]'s body, or None"""
    start = None
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith('[') and s.endswith(']'):
            if start is not None:
                return start, i
            if s[1:-1].lower() == name.lower():
                start = i + 1
    return (start, len(lines)) if start is not None else None


def set_key(lines, section, key, value):
    r = section_range(lines, section)
    if r is None:
        while lines and lines[-1] == '':
            lines.pop()
        lines += ['[%s]' % section, '%s=%s' % (key, value)]
        return
    start, end = r
    for i in range(start, end):
        if lines[i].split('=', 1)[0].strip().lower() == key.lower():
            lines[i] = '%s=%s' % (key, value)
            return
    while end > start and lines[end - 1].strip() == '':
        end -= 1
    lines.insert(end, '%s=%s' % (key, value))


def unset_key(lines, section, key):
    r = section_range(lines, section)
    if r is None:
        return False
    start, end = r
    for i in range(start, end):
        if lines[i].split('=', 1)[0].strip().lower() == key.lower():
            del lines[i]
            if not any(l.strip() for l in lines[start:end - 1]):
                del lines[start - 1:end - 1]   # the section header and any blank lines left in it
            return True
    return False


# No display arrangement reaches this far; FSX saved positions like 14484,16760 before winemac-offscreen-clamp.diff
OFFSCREEN = 10000


def drop_offscreen_location(lines):
    r = section_range(lines, 'MAIN')
    if r:
        for i in range(*r):
            k, _, v = lines[i].partition('=')
            if k.strip().lower() == 'location':
                try:
                    coords = [int(c) for c in v.split(',')[:4]]
                except ValueError:
                    return False
                if any(abs(c) >= OFFSCREEN for c in coords):
                    del lines[i]
                    return True
                return False
    return False


def trust(lines, prefix):
    r = section_range(lines, 'Trusted')
    n = 0
    if r:
        for i in range(*r):
            k = lines[i].split('=', 1)[0]
            if '=' in lines[i] and os.path.basename(k.replace('\\', '/')).lower().startswith(prefix.lower()):
                lines[i] = k + '=1'
                n += 1
    return n


def main(argv):
    if len(argv) >= 6 and argv[2] == 'set':
        lines = load(argv[1])
        set_key(lines, argv[3], argv[4], argv[5])
        save(argv[1], lines)
    elif len(argv) == 5 and argv[2] == 'unset':
        lines = load(argv[1])
        if unset_key(lines, argv[3], argv[4]):
            save(argv[1], lines)
    elif len(argv) == 4 and argv[2] == 'trust':
        lines = load(argv[1])
        if trust(lines, argv[3]):
            save(argv[1], lines)
    elif len(argv) == 3 and argv[2] == 'offscreen':
        lines = load(argv[1])
        if drop_offscreen_location(lines):
            print('%s: removed an off-screen window position' % os.path.basename(argv[1]))
            save(argv[1], lines)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
