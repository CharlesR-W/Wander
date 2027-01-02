"""Rebuild everything: uv run --with pillow gen/all.py  (flat art first, if changed: art.py and logbook.py)"""
import mats, bays, props; from sunkit import A
bays.build(); props.build(); A.save()
