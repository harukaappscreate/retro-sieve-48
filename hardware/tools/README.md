# tools

The scripts that made this board. They were written for KiCad 7.0.11 on Linux (`pcbnew`, `kicad-cli`), with NumPy, Shapely, fontTools, OpenCV and `rsvg-convert`, and run in this folder. `make_all.sh` makes everything in `../` again.

1. `design.py`: every part, what it is wired to, and where it is. The rest is made from this file, also the spiral and the prime factors.
2. `make_3d.py`, `make_lib.py`: the library `../lib` with a copy of every symbol and footprint, so that it looks the same in each version of KiCad.
3. `check.py`: does every pin exist, is every net used twice? `make_sch.py`: the schematic, one page for each row of the spiral (`run_sch.sh`). `netcmp.py` compares its netlist with `design.py`.
4. `place.py`: puts all parts in their places and looks for overlaps.
5. `wires.py`: every wire and every via. All of them follow a rule, so there is no router.
6. `pad.py`: everything that is printed: the head of the writing pad, the spiral, the numbers, the doodles, and the music behind.
7. `make_pcb.py` puts it all into the board. `fill.py` fills the areas and runs KiCad's design rule check. `stackup.py`: layers and colours.
8. `check_board.py` reads the finished board again and follows its copper: which lamps hang on which switch, and are these the multiples? Its result is `../checks/board.txt`.
9. `fab.py`: Gerber and drill files, parts list with shops (`sources.csv`), positions.
10. `picture.py`, `export_page.py`: flat pictures of both sides, and the places of the parts for the page.

The circuit is calculated in [`../checks/spice.py`](../checks/spice.py) with ngspice, for all 64 ways to set the six switches. It reads `design.py`, so what is calculated is what is wired.

`../run_kicad10.sh` runs the checks of KiCad 10 and makes 3D pictures, on a Mac.
