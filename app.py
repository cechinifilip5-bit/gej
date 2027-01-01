from flask import Flask, Response

app = Flask(__name__)

FLIPPER_HTML = r"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Flipper Zero</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;user-select:none;-webkit-user-select:none}
html,body{width:100%;height:100%;background:#111317;font-family:"Courier New",monospace;display:flex;align-items:center;justify-content:center;overflow:hidden;touch-action:manipulation}
.fp{width:min(94vw,390px);background:linear-gradient(155deg,#f7f8fa,#d6dae1);border-radius:34px;padding:18px 18px 24px;border:3px solid #c2c7d0;box-shadow:0 24px 55px rgba(0,0,0,.7)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding:0 4px}
.logo{font-weight:900;font-size:14px;letter-spacing:2px;color:#ff7700}
.lb{display:flex;align-items:center;gap:6px;font-size:11px;font-weight:900;color:#555}
.led{width:12px;height:12px;border-radius:50%;background:#2b2b2b;border:2px solid #888}
.led.ir{background:#ff1744;box-shadow:0 0 12px #ff1744}
.led.ble{background:#00b0ff;box-shadow:0 0 12px #00b0ff}
.led.wifi{background:#ff9100;box-shadow:0 0 12px #ff9100}
.led.sub{background:#00e676;box-shadow:0 0 12px #00e676}
.bz{background:#181a1f;border-radius:16px;padding:10px}
.lcd{width:100%;height:210px;background:#ff8c1a;border-radius:8px;border:3px solid #241404;color:#140c02;padding:8px 10px;display:flex;flex-direction:column;overflow:hidden;box-shadow:inset 0 0 16px rgba(0,0,0,.25)}
.st,.ft{display:flex;justify-content:space-between;font-size:10.5px;font-weight:900}
.st{border-bottom:2px solid #140c02;padding-bottom:3px;margin-bottom:6px}
.ft{border-top:2px solid #140c02;padding-top:3px;margin-top:4px}
.cnt{flex:1;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden}
ul{list-style:none;display:flex;flex-direction:column;gap:3px}
li{padding:4px 6px;font-size:12.5px;font-weight:900;border-radius:4px;display:flex;justify-content:space-between}
li.s{background:#140c02;color:#ff8c1a}
.asc{font-size:11px;line-height:1.15;font-weight:900;white-space:pre;text-align:center}
.log{font-size:11.5px;font-weight:800;line-height:1.35;flex:1}
.bw{width:100%;height:14px;border:2px solid #140c02;padding:1px;margin-top:5px}
.bar{height:100%;width:0%;background:#140c02;transition:width .1s linear}
.ctr{margin-top:20px;display:flex;justify-
