# 🤖 AI加密货币交易信号系统

*基于技术分析 + AI预测的综合交易信号系统*

## 🎯 功能特性

### 📊 核心功能
- **多周期分析** - 5分钟/15分钟/1小时/4小时/日线
- **技术指标** - RSI/MACD/EMA/成交量分析
- **AI预测** - 基于多维度数据的智能预测
- **风险评估** - 低/中/高三档风险评估

### 📈 信号系统
| 信号类型 | 说明 | 置信度范围 |
|----------|------|-------------|
| 🟢 强烈买入 | 多个指标共振看涨 | ≥80% |
| 🟢 买入 | 主要指标支持 | 60-80% |
| 🟡 中性 | 方向不明 | 40-60% |
| 🔴 卖出 | 主要指标偏空 | 40-60% |
| 🔴 强烈卖出 | 多个指标共振看跌 | <40% |

### 🔧 技术指标
| 指标 | 周期 | 说明 |
|------|------|------|
| RSI | 14 | 相对强弱指数 |
| MACD | 12/26/9 | 移动平均收敛发散 |
| EMA | 20/50/200 | 指数移动平均线 |
| Volume | - | 量比分析 |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip3 install aiohttp asyncio
```

### 2. 运行信号扫描

```bash
# 扫描市场信号
python3 signal_engine.py

# 或者导入使用
from signal_engine import CryptoTrader, SignalGenerator

trader = CryptoTrader()
signals = await trader.scan_market()
```

### 3. 打开Web界面

```bash
# 启动Web服务器
python3 -m http.server 8080

# 访问
open http://localhost:8080/ai-crypto-trader/web/
```

## 📖 使用示例

### Python API

```python
import asyncio
from signal_engine import CryptoTrader

async def main():
    trader = CryptoTrader()
    
    # 扫描市场
    signals = await trader.scan_market()
    
    # 获取最佳买入信号
    top_signals = trader.get_top_signals(5)
    
    # 导出信号
    csv = trader.export_signals("csv")
    print(csv)

asyncio.run(main())
```

### 自定义分析

```python
from signal_engine import TechnicalAnalyzer, SignalGenerator

analyzer = TechnicalAnalyzer()

# 计算RSI
prices = [45000, 45200, 44800, ...]
rsi = analyzer.calculate_rsi(prices)

# 计算MACD
macd, signal, hist = analyzer.calculate_macd(prices)

# 生成信号
generator = SignalGenerator()
signal = generator.generate_signal(market_data, sentiment=0.6)
```

## 📊 Web界面预览

```
┌─────────────────────────────────────────────────────────┐
│ 🤖 AI加密货币交易信号系统          BTC: $45,234  ETH: $2,567 │
├─────────────────────────────────────────────────────────┤
│ 🟢 3 买入    🔴 1 卖出    78% 平均置信度    12 监控币种    │
├────────────────────────┬────────────────────────────────┤
│ 📊 实时交易信号        │ 🎯 信号详情                     │
│                      │                                │
│ 🟢 BTC/USDT          │ BTC/USDT  BINANCE             │
│   $45,234  ↑2.5%      │ 🟢 买入                       │
│   买入  85%           │                                │
│                      │ 当前: $45,234  入场: $45,100   │
├────────────────────────┤ 止损: $44,500  止盈: $46,500  │
│ 🟢 ETH/USDT          │ 盈亏比: 1:2.5  置信度: 85%     │
│   $2,567  ↑3.2%      │                                │
│   买入  78%          │ 🤖 AI预测                      │
├────────────────────────┤ 强烈看涨，目标位 $46,500       │
│ 🟢 SOL/USDT          │                                │
│   $102  ↑5.8%        │ RSI: 42.5  MACD: 金叉          │
│   强烈买入  82%      │ EMA: 多头  成交量: 1.8x        │
├────────────────────────┤                                │
│ 🟡 BNB/USDT          │ [复制交易计划按钮]              │
│   $345  ↓0.5%        │                                │
│   中性  65%          │                                │
├────────────────────────┴────────────────────────────────┤
│ 👀 观察列表                                         │
│ [+ 添加]                                             │
│ BTC/USDT  $45,234                                 │
│ ETH/USDT  $2,567                                  │
└─────────────────────────────────────────────────────────┘
│              🔄 扫描市场                            │
└─────────────────────────────────────────────────────────┘
```

## 📁 文件结构

```
ai-crypto-trader/
├── signal_engine.py     # 核心引擎 (18KB)
├── web/
│   └── index.html       # Web界面 (30KB)
├── README.md            # 说明文档
└── requirements.txt     # 依赖
```

## 🎮 监控币种

| 交易对 | 基础价格 | 类型 |
|--------|----------|------|
| BTC/USDT | $45,000 | 主流 |
| ETH/USDT | $2,500 | 主流 |
| BNB/USDT | $350 | 主流 |
| XRP/USDT | $0.60 | 中型 |
| ADA/USDT | $0.50 | 中型 |
| SOL/USDT | $100 | 热门 |
| DOGE/USDT | $0.08 | 热门 |
| DOT/USDT | $7.00 | 中型 |

## 📈 交易策略

### 风险管理
- **仓位控制**: 单笔不超过总资金5%
- **止损设置**: 2-5%固定止损
- **止盈目标**: 止损的2-3倍

### 信号过滤
- 只操作置信度 >70% 的信号
- 避免在市场剧烈波动时操作
- 结合情绪指标判断入场时机

## 🔧 扩展开发

### 添加新指标

```python
def calculate_custom_indicator(self, prices: List[float]) -> float:
    # 实现自定义指标
    return value
```

### 添加新交易对

```python
# 在 CryptoTrader.popular_pairs 中添加
self.popular_pairs = [
    # 现有币种
    "NEW/USDT",  # 添加新币种
]
```

### 接入真实交易所

```python
class ExchangeAPI:
    async def get_price(self, symbol: str) -> float:
        # 接入Binance API
        pass
    
    async def get_klines(self, symbol: str, interval: str) -> List[float]:
        # 获取K线数据
        pass
```

## ⚠️ 风险提示

1. **加密货币交易有风险**
2. **信号仅供参考，不构成投资建议**
3. **请做好仓位管理和止损设置**
4. **DYOR (Do Your Own Research)**

## 📝 更新日志

See [CHANGELOG.md](docs/CHANGELOG.md)

## 🤝 贡献

欢迎贡献新指标、策略、优化！

## 📄 许可证

MIT License

---

*📊 用AI赋能交易决策，提升投资效率！*
