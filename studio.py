"""Fractal Studio — a little Flask app to tweak the lace_argz family live.

Run:  python3 studio.py    then open http://127.0.0.1:5000
Opens on the `lace_argz` keeper so you can tweak from there. Live preview re-renders
on every control change; click the image to recenter, scroll to zoom. Export saves a
hi-res PNG to studio_exports/.
"""
import io
import os
import time
import threading
from flask import Flask, request, send_file, jsonify, render_template_string

import shading
import palettes
import fastkernel

app = Flask(__name__)
os.makedirs("studio_exports", exist_ok=True)

GATES = ["argz", "absz", "rez"]
TWISTS = ["absw", "argw", "none"]
SOURCES = ["smooth", "trap_circ", "trap_pt", "trap_x", "trap_y", "mean_absz"]
SHADES = ["field", "deriv", "none"]
NORMS = ["hist", "log", "linear"]

# defaults = the lace_argz keeper
DEFAULTS = dict(
    beta=1.7, alpha=0.7, gate="argz", power=2.0, twist="absw",
    plane="param", cre=0.0, cim=0.0,
    cx=-0.8037152, cy=0.9351495, span=0.33333, max_iter=350,
    palette="ice", source="smooth", shade="field", shade_strength=0.55,
    norm="hist", gamma=1.0, offset=0.0, cycles=1.0, invert=0,
    light_az=2.3, light_el=0.9,
)
ASPECT = 1.6


def getf(name, cast=float):
    v = request.args.get(name)
    if v is None or v == "":
        return DEFAULTS[name]
    try:
        return cast(v)
    except (TypeError, ValueError):
        return DEFAULTS[name]


def build_spec(args_get):
    p = {}
    for k, d in DEFAULTS.items():
        v = args_get(k)
        if v is None or v == "":
            p[k] = d
        elif isinstance(d, str):
            p[k] = v
        elif isinstance(d, int) and not isinstance(d, bool):
            p[k] = int(float(v))
        else:
            p[k] = float(v)
    return p


def render_rgb(p, width, height, tile_rows=None):
    plane = p["plane"]
    c = complex(p["cre"], p["cim"]) if plane == "dynamic" else None
    fields = fastkernel.render_fields(
        beta=p["beta"], alpha=p["alpha"], gate=p["gate"], power=p["power"],
        twist=p["twist"], center=(p["cx"], p["cy"]), span=p["span"],
        width=width, height=height, max_iter=int(p["max_iter"]), escape_r=1e6,
        plane=plane, c=c, z0=0.0)
    shade = None if p["shade"] == "none" else p["shade"]
    rgb = shading.colorize(
        fields, source=p["source"], palette=p["palette"], norm=p["norm"],
        gamma=p["gamma"], offset=p["offset"], cycles=p["cycles"],
        shade=shade, shade_strength=p["shade_strength"],
        invert=bool(int(p["invert"])), light_az=p["light_az"], light_el=p["light_el"])
    return rgb


def rgb_to_png_bytes(rgb, downsample=1):
    import numpy as np
    from PIL import Image
    img = (np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8")
    im = Image.fromarray(img, "RGB")
    if downsample > 1:
        im = im.resize((im.width // downsample, im.height // downsample), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    buf.seek(0)
    return buf


@app.route("/render")
def render():
    p = build_spec(request.args.get)
    w = int(request.args.get("pw", 640))
    h = int(w / ASPECT)
    rgb = render_rgb(p, w, h)
    return send_file(rgb_to_png_bytes(rgb), mimetype="image/png")


# --- async hi-res export ---------------------------------------------------
_jobs = {}


def _export_job(job_id, p, long_edge, ssaa):
    try:
        w = long_edge * ssaa
        h = int(w / ASPECT)
        rgb = render_rgb(p, w, h, tile_rows=384)
        name = f"studio_{job_id}.png"
        path = os.path.join("studio_exports", name)
        rgb_to_png_bytes(rgb, downsample=ssaa)  # warm
        from PIL import Image
        import numpy as np
        img = (np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8")
        im = Image.fromarray(img, "RGB")
        if ssaa > 1:
            im = im.resize((im.width // ssaa, im.height // ssaa), Image.LANCZOS)
        im.save(path)
        _jobs[job_id] = dict(status="done", path=path, size=im.size)
    except Exception as e:  # noqa
        _jobs[job_id] = dict(status="error", error=str(e))


@app.route("/export")
def export():
    p = build_spec(request.args.get)
    long_edge = int(request.args.get("long_edge", 2560))
    ssaa = int(request.args.get("ssaa", 2))
    job_id = str(int(time.time()))
    _jobs[job_id] = dict(status="running")
    threading.Thread(target=_export_job, args=(job_id, p, long_edge, ssaa),
                     daemon=True).start()
    return jsonify(job_id=job_id)


@app.route("/export_status/<job_id>")
def export_status(job_id):
    return jsonify(_jobs.get(job_id, dict(status="unknown")))


@app.route("/exported/<job_id>")
def exported(job_id):
    j = _jobs.get(job_id)
    if not j or j.get("status") != "done":
        return "not ready", 404
    return send_file(os.path.abspath(j["path"]), mimetype="image/png")


@app.route("/")
def index():
    return render_template_string(
        PAGE, defaults=DEFAULTS, gates=GATES, twists=TWISTS, sources=SOURCES,
        shades=SHADES, norms=NORMS, palettes=list(palettes.CATALOG), aspect=ASPECT)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<title>Fractal Studio</title>
<style>
  :root{--bg:#0c0d12;--panel:#15171f;--ink:#d7dae2;--mut:#8a8f9c;--acc:#4aa3ff;}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.4 ui-monospace,Menlo,Consolas,monospace;display:flex}
  #stage{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:18px;min-width:0}
  #wrap{position:relative;box-shadow:0 10px 40px #000a}
  #img{display:block;max-width:100%;height:auto;cursor:crosshair;background:#000;border:1px solid #222;transition:opacity .12s}
  #img.busy{opacity:.45}
  #spin{position:absolute;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;gap:10px;color:var(--ink);font-size:12px;background:rgba(8,9,13,.35);pointer-events:none}
  #spin.on{display:flex}
  .ldr{width:34px;height:34px;border:3px solid #2a2e3a;border-top-color:var(--acc);border-radius:50%;animation:spin .8s linear infinite}
  @keyframes spin{to{transform:rotate(360deg)}}
  #hint{color:var(--mut);margin-top:10px;font-size:12px}
  #panel{width:330px;background:var(--panel);height:100vh;overflow-y:auto;padding:14px 16px;border-left:1px solid #222}
  h1{font-size:15px;margin:0 0 2px} .sub{color:var(--mut);margin:0 0 12px;font-size:11px}
  .row{margin:9px 0} label{display:flex;justify-content:space-between;color:var(--mut);font-size:11px;margin-bottom:3px}
  label b{color:var(--ink);font-weight:600}
  input[type=range]{width:100%;accent-color:var(--acc)}
  select,input[type=number]{width:100%;background:#0e1016;color:var(--ink);border:1px solid #2a2e3a;border-radius:5px;padding:5px}
  .grp{border-top:1px solid #23262f;margin-top:12px;padding-top:8px}
  .grp h2{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin:0 0 6px}
  .two{display:grid;grid-template-columns:1fr 1fr;gap:8px}
  button{background:var(--acc);color:#04111f;border:0;border-radius:6px;padding:8px 10px;font-weight:700;cursor:pointer;width:100%}
  button.sec{background:#222633;color:var(--ink)}
  .btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}
  #status{font-size:11px;color:var(--mut);margin-top:8px;min-height:14px}
  #cfg{white-space:pre-wrap;word-break:break-all;background:#0e1016;border:1px solid #2a2e3a;border-radius:6px;padding:8px;font-size:10.5px;color:#9fb6cf;margin-top:6px}
  a{color:var(--acc)}
</style></head><body>
<div id="stage">
  <div id="wrap"><img id="img"><div id="spin"><div class="ldr"></div>rendering…</div></div>
  <div id="hint">click to recenter · scroll to zoom · the engine is the same one behind the gallery</div>
</div>
<div id="panel">
  <h1>Fractal Studio</h1>
  <p class="sub">lace_argz family · gate-blend map</p>

  <div class="grp"><h2>Map</h2>
    {{ rng('beta','β gate strength',0.2,2.5,0.01) }}
    {{ rng('alpha','α twist',0.0,3.0,0.01) }}
    {{ rng('power','exponent p',1.5,4.0,0.05) }}
    <div class="two">
      {{ sel('gate','gate', gates) }}
      {{ sel('twist','twist', twists) }}
    </div>
    <div class="two">
      {{ sel('plane','plane', ['param','dynamic']) }}
      {{ rng('max_iter','iterations',60,800,1,true) }}
    </div>
    <div class="two" id="cbox" style="display:none">
      {{ num('cre','c.re') }} {{ num('cim','c.im') }}
    </div>
  </div>

  <div class="grp"><h2>View</h2>
    {{ num('cx','center x') }}
    {{ num('cy','center y') }}
    {{ num('span','span (width)') }}
    <div class="btns">
      <button class="sec" onclick="zoom(0.5)">zoom in ×2</button>
      <button class="sec" onclick="zoom(2.0)">zoom out ×2</button>
    </div>
    <div class="btns"><button class="sec" onclick="resetView()">reset view</button>
      <button class="sec" onclick="resetAll()">reset all</button></div>
  </div>

  <div class="grp"><h2>Color</h2>
    <div class="two">{{ sel('palette','palette', palettes) }} {{ sel('source','source', sources) }}</div>
    <div class="two">{{ sel('shade','shade', shades) }} {{ sel('norm','normalize', norms) }}</div>
    {{ rng('gamma','gamma',0.3,3.0,0.01) }}
    {{ rng('offset','palette offset',0.0,1.0,0.005) }}
    {{ rng('cycles','palette cycles',0.25,6.0,0.05) }}
    {{ rng('shade_strength','shade strength',0.0,1.0,0.01) }}
    <div class="two">{{ rng('light_az','light angle',0,6.28,0.02) }} {{ rng('light_el','light height',0.1,1.5,0.02) }}</div>
    <label style="margin-top:8px"><span>invert</span>
      <input type="checkbox" id="invert" {{ 'checked' if defaults.invert else '' }} onchange="schedule()"></label>
  </div>

  <div class="grp"><h2>Export</h2>
    <div class="two">
      <select id="long_edge"><option value="1920">1920</option><option value="2560" selected>2560 (2K)</option><option value="3840">3840 (4K)</option></select>
      <select id="ssaa"><option value="1">SSAA 1×</option><option value="2" selected>SSAA 2×</option></select>
    </div>
    <button style="margin-top:8px" onclick="doExport()">export PNG</button>
    <div id="status"></div>
  </div>

  <div class="grp"><h2>Config</h2><div id="cfg"></div></div>
</div>

<script>
const RANGE_IDS = {{ range_ids|tojson }};
const NUM_IDS = ['cx','cy','span','cre','cim'];
const SEL_IDS = ['gate','twist','plane','palette','source','shade','norm'];
const ASPECT = {{ aspect }};
const D = {{ defaults|tojson }};
let timer=null, busyTimer=null;
const IMG=document.getElementById('img'), SPIN=document.getElementById('spin');
function setBusy(b){
  if(b){busyTimer=setTimeout(()=>{SPIN.classList.add('on');IMG.classList.add('busy');},120);}
  else {clearTimeout(busyTimer);SPIN.classList.remove('on');IMG.classList.remove('busy');}
}
IMG.addEventListener('load',()=>setBusy(false));
IMG.addEventListener('error',()=>setBusy(false));

function val(id){const e=document.getElementById(id);
  if(e.type==='checkbox')return e.checked?1:0; return e.value;}
function setval(id,v){const e=document.getElementById(id);
  if(e.type==='checkbox')e.checked=!!v; else e.value=v;
  const lab=document.getElementById('lab_'+id); if(lab)lab.textContent=(+v).toString();}

function params(){
  const p=new URLSearchParams();
  RANGE_IDS.forEach(id=>p.set(id,val(id)));
  NUM_IDS.forEach(id=>p.set(id,val(id)));
  SEL_IDS.forEach(id=>p.set(id,val(id)));
  p.set('invert',val('invert'));
  return p;
}
function render(){
  const p=params(); p.set('pw',700);
  setBusy(true);
  IMG.src='/render?'+p.toString()+'&_t='+Date.now();
  document.getElementById('cfg').textContent=decodeURIComponent(p.toString().replace(/&_t=\d+/,'').replace(/&pw=\d+/,'')).replace(/&/g,'\n').replace(/=/g,' = ');
  document.getElementById('cbox').style.display = val('plane')==='dynamic'?'grid':'none';
}
function schedule(){clearTimeout(timer);timer=setTimeout(render,40);}

function zoom(f){ setval('span', (+val('span')*f)); render(); }
function resetView(){ setval('cx',D.cx);setval('cy',D.cy);setval('span',D.span);render(); }
function resetAll(){ Object.keys(D).forEach(k=>{if(document.getElementById(k))setval(k,D[k]);}); render(); }

document.getElementById('img').addEventListener('click',e=>{
  const im=e.target, r=im.getBoundingClientRect();
  const fx=(e.clientX-r.left)/r.width, fy=(e.clientY-r.top)/r.height;
  const span=+val('span'), cx=+val('cx'), cy=+val('cy'), hc=span/ASPECT;
  setval('cx', cx - span/2 + fx*span);
  setval('cy', cy - hc/2 + fy*hc);
  render();
});
document.getElementById('img').addEventListener('wheel',e=>{
  e.preventDefault();
  const im=e.target, r=im.getBoundingClientRect();
  const fx=(e.clientX-r.left)/r.width, fy=(e.clientY-r.top)/r.height;
  const span=+val('span'), cx=+val('cx'), cy=+val('cy'), hc=span/ASPECT;
  const px=cx-span/2+fx*span, py=cy-hc/2+fy*hc;
  const f=e.deltaY<0?0.8:1.25;
  setval('cx', px+(cx-px)*f); setval('cy', py+(cy-py)*f); setval('span', span*f);
  render();
},{passive:false});

function doExport(){
  const st=document.getElementById('status'); st.textContent='rendering… (4K can take a few minutes)';
  const p=params(); p.set('long_edge',val('long_edge')); p.set('ssaa',val('ssaa'));
  fetch('/export?'+p.toString()).then(r=>r.json()).then(j=>{
    const id=j.job_id;
    const poll=setInterval(()=>{
      fetch('/export_status/'+id).then(r=>r.json()).then(s=>{
        if(s.status==='done'){clearInterval(poll);
          st.innerHTML='saved '+s.path+' ('+s.size[0]+'×'+s.size[1]+') — <a href="/exported/'+id+'" target="_blank">open</a>';}
        else if(s.status==='error'){clearInterval(poll);st.textContent='error: '+s.error;}
      });
    },1500);
  });
}

// wire up all inputs
RANGE_IDS.concat(NUM_IDS).forEach(id=>{
  const e=document.getElementById(id); if(e){e.addEventListener('input',()=>{
    const lab=document.getElementById('lab_'+id); if(lab)lab.textContent=(+e.value).toString(); schedule();});}
});
SEL_IDS.forEach(id=>document.getElementById(id).addEventListener('change',render));
render();
</script>
</body></html>"""

# --- Jinja helper macros via globals ---------------------------------------
from markupsafe import Markup


@app.context_processor
def helpers():
    d = DEFAULTS

    def rng(name, label, lo, hi, step, integer=False):
        v = d[name]
        return Markup(f"""<div class="row"><label><span>{label}</span><b id="lab_{name}">{v}</b></label>
          <input type="range" id="{name}" min="{lo}" max="{hi}" step="{step}" value="{v}"></div>""")

    def num(name, label):
        return Markup(f"""<div class="row"><label><span>{label}</span></label>
          <input type="number" id="{name}" step="any" value="{d[name]}"></div>""")

    def sel(name, label, opts):
        o = "".join(f'<option {"selected" if str(x)==str(d[name]) else ""}>{x}</option>' for x in opts)
        return Markup(f"""<div class="row"><label><span>{label}</span></label>
          <select id="{name}">{o}</select></div>""")

    range_ids = ["beta", "alpha", "power", "max_iter", "gamma", "offset",
                 "cycles", "shade_strength", "light_az", "light_el"]
    return dict(rng=rng, num=num, sel=sel, range_ids=range_ids)


if __name__ == "__main__":
    print("warming up JIT kernel...")
    fastkernel.warmup()
    print("Fractal Studio -> http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, threaded=True, debug=False)
