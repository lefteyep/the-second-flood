# Taller stance for the five upright Dunefang (24.12.2026)
`hyk_u` hyena warrior, `kling_u` blade wolf, `stoss_u` tusk thrower, `rufer_u` salt caller, `salz_u` skull hyena: the banks that are in the game files now. They replace the ones in `modelle/bewegungen/duenenfang-aufrecht/fertig/`.
- Made with the movement thread's own scripts. Only addition: `gerade` = [chest, head] degrees in `fig_*.json`, used in `umotion.py` (`stand`, `solve`): idle, ready, walk, hits and blocks stand tall; attacks keep their bow and only start and end tall; running raises only the head. Deaths, flood, brace and awe are copied unchanged from the old banks (`altes.py`).
- Clip names, lengths, hit times and joints are the same.
- Again: copy `werkstatt/` to /root/anim, then `bank.sh hyk hyk` (needs /root/dune/glb/hyk_set.glb). About 10 seconds a figure.
- Trap: ground contact is taken from `mesh_*.json`. Ball, chain, cape and tail must not be in it, and helper points of the joint `root` must sit high up, otherwise deep lunges float up to 50 cm.
