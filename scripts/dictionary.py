"""Write data/leptospirosis_dictionary.csv from the study's SPSS file.

The published SPSS file (source/Leptospirosis clinical data.sav) carries, for each variable, the label the study gave
it and the labels of its codes. The CSV holds the same 1,734 rows and the same variables, by their long names. This
script reads those labels, in plain Python with nothing to install, and writes one row per column of the CSV, in the
CSV's order:

    variable     the column, as the CSV spells it
    label        the study's label for it, from the SPSS file
    description  its codes and their labels, from the SPSS file; empty where it has none
    source       where the row came from

Run from the repository, with Python's isolated mode:

    python3 -I scripts/dictionary.py

Nothing is written into the label or description that the SPSS file does not say.
"""
import csv
import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[0]).resolve().parent.parent
SAV = ROOT / 'source' / 'Leptospirosis clinical data.sav'
CSV = ROOT / 'data' / 'leptospirosis_clinical_data.csv'
OUT = ROOT / 'data' / 'leptospirosis_dictionary.csv'
SOURCE = 'The study\'s SPSS file, Mendeley Data doi:10.17632/zmxmp42g9p.4'


def read_sav(path):
    """The variables of a little-endian SPSS system file: short name, label, long name and value labels."""
    f = path.read_bytes()
    if f[:4] != b'$FL2':
        raise SystemExit(f'{path} is not an SPSS system file')
    encoding = 'latin-1'
    p = 176
    variables = []          # one entry per 8-byte slot; None for the continuation of a long string
    value_labels = {}       # short name -> [(code, label)]
    long_names = {}
    while True:
        rt, = struct.unpack_from('<i', f, p)
        if rt == 2:
            typ, has_label, n_missing, _, _ = struct.unpack_from('<iiiii', f, p + 4)
            short = f[p + 24:p + 32].decode('latin-1').rstrip()
            p += 32
            label = ''
            if has_label:
                n, = struct.unpack_from('<i', f, p)
                label = f[p + 4:p + 4 + n]
                p += 4 + ((n + 3) // 4) * 4
            p += 8 * abs(n_missing)
            variables.append(None if typ == -1 else {'short': short, 'label': label})
        elif rt == 3:
            n, = struct.unpack_from('<i', f, p + 4)
            p += 8
            labels = []
            for _ in range(n):
                code, = struct.unpack_from('<d', f, p)
                size = f[p + 8]
                labels.append((code, f[p + 9:p + 9 + size]))
                p += ((9 + size + 7) // 8) * 8
            rt4, k = struct.unpack_from('<ii', f, p)
            if rt4 != 4:
                raise SystemExit(f'value labels without their variables at byte {p}')
            p += 8
            for index in struct.unpack_from(f'<{k}i', f, p):
                value_labels[variables[index - 1]['short']] = labels
            p += 4 * k
        elif rt == 6:
            n, = struct.unpack_from('<i', f, p + 4)
            p += 8 + 80 * n
        elif rt == 7:
            sub, size, count = struct.unpack_from('<iii', f, p + 4)
            body = f[p + 16:p + 16 + size * count]
            if sub == 20:
                encoding = body.decode('ascii').strip() or encoding
            elif sub == 13:
                for pair in body.decode('latin-1').split('\t'):
                    if '=' in pair:
                        short, long = pair.split('=', 1)
                        long_names[short] = long
            p += 16 + size * count
        elif rt == 999:
            break
        else:
            raise SystemExit(f'unexpected record type {rt} at byte {p}')
    out = {}
    for v in variables:
        if v is None:
            continue
        name = long_names.get(v['short'], v['short'])
        labels = value_labels.get(v['short'], [])
        out[name.lower()] = {
            'label': v['label'].decode(encoding).strip(),
            'codes': [(code, text.decode(encoding).strip()) for code, text in labels],
        }
    return out


def code(value):
    return str(int(value)) if float(value).is_integer() else repr(value)


def main():
    sav = read_sav(SAV)
    with CSV.open(encoding='utf-8-sig', newline='') as handle:
        columns = next(csv.reader(handle))
    missing = [c for c in columns if c.lower() not in sav]
    rows = []
    for column in columns:
        entry = sav.get(column.lower())
        if entry is None:
            rows.append([column, '', '', 'Not in the SPSS file'])
            continue
        description = ', '.join(f'{code(v)} {text}' for v, text in entry['codes'])
        rows.append([column, entry['label'], description, SOURCE])
    with OUT.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['variable', 'label', 'description', 'source'])
        writer.writerows(rows)
    print(f'{OUT.relative_to(ROOT)}: {len(rows)} columns, {len(rows) - len(missing)} found in the SPSS file')
    for c in missing:
        print(f'  not in the SPSS file: {c}')


if __name__ == '__main__':
    main()
