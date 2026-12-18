from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
import sqlite3
from datetime import datetime

app = FastAPI(title="Solar Monitor API - WEC Power")
DB = "solar.db"
TARIFF = 250

BATTERY_CAPACITY_WH = 5120
BATTERY_FULL_VOLTAGE = 54.0
BATTERY_EMPTY_VOLTAGE = 44.0

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            panel_id INTEGER,
            watts REAL,
            voltage REAL,
            current REAL,
            temperature REAL,
            created_at TEXT
        )
    """)
    conn.commit()
    return conn

get_db().close()

panels = [
    {"id": 1, "name": "Panel A16 - Rooftop", "watts": 550},
    {"id": 2, "name": "Panel B12 - Backyard", "watts": 450},
    {"id": 3, "name": "Panel C08 - Balcony", "watts": 300},
]

class ReadingIn(BaseModel):
    panel_id: int = Field(1, ge=1, le=3)
    watts: float = Field(..., ge=0, le=600)
    voltage: float = Field(..., ge=0, le=60)
    current: float = 5
    temperature: float = 30

@app.get("/health")
def health():
    return {"status": "ok", "service": "solar-monitor-api", "time": datetime.now().isoformat()}
@app.get("/")
def dashboard():
    html = """<html><head><title>Solar Monitor - Elegushi, Lagos</title><meta name="viewport" content="width=device-width, initial-scale=1"><style>{box-sizing:border-box}body{font-family:'Segoe UI',Arial;background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);padding:15px;margin:0;min-height:100vh;color:#fff}.card{background:rgba(255,255,255,0.97);color:#222;padding:22px;border-radius:20px;max-width:650px;margin:auto}.current{text-align:center;background:linear-gradient(135deg,#ff8c00,#ffb347);color:white;border-radius:16px;padding:18px;margin:14px 0}.current div{font-size:52px;font-weight:900}.money{background:linear-gradient(135deg,#0f7a2e,#2ecc71);color:white;border-radius:16px;padding:14px;margin:10px 0;text-align:center}.money b{font-size:28px}select,input{padding:11px;margin:5px 0;border:1px solid #ddd;border-radius:10px;width:100%;font-size:15px}.row{display:flex;gap:8px}.row input{flex:1}button{background:#0f7a2e;color:white;padding:12px;border:none;border-radius:10px;cursor:pointer;font-weight:700;width:100%;margin-top:6px;font-size:15px}.auto{background:#111}.auto.on{background:#ff8c00}.danger{background:#d32f2f}li{background:#e8f5e8;padding:10px;margin:6px 0;border-radius:10px;list-style:none;display:flex;justify-content:space-between}ul{padding:0}canvas{width:100%;height:140px;background:#f9f9f9;border-radius:12px;margin-top:10px}.pill{display:inline-block;background:#e8f5e8;color:#0f7a2e;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700}.bms{background:#111;color:white;border-radius:16px;padding:14px;margin:10px 0}.bar{height:14px;background:#333;border-radius:10px;overflow:hidden;margin:8px 0}.bar div{height:100%;background:#2ecc71}.top{display:flex;gap:10px}.box{flex:1;background:#f2f7f2;border-radius:14px;padding:12px;text-align:center}.box b{font-size:11px;color:#888}.box div{font-size:20px;font-weight:800}</style></head><body><div class="card"><h1 style="color:#0f7a2e;text-align:center;margin:0">☀️ Solar Monitor</h1><div style="text-align:center;color:#777">By Prince Gabriel • Elegushi, Lagos • WEC Power</div><label><b>Select Panel</b></label><select id="panel" onchange="load()"><option value="1">Panel A16 - Rooftop (550W)</option><option value="2">Panel B12 - Backyard (450W)</option><option value="3">Panel C08 - Balcony (300W)</option></select><div class="current"><div><span id="current">...</span></div><span>Current Power • Latest Reading</span></div><div class="bms"><b>🔋 BMS - Battery Management</b><div style="display:flex;justify-content:space-between;margin-top:8px"><span>Charge: <b id="bmsSoc">--%</b></span><span id="bmsState">--</span><span><span id="bmsVolt">--</span>V</span></div><div class="bar"><div id="bmsBar" style="width:50%"></div></div><div style="font-size:12px;color:#aaa">Capacity 5.12 kWh • <span id="bmsKwh">--</span> kWh stored</div></div><div class="money">💰 Today: <b>₦<span id="saved">0</span></b> saved • <span id="todayKwh">0</span> kWh • <span id="todayCount">0</span> readings today</div><div class="top"><div class="box"><b>TOTAL</b><div><span id="total">0</span>W</div></div><div class="box"><b>READINGS</b><div><span id="count">0</span></div></div><div class="box"><b>STATUS</b><div style="color:#0f7a2e">● LIVE</div></div></div><canvas id="chart" width="500" height="140"></canvas><h3>⚡ Add Reading</h3><div class="row"><input id="watts" type="number" placeholder="Watts e.g 480"><input id="voltage" type="number" placeholder="Voltage e.g 24.5"></div><button onclick="addReading()">Send Reading ⚡</button><button class="auto" id="autoBtn" onclick="toggleAuto()">▶️ Start Auto Mode (every 5s)</button><button class="danger" onclick="deleteLast()">Delete Last ❌</button><h3>Recent Readings <span class="pill" id="panelName">Panel A16</span></h3><ul id="list"></ul><div style="text-align:center;color:#888;font-size:12px">Tariff ₦250/kWh • BMS v1</div><script>let auto=false,timer=null;function pid(){return document.getElementById('panel').value}function maxW(){return pid()==1?600:pid()==2?500:350}function pname(){return pid()==1?'Panel A16':pid()==2?'Panel B12':'Panel C08'}async function load(){let t=await(await fetch('/panels/'+pid()+'/total')).json();document.getElementById('current').innerText=t.latest_watts+'W';document.getElementById('total').innerText=t.total_watts;document.getElementById('count').innerText=t.count;document.getElementById('panelName').innerText=pname();let d=await(await fetch('/panels/'+pid()+'/daily')).json();document.getElementById('saved').innerText=d.saved_naira;document.getElementById('todayKwh').innerText=d.kwh;document.getElementById('todayCount').innerText=d.today_count;let b=await(await fetch('/bms/status')).json();document.getElementById('bmsSoc').innerText=b.soc_percent+'%';document.getElementById('bmsState').innerText=b.state;document.getElementById('bmsVolt').innerText=b.battery_voltage;document.getElementById('bmsKwh').innerText=b.stored_kwh;document.getElementById('bmsBar').style.width=b.soc_percent+'%';let r=await(await fetch('/readings?panel_id='+pid())).json();let h='';for(let i=0;i<r.length;i++){h+='<li><span>⚡ '+r[i].watts+'W - '+r[i].voltage+'V</span><span style="color:#888;font-size:12px">'+pname()+'</span></li>'}document.getElementById('list').innerHTML=h;let c=document.getElementById('chart');let ctx=c.getContext('2d');ctx.clearRect(0,0,500,140);ctx.fillStyle='#ff8c00';for(let i=0;i<r.length;i++){let hh=Math.min(r[i].watts/10,120);ctx.fillRect(20+i*45,130-hh,28,hh)}}async function addReading(){let w=Number(document.getElementById('watts').value);let v=Number(document.getElementById('voltage').value);if(!w||!v){alert('Enter Watts and Voltage');return}if(w>maxW()){alert('Too high! Max '+maxW()+'W');return}if(v>60){alert('Voltage too high! Max 60V');return}await fetch('/readings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({panel_id:Number(pid()),watts:w,voltage:v,current:5,temperature:30})});document.getElementById('watts').value='';document.getElementById('voltage').value='';load()}async function autoOne(){let cfg=pid()==1?[350,550]:pid()==2?[250,450]:[150,300];let w=Math.floor(Math.random()(cfg[1]-cfg[0])+cfg[0]);let v=(Math.random()*4+22).toFixed(1);await fetch('/readings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({panel_id:Number(pid()),watts:w,voltage:Number(v),current:5,temperature:30})});load()}function toggleAuto(){auto=!auto;let b=document.getElementById('autoBtn');if(auto){b.innerText='⏸️ Stop Auto Mode';b.classList.add('on');autoOne();timer=setInterval(autoOne,5000)}else{b.innerText='▶️ Start Auto Mode (every 5s)';b.classList.remove('on');clearInterval(timer)}}async function deleteLast(){if(!confirm('Delete last reading?'))return;await fetch('/readings/last?panel_id='+pid(),{method:'DELETE'});load()}load();setInterval(load,5000);</script></div></body></html>"""
    return HTMLResponse(html)

@app.get("/panels")
def list_panels():
    return panels

@app.get("/readings")
def list_readings(panel_id: int = 0):
    conn = get_db()
    if panel_id:
        rows = conn.execute("SELECT panel_id, watts, voltage, current, temperature FROM readings WHERE panel_id=? ORDER BY id DESC LIMIT 50", (panel_id,)).fetchall()
    else:
        rows = conn.execute("SELECT panel_id, watts, voltage, current, temperature FROM readings ORDER BY id DESC LIMIT 50").fetchall()
    conn.close()
    return [{"panel_id": r[0], "watts": r[1], "voltage": r[2], "current": r[3], "temperature": r[4]} for r in rows]

@app.post("/readings")
def create_reading(reading: ReadingIn):
    conn = get_db()
    conn.execute("INSERT INTO readings (panel_id, watts, voltage, current, temperature, created_at) VALUES (?, ?, ?, ?, ?, ?)", (reading.panel_id, reading.watts, reading.voltage, reading.current, reading.temperature, datetime.now().isoformat()))
    conn.commit(); conn.close()
    return {"message": "Reading saved"}

@app.delete("/readings/last")
def delete_last(panel_id: int = 0):
    conn = get_db()
    if panel_id:
        conn.execute("DELETE FROM readings WHERE id = (SELECT MAX(id) FROM readings WHERE panel_id=?)", (panel_id,))
    else:
        conn.execute("DELETE FROM readings WHERE id = (SELECT MAX(id) FROM readings)")
    conn.commit(); conn.close()
    return {"message": "Last deleted"}

@app.get("/panels/{panel_id}/total")
def panel_total(panel_id: int):
    conn = get_db()
    row = conn.execute("SELECT SUM(watts), COUNT(*), (SELECT watts FROM readings WHERE panel_id=? ORDER BY id DESC LIMIT 1) FROM readings WHERE panel_id=?", (panel_id, panel_id)).fetchone()
    conn.close()
    return {"panel_id": panel_id, "total_watts": row[0] if row[0] else 0, "count": row[1] if row[1] else 0, "latest_watts": row[2] if row[2] else 0}

@app.get("/panels/{panel_id}/daily")
def panel_daily(panel_id: int):
    conn = get_db()
    today = datetime.now().date().isoformat()
    row = conn.execute("SELECT SUM(watts), COUNT(*) FROM readings WHERE panel_id=? AND substr(created_at,1,10)=?", (panel_id, today)).fetchone()
    conn.close()
    total = row[0] if row[0] else 0
    kwh = round(total / 1000, 2)
    saved = round(kwh * TARIFF, 2)
    return {"panel_id": panel_id, "today_watts": total, "today_count": row[1] if row[1] else 0, "kwh": kwh, "saved_naira": saved}

@app.get("/bms/status")
def bms_status():
    conn = get_db()
    row = conn.execute("SELECT AVG(voltage), SUM(watts) FROM readings WHERE created_at >= datetime('now','-1 hour')").fetchone()
    conn.close()
    avg_v = row[0] if row and row[0] else 48.0
    soc = max(0, min(100, int((avg_v - BATTERY_EMPTY_VOLTAGE) / (BATTERY_FULL_VOLTAGE - BATTERY_EMPTY_VOLTAGE) * 100)))
    state = "CHARGING ⚡" if (row[1] or 0) > 100 else "DISCHARGING 🔋" if soc > 20 else "LOW BATTERY ⚠️"
    stored = round(BATTERY_CAPACITY_WH * soc / 100 / 1000, 2)
    return {"soc_percent": soc, "battery_voltage": round(avg_v, 1), "state": state, "capacity_kwh": BATTERY_CAPACITY_WH / 1000, "stored_kwh": stored, "updated_at": datetime.now().isoformat()}