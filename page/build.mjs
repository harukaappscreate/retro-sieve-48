// Puts the page into one file: ../docs/index.html. First: npm install three esbuild, then: node build.mjs
import { build } from 'esbuild'; import fs from 'fs';
const r = await build({ entryPoints: ['main.js'], bundle: true, minify: true, format: 'esm', write: false, loader: { '.webp': 'dataurl' }, legalComments: 'none', nodePaths: [process.env.NODE_MODULES || './node_modules'] });
const f = n => 'data:font/woff2;base64,' + fs.readFileSync(n).toString('base64'); let h = fs.readFileSync('template.html', 'utf8');
h = h.replaceAll('%FONT%', () => f('sieve-hand.woff2')).replace('%JS%', () => r.outputFiles[0].text.replace(/<\/script/g, '<\\/script')); fs.mkdirSync('../docs', { recursive: true }); fs.writeFileSync('../docs/index.html', h); console.log('docs/index.html', h.length);
