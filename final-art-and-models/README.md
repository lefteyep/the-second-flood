# Final art and 3D models

The paintings and 3D models that count for version 0.9.1, sorted by race. The game itself doesn't need this folder.

- `art/`: original paintings, model sheets, menu and loading pictures, maps, emblems, icons. `art/SOURCES.txt` says where each picture comes from.
- `models/`: full 3D models (`.glb`, open them with Blender or Windows 3D Viewer), the scripts that built them, notes and comparison pictures. Notes are partly in German.
- `SHA256SUMS.txt`: checksum of every file.

Four files are larger than GitHub allows, so they are cut into pieces ending in `.part0`, `.part1` and so on. To join them on Windows (cmd), for example:
`copy /b HE_Haldor-voll.glb.part0+HE_Haldor-voll.glb.part1 HE_Haldor-voll.glb`

Some scripts expect work files or paths from the machine they ran on, so a rebuild is not guaranteed from this folder alone.
