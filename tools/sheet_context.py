"""Validate a downloaded Work queue context and optionally compare private upload readback."""
import argparse
import hashlib
import json
from pathlib import Path

from library_verify import verify

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def inspect_context(context):
    """Only resolve a path from the trusted checkout, never the downloaded packet."""
    if context.get('schema') != 1:
        raise ValueError('Unsupported context version')
    register = json.loads((DOCS / 'data/studio-sheet-register.json').read_text())
    sheet = context['sheet']
    key = sheet['key']
    current = next((s for s in register['orders'] if s['key'] == key), None)
    if current != sheet:
        raise ValueError('Sheet differs from checkout. Refresh the register and context.')
    art = DOCS / 'building-queue' / current['art']
    if hashlib.sha256(art.read_bytes()).hexdigest() != current['sha256']:
        raise ValueError('Reference digest mismatch')
    return dict(sheet=key, ids=[i['id'] for i in current['items']],
                reference=art.relative_to(DOCS).as_posix(), sha256=current['sha256'],
                snapshot=context['asOf'], held=context.get('held') is not False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('context', type=Path)
    parser.add_argument('--compare', nargs=2, type=Path, metavar=('STAGED', 'READBACK'))
    args = parser.parse_args()
    try:
        result = inspect_context(json.loads(args.context.read_text()))
        if args.compare:
            staged, readback = args.compare
            if not staged.is_dir() or not readback.is_dir():
                raise ValueError('Supply the two loose-file directories')
            inventory = verify(staged, readback)
            if all(name.lower().endswith('.zip') for name in inventory):
                raise ValueError('ZIP-only delivery')
            result['matchingFiles'] = len(inventory)
            result['matchingBytes'] = sum(size for size, _ in inventory.values())
            result['nativeReopen'] = 'Separate check required'
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
