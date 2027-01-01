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
  .back-lbl { font-size:
