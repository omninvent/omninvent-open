# Notice

`machine-lab-kit.js` bundles two open-source projects into one file. The lab kit (the studio lighting, the
materials, the geometry helpers, cutaway / x-ray / take-apart, labels, sparks and falling parts) is `lab-kit.js`
from Machine Skill by Airsup, https://github.com/AirsupHQ/machine-skill, MIT licence, Copyright (c) 2026 Air Supply
Technologies Inc. (Airsup); it is changed here so that it downloads nothing (the HDRI option is removed), and it has
three added options (`intro`, `keys`, `maxPixelRatio`) and labels that stay inside the window. three.js r170 and its
addons (OrbitControls, EffectComposer and its passes, RoundedBoxGeometry, BufferGeometryUtils),
https://github.com/mrdoob/three.js, MIT licence, Copyright (c) 2010-2024 three.js authors. Both licence texts are at
the top of `machine-lab-kit.js`. The game logic in `index.html` is Omninvent's own. Nothing else from
Machine Skill (its build tools, film and music steps, publishing) is used.
