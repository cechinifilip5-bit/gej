import base64
import json
import ssl
import socket
import requests
import websocket
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

# --- PROTOKOŁY STEROWANIA SMART TV ---

def send_samsung(ip, cmd):
    key_map = {
        "power": "KEY_POWER",
        "mute": "KEY_MUTE",
        "vol_up": "KEY_VOLUP",
        "vol_down": "KEY_VOLDOWN",
        "home": "KEY_HOME"
    }
    name_b64 = base64.b64encode(b"FlipperRemote").decode()
    payload = json.dumps({
        "method": "ms.remote.control",
        "params": {
            "Cmd": "Click",
            "DataOfCmd": key_map.get(cmd, "KEY_POWER"),
            "Option": "false",
            "TypeOfRemote": "SendRemoteKey"
        }
    })
    errors = []
    for url in [
        f"wss://{ip}:8002/api/v2/channels/samsung.remote.control?name={name_b64}",
        f"ws://{ip}:8001/api/v2/channels/samsung.remote.control?name={name_b64}",
    ]:
        try:
            ws = websocket.create_connection(
                url, timeout=4, sslopt={"cert_reqs": ssl.CERT_NONE}
            )
            ws.send(payload)
            ws.close()
            return True, f"Samsung ({ip}): wysłano {key_map[cmd]}"
        except Exception as e:
            errors.append(str(e))
    return False, "Samsung błąd połączenia: " + " | ".join(errors)


def send_roku(ip, cmd):
    key_map = {
        "power": "PowerOff",
        "mute": "VolumeMute",
        "vol_up": "VolumeUp",
        "vol_down": "VolumeDown",
        "home": "Home"
    }
    r = requests.post(f"http://{ip}:8060/keypress/{key_map.get(cmd, 'PowerOff')}", timeout=4)
    return r.ok, f"Roku ({ip}): HTTP {r.status_code}"


def send_philips(ip, cmd):
    key_map = {
        "power": "Standby",
        "mute": "Mute",
        "vol_up": "VolumeUp",
        "vol_down": "VolumeDown",
        "home": "Home"
    }
    for ver in ["6", "1"]:
        try:
            r = requests.post(
                f"http://{ip}:1925/{ver}/input/key",
                json={"key": key_map.get(cmd, "Standby")},
                timeout=3
            )
            if r.ok:
                return True, f"Philips ({ip}): wysłano {key_map[cmd]}"
        except Exception:
            pass
    return False, f"Philips ({ip}): brak odpowiedzi na porcie 1925"


def send_sony(ip, cmd, psk="0000"):
    ircc_map = {
        "power": "AAAAAQAAAAEAAAAvAw==",
        "mute": "AAAAAQAAAAEAAAAUAw==",
        "vol_up": "AAAAAQAAAAEAAAASAw==",
        "vol_down": "AAAAAQAAAAEAAAATAw==",
        "home": "AAAAAQAAAAEAAABgAw=="
    }
    code = ircc_map.get(cmd, ircc_map["power"])
    body = f"""<?xml version="1.0"?>
    <s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
      <s:Body>
        <u:X_SendIRCC xmlns:u="urn:schemas-sony-com:service:IRCC:1">
          <IRCCCode>{code}</IRCCCode>
        </u:X_SendIRCC>
      </s:Body>
    </s:Envelope>"""
    headers = {
        "Content-Type": "text/xml; charset=UTF-8",
        "SOAPACTION": '"urn:schemas-sony-com:service:IRCC:1#X_SendIRCC"',
        "X-Auth-PSK": psk or "0000"
    }
    r = requests.post(f"http://{ip}/sony/IRCC", data=body, headers=headers, timeout=4)
    return r.ok, f"Sony Bravia ({ip}): HTTP {r.status_code}"


@app.route("/api/tv", methods=["POST"])
def api_tv():
    data = request.get_json(force=True)
    brand = data.get("brand", "samsung")
    ip = data.get("ip", "").strip()
    cmd = data.get("cmd", "power")
    psk = data.get("psk", "0000")

    if not ip:
        return jsonify({"ok": False, "msg": "Wpisz lokalne IP telewizora (np. 192.168.1.50)"})

    try:
        if brand == "samsung":
            ok, msg = send_samsung(ip, cmd)
        elif brand == "roku":
            ok, msg = send_roku(ip, cmd)
        elif brand == "philips":
            ok, msg = send_philips(ip, cmd)
        elif brand == "sony":
            ok, msg = send_sony(ip, cmd, psk)
        else:
            ok, msg = False, "Nieznana marka TV"
    except Exception as e:
        ok, msg = False, f"Błąd sieci: {e}"

    return jsonify({"ok": ok, "msg": msg})


HTML_UI = r"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Flipper Real Wi-Fi TV</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: "Courier New", monospace; }
  body { background: #121418; min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 14px; }
  .flipper {
    width: min(96vw, 400px); background: linear-gradient(155deg, #f6f7f9, #d5d9e0);
    border-radius: 34px; padding: 18px; border: 3px solid #bfc4ce;
    box-shadow: 0 22px 55px rgba(0,0,0,0.7);
  }
  .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
  .logo { font-weight: 900; font-size: 14px; color: #ff7700; letter-spacing: 2px; }
  .badge { font-size: 11px; font-weight: 900; color: #222; background: #ff8c1a; padding: 2px 7px; border-radius: 6px; }
  .bezel { background: #181a1f; border-radius: 16px; padding: 10px; }
  .lcd {
    background: #ff8c1a; border: 3px solid #241404; border-radius: 8px;
    padding: 10px; color: #140c02; min-height: 195px; display: flex; flex-direction: column; gap: 8px;
  }
  .row { display: flex; gap: 6px; }
  input, select {
    width: 100%; background: #ffa64d; border: 2px solid #140c02; color: #140c02;
    font-weight: 900; padding: 7px; border-radius: 6px; font-size: 13px;
  }
  #log {
    background: rgba(20,12,2,0.12); border: 2px solid #140c02; border-radius: 6px;
    padding: 7px; font-size: 11.5px; font-weight: 900; min-height: 62px; word-break: break-word;
  }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 16px; }
  button {
    padding: 14px 10px; border-radius: 14px; border: 2px solid #b8bec8;
    background: #eef0f4; color: #1a1c20; font-weight: 900; font-size: 14px; cursor: pointer;
    box-shadow: 0 4px 10px rgba(0,0,0,0.14);
  }
  button:active { transform: scale(0.95); background: #ff7700; color: #fff; }
  .pwr { grid-column: span 2; background: #ff3b30; color: #fff; border-color: #c62828; font-size: 16px; }
</style>
</head>
<body>
<div class="flipper">
  <div class="top">
    <div class="logo">FLIPPER REAL TV</div>
    <div class="badge">LAN WI-FI</div>
  </div>
  <div class="bezel">
    <div class="lcd">
      <div style="font-size:12px;font-weight:900;border-bottom:2px solid #140c02;padding-bottom:3px;">
        PRAWDZIWE STEROWANIE SMART TV
      </div>
      <div class="row">
        <select id="brand">
          <option value="samsung">Samsung Smart TV</option>
          <option value="roku">Roku TV</option>
          <option value="philips">Philips Smart TV</option>
          <option value="sony">Sony Bravia (PSK)</option>
        </select>
      </div>
      <div class="row">
        <input id="ip" type="text" placeholder="IP telewizora (np. 192.168.1.50)" value="192.168.1.">
        <input id="psk" type="text" placeholder="PSK (Sony)" style="width:95px;display:none;" value="0000">
      </div>
      <div id="log">> Wpisz IP telewizora z ustawień sieci TV i kliknij przycisk.</div>
    </div>
  </div>

  <div class="grid">
    <button class="pwr" onclick="send('power')">⏻ WYŁĄCZ / WŁĄCZ TV</button>
    <button onclick="send('mute')">🔇 WYCISZ</button>
    <button onclick="send('home')">🏠 MENU / HOME</button>
    <button onclick="send('vol_up')">🔊 GŁOŚNIEJ</button>
    <button onclick="send('vol_down')">🔉 CISZEJ</button>
  </div>
</div>

<script>
const brandEl = document.getElementById('brand');
const pskEl = document.getElementById('psk');
const logEl = document.getElementById('log');

brandEl.onchange = () => {
  pskEl.style.display = brandEl.value === 'sony' ? 'block' : 'none';
};

async function send(cmd) {
  const ip = document.getElementById('ip').value.trim();
  const brand = brandEl.value;
  const psk = pskEl.value.trim();
  logEl.textContent = `> Wysyłanie [${cmd}] do ${ip}...`;
  try {
    const res = await fetch('/api/tv', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ brand, ip, cmd, psk })
    });
    const data = await res.json();
    logEl.textContent = (data.ok ? '[✓] ' : '[!] ') + data.msg;
  } catch (e) {
    logEl.textContent = '[!] Błąd połączenia z lokalnym serwerem: ' + e;
  }
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return Response(HTML_UI, mimetype="text/html")

if __name__ == "__main__":
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "127.0.0.1"
    print(f"\n>>> Otwórz w Safari (to samo Wi-Fi): http://{local_ip}:5000\n")
    app.run(host="0.0.0.0", port=5000)
