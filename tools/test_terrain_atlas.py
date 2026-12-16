"""Gate Pages on the exact RF-03 survey snapshot and every linked web frame."""
import csv
import gzip
import hashlib
import json
import unittest
from pathlib import Path

from PIL import Image

BASE = Path(__file__).resolve().parents[1] / 'docs' / 'watershed'


def read(name):
    return json.loads((BASE / (name+'.json')).read_text())


def table(name):
    with (BASE / (name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def sha(data):
    return hashlib.sha256(data).hexdigest()


class TerrainAtlas(unittest.TestCase):
    def test_pairs(self):
        heights = gzip.decompress((BASE/'w9.bin').read_bytes())
        delta = gzip.decompress((BASE/'w8-xor.bin').read_bytes())
        n = 2049**2 * 2
        self.assertEqual((len(heights), len(delta)), (2*n,n))
        hashes = read('revision')['sha256']
        self.assertEqual(sha(heights[:n]), hashes['Relief.raw'])
        self.assertEqual(sha(heights[n:]), hashes['Water.raw'])
        prior = (int.from_bytes(heights[:n], 'little') ^ int.from_bytes(delta, 'little')).to_bytes(n,'little')
        self.assertEqual(sha(prior), read('record')['previousRelief'])

    def test_web_frames(self):
        record = read('record')
        frames = record['frames']
        self.assertEqual(set(frames), {p.relative_to(BASE).as_posix() for p in BASE.glob('w*/*.webp')})
        ids = [k for view in read('views') for k in view['layers']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual({f'w9/{i}.webp' for i in ids}, {key for key in frames if key.startswith('w9/')})
        for view in read('views'):
            self.assertIn(str(view['id']), view['layers'])
            self.assertIn(view.get('cut',0),range(952))
        for key, entry in frames.items():
            self.assertIn((BASE/key).stem, ids)
            self.assertEqual(sha((BASE/key).read_bytes()),entry['web'],key)
            with Image.open(BASE/key) as image:
                self.assertEqual(image.size,tuple(record['resolution']),key)
                self.assertEqual(image.format,'WEBP')
        self.assertEqual(len(frames),93)
        self.assertTrue(all(key.startswith('w9/') for key in frames))

    def test_current_grids_and_registers(self):
        atlas=json.loads((BASE.parent/'data/blueprint.json').read_text())
        world, prod=atlas['world'], atlas['production']
        self.assertEqual(world['version'],'Refresh · Watershed 9')
        self.assertEqual(world['grid'], [2049,2049])
        self.assertEqual(world['sha256'], read('revision')['sha256'])
        for name, digest in world['sha256'].items():
            self.assertEqual(sha((BASE.parent/'data'/name).read_bytes()),digest)
        self.assertEqual(sum(map(len,world['riverControlsUVY'])),952)
        for key, place in world['sites'].items():
            self.assertEqual(place['surface'], prod['sites'][key]['surface'])
        self.assertAlmostEqual(world['sites']['R5']['surface'],489.154,places=3)
        self.assertEqual(len([b for b in prod['buildings'] if b['gradeReview']=='Ground entrance']),90)

    def test_survey(self):
        data=read('survey')
        tiles=data['tiles']
        self.assertEqual(len(tiles),144)
        self.assertEqual(sum(int(t['triangles']) for t in tiles),5046352)
        self.assertEqual(sum(int(t['solid_metre_centres']) for t in tiles),22708484)
        self.assertEqual(data['river'],table('river_sections'))
        self.assertEqual(data['walks'],table('WalkSurvey'))
        self.assertEqual(data['parcels'],table('parcels'))
        self.assertEqual(len(data['river']),952)
        self.assertEqual(len(data['walks']),25)
        self.assertEqual(len(data['parcels']),96)
        for name in ['faces','GroundSurvey','tiles']:
            source = table(name)
            self.assertEqual(len(source),len(tiles))
            for row,expected in zip(tiles,source):
                self.assertEqual({k:row[k] for k in expected}, expected)
        atlas=json.loads((BASE.parent/'data/blueprint.json').read_text())
        def ids(key):
            return sorted(item for t in tiles if t[key] for item in t[key].split(' | '))
        self.assertEqual(ids('site_ids'),sorted(atlas['world']['sites']))
        self.assertEqual(ids('door_ids'),sorted(b['id'] for b in atlas['production']['buildings']))
        for row in data['river']:
            x,z=float(row['x']),float(row['z'])
            self.assertEqual(row['tile'],chr(65+int((x+4096)//512))+str(9-int((z+2304)//512)))
