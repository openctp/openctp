import subprocess
import json
import sys
import os

# ====================== 配置区 ======================
# ctp配置
CTPPRICE_BIN = "ctpprice"
CTPORDER_BIN = "ctporder"
CHANNEL = "SimNow-7x24"
USER = "xxx"
PASSWORD = "xxx"

# 行情监控设置
MONITOR_INSTRUMENT = "SHFE.ag2701"   # 监控合约
TRIGGER_PRICE = 10050.0              # 触发阈值：最新价 > 该价格就下单

# 触发后要下的委托（ctporder子命令，和sendorders.py格式一致）
ORDER_CMD_PARTS = [
    "buy", "open", "1", "share", "of", "SHFE.ag2701", "at", "10055"
]

TRIGGER_ONCE = True      # True 满足条件只触发一次；False每次满足条件都重复下单
# ====================================================

def run_one_order(sub_args: list[str]):
    """执行下单，复用逻辑，返回json对象"""
    cmd = [
        CTPORDER_BIN,
        "--channel", CHANNEL,
        "--user", USER,
        "--password", PASSWORD,
        "--no-pretty"
    ] + sub_args
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding=None
        )
        stdout_bytes, _ = proc.communicate(timeout=10)
        stdout = stdout_bytes.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        return {"code":-9998, "message":"order execute timeout"}
    except FileNotFoundError:
        return {"code":-9997, "message":"ctporder not found"}

    json_obj = None
    for line in stdout.splitlines():
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                json_obj = json.loads(s)
            except json.JSONDecodeError:
                continue
    return json_obj


def main():
    print("="*65)
    print("行情触发下单脚本（ctpprice subscribe）")
    print(f"通道:{CHANNEL}  用户:{USER}")
    print(f"监控合约: {MONITOR_INSTRUMENT}   触发条件: LastPrice > {TRIGGER_PRICE}")
    print(f"触发仅一次={TRIGGER_ONCE}")
    print("按下 Ctrl+C 停止程序")
    print("="*65)
    print()

    subscribe_args = ["subscribe", MONITOR_INSTRUMENT]
    cmd = [
        CTPPRICE_BIN,
        "--channel", CHANNEL,
        "--user", USER,
        "--password", PASSWORD,
        "--no-pretty"
    ] + subscribe_args

    triggered = False

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding=None
        )

        # 持续逐行读取ctpprice输出流
        while True:
            raw_line = proc.stdout.readline()
            if not raw_line:
                print("\n⚠️ ctpprice进程输出流关闭，退出")
                break
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not (line.startswith("{") and line.endswith("}")):
                continue
            try:
                j = json.loads(line)
            except json.JSONDecodeError:
                continue

            event = j.get("event")
            if event != "DepthMarketData":
                continue

            data = j.get("data", {})
            instrument = data.get("InstrumentID")
            last_price = data.get("LastPrice")

            instrumentID = MONITOR_INSTRUMENT.split(".")[1]
            if instrument != instrumentID:
                continue
            if last_price is None:
                continue

            print(f"📈 {instrument} 最新价: {last_price:.2f}  阈值:{TRIGGER_PRICE}")

            # 判断触发条件
            condition_hit = last_price > TRIGGER_PRICE
            if not condition_hit:
                continue

            if TRIGGER_ONCE and triggered:
                continue

            print(f"\n🔥 触发条件达成！ {last_price} > {TRIGGER_PRICE}")

            # 执行下单
            print(f"🚀 执行下单: {' '.join(ORDER_CMD_PARTS)}")
            res = run_one_order(ORDER_CMD_PARTS)
            if res is None:
                print("    ⚠️ 下单无返回json")
            else:
                code = res.get("code")
                msg = res.get("message")
                if code == 0:
                    od_data = res.get("data", {})
                    sysid = od_data.get("OrderSysID","")
                    print(f"    ✅ 报单成功 OrderSysID={sysid}")
                else:
                    print(f"    ❌ 报单失败 code={code} msg={msg}")
            triggered = True
            print()

    except KeyboardInterrupt:
        print("\n\n👋 用户Ctrl+C终止程序")
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
    print("\n程序结束")


if __name__ == "__main__":
    main()
