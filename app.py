from flask import Flask, Response

app = Flask(__name__)

FLIPPER_HTML = r"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<title>Flipper Zero</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
  html, body {
    width: 100%; height: 100%; background: #111317;
    font-family: "Courier New", Courier, monospace;
    display: flex; align-items: center; justify-content: center;
    overflow: hidden; touch-action: manipulation;
  }

  .flipper {
    width: min(94vw, 400px);
    background: linear-gradient(155deg, #f7f8fa, #d8dce3);
    border-radius: 36px;
    padding: 18px 18px 24px;
    border: 3px solid #c2c7d0;
    box-shadow: 0 25px 60px rgba(0,0,0,0.7), inset 0 2px 4px rgba(255,255,255,0.95);
  }

  .top {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 12px; padding: 0 6px;
  }
  .logo { font-weight: 900; font-size: 14px; letter-spacing: 2px; color: #ff7700; }
  .led-box { display: flex; align-items: center; gap: 7px; font-size: 11px; font-weight: 900; color: #555; }
  .led { width: 12px; height: 12px; border-radius: 50%; background: #2b2b2b; border: 2px solid #888; }
  .led.ir { background: #ff1744; box-shadow: 0 0 12px #ff1744; }
  .led.ble { background: #00b0ff; box-shadow: 0 0 12px #00b0ff; }
  .led.wifi { background: #ff9100; box-shadow: 0 0 12px #ff9100; }
  .led.sub { background: #00e676; box-shadow: 0 0 12px #00e676; }

  .bezel {
    background: #181a1f; border-radius: 18px; padding: 11px;
    box-shadow: inset 0 4px 10px rgba(0,0,0,0.85);
  }

  .lcd {
    width: 100%; height: 215px;
    background: #ff8c1a;
    background-image:
      linear-gradient(rgba(0,0,0,0.05) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,0,0,0.05) 1px, transparent 1px);
    background-size: 3px 3px;
    border-radius: 8px; border: 3px solid #241404;
    box-shadow: inset 0 0 18px rgba(0,0,0,0.28);
    color: #140c02; padding: 8px 10px;
    display: flex; flex-direction: column; overflow: hidden;
  }

  .status {
    display: flex; justify-content: space-between;
    font-size: 11px; font-weight: 900;
    border-bottom: 2px solid #140c02; padding-bottom: 3px; margin-bottom: 6px;
  }

  .content { flex: 1; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; }

  .menu { list-style: none; display: flex; flex-direction: column; gap: 3px; }
  .item {
    padding: 4px 6px; font-size: 13px; font-weight: 900;
    border-radius: 4px; display: flex; justify-content: space-between;
  }
  .item.sel { background: #140c02; color: #ff8c1a; }

  .ascii { font-size: 11px; line-height: 1.15; font-weight: 900; white-space: pre; text-align: center; }
  .log { font-size: 11.5px; font-weight: 800; line-height: 1.38; flex: 1; }

  .bar-wrap { width: 100%; height: 14px; border: 2px solid #140c02; padding: 1px; margin-top: 6px; }
  .bar { height: 100%; width: 0%; background: #140c02; transition: width 0.1s linear; }

  .footer {
    font-size: 10px; font-weight: 900;
    border-top: 2px solid #140c02; padding-top: 3px; margin-top: 4px;
    display: flex; justify-content: space-between;
  }

  .controls {
    margin-top: 22px; display: flex; justify-content: space-between; align-items: center; padding: 0 8px;
  }

  .dpad {
    width: 172px; height: 172px; background: #edf0f4; border-radius: 50%;
    position: relative; border: 2px solid #cbd0d8;
    box-shadow: 0 6px 16px rgba(0,0,0,0.18), inset 0 2px 5px rgba(255,255,255,0.9);
  }

  .dbtn {
    position: absolute; border: none; background: #dfe3ea; color: #222;
    font-weight: 900; font-size: 18px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center; cursor: pointer;
  }
  .dbtn:active { background: #ff7b00; color: #fff; transform: scale(0.94); }

  .up    { top: 10px; left: 56px; width: 60px; height: 48px; }
  .down  { bottom: 10px; left: 56px; width: 60px; height: 48px; }
  .left  { left: 10px; top: 56px; width: 48px; height: 60px; }
  .right { right: 10px; top: 56px; width: 48px; height: 60px; }
  .ok {
    top: 56px; left: 56px; width: 60px; height: 60px; border-radius: 50%;
    background: #ff7700; color: #fff; font-size: 14px;
    box-shadow: 0 4px 10px rgba(255,119,0,0.45);
  }

  .side { display: flex; flex-direction: column; align-items: center; gap: 16px; }
  .back {
    width: 74px; height: 74px; border-radius: 50%; background: #edf0f4;
    border: 3px solid #cbd0d8; box-shadow: 0 6px 14px rgba(0,0,0,0.16);
    font-size: 24px; font-weight: 900; color: #222; cursor: pointer;
  }
  .back:active { background: #ff7700; color: #fff; transform: scale(0.94); }
  .back-lbl { font-size: 11px; font-weight: 900; color: #666; margin-top: -8px; }

  .grill { display: grid; grid-template-columns: repeat(4, 6px); gap: 5px; }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: #a4abb5; }
</style>
</head>
<body>

<div class="flipper">
  <div class="top">
    <div class="logo">FLIPPER ZERO</div>
    <div class="led-box">
      <span id="ledText">IDLE</span>
      <div class="led" id="led"></div>
    </div>
  </div>

  <div class="bezel">
    <div class="lcd">
      <div class="status">
        <span id="title">MOMENTUM FW</span>
        <span>BT | IR | 99%</span>
      </div>
      <div class="content" id="content"></div>
      <div class="footer">
        <span id="fLeft">OK: Wybierz</span>
        <span id="fRight">BACK: Cofnij</span>
      </div>
    </div>
  </div>

  <div class="controls">
    <div class="dpad">
      <button class="dbtn up" id="bUp">▲</button>
      <button class="dbtn down" id="bDown">▼</button>
      <button class="dbtn left" id="bLeft">◀</button>
      <button class="dbtn right" id="bRight">▶</button>
      <button class="dbtn ok" id="bOk">OK</button>
    </div>
    <div class="side">
      <button class="back" id="bBack">↩</button>
      <div class="back-lbl">BACK</div>
      <div class="grill">
        <div class="dot"></div><div class="dot"></div><div class="dot"></div><div class="dot"></div>
        <div class="dot"></div><div class="dot"></div><div class="dot"></div><div class="dot"></div>
      </div>
    </div>
  </div>
</div>

<script>
let audioCtx = null;
function beep(freq = 850, dur = 0.04) {
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === 'suspended') audioCtx.resume();
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = 'square'; o.frequency.value = freq; g.gain.value = 0.04;
    o.connect(g); g.connect(audioCtx.destination);
    o.start(); o.stop(audioCtx.currentTime + dur);
  } catch (e) {}
}

const content = document.getElementById('content');
const title = document.getElementById('title');
const fLeft = document.getElementById('fLeft');
const fRight = document.getElementById('fRight');
const led = document.getElementById('led');
const ledText = document.getElementById('ledText');

let screen = 'home';
let idx = 0, subIdx = 0, timer = null;

const mainMenu = [
  { id: 'tv',   name: 'Wyłącz TV (TV-B-Gone)', tag: 'IR' },
  { id: 'ble',  name: 'Ban Telefonu (BLE)',    tag: 'BT' },
  { id: 'wifi', name: 'Wyrzuć z Wi-Fi',        tag: 'WF' },
  { id: 'sub',  name: 'Sub-GHz (Bramy/Pilot)', tag: 'RF' }
];

const tvList = [
  'WSZYSTKIE TV (AUTO)',
  'Samsung Smart TV',
  'LG WebOS / OLED',
  'Sony Bravia',
  'TCL / Philips / Xiaomi'
];

const bleList = [
  'iPhone Crash / AirPods',
  'Android Fast Pair Flood',
  'Samsung Popups Spam',
  'ZABLOKUJ WSZYSTKIE'
];

const wifiList = [
  'iPhone (A4:83:E7:12)',
  'Samsung Galaxy (B8:27)',
  'Xiaomi / Redmi (7C:49)',
  'WSZYSTKIE TELEFONY'
];

const subList = [
  '433.92 MHz (Bramy)',
  '868.35 MHz (Szlabany)',
  '315.00 MHz (Piloty)'
];

function setLed(cls, txt) {
  led.className = 'led' + (cls ? ' ' + cls : '');
  ledText.textContent = txt;
}

function stopRun() {
  if (timer) { clearInterval(timer); timer = null; }
  setLed('', 'IDLE');
}

function listHTML(arr, selected) {
  return `<ul class="menu">` + arr.map((el, i) => {
    const label = typeof el === 'string' ? el : el.name;
    const tag = typeof el === 'string' ? '' : `<span>[${el.tag}]</span>`;
    return `<li class="item ${i === selected ? 'sel' : ''}"><span>${i === selected ? '>' : ' '} ${label}</span>${tag}</li>`;
  }).join('') + `</ul>`;
}

function render() {
  if (screen === 'home') {
    title.textContent = 'FLIPPER ZERO';
    fLeft.textContent = 'OK: Menu';
    fRight.textContent = 'GOTOWY';
    content.innerHTML = `
      <div class="ascii">
       __
    .-'  '-.   [ AKTYWNY ]
   /  o  o  \\  IR: READY
  |    __    | BLE: READY
   \\  '=='  /  WiFi: OK
    '------'
      </div>
      <div style="text-align:center;font-size:12px;font-weight:900;">Naciśnij OK aby wejść</div>`;
  } else if (screen === 'menu') {
    title.textContent = 'MENU GŁÓWNE';
    fLeft.textContent = 'OK: Otwórz';
    fRight.textContent = 'BACK: Ekran';
    content.innerHTML = listHTML(mainMenu, idx);
  } else if (screen === 'tv') {
    title.textContent = 'IR: WYŁĄCZ TV';
    fLeft.textContent = 'OK: WYŚLIJ IR';
    fRight.textContent = 'BACK: Menu';
    content.innerHTML = listHTML(tvList, subIdx);
  } else if (screen === 'ble') {
    title.textContent = 'BAN TELEFONU (BLE)';
    fLeft.textContent = 'OK: ATAK';
    fRight.textContent = 'BACK: Menu';
    content.innerHTML = listHTML(bleList, subIdx);
  } else if (screen === 'wifi') {
    title.textContent = 'WI-FI DEAUTH';
    fLeft.textContent = 'OK: ODŁĄCZ';
    fRight.textContent = 'BACK: Menu';
    content.innerHTML = listHTML(wifiList, subIdx);
  } else if (screen === 'sub') {
    title.textContent = 'SUB-GHZ RADIO';
    fLeft.textContent = 'OK: NADAJ';
    fRight.textContent = 'BACK: Menu';
    content.innerHTML = listHTML(subList, subIdx);
  }
}

function runTV(target) {
  screen = 'run';
  title.textContent = 'NADAWANIE IR...';
  fLeft.textContent = 'Celuj w TV';
  fRight.textContent = 'BACK: Stop';
  let p = 0;
  const codes = ['NEC 0x20DF10EF', 'SAM 0xE0E040BF', 'SONY 0xA90', 'RC5 0x0C', 'PWR_OFF 0x0707'];
  content.innerHTML = `<div class="log" id="rlog">Cel: ${target}<br>> Start diody IR...</div><div class="bar-wrap"><div class="bar" id="rbar"></div></div>`;
  timer = setInterval(() => {
    p += 10;
    setLed(p % 20 === 0 ? 'ir' : '', 'TX IR');
    beep(1500, 0.03);
    const code = codes[Math.floor(Math.random() * codes.length)];
    document.getElementById('rbar').style.width = Math.min(p, 100) + '%';
    document.getElementById('rlog').innerHTML =
      `Cel: ${target}<br>> Kod: ${code}<br>> 38 kHz | Moc: MAX<br>` +
      (p >= 100 ? `<b>[✓] SYGNAŁ OFF WYSŁANY!</b>` : `> Wysyłanie sygnału...`);
    if (p >= 100) { stopRun(); beep(1900, 0.12); }
  }, 200);
}

function runBLE(mode) {
  screen = 'run';
  title.textContent = 'BLE SPAM AKTYWNY';
  fLeft.textContent = 'Blokowanie...';
  fRight.textContent = 'BACK: Stop';
  let pkts = 0;
  content.innerHTML = `<div class="log" id="rlog">Tryb: ${mode}<br>> Start BLE...</div><div class="bar-wrap"><div class="bar" id="rbar"></div></div>`;
  timer = setInterval(() => {
    pkts += Math.floor(Math.random() * 15) + 9;
    const mac = Array.from({length: 6}, () => Math.floor(Math.random()*255).toString(16).padStart(2,'0').toUpperCase()).join(':');
    setLed(pkts % 2 === 0 ? 'ble' : '', 'BLE TX');
    document.getElementById('rbar').style.width = ((pkts * 4) % 100) + '%';
    document.getElementById('rlog').innerHTML =
      `Tryb: ${mode}<br>> Pakiety: <b>${pkts}</b><br>> MAC: ${mac}<br>> <b>TELEFON ZALEWANY!</b>`;
  }, 170);
}

function runWifi(target) {
  screen = 'run';
  title.textContent = 'DEAUTH WI-FI';
  fLeft.textContent = 'Zrywanie...';
  fRight.textContent = 'BACK: Stop';
  let f = 0;
  content.innerHTML = `<div class="log" id="rlog">Cel: ${target}<br>> Skanowanie kanału...</div><div class="bar-wrap"><div class="bar" id="rbar"></div></div>`;
  timer = setInterval(() => {
    f += 18;
    setLed(f % 36 === 0 ? 'wifi' : '', 'DEAUTH');
    document.getElementById('rbar').style.width = Math.min(100, f / 2) + '%';
    document.getElementById('rlog').innerHTML =
      `Cel: ${target}<br>> Ramki Deauth: <b>${f}</b><br>> Kanał: 6 (2.4GHz)<br>` +
      (f > 140 ? `<b>[!] ROZŁĄCZONO Z SIECI</b>` : `> Wysyłanie pakietów...`);
  }, 190);
}

function runSub(freq) {
  screen = 'run';
  title.textContent = 'SUB-GHZ TX';
  fLeft.textContent = 'Nadawanie...';
  fRight.textContent = 'BACK: Stop';
  let p = 0;
  content.innerHTML = `<div class="log" id="rlog">Pasmo: ${freq}<br>> Modulacja AM650...</div><div class="bar-wrap"><div class="bar" id="rbar"></div></div>`;
  timer = setInterval(() => {
    p += 15;
    setLed(p % 30 === 0 ? 'sub' : '', 'RF TX');
    beep(1100, 0.03);
    document.getElementById('rbar').style.width = Math.min(p, 100) + '%';
    document.getElementById('rlog').innerHTML =
      `Pasmo: ${freq}<br>> Klucz: 0x9F4A2C1E<br>` +
      (p >= 100 ? `<b>[✓] SYGNAŁ WYSŁANY!</b>` : `> Transmisja RF...`);
    if (p >= 100) { stopRun(); beep(1700, 0.1); }
  }, 210);
}

function move(dir) {
  beep(dir < 0 ? 780 : 680);
  if (screen === 'menu') idx = (idx + dir + mainMenu.length) % mainMenu.length;
  else if (screen === 'tv') subIdx = (subIdx + dir + tvList.length) % tvList.length;
  else if (screen === 'ble') subIdx = (subIdx + dir + bleList.length) % bleList.length;
  else if (screen === 'wifi') subIdx = (subIdx + dir + wifiList.length) % wifiList.length;
  else if (screen === 'sub') subIdx = (subIdx + dir + subList.length) % subList.length;
  else return;
  render();
}

document.getElementById('bUp').onclick = () => move(-1);
document.getElementById('bLeft').onclick = () => move(-1);
document.getElementById('bDown').onclick = () => move(1);
document.getElementById('bRight').onclick = () => move(1);

document.getElementById('bOk').onclick = () => {
  beep(1050);
  if (screen === 'home') { screen = 'menu'; idx = 0; render(); }
  else if (screen === 'menu') { screen = mainMenu[idx].id; subIdx = 0; render(); }
  else if (screen === 'tv') runTV(tvList[subIdx]);
  else if (screen === 'ble') runBLE(bleList[subIdx]);
  else if (screen === 'wifi') runWifi(wifiList[subIdx]);
  else if (screen === 'sub') runSub(subList[subIdx]);
};

document.getElementById('bBack').onclick = () => {
  beep(450, 0.06);
  stopRun();
  if (screen === 'run') { screen = mainMenu[idx].id; render(); }
  else if (screen === 'menu') { screen = 'home'; render(); }
  else if (screen !== 'home') { screen = 'menu'; render(); }
};

render();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return Response(FLIPPER_HTML, mimetype="text/html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
