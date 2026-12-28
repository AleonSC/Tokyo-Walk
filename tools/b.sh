npx esbuild src/main.js --bundle --minify --format=esm --target=es2022 --outfile=site/main.js --log-level=warning && timeout 170 node tools/shot.mjs "$@"
