import subprocess
import json
import shlex

# ===================== 配置 =====================
CHANNEL = "SimNow-7x24"
USER = "xxx"
PASSWORD = "xxx"
# ================================================


def run_ctporder(sub_args: list[str]):
    """通用调用ctporder，返回解析后json对象，出错返回None"""
    cmd = [
        "ctporder",
        "--channel", CHANNEL,
        "--user", USER,
        "--password", PASSWORD,
        "--no-pretty"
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


def query_all_orders():
    """查询当日全部委托单"""
    print("🔍 正在查询全部当日委托单...")
    res = run_ctporder(["query_order"])
    if res is None:
        print("❗ 查询订单：无JSON响应")
        return []
    if res.get("code", -1) != 0:
        msg = res.get("message", "")
        print(f"❗ 查询订单失败, code={res.get('code')}, message={msg}")
        return []
    data = res.get("data", [])
    return data


def cancel_one_order(exchange_id: str, instrument_id: str, order_sys_id: str):
    """撤销一笔单: cancel OrderSysID of Exchange.InstrumentID"""
    print(f"➡️  撤单 OrderSysID={order_sys_id}  {exchange_id}.{instrument_id}")
    cancel_cmd = ["cancel", order_sys_id, "of", f"{exchange_id}.{instrument_id}"]
    res = run_ctporder(cancel_cmd)
    if res is None:
        print("    ⚠️  撤单：未收到JSON返回")
        return False
    code = res.get("code")
    msg = res.get("message")
    if code == 0:
        data = res.get("data")
        orderStatus = data.get("OrderStatus")
        statusMsg = data.get("StatusMsg")
        print(f"    ✅ 撤单成功，订单状态: '{orderStatus}' - {statusMsg}")
        return True
    else:
        print(f"    ❌ 撤单失败 code={code} message={msg}")
        return False


def main():
    print("=" * 60)
    print("ctporder 批量撤销全部可撤订单")
    print(f"通道:{CHANNEL}  用户:{USER}")
    print("=" * 60)
    print()

    order_list = query_all_orders()
    if len(order_list) == 0:
        print("📭 查询结果：没有委托单，无需撤单。")
        return

    # CTP OrderStatus:
    # THOST_FTDC_OST_AllTraded 全部成交(不可撤)
    # THOST_FTDC_OST_Canceled   已经撤销(不可撤)
    # 其余状态：部分成交 / 未成交，可以撤单
    cancelable = []
    for od in order_list:
        status = od.get("OrderStatus", "")
        sysid = od.get("OrderSysID", "")
        exid = od.get("ExchangeID", "").strip()
        insid = od.get("InstrumentID", "").strip()

        if not sysid or not exid or not insid:
            continue

        if status in ("0", "5"):
            # 0全部成交，5已撤销，跳过
            print(f"⏭ 跳过不可撤单：OrderSysID={sysid} OrderStatus='{status}'")
            continue
        cancelable.append((exid, insid, sysid))

    print(f"\n📋 共找到 {len(cancelable)} 笔可撤销委托")
    if len(cancelable) == 0:
        print("没有需要撤销的订单。")
        return

    # 逐笔撤单
    for ex, ins, sysid in cancelable:
        cancel_one_order(ex, ins, sysid)
        print()

    print("=" * 60)
    print("批量撤单流程执行完毕")


if __name__ == "__main__":
    main()
