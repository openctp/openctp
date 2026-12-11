import subprocess
import json
import shlex

# ===================== settings =====================
CHANNEL = "SimNow-7x24"
USER = "xxx"
PASSWORD = "xxx"
# ====================================================

# =====================   orders    ==================
orders = [
    "buy open 1 share of SHFE.ag2701 at 10000",
    "buy open 2 share of SHFE.ag2701 at 10100",
    "sell open 3 share of SHFE.ag2701 at 10300",
]
# ====================================================

def sendorder(order_str: str):
    sub_args = shlex.split(order_str)
    cmd = [
        "ctporder",
        "--no-pretty",
        "--channel", CHANNEL,
        "--user", USER,
        "--password", PASSWORD
    ] + sub_args

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace"
    )
    stdout, _ = proc.communicate()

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
    print("=" * 50)
    print("Batch order script using ctporder.")
    print(f"Channel:{CHANNEL}  User:{USER}")
    print("=" * 50)
    print()

    for idx, order_text in enumerate(orders, start=1):
        print(f"[{idx}] Sending Order: {order_text}")
        res = sendorder(order_text)

        if res is None:
            print("no response.")
        else:
            code = res.get("code")
            message = res.get("message")

            if code != 0:
                print(f"Order Failed: code={code}, message:{message}")
                continue

            data = res.get("data", {})
            order_sys_id = data.get("OrderSysID")
            instrument = data.get("InstrumentID")
            volume = data.get("VolumeTotalOriginal")
            price = data.get("LimitPrice")

            print(f"Order Accepted: OrderSysID:{order_sys_id} Instrument:{instrument} Volume:{volume} Price:{price} ")
        print()

    print("=" * 50)
    print("Completed!")


if __name__ == "__main__":
    main()
