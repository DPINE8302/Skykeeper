"""Assemble the inhabited Rift after the principal routes and foundations."""
from rift_aqueduct import old_line
from rift_stairs import descent
from rift_gate import gate
from rift_gallery import gallery


def build_rift():
    old_line()
    descent()
    gate()
    gallery()
