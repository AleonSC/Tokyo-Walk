# tools/look.sh  -> bundle and render the standard views, two browsers at once
npx esbuild src/main.js --bundle --minify --format=esm --target=es2022 --outfile=site/main.js --log-level=warning
A='[["v1",0,0,30,0,2],["v2",-20,0,-13.5,0,0],["v3",-14,0,-24,0,2]]'; B='[["v4",2,0,10,40,6],["v5",-20,0,-20,170,4],["v6",30,0,-10.5,0,3]]'
timeout 150 node tools/shot.mjs "${1:-$A}" out/shots ${3:-1200} ${4:-750} | grep -v -i warn & timeout 150 node tools/shot.mjs "${2:-$B}" out/shots ${3:-1200} ${4:-750} | grep -v -i warn & wait
