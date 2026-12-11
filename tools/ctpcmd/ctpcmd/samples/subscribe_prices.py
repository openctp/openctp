# 持续接收行情流示例（subscribe模式）
import subprocess
import json

proc = subprocess.Popen(
    [
        "ctpprice",
        "--no-pretty",
        "--channel", "SimNow-7x24",
        "subscribe",
        "ag2701,fu2701,CFFEX.IF2612,DCE.i2701"
    ],
    stdout=subprocess.PIPE,
    text=True
)

for line in proc.stdout:
    line = line.strip()
    if not line or (not line.startswith("{") or not line.endswith("}")):
            continue
    msg = json.loads(line)
    if msg is None:
        continue
    if msg["event"] != "DepthMarketData":
        continue
    data = msg.get("data")

    InstrumentID = data.get("InstrumentID")
    LastPrice = data.get("LastPrice")
    UpdateTime = data.get("UpdateTime")

    print(f"{InstrumentID} - {LastPrice} - {UpdateTime}")
