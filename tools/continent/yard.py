"""L-02's raised nursery, registered to the orchard cottage's doorway.

The apple trees are placed as instances by the orchard scene. The garden's
three art levels are built explicitly. Only the nearest owns collision.
"""
from craft import Craft
from yard_lamp import waylight
from yard_wall import stair, front_wall
from yard_plot import terrace
from yard_fruit import basket, grafts
from yard_herbs import edging, beds, root_beds


def build(f):
    waylight(f)
    stair(f)
    front_wall(f)
    terrace(f)
    basket(f)
    edging(f)
    beds(f)
    root_beds(f)
    grafts(f)


def bake_yard():
    for level in range(3):
        f=Craft('Croft')
        f.level=level
        build(f)
        f.save(level=level)
