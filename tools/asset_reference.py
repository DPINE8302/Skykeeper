import csv,io
import world

BASE='https://dpine8302.github.io/Skykeeper/'
ASSETS={a['id']:a for a in world.p['assets']}
CHECKS={}
for prefixes,test in [
 ('WAL PIE TRM ROF TRS DOM','Snap adjacent bays and inspect corners, seams, load paths and interior light leaks.'),
 ('FLR STR RDW BRG QUA','Traverse both directions and inspect joints, collision, camera clearance and edge transitions.'),
 ('DOR WIN BAL','Check opening dimensions, moving clearance where applicable and player collision at the boundary.'),
 ('FUR KIT HOM FAB','Place at human scale in the intended room and check support, drape where relevant and walkable clearance.'),
 ('LMP','Inspect the mounting point, light source, exposure and silhouette at dusk and in daylight.'),
 ('PAP ARC SIG','Check indexing or markings at intended reading distance and preserve access to the display.'),
 ('AGR BOT','Verify handling scale, contact surfaces and aisle clearance in the work area.'),
 ('RIG TRV','Check docking or travel interfaces, attachment points and approach clearance.'),
 ('HYD WAT','Check flow direction, bank contact, water level and transitions from above and below.'),
 ('OPT GEA AST IMP RFT','Verify the operative axis, sockets, line of sight and range of motion or fixed supports.'),
 ('GEO CAV RUI','Inspect terrain contact, exposed undersides, traversal collision and cave sightlines.'),
 ('TRE FLR2','Inspect roots, wind response, LOD transitions and path visibility in a planted group.'),
 ('SHP','Check deck and hull alignment, waterline, boarding and camera clearance on the assembled cutter.'),
 ('GLD','Check wearer attachment, folded and open clearances and deployment motion.'),
 ('CHR','Fit on the same pinned Wanderer body with adjacent layers and inspect clipping in motion across LODs.'),
 ('FX','Inspect motion, depth sorting, overdraw and frame time at gameplay distance.')]:
    for prefix in prefixes.split():CHECKS[prefix]=test

def refs(a):
    return (f"Sheet-{a['sheet']+1:02}.png",a['familyPlate'],CHECKS[a['id'].split('-')[0]])

def register():
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow('ID|Name|Purpose group|Site|Known buildings|Style image|Family image|Atlas|Dimensions m|Basis|Material|Pivot|Collision|LOD triangles|Texture|Unity test|Reference location and match type|Revision|Art evidence|Unity evidence'.split('|'))
    for k,a in ASSETS.items():
        sheet,family,test=refs(a)
        w.writerow([k,a['name'],a['group'],a['site'],' '.join(sorted(set(a['uses']+a['dressingIn']))),
                    BASE+'art/'+sheet,BASE+'art/'+family,BASE+'#item-'+k,' × '.join(map(str,a['dims'])),a['basis'],
                    a['primaryMaterial'],a['pivot'],a['collision'],a['triangles'],a['texture'],test,'','','',''])
    return out.getvalue()

if __name__=='__main__':
    (world.root/'docs/asset-references.csv').write_text(register(),encoding='utf-8-sig')
