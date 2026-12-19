"""Recover material intent where procedural Blender graphs export as white glTF."""
import hashlib,re

# sRGB with a deterministic variation for individually authored stone and clay types.
palette=[
    ('glazing','286588',0,.05,.19),
    ('fired clay','ba5129',248,.02,.72),
    ('cobalt|lapis','164193',251,.09,.31),
    ('drapery','16326a',0,0,.72),
    ('patinated brass','658169',0,.55,.51),
    ('gold|ormolu','efa83d',246,.81,.25),
    ('dark bronze','5f391e',0,.63,.45),
    ('bronze','b47a37',0,.72,.36),
    ('iron','403633',0,.61,.54),
    ('(dark oak|night wet|smoked|walnut)','5e321e',250,.015,.59),
    ('citron wood|end grain|honey plank','b8783e',250,.015,.6),
    ('oak|carved trim|rail contact','814528',250,.02,.61),
    ('^leaf[0-9]|^vine','55782b',0,.0,.68),
    ('damp|wet flags|threshold wear|calcite|gneiss|schist|river grey','78736a',253,.02,.57),
    ('submerged|waterfall|spring water','317c81',0,.13,.27),
    ('grey tiles','898376',249,0,.54),
    ('clay rose','c2835b',253,.02,.72),
    ('into dark','131320',0,0,.92),
    ('travertine|honey ashlar|warm seams|lime joint','c0a57d',253,.02,.71),
    ('keystones|chalk-drip|sill|hymettus|shell','f1e1c9',249,.07,.41),
    ('stone[0-9]|limestone|ashlar','d4b994',253,.02,.71),
    ('hemp|second-hand hem','a38557',0,0,.71),
    ('linen|sail streak|paper|exterior lime|salt line|salt chalk','f0dbb8',0,.0,.82),
]
def recover(label):
    for pattern,base,order,metal,rough in palette:
        if not re.search(pattern,label):continue
        variation=.86+hashlib.sha256(label.encode()).digest()[0]*.001
        return [min(255,round(channel*variation)) for channel in bytes.fromhex(base)],order,metal,rough
