#!/bin/zsh
# KiCad 10 on a Mac: reports of the schematic and board checks, and 3D pictures.
KICAD=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cd "$(dirname "$0")" || exit 1
N=retro-sieve-48
mkdir -p checks images
$KICAD version
echo "== ERC"; $KICAD sch erc --format report --units mm --severity-all -o checks/ERC.rpt $N.kicad_sch 2>&1 | grep -v Fontconfig
echo "== DRC"; $KICAD pcb drc --format report --units mm --severity-all --refill-zones -o checks/DRC.rpt $N.kicad_pcb
if [ "$1" = check ]; then echo "== done"; exit; fi
r() { echo "== 3D $1"; o=$1; shift; $KICAD pcb render --use-board-stackup-colors --quality high "$@" -o images/$o.png $N.kicad_pcb > /tmp/kicad_render.log 2>&1 || tail -5 /tmp/kicad_render.log; }
r top --side top --zoom 1.0 --width 2000 --height 2400
r bottom --side bottom --zoom 1.0 --width 2000 --height 2400
r angle --perspective --rotate '-45,0,20' --zoom 0.95 --width 2600 --height 2200
r keys --perspective --rotate '-50,0,-20' --zoom 3.2 --width 2600 --height 1800
echo "== done"
