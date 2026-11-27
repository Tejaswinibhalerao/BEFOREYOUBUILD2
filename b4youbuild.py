import streamlit as st
import json, math, re
from pathlib import Path
from datetime import date
from urllib.parse import quote_plus
import html as _html

st.set_page_config(page_title="Before You Build", page_icon="⚙️", layout="wide")
DB_FILE = Path("user_projects.json")

STATIC_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');
:root{--c1:#00d4ff;--c2:#2f6bff;--c3:#7c5cff;--tx:#dff3ff}

/* ===== base: blackish-blue background ===== */
.stApp{background:radial-gradient(ellipse at 15% 0%,#0a1a46 0%,transparent 55%),radial-gradient(ellipse at 95% 100%,#071642 0%,transparent 55%),linear-gradient(160deg,#02050f,#040b20 55%,#02040c);background-attachment:fixed;color:var(--tx);font-family:'Rajdhani',sans-serif}
[data-testid=stHeader]{background:transparent}
.block-container{position:relative;z-index:1}
h1,h2,h3,h4{font-family:'Orbitron',sans-serif!important;color:#5fd4ff!important;text-shadow:0 0 14px rgba(0,190,255,.55);letter-spacing:.06em}
p,label,li,[data-testid=stWidgetLabel],.stCaption,[data-testid=stCaptionContainer]{color:#dff3ff!important;font-family:'Rajdhani',sans-serif}
[data-testid=stCaptionContainer]{color:#8fb8dc!important}

/* ===== moving background layers ===== */
.stApp::before{content:"";position:fixed;left:-50%;right:-50%;top:52%;bottom:-60%;z-index:0;pointer-events:none;
 background-image:linear-gradient(rgba(0,212,255,.22) 1px,transparent 1px),linear-gradient(90deg,rgba(0,212,255,.22) 1px,transparent 1px);
 background-size:64px 64px;transform:perspective(420px) rotateX(64deg);animation:gridMove 3.2s linear infinite;
 -webkit-mask-image:linear-gradient(to bottom,transparent 0%,#000 45%);mask-image:linear-gradient(to bottom,transparent 0%,#000 45%)}
.stApp::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
 background:radial-gradient(circle at 15% 25%,rgba(0,140,255,.20),transparent 28%),radial-gradient(circle at 85% 20%,rgba(120,80,255,.17),transparent 26%),radial-gradient(circle at 60% 80%,rgba(0,212,255,.13),transparent 30%);
 animation:orbDrift 12s ease-in-out infinite alternate}
[data-testid=stAppViewContainer]::before{content:"";position:fixed;left:0;right:0;top:-160px;height:160px;z-index:0;pointer-events:none;
 background:linear-gradient(to bottom,transparent,rgba(0,212,255,.10),rgba(0,212,255,.28),transparent);animation:scanDown 5.5s linear infinite}
[data-testid=stAppViewContainer]::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.65;
 background-image:radial-gradient(2px 2px at 20px 30px,#7fe7ff,transparent),radial-gradient(1.5px 1.5px at 90px 120px,#5aa9ff,transparent),radial-gradient(2px 2px at 160px 60px,#a99bff,transparent),radial-gradient(1px 1px at 230px 170px,#fff,transparent),radial-gradient(2px 2px at 300px 90px,#00d4ff,transparent);
 background-size:340px 240px;animation:particlesUp 16s linear infinite}
@keyframes gridMove{from{background-position:0 0}to{background-position:0 64px}}
@keyframes orbDrift{from{transform:translate(0,0) scale(1)}to{transform:translate(-3%,4%) scale(1.18)}}
@keyframes scanDown{from{top:-160px}to{top:105%}}
@keyframes particlesUp{from{background-position:0 0}to{background-position:40px -240px}}

/* ===== inputs ===== */
input,textarea,[data-baseweb=select]>div,[data-baseweb=input],[data-baseweb=base-input],[data-baseweb=textarea]{background:rgba(6,18,50,.85)!important;color:#dff3ff!important;border-color:rgba(0,212,255,.35)!important}
input,textarea{-webkit-text-fill-color:#dff3ff!important;caret-color:#00d4ff}
input:focus,textarea:focus{box-shadow:0 0 0 1px #00d4ff,0 0 16px rgba(0,212,255,.55)!important}
[data-baseweb=select] *{color:#dff3ff!important}
[data-baseweb=popover] ul,[data-baseweb=popover] [role=listbox],[data-baseweb=menu]{background:#06122f!important}
[data-baseweb=popover] li{background:transparent!important;color:#dff3ff!important}
[data-baseweb=popover] li:hover,[data-baseweb=popover] li[aria-selected=true]{background:#0f2f6e!important}
[data-baseweb=tag]{background:#0e3a7a!important}
[data-testid=stNumberInput] button{background:#0b1d44!important;color:#bfe3ff!important}
[data-testid=stExpander]{border:1px solid rgba(0,212,255,.3)!important;border-radius:12px;background:rgba(5,14,40,.6)}

/* ===== buttons ===== */
.stButton button,.stDownloadButton button,[data-testid=stLinkButton] a{position:relative;overflow:hidden;background:linear-gradient(135deg,#0a2a6b,#0b4a9c)!important;color:#e6f7ff!important;border:1px solid #29b6ff!important;font-weight:700;letter-spacing:.06em;box-shadow:0 0 14px rgba(0,160,255,.35);transition:all .25s}
.stButton button:hover,.stDownloadButton button:hover,[data-testid=stLinkButton] a:hover{transform:translateY(-2px);box-shadow:0 0 28px rgba(0,210,255,.75);border-color:#8cecff!important}
.stButton button::after,.stDownloadButton button::after{content:"";position:absolute;top:0;left:-120%;width:55%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.38),transparent);transform:skewX(-20deg);transition:left .6s}
.stButton button:hover::after,.stDownloadButton button:hover::after{left:150%}

/* ===== metrics, plotly, sidebar ===== */
[data-testid=stMetric]{background:linear-gradient(135deg,rgba(8,24,64,.8),rgba(3,10,30,.8));border:1px solid rgba(0,212,255,.35);padding:14px;border-radius:12px;animation:glowPulse 3.5s ease-in-out infinite}
[data-testid=stMetricLabel],[data-testid=stMetricValue]{color:#e8f8ff!important;font-family:'Orbitron',sans-serif}
@keyframes glowPulse{0%,100%{box-shadow:0 0 10px rgba(0,150,255,.15),inset 0 0 14px rgba(0,120,255,.06)}50%{box-shadow:0 0 28px rgba(0,210,255,.45),inset 0 0 22px rgba(0,150,255,.14)}}
[data-testid=stPlotlyChart]{border:1px solid rgba(0,212,255,.35);border-radius:14px;background:radial-gradient(circle at 50% 40%,rgba(10,30,80,.55),rgba(2,6,20,.75));box-shadow:0 0 34px rgba(0,120,255,.25);overflow:hidden}
section[data-testid=stSidebar]{background:linear-gradient(180deg,#030816,#061233 70%,#040a1f);border-right:1px solid rgba(0,212,255,.3);box-shadow:0 0 30px rgba(0,120,255,.2)}
section[data-testid=stSidebar]::after{content:"";position:absolute;top:0;right:0;width:2px;height:100%;background:linear-gradient(180deg,transparent,#00d4ff,transparent);background-size:100% 220%;animation:edgeFlow 3s linear infinite}
@keyframes edgeFlow{from{background-position:0 -120%}to{background-position:0 120%}}
section[data-testid=stSidebar] [role=radiogroup] label{transition:all .25s;border-radius:8px;padding:2px 6px}
section[data-testid=stSidebar] [role=radiogroup] label:hover{background:rgba(0,150,255,.18);transform:translateX(6px);box-shadow:0 0 14px rgba(0,190,255,.3)}

/* ===== dashboard hero ===== */
.hero{position:relative;min-height:62vh;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:48px 20px;border:1px solid rgba(0,212,255,.28);border-radius:20px;background:linear-gradient(145deg,rgba(5,16,46,.7),rgba(2,6,20,.75));overflow:hidden;box-shadow:0 0 60px rgba(0,110,255,.2),inset 0 0 70px rgba(0,100,255,.08)}
.hero>*{position:relative;z-index:2}
.hero .ring{position:absolute;z-index:1;border-radius:50%;top:50%;left:50%}
.hero .r1{width:420px;height:420px;margin:-210px 0 0 -210px;border:1px dashed rgba(0,212,255,.4);animation:spin 22s linear infinite}
.hero .r2{width:560px;height:560px;margin:-280px 0 0 -280px;border:2px solid transparent;border-top-color:rgba(0,212,255,.6);border-bottom-color:rgba(124,92,255,.5);animation:spin 14s linear infinite reverse}
.hero .r3{width:720px;height:720px;margin:-360px 0 0 -360px;border:1px dotted rgba(0,212,255,.25);animation:spin 42s linear infinite}
.hero .core{position:absolute;z-index:1;top:50%;left:50%;width:300px;height:300px;margin:-150px 0 0 -150px;border-radius:50%;background:radial-gradient(circle,rgba(0,170,255,.28),transparent 70%);animation:corePulse 3s ease-in-out infinite}
.hero::before,.hero::after{content:"";position:absolute;width:36px;height:36px;border:2px solid #00d4ff;z-index:3;animation:blink 2.4s ease-in-out infinite}
.hero::before{top:14px;left:14px;border-right:0;border-bottom:0}
.hero::after{bottom:14px;right:14px;border-left:0;border-top:0}
.hero-tag{font-family:'Orbitron',sans-serif;font-size:12px;letter-spacing:.4em;color:#6fc8ff;margin-bottom:14px}
.hero-title{font-family:'Orbitron',sans-serif;font-weight:900;font-size:clamp(34px,6.5vw,76px);letter-spacing:.07em;line-height:1.05;background:linear-gradient(90deg,#00d4ff,#6aa8ff,#a99bff,#00d4ff);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;animation:shimmer 5s linear infinite;filter:drop-shadow(0 0 18px rgba(0,180,255,.5))}
.hero-sub{font-family:'Orbitron',sans-serif;font-size:clamp(14px,2vw,22px);letter-spacing:.35em;color:#9fe3ff;margin:14px 0 6px;text-shadow:0 0 12px rgba(0,200,255,.6)}
.hero-desc{max-width:620px;font-size:20px;color:#bcd9f2!important;margin:8px auto 0}
.sel{display:inline-flex;align-items:center;gap:14px;padding:14px 28px;border-radius:999px;margin-top:30px;border:1px solid;font-family:'Orbitron',sans-serif;background:rgba(2,10,32,.75)}
.sel .lbl{font-size:11px;letter-spacing:.28em;opacity:.7}
.sel b{font-size:16px;letter-spacing:.1em}
.sel .dot{width:10px;height:10px;border-radius:50%;animation:blink 1.3s ease-in-out infinite}
.sel.on{border-color:#00d4ff;color:#d8f6ff;box-shadow:0 0 26px rgba(0,212,255,.5),inset 0 0 18px rgba(0,212,255,.15)}
.sel.on .dot{background:#00ffa3;box-shadow:0 0 12px #00ffa3}
.sel.off{border-color:rgba(255,100,130,.55);color:#ffb3c3;box-shadow:0 0 22px rgba(255,80,120,.25)}
.sel.off .dot{background:#ff4d6d;box-shadow:0 0 12px #ff4d6d}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes corePulse{0%,100%{transform:scale(.85);opacity:.6}50%{transform:scale(1.15);opacity:1}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes shimmer{from{background-position:0 0}to{background-position:300% 0}}

/* ===== 3D lab header ===== */
.lab-head{position:relative;padding:18px 22px;border:1px solid rgba(0,212,255,.4);border-radius:14px;margin-bottom:12px;overflow:hidden;background:linear-gradient(110deg,rgba(4,12,36,.9),rgba(10,40,100,.55),rgba(4,12,36,.9));background-size:250% 100%;animation:shimmer 7s linear infinite}
.lab-head .t{color:#6fc8ff;font-size:12px;letter-spacing:.35em;font-family:'Orbitron',sans-serif}
.lab-head h3{margin:6px 0 2px!important}
.lab-head .s{color:#9cc4e8}
.unit{background:linear-gradient(135deg,rgba(8,26,70,.8),rgba(3,10,30,.8));border:1px solid rgba(0,212,255,.35);border-radius:10px;padding:10px 14px;margin:5px 0;color:#e6f7ff;transition:all .25s}
.unit:hover{transform:translateY(-3px);box-shadow:0 0 22px rgba(0,210,255,.45);border-color:#00d4ff}
.unit .u{color:#5fd4ff;font-size:11px;letter-spacing:.2em;font-family:'Orbitron',sans-serif}
@media (prefers-reduced-motion:reduce){.stApp::before,.stApp::after,[data-testid=stAppViewContainer]::before,[data-testid=stAppViewContainer]::after{animation:none}}
</style>"""
st.markdown(STATIC_CSS, unsafe_allow_html=True)

# Per-page "system opening" animation. "@@" is replaced by the page number so the keyframe
# names change on every page switch, which makes the browser replay the whole sequence.
BOOT_CSS = """<style>
.boot{position:fixed;inset:0;z-index:999999;pointer-events:none;display:flex;align-items:center;justify-content:center;overflow:hidden;
 background:repeating-linear-gradient(0deg,rgba(0,212,255,.05) 0 1px,transparent 1px 4px),radial-gradient(circle at center,rgba(4,16,52,.97),rgba(1,3,12,.99));
 animation:bootOut@@ 2.2s ease forwards}
@keyframes bootOut@@{0%{opacity:1;clip-path:inset(0 0 0 0)}70%{opacity:1;clip-path:inset(0 0 0 0)}100%{opacity:0;clip-path:inset(0 0 100% 0);visibility:hidden}}
.boot .sweep{position:absolute;left:0;right:0;height:3px;background:#00d4ff;box-shadow:0 0 34px 10px rgba(0,212,255,.75);animation:sweep@@ 1.5s ease-in-out forwards}
@keyframes sweep@@{0%{top:-4%}100%{top:104%}}
.boot .sweep2{position:absolute;top:0;bottom:0;width:3px;background:#7c5cff;box-shadow:0 0 30px 8px rgba(124,92,255,.7);animation:sweepx@@ 1.3s ease-in-out .15s forwards}
@keyframes sweepx@@{0%{left:-3%}100%{left:103%}}
.boot .box{position:relative;padding:36px 60px;border:1px solid rgba(0,212,255,.5);text-align:center;background:rgba(3,10,32,.65);animation:boxIn@@ .6s cubic-bezier(.2,.9,.2,1) both}
@keyframes boxIn@@{0%{transform:scale(.55);opacity:0;filter:blur(10px)}100%{transform:scale(1);opacity:1;filter:blur(0)}}
.boot .tag{font-family:'Orbitron',sans-serif;font-size:12px;letter-spacing:.4em;color:#6fc8ff;margin-bottom:10px}
.boot .ttl{font-family:'Orbitron',sans-serif;font-weight:900;font-size:clamp(24px,4.2vw,48px);letter-spacing:.1em;color:#e6f8ff;text-shadow:0 0 22px #00d4ff,3px 0 #ff2bd6,-3px 0 #00ffe1;animation:glitch@@ .9s steps(1) both}
@keyframes glitch@@{0%{transform:translate(0)}10%{transform:translate(-6px,2px);opacity:.6}20%{transform:translate(6px,-2px);opacity:1}30%{transform:translate(-3px,0)}40%{transform:translate(4px,1px);opacity:.7}50%,100%{transform:translate(0);opacity:1}}
.boot .bar{height:4px;width:340px;max-width:70vw;margin:24px auto 12px;background:rgba(0,212,255,.15);overflow:hidden}
.boot .bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#2f6bff,#00d4ff);box-shadow:0 0 14px #00d4ff;animation:fill@@ 1.4s ease-out .3s forwards}
@keyframes fill@@{to{width:100%}}
.boot .sub{font-family:'Orbitron',sans-serif;font-size:11px;letter-spacing:.32em;color:#7fc8ff;animation:blink .5s steps(2) infinite}
.boot .c{position:absolute;width:30px;height:30px;border:2px solid #00d4ff;animation:corner@@ .7s ease both}
.boot .c.tl{top:-1px;left:-1px;border-right:0;border-bottom:0}.boot .c.tr{top:-1px;right:-1px;border-left:0;border-bottom:0}
.boot .c.bl{bottom:-1px;left:-1px;border-right:0;border-top:0}.boot .c.br{bottom:-1px;right:-1px;border-left:0;border-top:0}
@keyframes corner@@{from{opacity:0;transform:scale(2.5)}to{opacity:1;transform:scale(1)}}
.boot .hex{position:absolute;top:7%;left:4%;font-family:monospace;font-size:11px;line-height:1.5;color:rgba(0,212,255,.4);white-space:pre;animation:hexIn@@ 1.8s steps(12) forwards}
.boot .hex.r{top:auto;left:auto;bottom:7%;right:4%;text-align:right}
@keyframes hexIn@@{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
/* the page content assembles itself after the opening sequence */
.block-container [data-testid="stElementContainer"]:not(:has(.boot)),.block-container .element-container:not(:has(.boot)){animation:reveal@@ .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes reveal@@{0%{opacity:0;transform:translateY(34px) scale(.97);filter:blur(8px) brightness(2)}60%{filter:blur(0) brightness(1.4)}100%{opacity:1;transform:none;filter:none}}
.block-container [data-testid="stElementContainer"]:nth-child(2){animation-delay:1.25s}
.block-container [data-testid="stElementContainer"]:nth-child(3){animation-delay:1.35s}
.block-container [data-testid="stElementContainer"]:nth-child(4){animation-delay:1.45s}
.block-container [data-testid="stElementContainer"]:nth-child(5){animation-delay:1.55s}
.block-container [data-testid="stElementContainer"]:nth-child(n+6){animation-delay:1.65s}
.block-container h1,.block-container h2{animation:hglitch@@ 1.2s steps(1) 1.25s both}
@keyframes hglitch@@{0%{transform:translateX(-8px);opacity:.3}15%{transform:translateX(7px);opacity:1}30%{transform:translateX(-4px)}45%{transform:translateX(3px);opacity:.6}60%,100%{transform:none;opacity:1}}
</style>"""

def hexlines(seed, n=7):
    import random
    r = random.Random(seed)
    return "\n".join(" ".join("%04X" % r.randint(0, 65535) for _ in range(5)) for _ in range(n))

BOOT_LABEL = {"Dashboard":"MISSION CONTROL","Idea Lab":"CONCEPT ENGINE","Component Lab":"HARDWARE MATRIX",
"Cost & Time":"FINANCIAL CORE","Procurement":"SUPPLY LINK","3D Model Lab":"HOLOGRAPHIC VISUALIZER",
"Feasibility":"RISK ANALYZER","Roadmap":"TIMELINE DRIVE","Report":"DATA ARCHIVE"}

def boot_sequence(page, idx):
    css = BOOT_CSS.replace("@@", str(idx))
    h1_ = "\n".join(" ".join("%04X" % ((idx*977+i*131+j*53) % 65536) for j in range(5)) for i in range(7))
    h2_ = "\n".join(" ".join("%04X" % ((idx*613+i*271+j*89) % 65536) for j in range(5)) for i in range(7))
    block = (f"<div class='boot'><div class='sweep'></div><div class='sweep2'></div>"
             f"<div class='hex'>{h1_}</div><div class='hex r'>{h2_}</div>"
             f"<div class='box'><span class='c tl'></span><span class='c tr'></span><span class='c bl'></span><span class='c br'></span>"
             f"<div class='tag'>SYSTEM {idx+1:02d} // ACCESS GRANTED</div>"
             f"<div class='ttl'>{_html.escape(page.upper())}</div>"
             f"<div class='bar'><i></i></div>"
             f"<div class='sub'>INITIALIZING {_html.escape(BOOT_LABEL.get(page,'MODULE'))}...</div></div></div>")
    st.markdown(css + "\n" + block, unsafe_allow_html=True)


# Component database: indicative INR price and estimated work-hours per item.
C = {
"Arduino Uno":(450,2),"Arduino Nano":(300,2),"ESP32":(400,2),"Raspberry Pi Pico":(500,2),
"Ultrasonic Sensor":(120,1),"IR Sensor":(80,1),"PIR Motion Sensor":(130,1),
"Line Tracking Sensor":(150,1),"DHT11 Sensor":(100,1),"DHT22 Sensor":(220,1),
"Soil Moisture Sensor":(100,1),"Rain Sensor":(90,1),"Gas Sensor MQ-2":(160,1),
"Flame Sensor":(100,1),"Water Level Sensor":(90,1),"RFID Reader":(180,1),
"RFID Card":(25,.2),"LDR Sensor":(40,.5),"Sound Sensor":(80,1),
"Bluetooth HC-05":(350,1),"Wi-Fi Module":(180,1),"GPS Module":(650,2),
"Servo Motor":(180,2),"DC Gear Motor":(160,2),"Motor Driver L298N":(180,1),
"Relay Module":(100,1),"Buzzer":(30,.2),"LED":(10,.2),"RGB LED":(35,.3),
"LCD 16x2":(200,1),"OLED Display":(250,1),"Breadboard":(100,.5),
"Jumper Wires":(60,.5),"Battery Pack":(180,1),"Solar Panel":(450,1),
"Push Button":(10,.2),"Water Pump":(250,1),"Camera Module":(900,2),
"Arduino Mega":(1100,2),"ESP8266 NodeMCU":(350,2),"Raspberry Pi 4":(5500,3),
"ESP32-CAM":(900,2),"Joystick Module":(90,.5),"Potentiometer":(30,.3),
"Touch Sensor TTP223":(40,.5),"MPU6050 Gyro/Accelerometer":(280,1.5),
"Fingerprint Sensor":(1800,2),"Temperature Sensor DS18B20":(90,1),
"Pulse Heart Rate Sensor":(150,1),"Keypad 4x4":(90,1),"TFT Display":(550,1.5),
"Stepper Motor NEMA17":(900,2),"Stepper Driver A4988":(150,1),
"LoRa Module":(700,2),"GSM Module SIM800L":(600,2),"RTC DS3231":(150,1),
"Buck Converter":(60,.5),"Li-ion 18650 Cell":(120,.5),"Speaker":(60,.5),
"Robot Chassis Kit":(450,2),"Wheels (pair)":(80,.5),"Resistor Pack":(50,.3)
}

# Project: category, purpose, comma-separated components, suggested budget, keywords.
P = {
"Obstacle Detection Robot":("Robotics","A mobile robot that detects nearby obstacles and changes direction.","Arduino Uno,Ultrasonic Sensor,Servo Motor,DC Gear Motor,Motor Driver L298N,Battery Pack,Robot Chassis Kit,Wheels (pair),Jumper Wires",2500,"obstacle avoiding robot distance autonomous"),
"Line Following Robot":("Robotics","A robot that follows a marked path using infrared sensors.","Arduino Nano,Line Tracking Sensor,DC Gear Motor,Motor Driver L298N,Battery Pack,Robot Chassis Kit,Wheels (pair)",2200,"line follower path tracking"),
"Smart Dustbin":("Automation","A touch-free bin that opens its lid when someone approaches.","Arduino Uno,Ultrasonic Sensor,Servo Motor,Buzzer,Battery Pack",1300,"automatic dustbin touchless garbage"),
"Home Automation":("IoT","A phone-controlled model for switching household devices.","ESP32,Relay Module,Bluetooth HC-05,LED,Breadboard,Jumper Wires",1600,"smart home appliance control"),
"Weather Monitoring Station":("IoT","A device that measures and displays local temperature and humidity.","ESP32,DHT22 Sensor,LCD 16x2,Wi-Fi Module,Breadboard",1300,"weather temperature humidity monitor"),
"Smart Irrigation System":("Smart Systems","A soil-moisture based model that controls a small water pump.","Arduino Uno,Soil Moisture Sensor,Relay Module,Water Pump,LCD 16x2",1500,"automatic plant watering agriculture"),
"Gas Leakage Alert":("Smart Systems","A model that detects gas and gives an audible warning.","Arduino Uno,Gas Sensor MQ-2,Buzzer,LED,LCD 16x2",900,"gas leak detector alarm"),
"Smart Parking System":("Automation","A model that detects vehicle presence and displays parking status.","Arduino Uno,Ultrasonic Sensor,IR Sensor,LCD 16x2,LED,Buzzer",1100,"vehicle parking slot detection"),
"RFID Attendance System":("Automation","A prototype that reads RFID cards and displays attendance status.","Arduino Uno,RFID Reader,RFID Card,LCD 16x2,Buzzer",1100,"student attendance identification"),
"Water Level Indicator":("Smart Systems","A system that indicates the level of water in a tank.","Arduino Uno,Water Level Sensor,LED,Buzzer,LCD 16x2",800,"tank water level alarm"),
"Plant Health Monitor":("IoT","A monitor that tracks soil moisture and surrounding conditions.","ESP32,Soil Moisture Sensor,DHT11 Sensor,OLED Display,Wi-Fi Module",1200,"plant health soil moisture"),
"Automatic Street Light":("Automation","A light model that switches on when ambient light is low.","Arduino Nano,LDR Sensor,LED,Relay Module,Breadboard",550,"automatic street lamp darkness"),
"Solar Tracking Model":("Robotics","A model that adjusts a panel toward brighter light.","Arduino Uno,LDR Sensor,Servo Motor,Solar Panel,Battery Pack",1400,"solar panel sun tracking"),
"Bluetooth Controlled Car":("Robotics","A small car controlled wirelessly from a phone.","Arduino Uno,Bluetooth HC-05,DC Gear Motor,Motor Driver L298N,Battery Pack,Robot Chassis Kit,Wheels (pair)",2200,"wireless remote control car"),
"Fire Alert Prototype":("Smart Systems","A sensor-based model that gives an alert when flame is detected.","Arduino Uno,Flame Sensor,Buzzer,LED,LCD 16x2",850,"fire flame detection alarm"),
"Smart Door Lock":("Automation","An electronic access prototype controlled by a keypad.","Arduino Uno,Keypad 4x4,Servo Motor,LCD 16x2,Buzzer",1200,"password door security lock"),
"Fingerprint Door Access":("Automation","A prototype that verifies a fingerprint before allowing access.","Arduino Uno,Fingerprint Sensor,Servo Motor,LCD 16x2",2500,"biometric fingerprint security"),
"Air Quality Monitor":("IoT","A device that senses air-quality changes and displays readings.","ESP32,Gas Sensor MQ-2,OLED Display,Wi-Fi Module",1100,"pollution air quality monitor"),
"Rain Detection System":("Smart Systems","A model that detects rain and triggers an alert.","Arduino Uno,Rain Sensor,Buzzer,LED,LCD 16x2",800,"rain alert water detection"),
"Smart Helmet Prototype":("Smart Systems","A demonstration model with motion sensing and an alert indicator.","Arduino Nano,MPU6050 Gyro/Accelerometer,Buzzer,LED,Battery Pack",1200,"helmet safety motion sensor"),
"GPS Tracker Prototype":("IoT","A prototype that reads GPS position and displays or transmits it.","Arduino Uno,GPS Module,LCD 16x2,Battery Pack",1800,"location tracking gps"),
"Gesture Controlled Robot":("Robotics","A robot controlled using hand-tilt input from a motion sensor.","Arduino Uno,MPU6050 Gyro/Accelerometer,DC Gear Motor,Motor Driver L298N,Battery Pack",2200,"gesture hand motion robot"),
"Voice Alert System":("Automation","A sensor-triggered system that plays an audible notification.","Arduino Uno,Sound Sensor,Speaker,Buzzer",900,"voice sound alert notification"),
"Smart Energy Meter Demo":("IoT","A learning prototype that displays electrical measurement readings.","ESP32,Current Sensor ACS712,LCD 16x2,Breadboard,Jumper Wires",1200,"energy electricity current meter"),
"Automatic Pet Feeder":("Automation","A timed feeder prototype that releases a measured portion.","Arduino Uno,RTC DS3231,Servo Motor,Buzzer,Battery Pack",1300,"pet food automatic feeder"),
"Medicine Reminder Box":("Smart Systems","A reminder prototype that uses a clock module and buzzer.","Arduino Uno,RTC DS3231,Buzzer,LCD 16x2,LED",900,"medicine pill reminder"),
"Smart Blind Stick Demo":("Smart Systems","A mobility-assistance prototype that detects nearby obstacles.","Arduino Nano,Ultrasonic Sensor,Buzzer,Battery Pack",800,"blind stick obstacle alert"),
"Mini Weather IoT Node":("IoT","A compact sensor node that sends environmental readings over Wi-Fi.","ESP8266 NodeMCU,DHT11 Sensor,Wi-Fi Module,Breadboard",850,"iot environment temperature"),
"Automatic Plant Lighting":("Automation","A light-sensitive plant lamp that switches on in low light.","Arduino Nano,LDR Sensor,LED,Relay Module",500,"plant grow light automatic"),
"RFID Smart Locker":("Automation","A locker demonstration that unlocks after reading an authorized card.","Arduino Uno,RFID Reader,RFID Card,Servo Motor,Buzzer",1200,"rfid locker access control")
}
BASE={"Robotics":5,"IoT":4,"Automation":4,"Smart Systems":3,"Other":3}
MULT={"Beginner":1,"Intermediate":1.5,"Advanced":2}
DEFAULT={"project":"Custom project","name":"","purpose":"","category":"Robotics","budget":2000,
"level":"Beginner","team":1,"hours":4,"parts":[],"qty":{},"custom":{},"saved":{},"market_prices":{}}

def load_json():
    try:
        return json.loads(DB_FILE.read_text(encoding="utf-8")) if DB_FILE.exists() else {}
    except Exception:
        return {}

def save_json(data):
    DB_FILE.write_text(json.dumps(data,indent=2),encoding="utf-8")

for k,v in DEFAULT.items():
    st.session_state.setdefault(k,v.copy() if isinstance(v,(dict,list)) else v)
# Restore user-saved projects from local JSON file.
for n,v in load_json().items():
    st.session_state.saved.setdefault(n,v)
A={**C,**st.session_state.custom}

def apply_project(n, data):
    cat,purpose,parts,budget=data[:4]
    parts=[x for x in parts.split(",") if x in A]
    st.session_state.update(name=n,purpose=purpose,category=cat,budget=budget,
        parts=parts,qty={x:1 for x in parts},project=n)

def load_preset():
    n=st.session_state.project
    if n in P: apply_project(n,P[n])
    elif n in st.session_state.saved: apply_project(n,st.session_state.saved[n])

def add_component():
    n=st.session_state.cn.strip()
    if n:
        st.session_state.custom[n]=(st.session_state.cp,st.session_state.ch)
        st.session_state.parts=list(dict.fromkeys(st.session_state.parts+[n]))
        st.session_state.qty.setdefault(n,1)

def norm(s):
    return re.sub(r"[^a-z0-9 ]"," ",s.lower()).strip()

def recommend_project(name, topic):
    query=norm(name+" "+topic)
    words=set(query.split())
    ranked=[]
    for n,d in {**P,**st.session_state.saved}.items():
        text=norm(n+" "+d[1]+" "+(d[4] if len(d)>4 else ""))
        overlap=len(words & set(text.split()))
        if n.lower() in query: overlap+=5
        if overlap: ranked.append((overlap,n,d))
    return sorted(ranked,reverse=True)[:5]

def auto_components(name, topic):
    matches=recommend_project(name,topic)
    if matches and matches[0][0]>=1:
        return matches[0][1],matches[0][2][2].split(",")
    t=norm(name+" "+topic)
    rules={
    ("robot","obstacle"):["Arduino Uno","Ultrasonic Sensor","DC Gear Motor","Motor Driver L298N","Battery Pack","Robot Chassis Kit"],
    ("line","follower"):["Arduino Nano","Line Tracking Sensor","DC Gear Motor","Motor Driver L298N","Battery Pack"],
    ("weather","temperature","humidity"):["ESP32","DHT22 Sensor","LCD 16x2","Wi-Fi Module"],
    ("plant","irrigation","water"):["Arduino Uno","Soil Moisture Sensor","Relay Module","Water Pump"],
    ("gas","leak"):["Arduino Uno","Gas Sensor MQ-2","Buzzer","LED"],
    ("fire","flame"):["Arduino Uno","Flame Sensor","Buzzer","LED"],
    ("parking","vehicle"):["Arduino Uno","Ultrasonic Sensor","IR Sensor","LCD 16x2","LED"],
    ("dustbin","garbage"):["Arduino Uno","Ultrasonic Sensor","Servo Motor","Battery Pack"],
    ("solar","tracking"):["Arduino Uno","LDR Sensor","Servo Motor","Solar Panel"],
    ("rfid","attendance"):["Arduino Uno","RFID Reader","RFID Card","LCD 16x2"],
    ("fingerprint","door"):["Arduino Uno","Fingerprint Sensor","Servo Motor","Buzzer"],
    ("gps","tracker"):["Arduino Uno","GPS Module","LCD 16x2","Battery Pack"],
    ("smart","home"):["ESP32","Relay Module","Wi-Fi Module","Breadboard","Jumper Wires"],
    }
    for keys,parts in rules.items():
        if any(k in t for k in keys):
            return "Keyword-based suggestion",parts
    return "Generic starter suggestion",["Arduino Uno","Breadboard","Jumper Wires","LED","Resistor Pack","Buzzer"]

def make_3d(parts, project_name=""):
    """Project-specific interactive 3D concept assembly. Geometry is illustrative, not CAD."""
    try:
        import plotly.graph_objects as go
        from math import sin, cos, pi

        if not parts:
            st.info("Select a project with components to generate its 3D preview.")
            return

        fig = go.Figure()
        GREEN = "#163d32"
        GREEN2 = "#245b49"
        EDGE = "#65d6a6"
        METAL = "#9aaea5"
        DARK = "#091510"
        GLOW = "#b8ffdc"
        OP = 0.5  # see-through level of every solid

        def tone(c):
            """Map any colour in the model code to a greyish-black shade (keeps relative brightness)."""
            c = c.lstrip("#")
            r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
            l = (0.299*r + 0.587*g + 0.114*b) / 255
            v = int(38 + l*105)
            return f"rgb({v},{v+3},{v+8})"

        def mesh_box(x,y,z,dx,dy,dz,name,color=GREEN2):
            v=[(x,y,z),(x+dx,y,z),(x+dx,y+dy,z),(x,y+dy,z),
               (x,y,z+dz),(x+dx,y,z+dz),(x+dx,y+dy,z+dz),(x,y+dy,z+dz)]
            f=[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),
               (1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)]
            fig.add_trace(go.Mesh3d(x=[a[0] for a in v],y=[a[1] for a in v],z=[a[2] for a in v],
                i=[q[0] for q in f],j=[q[1] for q in f],k=[q[2] for q in f],
                color=tone(color), opacity=OP, name=name, hovertemplate="<b>"+name+"</b><extra></extra>",
                flatshading=False, showscale=False, lighting=dict(ambient=.6,diffuse=.8,specular=.9,roughness=.25,fresnel=.6)))
            # thin glass-like edge lines so transparent parts stay readable
            ex=[];ey=[];ez=[]
            for p,q in ((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)):
                ex+=[v[p][0],v[q][0],None]; ey+=[v[p][1],v[q][1],None]; ez+=[v[p][2],v[q][2],None]
            fig.add_trace(go.Scatter3d(x=ex,y=ey,z=ez,mode="lines",line=dict(color="rgba(140,160,185,.55)",width=2),
                hoverinfo="skip",showlegend=False))

        def cyl(x,y,z,r,h,name,color=METAL,axis="z",sides=24):
            # Cylinder along z or x, with separately hoverable trace.
            xx=[]; yy=[]; zz=[]
            for end in (0,h):
                for j in range(sides):
                    a=2*pi*j/sides
                    if axis=="x": xx.append(x+end); yy.append(y+r*cos(a)); zz.append(z+r*sin(a))
                    else: xx.append(x+r*cos(a)); yy.append(y+r*sin(a)); zz.append(z+end)
            ii=[]; jj=[]; kk=[]
            for j in range(sides):
                n=(j+1)%sides
                ii.extend([j,j,sides+j]); jj.extend([n,sides+n,sides+n]); kk.extend([sides+n,sides+j,n])
            fig.add_trace(go.Mesh3d(x=xx,y=yy,z=zz,i=ii,j=jj,k=kk,color=tone(color),name=name,
                hovertemplate="<b>"+name+"</b><extra></extra>",showscale=False,opacity=OP,
                lighting=dict(ambient=.6,diffuse=.8,specular=.9,roughness=.25,fresnel=.6)))

        def sphere(x,y,z,r,name,color=EDGE):
            u=[2*pi*i/24 for i in range(25)]; v=[pi*j/12 for j in range(13)]
            xx=[]; yy=[]; zz=[]
            for vv in v:
                for uu in u:
                    xx.append(x+r*cos(uu)*sin(vv)); yy.append(y+r*sin(uu)*sin(vv)); zz.append(z+r*cos(vv))
            ii=[]; jj=[]; kk=[]
            for a in range(len(v)-1):
                for b in range(len(u)-1):
                    q=a*len(u)+b; ii.append(q); jj.append(q+1); kk.append(q+len(u))
            fig.add_trace(go.Mesh3d(x=xx,y=yy,z=zz,i=ii,j=jj,k=kk,color=tone(color),name=name,
                hovertemplate="<b>"+name+"</b><extra></extra>",showscale=False,opacity=OP,
                lighting=dict(ambient=.6,diffuse=.8,specular=.9,roughness=.25,fresnel=.6)))

        def label(x,y,z,text):
            fig.add_trace(go.Scatter3d(x=[x],y=[y],z=[z],mode="text",text=[text],
                textfont=dict(size=11,color="#8fd8ff"),hoverinfo="skip",showlegend=False))

        def board(x,y,z,name):
            mesh_box(x,y,z,1.55,.95,.12,name,"#174c3b")
            mesh_box(x+.42,y+.25,z+.12,.62,.42,.18,name+" controller chip","#101d18")
            for q in range(6):
                cyl(x+.12+q*.23,y+.05,z+.12,.035,.12,name+" pin",METAL,sides=8)

        def wheel(x,y,z,name):
            cyl(x,y,z,.38,.22,name,"#17221e",axis="x")
            cyl(x-.015,y,z,.19,.235,name+" hub", "#d0e1d8",axis="x")

        name=project_name.lower()
        is_robot=any(k in name for k in ["robot","car","gesture"])
        is_bin="dustbin" in name
        is_house="home automation" in name
        is_weather="weather" in name or "air quality" in name
        is_plant=any(k in name for k in ["irrigation","plant health","plant lighting"])
        is_parking="parking" in name
        is_solar="solar" in name
        is_street="street light" in name
        is_water="water level" in name
        is_lock=any(k in name for k in ["locker","door lock","fingerprint"])
        is_meter="energy meter" in name
        is_helmet="helmet" in name
        is_stick="blind stick" in name
        is_gps="gps" in name
        is_feeder="pet feeder" in name
        is_medicine="medicine" in name
        is_rfid="rfid" in name
        is_alert=any(k in name for k in ["gas","fire","rain","voice alert"])

        # Shared presentation plinth and mounting rails.
        mesh_box(-2.5,-1.65,-.18,5.0,3.3,.18,"Display base", "#10251c")
        mesh_box(-2.42,-1.57,-.02,4.84,3.14,.035,"Base trim", "#39785e")

        if is_robot:
            mesh_box(-1.45,-.72,.42,2.9,1.44,.38,"Robot chassis", "#1d4939")
            mesh_box(-.72,-.52,.82,1.45,1.04,.32,"Controller and wiring deck", "#28664d")
            board(-.55,-.35,1.15,"Microcontroller board")
            # Four wheels, front sensor bar and ultrasonic eyes.
            for xx in (-1.58,1.36):
                for yy in (-.82,.60): wheel(xx,yy,.48,"Drive wheel")
            mesh_box(-.92,-.9,.9,1.84,.16,.2,"Front sensor bracket",METAL)
            for xx in (-.42,.42):
                cyl(xx,-.93,1.08,.22,.22,"Ultrasonic sensor barrel",METAL,axis="x")
                sphere(xx,-1.02,1.19,.105,"Ultrasonic sensor lens", "#9be8d0")
            label(0,0,1.78,"MOBILE ROBOT")
        elif is_bin:
            mesh_box(-.95,-.78,.05,1.9,1.55,2.2,"Smart bin body","#14543d")
            mesh_box(-1.05,-.87,2.23,2.1,1.73,.18,"Hinged lid", "#2a805c")
            mesh_box(-.82,-.65,2.42,1.64,1.3,.07,"Lid inner panel", "#0b2419")
            for xx in (-.42,.42): sphere(xx,-.81,1.85,.16,"Ultrasonic proximity sensor")
            board(1.05,-.35,.45,"Controller module")
            label(0,0,2.8,"AUTO-OPEN SMART BIN")
        elif is_house:
            mesh_box(-1.45,-.95,.05,2.9,1.9,.18,"House platform")
            mesh_box(-1.12,-.65,.23,2.24,1.25,1.35,"Smart home structure","#245b49")
            # Roof as two sloping panels.
            mesh_box(-1.38,-.72,1.58,1.38,1.5,.13,"Left roof panel","#477b5f")
            mesh_box(0,-.72,1.58,1.38,1.5,.13,"Right roof panel","#477b5f")
            mesh_box(-.22,-.67,.23,.48,.08,.88,"Front door", "#10251c")
            for xx in (-.82,.48): mesh_box(xx,-.76,.95,.42,.08,.4,"Smart window", "#b8ffdc")
            board(-1.9,-.35,.25,"Home automation controller")
            label(0,0,2.1,"CONNECTED HOME")
        elif is_weather:
            mesh_box(-.4,-.4,.05,.8,.8,2.2,"Weather station mast",METAL)
            cyl(0,0,2.25,.55,.18,"Anemometer hub",METAL)
            for a in (0,2*pi/3,4*pi/3):
                xx=.65*cos(a); yy=.65*sin(a)
                cyl(xx,yy,2.22,.13,.12,"Wind cup", "#b8ffdc")
            mesh_box(-1.45,-.75,.12,1.05,.22,.95,"Sensor shield", "#d0e1d8")
            board(.45,-.55,.15,"Weather controller")
            mesh_box(.62,-.45,.42,.72,.12,.36,"LCD readout","#8af0b7")
            mesh_box(1.35,.35,.15,.8,.65,.12,"Solar power panel","#173b30")
            label(0,0,2.85,"WEATHER / AIR NODE")
        elif is_plant:
            cyl(-.85,0,.1,.62,1.0,"Plant pot","#a9b8ae")
            cyl(-.85,0,1.08,.5,.12,"Soil surface","#344b3c")
            for xx,zz in [(-1.1,1.65),(-.55,1.85),(-.85,2.2)]:
                sphere(xx,0,zz,.27,"Plant leaves","#4ca878")
            board(.55,-.5,.18,"Soil monitoring controller")
            mesh_box(.75,-.38,.48,.85,.12,.42,"OLED status display","#8af0b7")
            cyl(1.5,.45,.18,.13,.85,"Water pump",METAL)
            cyl(1.5,.45,1.0,.055,.8,"Water tube","#6dc9b0")
            label(0,0,2.65,"SMART PLANT SYSTEM")
        elif is_parking:
            mesh_box(-1.8,-1.0,.05,3.6,2.0,.15,"Parking roadway","#263d33")
            for yy in (-.7,.65): mesh_box(-1.55,yy,.22,3.1,.035,.02,"Lane marking","#d9e9df")
            mesh_box(-1.3,-.38,.24,1.15,.62,.35,"Vehicle body","#3f8b68")
            for xx in (-1.05,-.2): wheel(xx,-.43,.3,"Vehicle wheel")
            mesh_box(.65,-.08,.25,.16,.16,1.0,"Gate post",METAL)
            mesh_box(.75,-.02,1.05,1.5,.12,.12,"Barrier arm","#b8ffdc")
            mesh_box(1.35,.45,.22,.5,.35,.55,"Parking sensor tower")
            label(0,0,1.65,"SMART PARKING")
        elif is_solar:
            for xx in (-.95,.95):
                mesh_box(xx-.08,-.08,.15,.16,.16,1.5,"Panel support",METAL)
                cyl(xx,0,1.6,.13,.16,"Servo tracking joint",EDGE,axis="x")
            mesh_box(-1.35,-.9,1.68,2.7,1.8,.14,"Solar panel frame",METAL)
            for xx in range(5): mesh_box(-1.25+xx*.52,-.82,1.83,.46,1.64,.035,"Solar cell","#174c63")
            for yy in range(3): mesh_box(-1.28,-.82+yy*.54,1.84,2.56,.025,.025,"Panel conductor",EDGE)
            board(-.7,-1.25,.12,"Solar tracking controller")
            label(0,0,2.25,"DUAL-AXIS SOLAR TRACKER")
        elif is_street:
            mesh_box(-.25,-.25,.05,.5,.5,.18,"Lamp base",METAL)
            cyl(0,0,.2,.1,2.1,"Streetlight pole",METAL)
            cyl(0,0,2.25,.1,.95,"Lamp arm",METAL,axis="x")
            mesh_box(.78,-.22,2.12,.52,.44,.18,"LED lamp head","#b8ffdc")
            board(-1.25,-.55,.12,"LDR control board")
            label(0,0,3.0,"AUTOMATIC STREET LIGHT")
        elif is_water:
            mesh_box(-.8,-.65,.12,1.6,1.3,2.1,"Transparent water tank","#5b9d88")
            mesh_box(-.68,-.53,.35,1.36,1.06,1.15,"Water volume","#287d69")
            cyl(-.2,-.73,.35,.08,1.5,"Level probe",METAL)
            board(1.0,-.4,.15,"Water level controller")
            for z in (.45,.9,1.35): sphere(1.25,-.42,z,.12,"Level indicator LED")
            label(0,0,2.55,"TANK LEVEL MONITOR")
        elif is_lock or is_rfid:
            mesh_box(-.65,-.16,.08,1.3,.3,2.25,"Access panel housing","#1b4c3b")
            mesh_box(-.45,-.02,1.45,.9,.08,.45,"LCD status window","#8af0b7")
            mesh_box(-.38,-.01,.65,.76,.07,.5,"RFID reader pad",METAL)
            board(1.0,-.55,.2,"Access controller")
            if is_lock:
                cyl(-.65,.05,1.0,.12,.6,"Servo lock actuator",EDGE,axis="x")
            label(0,0,2.65,"RFID / ACCESS CONTROL")
        elif is_meter:
            mesh_box(-1.15,-.65,.1,2.3,1.3,.32,"Energy meter enclosure")
            mesh_box(-.75,-.4,.45,1.5,.12,.58,"Digital display","#8af0b7")
            board(-.7,-1.0,.12,"Measurement controller")
            cyl(1.05,.35,.22,.18,.55,"Current sensor",METAL)
            label(0,0,1.35,"SMART ENERGY METER")
        elif is_helmet:
            sphere(0,0,1.15,.95,"Helmet shell","#245b49")
            mesh_box(-.5,-.55,.95,1.0,.15,.28,"Helmet front rim",METAL)
            board(1.05,-.35,.15,"Motion sensor module")
            cyl(1.3,.15,.25,.12,.3,"Buzzer",EDGE)
            label(0,0,2.3,"MOTION-SENSING HELMET")
        elif is_stick:
            cyl(0,0,.12,.09,2.45,"Assistive stick shaft",METAL)
            mesh_box(-.25,-.18,2.5,.5,.36,.18,"Handle grip","#1b4c3b")
            sphere(0,-.02,.22,.18,"Distance sensor")
            board(.7,-.5,.15,"Alert controller")
            label(0,0,2.95,"SMART ALERT STICK")
        elif is_gps:
            mesh_box(-.7,-.55,.1,1.4,1.1,.25,"Tracker enclosure")
            board(-.6,-.4,.38,"GPS controller")
            cyl(.65,.25,.4,.18,.65,"GPS antenna",METAL)
            label(0,0,1.4,"GPS TRACKER")
        elif is_feeder:
            mesh_box(-.85,-.7,.08,1.7,1.4,1.5,"Feeder body")
            mesh_box(-.65,-.5,1.6,1.3,1.0,.15,"Food hopper lid",METAL)
            cyl(0,0,.25,.38,.75,"Portioning servo drum",EDGE)
            board(1.05,-.4,.15,"Timer controller")
            label(0,0,2.05,"AUTOMATIC PET FEEDER")
        elif is_medicine:
            mesh_box(-1,-.7,.08,2.0,1.4,.35,"Reminder box base")
            for xx in (-.68,-.22,.24,.7):
                mesh_box(xx,-.35,.45,.38,.72,.48,"Medicine compartment", "#245b49")
            mesh_box(-.5,-.75,.95,1.0,.12,.3,"LCD reminder display","#8af0b7")
            cyl(1.2,.2,.2,.13,.42,"Buzzer",EDGE)
            label(0,0,1.55,"MEDICINE REMINDER")
        elif is_alert:
            board(-.85,-.5,.15,"Sensor and alarm board")
            cyl(.85,.2,.15,.22,.62,"Buzzer",METAL)
            cyl(1.35,.2,.15,.22,.65,"Warning beacon", "#55d88c")
            sphere(0,-.05,1.15,.22,"Detection sensor")
            label(0,0,1.75,"SENSOR ALERT UNIT")
        else:
            # General electronics project: controller, display, sensor and power module.
            board(-1.2,-.45,.18,"Microcontroller board")
            mesh_box(.45,-.35,.2,1.1,.75,.16,"Display / interface module","#245b49")
            mesh_box(.58,-.2,.38,.84,.08,.35,"Display window","#8af0b7")
            cyl(1.45,.5,.18,.2,.55,"Sensor module",METAL)
            cyl(-1.55,.65,.18,.22,.7,"Power module",EDGE)
            label(0,0,1.55,"PROJECT ELECTRONICS")

        # Small labelled parts rail: every component name is available in hover and index.
        # These markers identify the selected BOM without pretending every item is dimensionally exact.
        for i,part in enumerate(parts):
            xx=-2.0+(i%6)*.8; yy=1.25-(i//6)*.48
            sphere(xx,yy,.18,.075,part,EDGE if i%2==0 else METAL)

        fig.update_layout(height=690,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=0,t=8,b=0),font=dict(color="#cfeaff",family="Arial"),
            scene=dict(bgcolor="rgba(0,0,0,0)",aspectmode="data",
                xaxis=dict(visible=False,showgrid=False,zeroline=False),
                yaxis=dict(visible=False,showgrid=False,zeroline=False),
                zaxis=dict(visible=False,showgrid=False,zeroline=False),
                camera=dict(eye=dict(x=1.55,y=1.7,z=1.25))),
            showlegend=False)
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False,"scrollZoom":True,"modeBarButtonsToAdd":["resetCameraDefault3d"]})
        st.caption("Drag to orbit through 360° • scroll or pinch to zoom • hover over a model part to identify it")
    except ImportError:
        st.warning("Install Plotly to view the interactive 3D project models: pip install plotly")


nav=["Dashboard","Idea Lab","Component Lab","Cost & Time","Procurement","3D Model Lab","Feasibility","Roadmap","Report"]
page=st.sidebar.radio("NAVIGATION",nav)
boot_sequence(page, nav.index(page))   # futuristic opening effect for every system
if page!="Dashboard":
    st.title("⚙️ BEFORE YOU BUILD")
    st.caption("Think. Simulate. Build. | Plan your engineering project before you start building.")
project_names=["Custom project",*P.keys(),*st.session_state.saved.keys()]
st.sidebar.selectbox("START WITH A BUILT-IN / SAVED PROJECT",list(dict.fromkeys(project_names)),
    key="project",on_change=load_preset)

A={**C,**st.session_state.custom}
parts=st.session_state.parts
cost=sum(st.session_state.market_prices.get(x,A[x][0])*st.session_state.qty.get(x,1) for x in parts if x in A)
work=sum(A[x][1]*st.session_state.qty.get(x,1) for x in parts if x in A)
hours=math.ceil((BASE.get(st.session_state.category,3)+work)*MULT[st.session_state.level])
days=math.ceil(hours/(st.session_state.team*st.session_state.hours))
left=st.session_state.budget-cost

if page=="Idea Lab":
    st.header("💡 IDEA LAB")
    st.text_input("Project name",key="name",placeholder="Enter your project name")
    st.text_area("Project topic / problem",key="purpose",placeholder="Explain what your project does")
    st.selectbox("Category",list(BASE),key="category")
    st.number_input("Estimated budget (₹)",100,100000,key="budget",step=100)
    st.selectbox("Difficulty",list(MULT),key="level")
    st.number_input("Team members",1,20,key="team")
    st.number_input("Hours per person per day",1,12,key="hours")
    if st.button("🔎 FIND SIMILAR PROJECTS"):
        st.session_state.matches=recommend_project(st.session_state.name,st.session_state.purpose)
    for score,n,d in st.session_state.get("matches",[]):
        st.write(f"**{n}** — {d[1]} (match score: {score})")
        if st.button("LOAD "+n,key="load_"+n): apply_project(n,d); st.rerun()
    if st.button("✨ SUGGEST COMPONENTS FROM MY PROJECT"):
        source,rec=auto_components(st.session_state.name,st.session_state.purpose)
        st.session_state.parts=list(dict.fromkeys([x for x in rec if x in A]))
        st.session_state.qty={x:1 for x in st.session_state.parts}
        st.session_state.suggestion_source=source
        st.success(f"Added {len(st.session_state.parts)} suggested components. Method: {source}. Review compatibility.")
    if st.session_state.get("suggestion_source"):
        st.caption("Suggestion method: "+st.session_state.suggestion_source)
    if st.button("💾 SAVE MY PROJECT TO INBUILT SECTION"):
        if not st.session_state.name.strip():
            st.error("Enter a project name first.")
        else:
            data=(st.session_state.category,st.session_state.purpose,",".join(st.session_state.parts),
                  st.session_state.budget," ".join(norm(st.session_state.name+" "+st.session_state.purpose).split()))
            st.session_state.saved[st.session_state.name]=data
            save_json(st.session_state.saved)
            st.success("Saved locally. It will appear in the project selector next time this app runs on the same machine.")

elif page=="Component Lab":
    st.header("🔧 COMPONENT LAB")
    q=st.text_input("🔍 Search components",placeholder="sensor, motor, display...").strip().lower()
    opts=[x for x in A if q in x.lower() or x in parts]
    st.caption(f"{sum(q in x.lower() for x in A)} of {len(A)} components match")
    st.multiselect("Select components",opts,key="parts")
    with st.expander("➕ Add your own component"):
        st.text_input("Component name",key="cn")
        st.number_input("Indicative price each (₹)",1,100000,100,key="cp")
        st.number_input("Work-hours needed",0.0,50.0,1.0,step=.5,key="ch")
        st.button("ADD COMPONENT",on_click=add_component)
    A={**C,**st.session_state.custom}
    for x in st.session_state.parts:
        if x in A:
            st.session_state.qty[x]=st.number_input(f"{x} — indicative ₹{A[x][0]} each",1,100,
                int(st.session_state.qty.get(x,1)),key="qty_"+x)
    st.metric("Estimated component cost",f"₹{sum(A[x][0]*st.session_state.qty.get(x,1) for x in parts if x in A):,}")
    st.caption("Database prices are indicative estimates, not verified live marketplace prices.")

elif page=="Dashboard":
    sel=(st.session_state.name or "").strip()
    if sel:
        chip=f"<div class='sel on'><span class='dot'></span><span class='lbl'>SELECTED PROJECT</span><b>{_html.escape(sel)}</b></div>"
    else:
        chip="<div class='sel off'><span class='dot'></span><span class='lbl'>SELECTED PROJECT</span><b>NO PROJECT SELECTED</b></div>"
    st.markdown("<div class='hero'><div class='ring r3'></div><div class='ring r2'></div><div class='ring r1'></div><div class='core'></div>"
        "<div class='hero-tag'>ENGINEERING PROJECT PLANNER</div>"
        "<div class='hero-title'>BEFORE YOU BUILD</div>"
        "<div class='hero-sub'>THINK. SIMULATE. BUILD.</div>"
        "<p class='hero-desc'>Plan your engineering project before you start building.</p>"+chip+"</div>", unsafe_allow_html=True)

elif page=="Cost & Time":
    st.header("📊 COST & TIME")
    a,b,c=st.columns(3); a.metric("Estimated cost",f"₹{cost:,}")
    b.metric("Budget",f"₹{st.session_state.budget:,}"); c.metric("Remaining",f"₹{left:,}")
    a,b=st.columns(2); a.metric("Estimated work",f"{hours} hours"); b.metric("Estimated completion",f"{days} days")

elif page=="Procurement":
    st.header("🛒 PROCUREMENT")
    st.warning("Marketplace prices are not automatically scraped. Open the live search results, verify the exact item/seller, then enter the displayed price below.")
    for x in parts:
        st.write(f"**{x}** — indicative database price ₹{A[x][0]} × {st.session_state.qty.get(x,1)}")
        q=quote_plus(x); a,b=st.columns(2)
        a.link_button("Search Amazon India",f"https://www.amazon.in/s?k={q}")
        b.link_button("Search Flipkart",f"https://www.flipkart.com/search?q={q}")
        price=st.number_input(f"Verified price per unit for {x} (₹)",0,100000,
            int(st.session_state.market_prices.get(x,A[x][0])),key="market_"+x)
        st.session_state.market_prices[x]=price

elif page=="3D Model Lab":
    st.header("🧊 3D MODEL LAB")
    st.markdown("<div class='lab-head'><span class='t'>ENGINEERING VISUALIZER / 01</span><h3>HOLOGRAPHIC COMPONENT ASSEMBLY</h3><span class='s'>Interactive 3D preview • rotate • zoom • hover to inspect</span></div>", unsafe_allow_html=True)
    available=list(P)+list(st.session_state.saved)
    selected=st.selectbox("Choose project to preview",available,
        index=available.index(st.session_state.name) if st.session_state.name in available else 0)
    data=P.get(selected,st.session_state.saved.get(selected))
    model_parts=[x for x in data[2].split(",") if x in A]
    st.write("**Project:** "+selected)
    st.caption(f"{len(model_parts)} components detected • TRANSPARENT GREY-BLACK HOLOGRAM THEME")
    make_3d(model_parts, selected)
    # Compact component index with the exact names used by the project database.
    st.markdown("### COMPONENT INDEX")
    cards = st.columns(3)
    for i, component in enumerate(model_parts):
        with cards[i % 3]:
            st.markdown(f"<div class='unit'><span class='u'>UNIT {i+1:02d}</span><br><b>{_html.escape(component)}</b></div>", unsafe_allow_html=True)
    st.caption("Conceptual 3D component representations for project planning; dimensions and internal details are illustrative, not manufacturing-ready CAD.")

elif page=="Feasibility":
    st.header("📊 FEASIBILITY & RISK")
    (st.success if left>=0 else st.error)("Within budget" if left>=0 else "Estimated cost exceeds budget")
    st.write(f"Technical: check component compatibility and controller capacity.\n\nBudget: ₹{cost:,} estimated against ₹{st.session_state.budget:,}.\n\nTime: approximately {days} days.\n\nTeam: {st.session_state.team} member(s).\n\nSafety: follow instructor and laboratory guidance.")
    for x in parts:
        if any(k in x for k in ["Motor","Pump","Servo"]): st.warning(f"{x}: check voltage and current requirements.")
        if any(k in x for k in ["Arduino","ESP32","ESP8266"]): st.warning(f"{x}: check pins, voltage levels and memory limits.")

elif page=="Roadmap":
    st.header("📅 PROJECT ROADMAP")
    for i,s in enumerate(["Research and identify the problem","Plan the design","Procure components","Assemble prototype","Program and integrate","Test and debug","Improve and document"],1):
        st.write(f"**Stage {i}:** {s}")
    st.success(f"Estimated completion: {days} days")

elif page=="Report":
    st.header("📄 PROJECT REPORT")
    S=st.session_state
    report=(f"BEFORE YOU BUILD\nProject Name: {S.name or 'Not entered'}\nProject Topic: {S.purpose or 'Not entered'}\n"
    f"Category: {S.category}\nDifficulty: {S.level}\nTeam: {S.team} member(s)\n"
    f"Components: {', '.join(f'{x} x{S.qty.get(x,1)}' for x in parts) or 'None'}\n"
    f"Cost (verified prices where entered; otherwise indicative): ₹{cost}\nBudget: ₹{S.budget}\nRemaining: ₹{left}\n"
    f"Estimated time: {days} days\nGenerated: {date.today()}")
    st.text(report)
    st.download_button("DOWNLOAD REPORT",report,"before_you_build_report.txt")

st.sidebar.caption("BEFORE YOU BUILD • Engineering project planner")
