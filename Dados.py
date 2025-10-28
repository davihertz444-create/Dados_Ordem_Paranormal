from flask import Flask, request, render_template_string, redirect, url_for
import random
from datetime import datetime

app = Flask(__name__)

TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dados — Ordem Paranormal</title>
<style>
body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; background:#0f1724; color:#e6eef8; display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0;}
.card { background: linear-gradient(180deg,#112233, #0b1220); padding:20px; border-radius:12px; box-shadow: 0 8px 30px rgba(2,6,23,0.7); width: 400px; }
h1 { margin:0 0 12px 0; font-size:20px; }
.row { display:flex; gap:8px; margin-bottom:12px; }
button { flex:1; padding:8px; border-radius:8px; border:0; background:#1f6feb; color:white; cursor:pointer; font-weight:600; }
input[type="number"] { width:70px; padding:6px; border-radius:6px; border:1px solid #223344; background:#08101a; color:#dfefff; }
.result { margin-top:12px; padding:10px; background:rgba(255,255,255,0.02); border-radius:8px; font-size:14px; }
.chip { display:inline-block; padding:6px 8px; border-radius:999px; border:1px solid #163047; margin:2px; font-size:13px; }
.fracasso { background:#330000; color:#ff6666; }
.normal { background:#0b1f3a; color:#cfe8ff; }
.sucesso-bom { background:#073d18; color:#8ef5a4; }
.sucesso-extremo { background:#6b5900; color:#ffd700; font-weight:700; }
footer { margin-top:10px; font-size:12px; color:#9fb0c8; text-align:center; }
label { font-size:13px; color:#cfe8ff; }
</style>
</head>
<body>
<div class="card">
<h1>Rolador de Dados — (d6, d10, d12, d20, d100) + DT + Bônus</h1>

<form method="post" action="{{ url_for('dados') }}">
  <div class="row">
    <label>Quantidade:
      <input type="number" name="count" value="{{ form.count }}" min="1" max="100">
    </label>
    <label>DT:
      <input type="number" name="dt" value="{{ form.dt }}" min="0" max="1000">
    </label>
    <label>Bônus:
      <input type="number" name="bonus" value="{{ form.bonus }}" step="1">
    </label>
  </div>

  <div class="row">
    <button type="submit" name="die" value="d6">d6</button>
    <button type="submit" name="die" value="d10">d10</button>
    <button type="submit" name="die" value="d12">d12</button>
    <button type="submit" name="die" value="d20">d20</button>
    <button type="submit" name="die" value="d100">d100</button>
  </div>
</form>

{% if rolled %}
<div class="result">
  <div><strong>Tipo:</strong> {{ die }} &nbsp; &nbsp; <strong>Quantidade:</strong> {{ count }} &nbsp; &nbsp; <strong>Bônus:</strong> {{ bonus }}</div>
  <div style="margin-top:6px;"><strong>Resultados:</strong></div>
  <div style="margin-top:6px;">
    {% for r, c in zip(rolls, classes) %}
      <span class="chip {{ c }}">{{ r }} → {{ c.replace('-',' ') }}</span>
    {% endfor %}
  </div>
  <div style="margin-top:10px;"><strong>Total (soma):</strong> {{ total }}</div>
  {% if dt is not none %}
    <div style="margin-top:8px;">
      <strong>DT:</strong> {{ dt }} &nbsp; — &nbsp;
      {% if successes > 0 %}
        <span class="sucesso-bom">{{ successes }} sucesso(s)</span>
      {% else %}
        <span class="fracasso">0 sucessos</span>
      {% endif %}
    </div>
  {% endif %}
  <div style="margin-top:8px; font-size:12px; color:#9fb0c8;">Rolado em {{ timestamp }}</div>
</div>
{% endif %}

<footer>Feito por Davi</footer>
</div>
</body>
</html>
"""

DICE_MAP = {"d6":6,"d10":10,"d12":12,"d20":20,"d100":100}

def classificar_rolagem(valor, dt):
    if dt is None:
        return ""
    if valor >= dt*2:
        return "sucesso-extremo"
    elif valor >= dt:
        return "sucesso-bom"
    elif valor >= dt/2:
        return "normal"
    else:
        return "fracasso"

# Redireciona a rota raiz para /dados
@app.route("/")
def index_redirect():
    return redirect(url_for("dados"))

@app.route("/dados", methods=["GET","POST"])
def dados():
    if request.method == "GET":
        form = {"count":1,"dt":"","bonus":0}
        return render_template_string(TEMPLATE, rolled=False, form=form, zip=zip)

    # POST
    die = request.form.get("die","d20")
    try:
        count = int(request.form.get("count",1))
        count = max(1,min(count,100))
    except:
        count=1
    try:
        dt_raw = request.form.get("dt","").strip()
        dt = int(dt_raw) if dt_raw != "" else None
    except:
        dt=None
    try:
        bonus = int(request.form.get("bonus",0))
    except:
        bonus=0

    faces = DICE_MAP.get(die,20)
    rolls = [random.randint(1, faces) + bonus for _ in range(count)]
    total = sum(rolls)
    classes = [classificar_rolagem(r, dt) for r in rolls]
    successes = sum(1 for r in rolls if dt is not None and r >= dt)

    form = {"count":count,"dt":(dt if dt is not None else ""), "bonus":bonus}
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return render_template_string(TEMPLATE, rolled=True, die=die, count=count, rolls=rolls,
                                  total=total, dt=dt, successes=successes, timestamp=timestamp,
                                  form=form, classes=classes, bonus=bonus, zip=zip)

if __name__=="__main__":
    app.run(debug=True)
