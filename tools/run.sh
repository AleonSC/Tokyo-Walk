# quick loop: bake, walkable space, visibility, wall check
python3 tools/bake.py ${1:---fast} > out/bake.log 2>&1; tail -3 out/bake.log | cut -c1-160; node tools/checkroutes.mjs | tail -5; python3 tools/vis.py & python3 tools/checkwalls.py --save | cut -c1-170 & wait
