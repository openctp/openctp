import subprocess
import json
import winsound
import time
import argparse
from collections import defaultdict

# ====================== 配置区 ======================
THRESHOLD_PCT = 3.0      # 涨跌幅阈值，±3.0%告警，按需修改
ALARM_INTERVAL = 3.0     # 同一合约，3秒内不重复告警，防刷屏
CTPPRICE_EXE = "ctpprice"
# ====================================================

last_alarm_time = defaultdict(float)

def alarm():
    winsound.Beep(800, 250)

def parse_line(line):
    try:
        return json.loads(line.strip())
    except Exception:
        return None

def main():
    # 从命令行取合约列表，逗号分隔
    parser = argparse.ArgumentParser(description="CTP行情涨跌幅监控工具")
    parser.add_argument("--config", default="brokers.xml", help="brokers xml配置文件")
    parser.add_argument("--channel", required=True, help="channel名称，对应xml中的broker name字段")
    # 末尾可变位置参数：直接跟多个合约代码
    parser.add_argument("instruments", help="合约列表，例 ag2701,fu2701")

    args = parser.parse_args()

    INSTRUMENTS = [x.strip() for x in args.instruments.split(",") if x.strip()]
    if not INSTRUMENTS:
        print("合约列表不能为空")
        return

    cmd = [
        CTPPRICE_EXE,
        "--no-pretty",
        "--config", args.config,
        "--channel", args.channel,
        "subscribe",
        ",".join(INSTRUMENTS)
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="ignore")
    print(f"启动监控：相对【昨收盘价】涨跌幅，阈值 ±{THRESHOLD_PCT}%")
    print(f"通道：{args.channel}，监控合约：{INSTRUMENTS}")
    print("-" * 70)

    for line in proc.stdout:
        line = line.strip()
        if not line or (not line.startswith("{") or not line.endswith("}")):
            continue
        msg = parse_line(line)
        if msg is None:
            continue
        if msg["event"] != "DepthMarketData":
            continue
        data = msg.get("data")

        inst = data.get("InstrumentID")
        last_price = data.get("LastPrice")
        pre_close = data.get("PreClosePrice")
        update_time = data.get("UpdateTime")

        if not inst or last_price is None or pre_close is None:
            continue
        last_price = float(last_price)
        pre_close = float(pre_close)
        if pre_close <= 0 or last_price <= 0:
            continue

        # 每次直接从tick取昨收价计算
        pct = (last_price - pre_close) / pre_close * 100
        now = time.time()

        print(f"[{inst}] 最新价:{last_price:.2f}  涨跌幅:{pct:+.3f}%  {update_time}")

        if abs(pct) >= THRESHOLD_PCT:
            if now - last_alarm_time[inst] > ALARM_INTERVAL:
                print(f"⚠️ 异动告警！{inst} 涨跌幅 {pct:+.3f}%，超出阈值！")
                alarm()
                last_alarm_time[inst] = now

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n监控退出")
