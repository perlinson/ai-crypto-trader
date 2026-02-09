#!/usr/bin/env python3
"""
AI Crypto Trading Signal System
智能加密货币交易信号生成器
基于技术分析 + AI预测的综合交易系统
"""

import json
import time
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
import aiohttp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SignalStrength(Enum):
    """信号强度"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTRAL"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"


class TimeFrame(Enum):
    """时间周期"""
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
    W1 = "1w"


@dataclass
class TradingSignal:
    """交易信号"""
    symbol: str
    exchange: str
    timeframe: str
    signal: str
    strength: SignalStrength
    confidence: float  # 置信度 0-1
    
    # 价格信息
    current_price: float
    entry_price: float
    stop_loss: float
    take_profit: float
    
    # 技术指标
    rsi: float
    macd_signal: str
    ema_trend: str
    volume_ratio: float
    
    # AI分析
    sentiment_score: float
    prediction: str
    risk_level: str
    
    # 元数据
    created_at: str
    expires_at: str
    indicators_used: List[str]


@dataclass
class MarketData:
    """市场数据"""
    symbol: str
    price: float
    change_24h: float
    volume_24h: float
    high_24h: float
    low_24h: float
    rsi: float
    macd: float
    macd_signal: float
    ema20: float
    ema50: float
    ema200: float
    volume_ratio: float
    support: float
    resistance: float


class TechnicalAnalyzer:
    """技术分析引擎"""
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> float:
        """计算RSI"""
        if len(prices) < period + 1:
            return 50.0
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 70.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return min(100, max(0, rsi))
    
    @staticmethod
    def calculate_macd(prices: List[float], 
                      fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[float, float, float]:
        """计算MACD"""
        def ema(data, period):
            multiplier = 2 / (period + 1)
            result = [data[0]]
            for i in range(1, len(data)):
                result.append((data[i] - result[-1]) * multiplier + result[-1])
            return result[-1]
        
        if len(prices) < slow + signal:
            return 0, 0, 0
        
        ema_fast = ema(prices[-fast:], fast)
        ema_slow = ema(prices[-slow:], slow)
        macd_line = ema_fast - ema_slow
        
        macd_values = []
        for i in range(slow - fast, len(prices)):
            if i - slow + signal < len(prices):
                window = prices[i - slow + 1:i + 1]
                if len(window) >= signal:
                    multiplier = 2 / (signal + 1)
                    if not macd_values:
                        macd_values.append(macd_line)
                    else:
                        macd_values.append((macd_line - macd_values[-1]) * multiplier + macd_values[-1])
        
        signal_line = macd_values[-1] if macd_values else 0
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> float:
        """计算EMA"""
        if len(prices) < period:
            return prices[-1] if prices else 0
        
        multiplier = 2 / (period + 1)
        result = prices[0]
        for price in prices[1:]:
            result = (price - result) * multiplier + result
        return result
    
    @staticmethod
    def calculate_support_resistance(prices: List[float], 
                                     window: int = 20) -> Tuple[float, float]:
        """计算支撑和阻力"""
        relevant = prices[-window:] if len(prices) > window else prices
        
        support = min(relevant) * 0.995
        resistance = max(relevant) * 1.005
        
        return support, resistance
    
    @staticmethod
    def calculate_volume_ratio(current_volume: float, 
                              avg_volume: float) -> float:
        """计算量比"""
        if avg_volume == 0:
            return 1.0
        return current_volume / avg_volume
    
    @staticmethod
    def determine_trend(ema20: float, ema50: float, ema200: float) -> str:
        """判断趋势"""
        if ema200 == 0:
            return "NEUTRAL"
        
        if ema20 > ema50 > ema200:
            return "BULLISH"
        elif ema20 < ema50 < ema200:
            return "BEARISH"
        elif ema20 > ema50:
            return "SLIGHTLY_BULLISH"
        elif ema20 < ema50:
            return "SLIGHTLY_BEARISH"
        else:
            return "NEUTRAL"


class SignalGenerator:
    """信号生成器"""
    
    def __init__(self):
        self.analyzer = TechnicalAnalyzer()
        self.strength_weights = {
            SignalStrength.STRONG_BUY: 2.0,
            SignalStrength.BUY: 1.0,
            SignalStrength.NEUTRAL: 0,
            SignalStrength.SELL: -1.0,
            SignalStrength.STRONG_SELL: -2.0
        }
    
    def analyze_market(self, symbol: str, prices: List[float], 
                       volumes: List[float]) -> MarketData:
        """分析市场"""
        current_price = prices[-1] if prices else 0
        change_24h = ((prices[-1] - prices[-24]) / prices[-24] * 100) if len(prices) > 24 else 0
        
        avg_volume = sum(volumes[-20:]) / 20 if volumes else 0
        current_volume = volumes[-1] if volumes else 0
        
        rsi = self.analyzer.calculate_rsi(prices)
        macd, macd_signal, histogram = self.analyzer.calculate_macd(prices)
        ema20 = self.analyzer.calculate_ema(prices, 20)
        ema50 = self.analyzer.calculate_ema(prices, 50)
        ema200 = self.analyzer.calculate_ema(prices, 200)
        
        support, resistance = self.analyzer.calculate_support_resistance(prices)
        volume_ratio = self.analyzer.calculate_volume_ratio(current_volume, avg_volume)
        trend = self.analyzer.determine_trend(ema20, ema50, ema200)
        
        return MarketData(
            symbol=symbol,
            price=current_price,
            change_24h=change_24h,
            volume_24h=current_volume,
            high_24h=max(prices[-24:]) if len(prices) > 24 else current_price,
            low_24h=min(prices[-24:]) if len(prices) > 24 else current_price,
            rsi=rsi,
            macd=macd,
            macd_signal=macd_signal,
            ema20=ema20,
            ema50=ema50,
            ema200=ema200,
            volume_ratio=volume_ratio,
            support=support,
            resistance=resistance
        )
    
    def generate_signal(self, market: MarketData, 
                        sentiment_score: float = 0.5) -> TradingSignal:
        """生成交易信号"""
        score = 0
        indicators = []
        
        # RSI分析 (权重: 2)
        if market.rsi < 25:
            score += 2
            indicators.append("RSI超卖 (+2)")
        elif market.rsi < 35:
            score += 1
            indicators.append("RSI偏弱 (+1)")
        elif market.rsi > 75:
            score -= 2
            indicators.append("RSI超买 (-2)")
        elif market.rsi > 65:
            score -= 1
            indicators.append("RSI偏强 (-1)")
        else:
            indicators.append("RSI中性")
        
        # MACD分析 (权重: 2)
        macd_trend = "NEUTRAL"
        if market.macd > market.macd_signal:
            score += 1.5
            macd_trend = "BULLISH"
            indicators.append("MACD金叉 (+1.5)")
        elif market.macd < market.macd_signal:
            score -= 1.5
            macd_trend = "BEARISH"
            indicators.append("MACD死叉 (-1.5)")
        else:
            indicators.append("MACD中性")
        
        # EMA趋势分析 (权重: 2)
        if market.ema20 > market.ema50:
            score += 1.5
            indicators.append("EMA短期多头 (+1.5)")
        elif market.ema20 < market.ema50:
            score -= 1.5
            indicators.append("EMA短期空头 (-1.5)")
        
        # 成交量分析 (权重: 1)
        if market.volume_ratio > 2:
            score += 1
            indicators.append("放量突破 (+1)")
        elif market.volume_ratio < 0.5:
            indicators.append("缩量整理")
        
        # 24h涨跌幅 (权重: 1.5)
        if market.change_24h > 5:
            score -= 1
            indicators.append("短线超涨 (-1)")
        elif market.change_24h < -5:
            score += 1
            indicators.append("短线超跌 (+1)")
        
        # 情绪分数 (权重: 1)
        score += (sentiment_score - 0.5) * 2
        
        # 支撑阻力
        entry_price = market.price
        stop_loss = market.support
        take_profit = market.resistance
        
        if score >= 5:
            strength = SignalStrength.STRONG_BUY
        elif score >= 2:
            strength = SignalStrength.BUY
        elif score >= -2:
            strength = SignalStrength.NEUTRAL
        elif score >= -5:
            strength = SignalStrength.SELL
        else:
            strength = SignalStrength.STRONG_SELL
        
        # 置信度
        confidence = min(0.95, 0.5 + abs(score) * 0.05)
        
        # 风险等级
        if abs(score) >= 5:
            risk = "LOW"
        elif abs(score) >= 3:
            risk = "MEDIUM"
        else:
            risk = "HIGH"
        
        # AI预测
        prediction = self._generate_prediction(score, market)
        
        now = datetime.now()
        return TradingSignal(
            symbol=market.symbol,
            exchange="BINANCE",
            timeframe=TimeFrame.H4.value,
            signal=strength.value,
            strength=strength,
            confidence=confidence,
            current_price=market.price,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            rsi=market.rsi,
            macd_signal=macd_trend,
            ema_trend=self.analyzer.determine_trend(market.ema20, market.ema50, market.ema200),
            volume_ratio=market.volume_ratio,
            sentiment_score=sentiment_score,
            prediction=prediction,
            risk_level=risk,
            created_at=now.isoformat(),
            expires_at=(now + timedelta(hours=4)).isoformat(),
            indicators_used=indicators
        )
    
    def _generate_prediction(self, score: float, market: MarketData) -> str:
        """生成AI预测"""
        if score >= 5:
            return f"强烈看涨，目标位 ${market.resistance:.2f}"
        elif score >= 2:
            return f"温和看涨，有望突破 ${market.price * 1.02:.2f}"
        elif score >= -2:
            return f"震荡整理，观望为主"
        elif score >= -5:
            return f"温和看跌，可能测试 ${market.support:.2f}"
        else:
            return f"强烈看跌，警惕 ${market.support:.2f} 破位"


class CryptoTrader:
    """加密货币交易机器人"""
    
    def __init__(self):
        self.signal_generator = SignalGenerator()
        self.signals: List[TradingSignal] = []
        self.watchlist: List[str] = []
        
        # 主流交易对
        self.popular_pairs = [
            "BTC/USDT", "ETH/USDT", "BNB/USDT", "XRP/USDT",
            "ADA/USDT", "SOL/USDT", "DOGE/USDT", "DOT/USDT",
            "MATIC/USDT", "LTC/USDT", "LINK/USDT", "UNI/USDT"
        ]
    
    def add_to_watchlist(self, symbol: str):
        """添加到观察列表"""
        if symbol not in self.watchlist:
            self.watchlist.append(symbol)
            logger.info(f"Added {symbol} to watchlist")
    
    def remove_from_watchlist(self, symbol: str):
        """从观察列表移除"""
        if symbol in self.watchlist:
            self.watchlist.remove(symbol)
            logger.info(f"Removed {symbol} from watchlist")
    
    async def fetch_price_data(self, symbol: str) -> Tuple[List[float], List[float]]:
        """获取价格数据（模拟）"""
        # 实际应用中应该调用交易所API
        base_price = {
            "BTC/USDT": 45000,
            "ETH/USDT": 2500,
            "BNB/USDT": 350,
            "XRP/USDT": 0.6,
            "ADA/USDT": 0.5,
            "SOL/USDT": 100,
            "DOGE/USDT": 0.08,
            "DOT/USDT": 7,
            "MATIC/USDT": 0.8,
            "LTC/USDT": 100,
            "LINK/USDT": 15,
            "UNI/USDT": 5
        }.get(symbol, 100)
        
        prices = []
        volumes = []
        
        import random
        for i in range(100):
            change = random.gauss(0, 0.02)
            price = base_price * (1 + change) * (1 + (len(prices) - 50) * 0.001)
            prices.append(max(0.001, price))
            volumes.append(random.uniform(1000000, 10000000))
        
        return prices, volumes
    
    async def analyze_symbol(self, symbol: str, 
                            sentiment: float = 0.5) -> Optional[TradingSignal]:
        """分析单个交易对"""
        prices, volumes = await self.fetch_price_data(symbol)
        
        if len(prices) < 50:
            logger.warning(f"Insufficient data for {symbol}")
            return None
        
        market = self.signal_generator.analyze_market(
            symbol.replace("/USDT", "/USD"), prices, volumes
        )
        
        signal = self.signal_generator.generate_signal(market, sentiment)
        self.signals.append(signal)
        
        return signal
    
    async def scan_market(self, sentiment: float = 0.5) -> List[TradingSignal]:
        """扫描市场"""
        signals = []
        
        for symbol in self.popular_pairs:
            try:
                signal = await self.analyze_symbol(symbol, sentiment)
                if signal:
                    signals.append(signal)
            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
        
        return sorted(signals, key=lambda s: s.confidence, reverse=True)
    
    def get_top_signals(self, limit: int = 5) -> List[TradingSignal]:
        """获取最佳信号"""
        buy_signals = [s for s in self.signals if s.strength in [
            SignalStrength.STRONG_BUY, SignalStrength.BUY
        ]]
        return buy_signals[:limit]
    
    def get_signal_summary(self) -> Dict:
        """获取信号汇总"""
        summary = {
            "total_signals": len(self.signals),
            "strong_buy": len([s for s in self.signals if s.strength == SignalStrength.STRONG_BUY]),
            "buy": len([s for s in self.signals if s.strength == SignalStrength.BUY]),
            "neutral": len([s for s in self.signals if s.strength == SignalStrength.NEUTRAL]),
            "sell": len([s for s in self.signals if s.strength == SignalStrength.SELL]),
            "strong_sell": len([s for s in self.signals if s.strength == SignalStrength.STRONG_SELL]),
            "avg_confidence": sum(s.confidence for s in self.signals) / len(self.signals) if self.signals else 0
        }
        return summary
    
    def export_signals(self, format: str = "json") -> str:
        """导出信号"""
        data = {
            "generated_at": datetime.now().isoformat(),
            "summary": self.get_signal_summary(),
            "signals": [asdict(s) for s in self.signals]
        }
        
        if format == "json":
            return json.dumps(data, indent=2, ensure_ascii=False)
        elif format == "csv":
            lines = ["symbol,signal,strength,confidence,price,entry,sl,tp,rsi"]
            for s in self.signals:
                lines.append(f"{s.symbol},{s.signal},{s.strength.value},{s.confidence:.2f},{s.current_price:.4f},{s.entry_price:.4f},{s.stop_loss:.4f},{s.take_profit:.4f},{s.rsi:.1f}")
            return "\n".join(lines)
        
        return json.dumps(data)


def demo():
    """演示"""
    import asyncio
    
    async def main():
        print("=" * 60)
        print("🤖 AI加密货币交易信号系统")
        print("=" * 60)
        
        trader = CryptoTrader()
        
        print("\n📊 扫描市场信号...")
        signals = await trader.scan_market()
        
        print("\n📈 信号汇总:")
        summary = trader.get_signal_summary()
        for key, value in summary.items():
            print(f"  {key}: {value}")
        
        print("\n🎯 最佳买入信号:")
        top = trader.get_top_signals(5)
        for i, signal in enumerate(top, 1):
            print(f"\n{i}. {signal.symbol}")
            print(f"   信号: {signal.signal}")
            print(f"   置信度: {signal.confidence:.1%}")
            print(f"   价格: ${signal.current_price:.4f}")
            print(f"   入场: ${signal.entry_price:.4f}")
            print(f"   止损: ${signal.stop_loss:.4f}")
            print(f"   止盈: ${signal.take_profit:.4f}")
            print(f"   RSI: {signal.rsi:.1f}")
            print(f"   预测: {signal.prediction}")
            print(f"   风险: {signal.risk_level}")
        
        print("\n📋 所有信号:")
        for signal in signals:
            icon = {"STRONG_BUY": "🟢", "BUY": "🟢", "NEUTRAL": "🟡", "SELL": "🔴", "STRONG_SELL": "🔴"}
            print(f"  {icon.get(signal.signal, '⚪')} {signal.symbol}: {signal.signal} ({signal.confidence:.1%})")
        
        # 导出
        print("\n💾 导出信号...")
        csv = trader.export_signals("csv")
        print(csv[:500] + "...")
    
    asyncio.run(main())


if __name__ == "__main__":
    demo()
