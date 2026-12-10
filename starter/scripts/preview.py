"""Build preview.html: one page with the 3D model inside it. Spin it, explode it, hide parts.

    python scripts/preview.py path/to/enclosure.py ["Device name"]

The page holds the meshes itself, so it opens with a double click. It loads three.js from a CDN.
"""
import base64, json, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from export import load

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ · 3D preview</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<style>
:root{--bg:#ece9e0;--panel:#f4f1e8;--ink:#1c1a15;--mut:#6d675a;--line:#d3cebf;--acc:#2f8f57}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--ink);font:400 15px/1.5 "IBM Plex Sans",system-ui,sans-serif;display:grid;grid-template-columns:1fr 300px}
canvas{display:block;width:100%;height:100vh;cursor:grab}
aside{background:var(--panel);border-left:1px solid var(--line);padding:26px 22px;overflow:auto;height:100vh}
.lab{font:500 11px "IBM Plex Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
h1{font-weight:300;font-size:28px;letter-spacing:-.02em;line-height:1.1;margin:6px 0 4px}
.size{font:13px "IBM Plex Mono",monospace;color:var(--mut);margin-bottom:26px}
input[type=range]{width:100%;accent-color:var(--acc);margin:8px 0 26px}
label.p{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);cursor:pointer}
label.p input{accent-color:var(--acc)}
.chip{width:12px;height:12px;border:1px solid var(--line);flex:none}
.tag{margin-left:auto;font:11px "IBM Plex Mono",monospace;color:var(--acc);text-transform:uppercase;letter-spacing:.06em}
.hint{font-size:13px;color:var(--mut);margin-top:22px}
button{font:500 12px "IBM Plex Mono",monospace;letter-spacing:.06em;text-transform:uppercase;background:var(--ink);color:var(--panel);border:0;padding:11px 16px;margin-top:10px;cursor:pointer;width:100%}
@media(max-width:760px){body{grid-template-columns:1fr;grid-template-rows:60vh auto}canvas{height:60vh}aside{height:auto;border-left:0;border-top:1px solid var(--line)}}
</style></head><body>
<canvas id="c"></canvas>
<aside><div class="lab">3D preview</div><h1>__TITLE__</h1><div class="size" id="size"></div>
<div class="lab">Explode</div><input id="ex" type="range" min="0" max="100" value="0">
<div class="lab">Parts</div><div id="list"></div>
<label class="p" style="border:0;margin-top:14px"><input id="spin" type="checkbox">Turntable</label>
<button id="shot">Save image</button>
<p class="hint">Drag to spin. Scroll to zoom. Right-drag to pan. Save image writes a 4x PNG of the current view.</p></aside>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const DATA=__DATA__;
const b64=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)};
const canvas=document.getElementById('c'),renderer=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const scene=new THREE.Scene();scene.background=new THREE.Color('#ece9e0');
scene.environment=new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(),.03).texture;scene.environmentIntensity=.55;   // soft studio reflections
const sun=new THREE.DirectionalLight('#fff6e8',2.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.radius=6;sun.shadow.bias=-.0004;scene.add(sun);
const rim=new THREE.DirectionalLight('#dfe8ff',1.1);scene.add(rim);
// finishes: set "finish" on a part in PARTS. Anything else falls back to satin plastic.
const FIN={plastic:{roughness:.5,metalness:0},matte:{roughness:.88,metalness:0},gloss:{roughness:.16,metalness:0,clearcoat:1,clearcoatRoughness:.1},
  metal:{roughness:.28,metalness:1},rubber:{roughness:.95,metalness:0},pcb:{roughness:.42,metalness:.1,clearcoat:.6,clearcoatRoughness:.3},
  screen:{roughness:.06,metalness:0,clearcoat:1,clearcoatRoughness:.03},glass:{roughness:.04,metalness:0,transmission:.92,thickness:2,ior:1.45,transparent:true,opacity:1}};
const root=new THREE.Group();root.rotation.x=-Math.PI/2;scene.add(root);   // CAD has z up; three.js has y up
const list=document.getElementById('list'),meshes=[];
for(const p of DATA.parts){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(b64(p.pos,Float32Array),3));
  g.setIndex(new THREE.BufferAttribute(b64(p.idx,Uint32Array),1));
  const sg=toCreasedNormals(g,Math.PI/5);   // curved faces shade smooth, real edges stay crisp
  const fin=p.clear?FIN.glass:(FIN[p.finish]||FIN.plastic);
  const m=new THREE.Mesh(sg,new THREE.MeshPhysicalMaterial({color:p.color,...fin}));m.castShadow=!p.clear;m.receiveShadow=true;
  m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,32),new THREE.LineBasicMaterial({color:'#1c1a15',transparent:true,opacity:.1})));
  m.userData.explode=new THREE.Vector3(...p.explode);root.add(m);meshes.push(m);
  const l=document.createElement('label');l.className='p';
  l.innerHTML=`<input type="checkbox" checked><span class="chip" style="background:${p.color}"></span>${p.name}${p.printed?'<span class="tag">print</span>':''}`;
  l.querySelector('input').onchange=e=>{m.visible=e.target.checked};list.appendChild(l);
}
document.getElementById('size').textContent=DATA.size.map(v=>Math.round(v)).join(' × ')+' mm';
const box=new THREE.Box3().setFromObject(root),c=box.getCenter(new THREE.Vector3()),r=box.getSize(new THREE.Vector3()).length();
const cam=new THREE.PerspectiveCamera(32,1,r/50,r*40);cam.position.set(c.x+r*.95,c.y+r*.8,c.z+r*1.25);
const ctl=new OrbitControls(cam,canvas);ctl.target.copy(c);ctl.enableDamping=true;ctl.autoRotateSpeed=1.2;
sun.position.set(c.x+r*.6,box.max.y+r*1.3,c.z+r*.8);sun.target.position.copy(c);scene.add(sun.target);rim.position.set(c.x-r,c.y+r*.5,c.z-r*1.2);
Object.assign(sun.shadow.camera,{left:-r*1.6,right:r*1.6,top:r*1.6,bottom:-r*1.6,near:.1,far:r*6});sun.shadow.camera.updateProjectionMatrix();
const floor=new THREE.Mesh(new THREE.PlaneGeometry(r*30,r*30),new THREE.ShadowMaterial({opacity:.22}));floor.rotation.x=-Math.PI/2;floor.position.y=box.min.y-.02;floor.receiveShadow=true;scene.add(floor);
document.getElementById('spin').onchange=e=>{ctl.autoRotate=e.target.checked};
document.getElementById('shot').onclick=()=>{const w=canvas.clientWidth,h=canvas.clientHeight,pr=renderer.getPixelRatio();renderer.setPixelRatio(4);renderer.setSize(w,h,false);renderer.render(scene,cam);
  const a=document.createElement('a');a.download=document.title.split(' · ')[0].toLowerCase().replace(/\s+/g,'-')+'.png';a.href=canvas.toDataURL('image/png');a.click();renderer.setPixelRatio(pr);renderer.setSize(w,h,false)};
const slider=document.getElementById('ex');
slider.oninput=()=>{const k=slider.value/100;for(const m of meshes)m.position.copy(m.userData.explode).multiplyScalar(k);
  const b=new THREE.Box3().setFromObject(root);ctl.target.copy(b.getCenter(new THREE.Vector3()))};
const k0=new URLSearchParams(location.search).get('explode');   // preview.html?explode=100 opens exploded
if(k0){slider.value=k0;slider.oninput();const r2=new THREE.Box3().setFromObject(root).getSize(new THREE.Vector3()).length(),c2=ctl.target;cam.position.set(c2.x+r2*1.05,c2.y+r2*.75,c2.z+r2*1.4)}
function fit(){const w=canvas.clientWidth,h=canvas.clientHeight;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
addEventListener('resize',fit);fit();
(function loop(){ctl.update();renderer.render(scene,cam);requestAnimationFrame(loop)})();
</script></body></html>"""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    script = Path(sys.argv[1]).resolve()
    title = sys.argv[2] if len(sys.argv) > 2 else script.parent.name.replace("-", " ").title()
    parts, lo, hi = [], [1e9] * 3, [-1e9] * 3
    for p in load(script):
        verts, tris = p["shape"].tessellate(0.1, 0.2)
        pos = [c for v in verts for c in (v.X, v.Y, v.Z)]
        for i in range(3):
            lo[i], hi[i] = min(lo[i], *pos[i::3]), max(hi[i], *pos[i::3])
        parts.append({"name": p["name"], "color": p["color"], "printed": p["printed"], "clear": bool(p.get("clear")), "finish": p.get("finish", ""),
                      "explode": list(p["explode"]),
                      "pos": base64.b64encode(struct.pack(f"<{len(pos)}f", *pos)).decode(),
                      "idx": base64.b64encode(struct.pack(f"<{len(tris) * 3}I", *[i for t in tris for i in t])).decode()})
    data = {"parts": parts, "size": [hi[i] - lo[i] for i in range(3)]}
    out = script.parent / "preview.html"
    out.write_text(PAGE.replace("__TITLE__", title).replace("__DATA__", json.dumps(data)), encoding="utf-8")
    print(f"{out.name}: {len(parts)} parts, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
