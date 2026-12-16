"""Make the Pages snapshot from committed terrain data and verified Play Mode captures."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'watershed'
LANE = 'worklanes/02-world-geography'
SOURCES = {
    9: '4c28745f08aeb3fcd35dea656eb447c3f265280b',
    8: 'a856b572856f03aaeff15e50aea3b41e456ba255',
    7: '216088eb31ce090ee049424efa11ac1c744da825',
    6: '11b5e6ee33eafe19892623d9941c526b47545587',
}
REPORTS = ['tiles', 'faces', 'parcels', 'sections', 'river_sections', 'walking', 'perimeters',
           'GroundSurvey', 'WalkSurvey', 'AccessSurvey', 'RouteSurvey']


def digest(data):
    return hashlib.sha256(data).hexdigest()


def committed(version, name):
    return subprocess.check_output(['git', 'show', f'{SOURCES[version]}:{name}'], cwd=ROOT)


def grids():
    # Zero is reserved for the cloud sea. Keep the exact UInt16 elevations,
    # including the dry fringe of the stage raster, in the original row order.
    import numpy as np
    current = json.loads(committed(9, 'terrain/revision.json'))
    (OUT/'revision.json').write_bytes(committed(9, 'terrain/revision.json'))
    def checked(version, key):
        raw = committed(version, 'terrain/'+key)
        info = json.loads(committed(version, 'terrain/revision.json'))
        assert digest(raw) == info['sha256'][key]
        return raw
    ground = checked(9, 'Relief.raw')
    stage = checked(9, 'Water.raw')
    prior = checked(8, 'Relief.raw')
    mask = np.frombuffer(checked(9, 'Land.u8'), 'u1') > 0
    assert np.array_equal(np.frombuffer(ground, '<u2') > 0, mask)
    assert np.array_equal(np.frombuffer(prior, '<u2') > 0, mask)
    assert len(ground) == len(prior) == len(stage) == 2049**2*2
    assert current['version'] == 'RF-03 watershed 9'
    # Store only changes for the previous version. Gzip the review data locally
    # to avoid relying on a particular Content-Encoding on the Pages CDN.
    delta = np.bitwise_xor(np.frombuffer(prior, 'u1'), np.frombuffer(ground, 'u1'))
    for name, raw in [('w9', ground + stage), ('w8-xor', delta.tobytes())]:
        (OUT/(name+'.bin')).write_bytes(gzip.compress(raw, mtime=0))
    return digest(prior)


def reports():
    tables = {}
    for name in REPORTS:
        folder = LANE if name.endswith('Survey') else 'terrain'
        data = committed(9, f'{folder}/{name}.csv')
        (OUT/(name+'.csv')).write_bytes(data)
        tables[name] = list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
    tiles = tables['tiles']
    for table in ['faces', 'GroundSurvey']:
        assert [t['tile'] for t in tiles] == [t['tile'] for t in tables[table]]
        for tile, row in zip(tiles, tables[table]):
            tile.update(row)
    data = {'tiles': tiles, 'river': tables['river_sections'], 'walks': tables['WalkSurvey'],
            'parcels': tables['parcels']}
    (OUT/'survey.json').write_text(json.dumps(data, separators=(',', ':'))+'\n')


def captures(now, earlier):
    recent = json.loads((now/'record.json').read_text())
    old = json.loads((earlier/'record.json').read_text())
    assert recent['source'] == SOURCES[9] and old['source'] == SOURCES[8]
    batches = [(9, now, 'Tests/Final', recent['sha256']),
               (8, earlier, 'Tests/Final', old['files']),
               (7, earlier, 'Tests/Project', old['files']),
               (6, earlier, 'Before', old['files'])]
    tasks = []
    for version, folder, prefix, hashes in batches:
        (OUT/f'w{version}').mkdir(exist_ok=True)
        for path, sha in hashes.items():
            match = re.fullmatch(prefix+r'/Study-(\d+)\.png', path)
            if match:
                key = f'w{version}/{int(match[1])}.webp'
                tasks.append((key, folder/path, sha))
    def encode(task):
        key, source, sha = task
        assert digest(source.read_bytes()) == sha, source.name
        dest = OUT/key
        subprocess.run(['cwebp', '-quiet', '-q', '90', '-m', '4', '-sharp_yuv',
                        '-metadata', 'none', str(source), '-o', str(dest)], check=True)
        return key, {'capture': sha, 'web': digest(dest.read_bytes())}
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(encode, sorted(tasks)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('history', type=Path)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    reports()
    record = {'commits': SOURCES, 'unity': '6000.7.0f1 Metal', 'resolution': [1600, 900],
              'previousRelief': grids(), 'frames': captures(args.current, args.history)}
    (OUT/'record.json').write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    main()
