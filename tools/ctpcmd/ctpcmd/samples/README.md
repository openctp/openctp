# ctpcmd samples 示例脚本

基于 openctp ctpcmd程序化交易工具链 `ctporder`、`ctpprice`、`ctpoptorder`、`ctpoptprice` 等命令行工具的简易量化辅助脚本，适合仿真测试、学习、条件单原型验证。
> ⚠️ 重要提醒：本系列脚本仅用于学习和仿真环境测试，实盘请自行做好风控、异常兜底，不承诺稳定性。

## 文件清单
| 文件 | 功能说明                                    |
| ---- |-----------------------------------------|
| cancelorders.py | 查询当日委托，一键批量撤销所有可撤挂单；兼容带前导空格的 OrderSysID |
| sendorders.py | 批量提交报单，支持多单批量下单                         |
| subscribe_prices.py | 订阅合约行情，持续打印 DepthMarketData 原始行情JSON    |
| price_monitor.py | 简单行情监控，只打印行情、不触发下单                      |
| trigger_order.py | 价格条件触发下单：价格突破阈值自动报单，默认只触发一次             |
| trading_monitor.py | 频繁报撤单监控                                 |
| query_prices.bat | Windows 批处理：一次性拉取快照行情（ctpprice query）   |
| sendorders.bat | Windows 批处理：批量下单     |

## 前置依赖
1. 已编译好 `ctporder`、`ctpprice`、`ctpoptorder`、`ctpoptprice` 二进制及配套ctpcmd文件，放在同目录
2. json解析命令jq
2. Python3 环境
3. 提前准备好你的经纪商通道、账号密码

## 公共配置说明
大部分py脚本顶部都有配置区：
```python
CHANNEL = "SimNow-7x24"
USER = "你的账号"
PASSWORD = "你的密码"
```
