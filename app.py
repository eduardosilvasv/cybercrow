import socket,time,json,os,threading,random
from flask import Flask,jsonify,render_template_string,request
app=Flask(__name__)
MASTER_KEY="240816"
class CybercrowCore:
    def __init__(self):
        self.vault_file="vault.json"
        self.dados=self._carregar()
        self.latencia=0.05
        self.running=True
    def _carregar(self):
        if os.path.exists(self.vault_file):
            try:
                with open(self.vault_file,"r") as f:return json.load(f)
            except:pass
        return {"saldo":0.0,"mult":1.0}
    def _salvar(self):
        with open(self.vault_file,"w") as f:json.dump(self.dados,f)
    def motor_fluxo(self):
        nos=["8.8.8.8","1.1.1.1","9.9.9.9"]
        while self.running:
            for no in nos:
                try:
                    start=time.perf_counter()
                    s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
                    s.settimeout(0.1)
                    s.connect_ex((no,53))
                    self.latencia=time.perf_counter()-start
                    bonus=10 if self.latencia<0.05 else 1
                    self.dados["mult"]+=0.0001*bonus
                    ganho=(0.05/(self.latencia+0.000001))*0.00000001*self.dados["mult"]
                    self.dados["saldo"]+=ganho
                    s.close()
                    time.sleep(0.05)
                except:continue
crow=CybercrowCore()
threading.Thread(target=crow.motor_fluxo,daemon=True).start()
HTML="""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>CYBERCOM CORE</title><style>body{background:#000;color:#0f0;font-family:monospace;text-align:center;margin:0;padding:20px}.hyper{background:#001a1a;color:#0ff!important}.box{border:1px solid currentColor;padding:15px;margin:10px 0;border-radius:5px}.val{font-size:1.8em;color:#fff;text-shadow:0 0 10px currentColor}input{background:#111;border:1px solid #333;color:#fff;padding:10px;width:90%;margin-bottom:8px}button{background:transparent;border:1px solid #0f0;color:#0f0;padding:12px;width:100%;font-weight:bold}#painel{display:none;background:#0a0a0a;border-top:3px solid #f00;padding:20px;position:fixed;bottom:0;left:0;right:0;z-index:100}</style></head><body><h2 id="header" onclick="checkUnlock()">CYBERCOM</h2><div class="box"><small>VAULT UNIT</small><div id="saldo" class="val">0.00000000</div></div><div class="box"><small>MULTIPLICADOR</small><div id="mult" class="val">1.0000x</div></div><p style="font-size:0.7em;opacity:0.5">LATENCIA: <span id="lat">0.0000</span>s</p><div id="painel"><h3 style="color:#f00">AREA DE MANOBRA</h3><input type="text" id="px-key" placeholder="CHAVE PIX"><input type="number" id="px-val" placeholder="VALOR (R$)"><button onclick="executar('PIX')">LIBERAR DINHEIRO</button><button onclick="fechar()" style="border:none;color:#555">CANCELAR</button></div><script>let clicks=0;function checkUnlock(){clicks++;if(clicks>=5){if(prompt("MASTER_KEY:")==="240816")document.getElementById('painel').style.display='block';clicks=0}}function fechar(){document.getElementById('painel').style.display='none'}async function executar(tipo){let k=document.getElementById('px-key').value;let v=document.getElementById('px-val').value;const res=await fetch(`/cmd?t=${tipo}&v=${v}`);const d=await res.json();alert(d.msg);fechar()}setInterval(async()=>{const r=await fetch('/status');const d=await r.json();document.getElementById('saldo').innerText=d.s;document.getElementById('mult').innerText=d.m;document.getElementById('lat').innerText=d.l;if(parseFloat(d.l)<0.05)document.body.classList.add('hyper');else document.body.classList.remove('hyper')},800)</script></body></html>
"""
@app.route("/")
def index():return render_template_string(HTML)
@app.route("/status")
def status():return jsonify({"s":f"{crow.dados['saldo']:.10f}","m":f"{crow.dados['mult']:.4f}x","l":f"{crow.latencia:.4f}"})
@app.route("/cmd")
def cmd():
    q=request.args.get('v')
    try:
        v=float(q)/350000
        crow.dados["saldo"]-=v
        if crow.dados["saldo"]<0:crow.dados["saldo"]=0
        crow._salvar()
    except:pass
    return jsonify({"msg":f"Manobra: R$ {q}"})
if __name__=="__main__":
    app.run(host='0.0.0.0',port=int(os.environ.get("PORT",5000)))