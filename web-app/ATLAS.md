# Unified Whole Theory · Magic Science atlas

Copyright © 2026 Andrey Tikhonov (XTeam-Pro). This source distribution
covers the interactive visualisers and reading slides in the Magic Science
edition of the UWT web application, under AGPL-3.0-only. See ../LICENSE.
The included Manrope and Unbounded fonts retain their SIL Open Font
Licenses in src/fonts. Packages installed by npm retain their own licences.

To reproduce the embedded edition, use Node.js 20 or later, npm and tar.
From the extracted web-app directory run the following commands.

```sh
npm ci --ignore-scripts
npm run build:atlas
```

Serve dist-atlas under /uwt/atlas/ with directory indexes enabled.
The seven models use /uwt/atlas/examples/?model=matter, with the model
parameter accepting matter, uwt, wave, electrons, dna, brain and magicbrain.
Use ?lang=en (or &lang=en alongside model) to start in English. Some
technical notes in the original visualisers are in Russian.
The atlas runs entirely in the browser. The standalone UWT site's optional
Python runtime, additional documents and services are outside this edition.
