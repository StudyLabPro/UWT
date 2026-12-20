// This distribution of the public visualisers is independent of the donation
// API, infrastructure graph, Python CDN and the monograph in the main app.
import { build } from 'vite'
import react from '@vitejs/plugin-react'
import { copyFile, mkdir, rename } from 'node:fs/promises'
import { execFileSync } from 'node:child_process'

const outDir='dist-atlas'
await build({
  configFile:false,
  mode:'atlas',
  base:'/uwt/atlas/',
  plugins:[react()],
  build:{outDir, copyPublicDir:false, rollupOptions:{input:'atlas.html'}},
})
await mkdir(outDir+'/examples',{recursive:true})
await rename(outDir+'/atlas.html',outDir+'/index.html')
await copyFile(outDir+'/index.html',outDir+'/examples/index.html')
await copyFile('public/favicon.svg',outDir+'/favicon.svg')

const components=[
  'DnaModelSimulation','ElectronInteractionSimulation','ExamplesLab','HomeSlides',
  'MagicBrainSimulation','MatterAtomsSimulation','MiniUniverseCanvas','NeuromorphicBrainSimulation',
  'Observatory','PhaseSweep','RangeControl','TopNavigation','WaveFunctionSimulation',
]
const files=[
  'package.json','package-lock.json','postcss.config.js','tailwind.config.js','public/favicon.svg',
  'atlas.html','scripts/atlas.mjs','ATLAS.md','src/atlas.tsx','src/vite-env.d.ts','src/styles.css','src/atlas.css',
  'src/data/slides.ts','src/data/navigation.ts','src/i18n/language.tsx',
  'src/lib/matter.ts','src/lib/viewport.ts','src/lib/galaxy.ts',
  ...components.map(name=>'src/components/'+name+'.tsx'),
  ...['unbounded','manrope'].flatMap(name=>['/OFL.txt','-latin.woff2','-cyrillic.woff2'].map(file=>'src/fonts/'+name+file)),
]
execFileSync('tar',['-czf',outDir+'/uwt-atlas-source.tar.gz','-C','..','LICENSE',...files.map(file=>'web-app/'+file)])
