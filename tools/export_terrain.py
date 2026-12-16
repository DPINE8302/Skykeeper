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
    9: 'b93fbf3c78ab791d1440f6a33e4d54b570c986fb',
    8: 'a856b572856f03aaeff15e50aea3b41e456ba255',
}
CAPTURE_SOURCE = '4c28745f08aeb3fcd35dea656eb447c3f265280b'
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


def publish_blueprint():
    """Keep existing URLs, site anchors and floor Y values. Replace all ground measurements."""
    import numpy as np
    folder = ROOT / 'docs' / 'data'
    blueprint = folder/'blueprint.json'
    atlas = json.loads(blueprint.read_text())
    world, prod = atlas['world'], atlas['production']
    revision = json.loads((OUT/'revision.json').read_text())
    for name, expected in revision['sha256'].items():
        data = committed(9, 'terrain/'+name)
        assert digest(data) == expected
        (folder/name).write_bytes(data)
    ground = np.fromfile(folder/'Relief.raw', '<u2').reshape(2049,2049).astype(float)*(1600/65535)
    def sample(x,z):
        a,b=x/4+1024,z/2.25+1024
        i,j=int(a),int(b)
        u,v=a-i,b-j
        (sw,se),(nw,ne)=ground[j:j+2,i:i+2]
        assert min(sw,se,nw,ne)>0
        y=sw+((se-sw)*u+(ne-se)*v if u>v else (nw-sw)*v+(ne-nw)*u)
        return round(float(y),3)
    world.update(version='Refresh · Watershed 9', grid=[2049,2049], sha256=revision['sha256'],
                 terrainEncoding='South to north rows. West to east columns. Relief and water are UInt16 LE at 1600/65535 metres per unit. Land.u8 is the vertex mask. A wet point needs four nonzero water corners and a stage above ground. Ground.rgb contains parcel, drainage and bank weights.')
    prod['version']='Watershed 9 · production planning'
    for site, anchor in world['sites'].items():
        anchor['surface']=sample(anchor['x'],anchor['z'])
        prod['sites'][site]['surface']=anchor['surface']
    survey = json.loads((OUT/'survey.json').read_text())
    lots = {row['id']:row for row in survey['parcels']}
    for building in prod['buildings']:
        lot = lots[building['id']]
        assert building['site']==lot['site'] and float(lot['floor_m'])==building['y']
        building['terrain']=sample(*building['doorXZ'])
        building['gradeReview']={'grade':'Ground entrance','pier':'Pier deck required',
            'underground':'Cavern insert required','review':'Review grade'}[lot['status']]
        building['maxRelief']=round(float(lot['max_ground_m'])-float(lot['min_ground_m']),3) if lot['status']=='grade' else None
    world['riverOrder']=['main','mill','falls']
    world['riverControlsUVY']=[
        [[round((float(q['x'])+4096)/8,5), round((2304-float(q['z']))/8,5),float(q['stage_m'])]
         for q in survey['river'] if q['river']==name] for name in world['riverOrder']]
    blueprint.write_text(json.dumps(atlas,indent=2,ensure_ascii=False)+'\n')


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


def captures(now):
    recent = json.loads((now/'record.json').read_text())
    assert recent['source'] == CAPTURE_SOURCE
    for name in json.loads((OUT/'revision.json').read_text())['sha256']:
        assert committed(9, 'terrain/'+name) == subprocess.check_output(
            ['git','show',CAPTURE_SOURCE+':terrain/'+name],cwd=ROOT)
    batches = [(9, now, 'Tests/Final', recent['sha256'])]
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
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    reports()
    publish_blueprint()
    record = {'commits': SOURCES, 'unity': '6000.7.0f1 Metal', 'resolution': [1600, 900],
              'previousRelief': grids(), 'frames': captures(args.current), 'captureSource': CAPTURE_SOURCE}
    (OUT/'record.json').write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    main()
