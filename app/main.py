import os
import threading
import time
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)
STARTED_AT = datetime.now(timezone.utc).isoformat()
STAGES = ["Build", "Test", "Docker image", "Deploy", "Health check", "Live"]
_lock = threading.Lock()
_next_id = 4
_deployments = [
    {"id": 1, "app": "client-storefront", "env": "production", "version": "v1.4.0", "stage": 5, "status": "live", "created_at": STARTED_AT},
    {"id": 2, "app": "booking-api", "env": "production", "version": "v2.1.3", "stage": 5, "status": "live", "created_at": STARTED_AT},
    {"id": 3, "app": "admin-dashboard", "env": "staging", "version": "v0.9.7", "stage": 2, "status": "running", "created_at": STARTED_AT},
]

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DeployDesk Pro — SamDeploy Demo 3 · CI/CD application</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:#0b1220;color:#eef2ff}
header,main{max-width:980px;margin:auto;padding:24px 20px 8px}main{padding-bottom:40px}
.badge{display:inline-block;background:#7c3aed;padding:4px 12px;border-radius:999px;font-size:13px}
h1{margin:10px 0 4px;font-size:34px}.sub{color:#c4b5fd;margin:0 0 6px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:14px 0}
.stat{background:#141b33;border:1px solid #2e3560;border-radius:14px;padding:14px;text-align:center}
.stat b{font-size:26px;display:block}.stat span{color:#c4b5fd;font-size:13px}
.card{background:#141b33;border:1px solid #2e3560;border-radius:16px;padding:18px;margin:14px 0}
label{font-size:13px;color:#c4b5fd;display:block;margin-bottom:5px}
input,select{width:100%;padding:11px;border-radius:10px;border:1px solid #3b4478;background:#0b1220;color:#eef2ff;font:inherit}
.row{display:grid;grid-template-columns:2fr 1fr 1fr auto;gap:10px;align-items:end}
button{padding:11px 16px;border:0;border-radius:10px;background:#7c3aed;color:#fff;font-weight:600;cursor:pointer}
button:hover{background:#6d28d9}.ghost{background:#232c52}.danger{background:#7f1d1d}
.dep{background:#0e1830;border:1px solid #2e3560;border-radius:14px;padding:16px;margin:12px 0}
.dep h3{margin:0}.meta{color:#b6c2e8;font-size:14px;margin:4px 0 12px}
.pipe{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.stage{flex:1;min-width:105px;text-align:center;padding:9px 4px;border-radius:10px;background:#1b2447;color:#8b98c9;font-size:13px}
.stage.done{background:#14532d;color:#bbf7d0}.stage.now{background:#7c3aed;color:#fff;font-weight:700}
.bar{height:9px;background:#1b2447;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;background:#22c55e;transition:width .5s}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}.actions button{padding:8px 13px;font-size:14px}
.pill{font-size:11px;padding:2px 9px;border-radius:999px;background:#312e81;color:#c7d2fe}
.live{background:#14532d;color:#bbf7d0}.running{background:#713f12;color:#fde68a}.rolled-back{background:#7f1d1d;color:#fecaca}
#msg{color:#86efac;min-height:20px}.err{color:#fca5a5!important}
footer{color:#7c8db5;font-size:13px;text-align:center;padding:0 20px 30px}
@media(max-width:700px){.row{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}}
</style></head><body>
<header>
<span class="badge">SamDeploy Demo 3 · Pro ₹9,999 · CI/CD working application</span>
<h1>⚙️ DeployDesk Pro</h1>
<p class="sub">A working deployment-pipeline application. Create a deployment and watch it move through Build → Test → Docker → Deploy → Health check → Live.</p>
<p class="sub" id="health">Checking server…</p>
</header>
<main>
<section class="stats">
<div class="stat"><b id="s-total">–</b><span>Deployments</span></div>
<div class="stat"><b id="s-live">–</b><span>Live</span></div>
<div class="stat"><b id="s-running">–</b><span>Running</span></div>
<div class="stat"><b id="s-rb">–</b><span>Rolled back</span></div>
</section>
<section class="card">
<h2 style="margin-top:0">New deployment</h2>
<div class="row">
<div><label>Application name *</label><input id="app" placeholder="e.g. my-shop-website" maxlength="60"></div>
<div><label>Environment</label><select id="env"><option>production</option><option>staging</option></select></div>
<div><label>Version</label><input id="version" placeholder="v1.0.0" maxlength="20"></div>
<button id="create">▶ Run pipeline</button>
</div>
<p id="msg"></p>
</section>
<section class="card"><h2 style="margin-top:0">Pipelines</h2><div id="list">Loading…</div></section>
</main>
<footer>Public demo by SamDeploy — simulated pipeline, no real client data. Please don't enter private information.<br>
Deployed by SamDeploy · Fixed-cost application deployment · <a href="https://github.com/samdeploy-DevOps" style="color:#c4b5fd">GitHub</a></footer>
<script>
let deps=[];const STAGES=["Build","Test","Docker image","Deploy","Health check","Live"];
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function msg(t,err=false){$('msg').textContent=t;$('msg').className=err?'err':''}
async function api(p,o){const r=await fetch(p,o);const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.error||'Request failed');return d}
async function load(){
 try{
  const h=await api('/health');
  $('health').textContent='● Server live · started '+new Date(h.started_at).toLocaleString();
  deps=(await api('/api/deployments')).deployments;render();
 }catch(e){$('health').textContent='Server waking up… refresh in a few seconds.';$('list').textContent='Could not load yet. Free hosting can take ~30 seconds to wake.'}
}
function render(){
 $('s-total').textContent=deps.length;
 $('s-live').textContent=deps.filter(d=>d.status==='live').length;
 $('s-running').textContent=deps.filter(d=>d.status==='running').length;
 $('s-rb').textContent=deps.filter(d=>d.status==='rolled-back').length;
 $('list').innerHTML=deps.slice().reverse().map(d=>`
 <article class="dep">
  <h3>${esc(d.app)} <span class="pill ${esc(d.status)}">${esc(d.status)}</span></h3>
  <p class="meta">${esc(d.env)} · ${esc(d.version)} · pipeline ${Math.round((d.stage+1)/6*100)}% complete</p>
  <div class="pipe">${STAGES.map((s,i)=>`<div class="stage ${i<d.stage||d.status==='live'?'done':i===d.stage?'now':''}">${i<d.stage||d.status==='live'?'✓ ':''}${s}</div>`).join('')}</div>
  <div class="bar"><i style="width:${(d.stage+1)/6*100}%"></i></div>
  <div class="actions">
   ${d.status==='running'?`<button onclick="advance(${d.id})">Next stage →</button>`:''}
   ${d.status==='live'?`<button class="danger" onclick="rollback(${d.id})">Rollback</button>`:''}
   ${d.status==='rolled-back'?`<button onclick="redeploy(${d.id})">Redeploy</button>`:''}
   <button class="ghost" onclick="del(${d.id})">Delete</button>
  </div>
 </article>`).join('')||'<p>No deployments yet. Create one above.</p>';
}
async function act(id,action){try{await api(`/api/deployments/${id}/${action}`,{method:'POST'});await load()}catch(e){msg(e.message,true)}}
const advance=id=>act(id,'advance'), rollback=id=>act(id,'rollback'), redeploy=id=>act(id,'redeploy');
async function del(id){if(!confirm('Delete this deployment?'))return;try{await api('/api/deployments/'+id,{method:'DELETE'});await load()}catch(e){msg(e.message,true)}}
$('create').onclick=async()=>{
 const app=$('app').value.trim();if(!app){msg('Please enter an application name.',true);return}
 try{
  const d=await api('/api/deployments',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({app,env:$('env').value,version:$('version').value.trim()||'v1.0.0'})});
  $('app').value='';$('version').value='';
  msg('Pipeline started for '+d.deployment.app+' — watch it go live automatically ✓');
  await load();
  const timer=setInterval(async()=>{await load();const cur=deps.find(x=>x.id===d.deployment.id);if(!cur||cur.status!=='running')clearInterval(timer)},1600);
 }catch(e){msg(e.message,true)}
};
load();
</script></body></html>
"""


def _advance_later(dep_id):
    for _ in range(5):
        time.sleep(1.4)
        with _lock:
            dep = next((d for d in _deployments if d["id"] == dep_id), None)
            if not dep or dep["status"] != "running":
                return
            if dep["stage"] < 5:
                dep["stage"] += 1
            if dep["stage"] >= 5:
                dep["status"] = "live"
                return


@app.get("/")
def index():
    return PAGE


@app.get("/health")
def health():
    return jsonify(status="ok", started_at=STARTED_AT, app="DeployDesk Pro")


@app.get("/api/deployments")
def list_deployments():
    with _lock:
        return jsonify(deployments=list(_deployments))


@app.post("/api/deployments")
def create_deployment():
    global _next_id
    data = request.get_json(silent=True) or {}
    name = str(data.get("app", "")).strip()[:60]
    if not name:
        return jsonify(error="Application name is required"), 400
    env = data.get("env") if data.get("env") in ("production", "staging") else "production"
    version = str(data.get("version", "v1.0.0")).strip()[:20] or "v1.0.0"
    with _lock:
        dep = {"id": _next_id, "app": name, "env": env, "version": version,
               "stage": 0, "status": "running",
               "created_at": datetime.now(timezone.utc).isoformat()}
        _next_id += 1
        _deployments.append(dep)
    threading.Thread(target=_advance_later, args=(dep["id"],), daemon=True).start()
    return jsonify(deployment=dep), 201


@app.post("/api/deployments/<int:dep_id>/advance")
def advance(dep_id):
    with _lock:
        dep = next((d for d in _deployments if d["id"] == dep_id), None)
        if not dep:
            return jsonify(error="Deployment not found"), 404
        if dep["status"] == "running" and dep["stage"] < 5:
            dep["stage"] += 1
            if dep["stage"] >= 5:
                dep["status"] = "live"
        return jsonify(deployment=dep)


@app.post("/api/deployments/<int:dep_id>/rollback")
def rollback(dep_id):
    with _lock:
        dep = next((d for d in _deployments if d["id"] == dep_id), None)
        if not dep:
            return jsonify(error="Deployment not found"), 404
        dep["status"] = "rolled-back"
        dep["stage"] = 3
        return jsonify(deployment=dep)


@app.post("/api/deployments/<int:dep_id>/redeploy")
def redeploy(dep_id):
    with _lock:
        dep = next((d for d in _deployments if d["id"] == dep_id), None)
        if not dep:
            return jsonify(error="Deployment not found"), 404
        dep["status"] = "running"
        dep["stage"] = 0
    threading.Thread(target=_advance_later, args=(dep_id,), daemon=True).start()
    return jsonify(deployment=dep)


@app.delete("/api/deployments/<int:dep_id>")
def delete_deployment(dep_id):
    with _lock:
        before = len(_deployments)
        _deployments[:] = [d for d in _deployments if d["id"] != dep_id]
        if len(_deployments) == before:
            return jsonify(error="Deployment not found"), 404
    return jsonify(deleted=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
