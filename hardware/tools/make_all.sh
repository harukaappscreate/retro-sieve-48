#!/bin/bash
# Makes everything in ../ again (KiCad 7)
set -e; cd "$(dirname "$0")"; mkdir -p /tmp/sieve
python3 make_3d.py; python3 make_lib.py; bash run_sch.sh; python3 place.py
python3 make_pcb.py | tail -1; python3 fill.py; python3 stackup.py; python3 fab.py; python3 check_board.py | tee ../checks/board.txt | tail -1
rm -f ../*.kicad_prl ../root_uuid.json ../symbol_records.json
