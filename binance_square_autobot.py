#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BINANCE SQUARE WRITE-TO-EARN AUTO-BOT V6.1 (FINAL AUDITED PRODUCTION EDITION)
- Geo-Block Proof Hybrid Market Engine (Futures OI/Funding + Unblocked Vision Orderbook/RVOL)
- ATR-Protected Deterministic Fact-Lock Math (Zero Hallucination, Zero Parabolic Crashes)
- Dual-Brain Structured JSON LLM (Gemini 2.5/2.0 Flash -> Cloudflare Llama-3.3-70B -> Fallback)
- 55-25-20 High-Conversion Mix (Orderflow Setup + Top 3 Radar Table + Catalyst/Battle Card)
- 100% Visual Coverage + Clean X (Twitter) Payload + 24h Fresh Crypto-Only News Filter
File Name: binance_square_autobot.py
"""

import argparse
import datetime
import email.utils
import hashlib
import html
import json
import os
import random
import re
import subprocess
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import numpy as np

plt.rcParams["text.parse_math"] = False


def clean_url(raw_url: str) -> str:
    u = str(raw_url).strip()
    m = re.search(r"\((https?://[^\s\)\]]+)\)", u)
    if m:
        u = m.group(1)
    u = u.replace("[", "").replace("]", "").replace(" ", "")
    return u


SCHEME = "https" + "://"
BINANCE_SPOT_ENDPOINTS = [
    SCHEME + ".".join(["data-api", "binance", "vision"]),
    SCHEME + ".".join(["api", "binance", "com"]),
]
BINANCE_FUTURES_BASE = SCHEME + ".".join(["fapi", "binance", "com"])
BINANCE_SQUARE_OPENAPI_URL = (
    SCHEME + ".".join(["www", "binance", "com"]) + "/bapi/composite/v1/public/pgc/openApi/content/add"
)
GEMINI_API_BASE = SCHEME + ".".join(["generativelanguage", "googleapis", "com"]) + "/v1beta/models"
CF_API_HOST = SCHEME + ".".join(["api", "cloudflare", "com"])
TG_API_HOST = SCHEME + ".".join(["api", "telegram", "org"])
SQUARE_POST_BASE_URL = SCHEME + ".".join(["www", "binance", "com"]) + "/square/post/"
PROFILE_FALLBACK_URL = SCHEME + ".".join(["www", "binance", "com"]) + "/en/square/profile/alphapulse_io"

GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]
CF_TEXT_MODELS = [
    os.environ.get("CF_TEXT_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"),
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
]

CRYPTO_RSS_FEEDS = [
    ("CoinTelegraph", "https://cointelegraph.com/rss"),
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    ("Decrypt", "https://decrypt.co/feed"),
    ("CryptoSlate", "https://cryptoslate.com/feed/"),
]

# স্ট্রিক্ট নন-ক্রিপ্টো, স্টেবলকয়েন, স্টক/ইটিএফ এবং জিরো-কমিশন ব্ল্যাকলিস্ট
BLACKLISTED_BASES = {
    "USDC", "FDUSD", "USDT", "TUSD", "BUSD", "DAI", "USDP", "USDE", "PYUSD",
    "USD1", "XUSD", "EUR", "EURI", "AEUR", "TRY", "BRL", "JPY", "GBP", "AUD",
    "RUB", "UAH", "PLN", "RON", "ZAR", "ARS", "MXN", "IDRT", "BIDR", "NGN",
    "PAXG", "XAUT", "WBTC", "WBETH", "BETH", "STETH", "CBETH", "BTTC", "WIN",
    "BTCDOM", "DEFI", "SOXLB", "SOXL", "TSLA", "AAPL", "NVDA", "MSFT", "AMZN",
    "GOOGL", "META", "COIN", "MSTR", "SPY", "QQQ", "TQQQ", "SQQQ",
}

HIGH_LIQUIDITY_CRYPTOS = {
    "BTC", "ETH", "SOL", "BNB", "XRP", "DOGE", "PEPE", "SUI", "ADA", "AVAX",
    "LINK", "TRUMP", "WIF", "SHIB", "NEAR", "APT", "FET", "RENDER", "INJ",
    "ARB", "OP", "TON", "TIA", "TAO", "AAVE", "UNI", "DOT", "LTC", "BCH",
    "FIL", "PENDLE", "ENA", "ONDO", "JUP", "ZEC", "MEME", "BONK", "FLOKI",
    "SEI", "STX", "ATOM", "HBAR", "ALGO", "VET", "ICP", "RUNE", "GRT", "IMX",
    "GALA", "SAND", "MANA", "CRV", "LDO", "MKR", "SNX", "COMP", "DYDX", "GMX",
    "WLD", "PYTH", "JTO", "STRK", "ORDI", "SATS", "NOT", "DOGS", "HMSTR",
    "EIGEN", "SCR", "VIRTUAL", "AI16Z", "PNUT", "ACT", "PENGU", "HYPE", "BERA",
    "KAITO", "IP", "TST", "RED", "GPS", "SHELL", "LAYER", "BMT", "FORM", "NIL",
    "PARTI", "MUBARAK", "TUT", "BROCCOLI", "BANANA", "CAKE", "XLM", "TRX",
    "ETC", "POL", "MATIC", "KAS", "FTM", "S", "CFX", "CHZ", "APE", "BLUR",
}

NEWS_COIN_KEYWORDS = {
    "bitcoin": "BTC", "btc": "BTC",
    "ethereum": "ETH", "eth": "ETH", "ether": "ETH",
    "solana": "SOL", "sol": "SOL",
    "binance": "BNB", "bnb": "BNB",
    "ripple": "XRP", "xrp": "XRP",
    "dogecoin": "DOGE", "doge": "DOGE",
    "cardano": "ADA", "ada": "ADA",
    "sui": "SUI", "avalanche": "AVAX", "avax": "AVAX",
    "chainlink": "LINK", "link": "LINK",
    "pepe": "PEPE", "shiba": "SHIB", "toncoin": "TON",
    "arbitrum": "ARB", "optimism": "OP", "aave": "AAVE",
    "uniswap": "UNI", "near": "NEAR", "bittensor": "TAO",
    "render": "RENDER", "ondo": "ONDO", "ethena": "ENA",
    "litecoin": "LTC", "polkadot": "DOT", "aptos": "APT",
    "injective": "INJ", "celestia": "TIA", "zcash": "ZEC",
}

COIN_DISPLAY_NAMES = {
    "BTC": "Bitcoin", "ETH": "Ethereum", "SOL": "Solana", "BNB": "BNB",
    "XRP": "XRP", "DOGE": "Dogecoin", "ADA": "Cardano", "AVAX": "Avalanche",
    "LINK": "Chainlink", "SHIB": "Shiba Inu", "TON": "Toncoin", "ARB": "Arbitrum",
    "OP": "Optimism", "UNI": "Uniswap", "LTC": "Litecoin", "DOT": "Polkadot",
    "APT": "Aptos", "INJ": "Injective", "TIA": "Celestia", "TAO": "Bittensor",
    "ENA": "Ethena", "ONDO": "Ondo", "SUI": "Sui", "NEAR": "NEAR", "ZEC": "Zcash",
}

CRYPTO_CATALYST_REQUIRED_TERMS = (
    "bitcoin", "btc", "ethereum", "eth", "solana", "sol", "binance", "bnb",
    "xrp", "crypto", "etf", "sec", "fed", "fomc", "cpi", "whale", "liquidation",
    "defi", "stablecoin", "token unlock", "listing", "mainnet", "airdrop",
    "altcoin", "memecoin", "blockchain", "spot etf", "futures", "open interest",
)

NON_CRYPTO_NOISE_BLOCKLIST = (
    "sponsored", "press release", "price prediction", "best presale", "casino",
    "apple", "iphone", "openai", "trade-secret", "antitrust", "netflix",
    "disney", "movies", "sports betting", "giveaway", "ico to buy",
)

# 55-25-20 হাই-কনভার্শন পিলার ওয়েট
PILLAR_WEIGHTS = [
    ("FUTURES_ORDERFLOW_SETUP", 55),
    ("TOP3_MARKET_RADAR", 25),
    ("CATALYST_OR_DEBATE", 20),
]

GLOBAL_SESSIONS = {
    "ASIA_PEAK": {"name": "Asian Session", "utc_hours": (0, 8)},
    "EUROPE_LONDON_PEAK": {"name": "London Session", "utc_hours": (8, 13)},
    "US_EUROPE_OVERLAP_PEAK": {"name": "US & London Overlap", "utc_hours": (13, 21)},
    "LATE_US_PACIFIC": {"name": "Daily Close", "utc_hours": (21, 24)},
}


# ---------------------------------------------------------------------------
# MEMORY & PILLAR SELECTION
# ---------------------------------------------------------------------------

def load_bot_memory(memory_file: str) -> Dict[str, List[str]]:
    path = Path(memory_file)
    default_mem = {
        "recent_coins": [],
        "recent_pillars": [],
        "recent_news_hashes": [],
        "recent_subtypes": [],
    }
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return {
                "recent_coins": list(data.get("recent_coins", []))[-10:],
                "recent_pillars": list(data.get("recent_pillars", []))[-6:],
                "recent_news_hashes": list(data.get("recent_news_hashes", []))[-40:],
                "recent_subtypes": list(data.get("recent_subtypes", []))[-4:],
            }
        except Exception:
            pass
    return default_mem


def save_bot_memory(
    memory_file: str,
    memory: Dict[str, List[str]],
    coins: List[str],
    pillar: str,
    news_hash: Optional[str] = None,
    subtype: Optional[str] = None,
) -> None:
    memory["recent_coins"] = (memory.get("recent_coins", []) + coins)[-10:]
    memory["recent_pillars"] = (memory.get("recent_pillars", []) + [pillar])[-6:]
    if news_hash:
        memory["recent_news_hashes"] = (memory.get("recent_news_hashes", []) + [news_hash])[-40:]
    if subtype:
        memory["recent_subtypes"] = (memory.get("recent_subtypes", []) + [subtype])[-4:]
    path = Path(memory_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(memory, indent=2), encoding="utf-8")


def choose_next_pillar(recent_pillars: List[str], force_format: Optional[str] = None) -> str:
    if force_format and force_format in {p for p, _ in PILLAR_WEIGHTS}:
        return force_format
    last_two = recent_pillars[-2:]
    if len(last_two) == 2 and last_two[0] == last_two[1]:
        candidates = [(p, w) for p, w in PILLAR_WEIGHTS if p != last_two[-1]]
    else:
        candidates = list(PILLAR_WEIGHTS)
    return random.choices([c[0] for c in candidates], weights=[c[1] for c in candidates], k=1)[0]


# ---------------------------------------------------------------------------
# HTTP & BINANCE HYBRID DATA ENGINE (US GEO-BLOCK PROOF)
# ---------------------------------------------------------------------------

def http_get_raw(url: str, timeout: int = 10) -> Optional[str]:
    try:
        req = urllib.request.Request(
            clean_url(url),
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, application/rss+xml, application/xml, text/xml, */*",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return None


def http_get_json(url: str, timeout: int = 10) -> Optional[object]:
    raw = http_get_raw(url, timeout=timeout)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def fetch_binance_spot_json(path: str, timeout: int = 10) -> Optional[object]:
    for base in BINANCE_SPOT_ENDPOINTS:
        res = http_get_json(f"{base}{path}", timeout=timeout)
        if res is not None:
            return res
    return None


def format_price(value: float) -> str:
    v = abs(float(value))
    if v >= 1000:
        return f"${value:,.2f}"
    if v >= 10:
        return f"${value:.2f}"
    if v >= 1:
        return f"${value:.3f}"
    if v >= 0.01:
        return f"${value:.4f}"
    if v >= 0.0001:
        return f"${value:.6f}"
    return f"${value:.8f}"


def is_valid_crypto_symbol(symbol: str, futures_symbols: Optional[set] = None) -> bool:
    if not symbol.endswith("USDT"):
        return False
    base = symbol[:-4]
    if base in BLACKLISTED_BASES:
        return False
    if not base.isalpha() or not (2 <= len(base) <= 8):
        return False
    for bad_suffix in ("UP", "DOWN", "BULL", "BEAR", "3L", "3S", "5L", "5S"):
        if base.endswith(bad_suffix) and base != "JUP":
            return False
    # ফিউচার্স লিস্ট অ্যাভেইলেবল থাকলে শুধুমাত্র অ্যাক্টিভ ফিউচার্স পেয়ার অনুমোদন করবে
    if futures_symbols:
        return symbol in futures_symbols
    # ফিউচার্স জিও-ব্লক হলে সুপরিচিত ক্রিপ্টো বা ভ্যালিড হাই-ভলিউম স্পট পেয়ার (স্টক-সদৃশ শেষ অক্ষর B বাদ)
    if base.endswith("B") and base not in HIGH_LIQUIDITY_CRYPTOS:
        return False
    return True


def fetch_futures_derivatives_snapshot(symbol: str) -> Dict[str, Optional[float]]:
    """বাইনান্স ফিউচার্স থেকে Funding, 4H OI Change এবং Long/Short Ratio আনে (ব্লক হলে নিরাপদে None দেয়)।"""
    out: Dict[str, Optional[float]] = {
        "funding_pct": None,
        "oi_4h_pct": None,
        "ls_ratio": None,
    }
    prem = http_get_json(f"{BINANCE_FUTURES_BASE}/fapi/v1/premiumIndex?symbol={symbol}", timeout=6)
    if isinstance(prem, dict) and "lastFundingRate" in prem:
        try:
            out["funding_pct"] = float(prem["lastFundingRate"]) * 100.0
        except ValueError:
            pass
    else:
        # ফিউচার্স API 451 জিও-ব্লক হলে বাকি দুটো কল করে সময় নষ্ট করব না
        return out

    oi_hist = http_get_json(
        f"{BINANCE_FUTURES_BASE}/futures/data/openInterestHist?symbol={symbol}&period=1h&limit=5",
        timeout=6,
    )
    if isinstance(oi_hist, list) and len(oi_hist) >= 2:
        try:
            first_oi = float(oi_hist[0]["sumOpenInterestValue"])
            last_oi = float(oi_hist[-1]["sumOpenInterestValue"])
            if first_oi > 0:
                out["oi_4h_pct"] = ((last_oi - first_oi) / first_oi) * 100.0
        except Exception:
            pass

    ls_data = http_get_json(
        f"{BINANCE_FUTURES_BASE}/futures/data/globalLongShortAccountRatio?symbol={symbol}&period=1h&limit=2",
        timeout=6,
    )
    if isinstance(ls_data, list) and ls_data:
        try:
            out["ls_ratio"] = float(ls_data[-1]["longShortRatio"])
        except Exception:
            pass

    return out


def fetch_spot_orderbook_imbalance(symbol: str) -> float:
    """আনব্লকড Binance Vision API থেকে টপ ২০ বিড/আস্ক অর্ডারবুক বায়ার-প্রেশার (%) হিসাব করে।"""
    depth = fetch_binance_spot_json(f"/api/v3/depth?symbol={symbol}&limit=20", timeout=8)
    if isinstance(depth, dict):
        bids = depth.get("bids") or []
        asks = depth.get("asks") or []
        try:
            bid_val = sum(float(p) * float(q) for p, q in bids)
            ask_val = sum(float(p) * float(q) for p, q in asks)
            if (bid_val + ask_val) > 0:
                return (bid_val / (bid_val + ask_val)) * 100.0
        except Exception:
            pass
    return 50.0


def compute_ema(values: List[float], period: int) -> np.ndarray:
    arr = np.array(values, dtype=float)
    if len(arr) < period:
        return arr
    ema = np.zeros_like(arr)
    ema[0] = arr[0]
    alpha = 2.0 / (period + 1.0)
    for i in range(1, len(arr)):
        ema[i] = alpha * arr[i] + (1.0 - alpha) * ema[i - 1]
    return ema


def compute_rsi(closes: List[float], period: int = 14) -> np.ndarray:
    arr = np.array(closes, dtype=float)
    if len(arr) <= period:
        return np.full_like(arr, 50.0)
    deltas = np.diff(arr)
    seed = deltas[:period]
    up = seed[seed >= 0].sum() / period
    down = -seed[seed < 0].sum() / period
    rs = up / down if down != 0 else 100.0
    rsi = np.zeros_like(arr)
    rsi[:period] = 50.0
    rsi[period] = 100.0 - 100.0 / (1.0 + rs)
    for i in range(period + 1, len(arr)):
        delta = deltas[i - 1]
        upval = max(delta, 0.0)
        downval = -min(delta, 0.0)
        up = (up * (period - 1) + upval) / period
        down = (down * (period - 1) + downval) / period
        rs = up / down if down != 0 else 100.0
        rsi[i] = 100.0 - 100.0 / (1.0 + rs)
    return rsi


def compute_atr(highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> float:
    if len(closes) < 3:
        return closes[-1] * 0.02
    trs = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        trs.append(tr)
    recent_trs = trs[-period:] if len(trs) >= period else trs
    atr = float(np.mean(recent_trs))
    return max(atr, closes[-1] * 0.012)


def get_active_market_pool(min_quote_vol: float = 30_000_000.0) -> Tuple[List[dict], set]:
    """স্পট + ফিউচার্স (যদি আনব্লকড থাকে) মিলিয়ে হাই-ভলিউম ভ্যালিড ক্রিপ্টো পুল তৈরি করে।"""
    spot_tickers = fetch_binance_spot_json("/api/v3/ticker/24hr", timeout=12)
    futures_tickers = http_get_json(f"{BINANCE_FUTURES_BASE}/fapi/v1/ticker/24hr", timeout=6)

    futures_symbols: set = set()
    if isinstance(futures_tickers, list):
        for ft in futures_tickers:
            sym = str(ft.get("symbol", ""))
            if sym.endswith("USDT") and float(ft.get("quoteVolume", 0.0)) >= 40_000_000:
                futures_symbols.add(sym)

    pool: List[dict] = []
    if isinstance(spot_tickers, list):
        for t in spot_tickers:
            sym = str(t.get("symbol", ""))
            vol = float(t.get("quoteVolume", 0.0))
            if vol < min_quote_vol:
                continue
            if not is_valid_crypto_symbol(sym, futures_symbols if futures_symbols else None):
                continue
            pool.append(t)

    # পুল খুব ছোট হলে ভলিউম থ্রেশহোল্ড একটু শিথিল করা
    if len(pool) < 5 and isinstance(spot_tickers, list):
        for t in spot_tickers:
            sym = str(t.get("symbol", ""))
            if float(t.get("quoteVolume", 0.0)) >= 12_000_000 and is_valid_crypto_symbol(sym, None):
                pool.append(t)

    return pool, futures_symbols


def build_locked_coin_analysis(
    ticker_info: dict,
    timeframe: str = "4h",
) -> Dict[str, object]:
    """ATR-সুরক্ষিত ডিটারমিনিস্টিক ফ্যাক্ট-লকড টেকনিক্যাল + অর্ডারফ্লো বিশ্লেষণ তৈরি করে।"""
    symbol = str(ticker_info["symbol"])
    base_coin = symbol[:-4]
    raw_klines = fetch_binance_spot_json(f"/api/v3/klines?symbol={symbol}&interval={timeframe}&limit=48", timeout=12)
    if not isinstance(raw_klines, list) or len(raw_klines) < 25:
        raise RuntimeError(f"Failed to fetch klines for {symbol} ({timeframe})")

    opens = [float(k[1]) for k in raw_klines]
    highs = [float(k[2]) for k in raw_klines]
    lows = [float(k[3]) for k in raw_klines]
    closes = [float(k[4]) for k in raw_klines]
    volumes = [float(k[5]) for k in raw_klines]

    last_price = closes[-1]
    change_24h = float(ticker_info.get("priceChangePercent", 0.0))
    quote_vol_24h = float(ticker_info.get("quoteVolume", 0.0))
    high_24h = float(ticker_info.get("highPrice", max(highs[-10:])))
    low_24h = float(ticker_info.get("lowPrice", min(lows[-10:])))

    ema20_series = compute_ema(closes, 20)
    ema50_series = compute_ema(closes, 35)
    rsi_series = compute_rsi(closes, 14)
    atr = compute_atr(highs, lows, closes, 14)

    ema20 = float(ema20_series[-1])
    rsi14 = float(rsi_series[-1])

    # ক্লোজড ক্যান্ডেল RVOL (বর্তমান অসম্পূর্ণ ক্যান্ডেল বাদ দিয়ে)
    recent_closed_vol = float(np.mean(volumes[-4:-1])) if len(volumes) >= 24 else float(np.mean(volumes[-3:]))
    baseline_vol = float(np.mean(volumes[-24:-4])) if len(volumes) >= 24 else float(np.mean(volumes[:-3]))
    rvol = round(recent_closed_vol / max(baseline_vol, 1e-9), 2)

    # অর্ডারবুক ইমব্যালান্স + ফিউচার্স ডেটা
    bid_pct = fetch_spot_orderbook_imbalance(symbol)
    deriv = fetch_futures_derivatives_snapshot(symbol)

    # ডিটারমিনিস্টিক বায়াস লজিক (চার্টের সাথে ১০০% মিল থাকবে)
    is_bullish = (
        (last_price >= ema20 and change_24h >= -1.0 and rsi14 < 76)
        or (rsi14 <= 32)
        or (change_24h >= 4.0 and last_price >= ema20)
    )
    bias = "BULLISH" if is_bullish else "BEARISH"

    swing_low = min(lows[-16:])
    swing_high = max(highs[-16:])

    # ATR-সুরক্ষিত ও মিনিমাম 1.55x R:R লকড লেভেল ক্যালকুলেশন
    if is_bullish:
        raw_support = swing_low if swing_low < last_price * 0.988 else (last_price - 1.1 * atr)
        demand_support = max(raw_support, last_price - 2.0 * atr)
        stop_loss = min(demand_support * 0.994, last_price - 0.9 * atr)
        risk = max(last_price - stop_loss, last_price * 0.008)
        min_tp1 = last_price + 1.55 * risk
        tp1 = swing_high if swing_high >= min_tp1 else min_tp1
        tp2 = max(tp1 + 1.1 * risk, last_price + 2.6 * risk)
        supply_resistance = tp1
        entry_zone = f"{format_price(max(demand_support, last_price - 0.45 * atr))} - {format_price(last_price)}"
        assert stop_loss < last_price < tp1 < tp2
    else:
        raw_resistance = swing_high if swing_high > last_price * 1.012 else (last_price + 1.1 * atr)
        supply_resistance = min(raw_resistance, last_price + 2.0 * atr)
        stop_loss = max(supply_resistance * 1.006, last_price + 0.9 * atr)
        risk = max(stop_loss - last_price, last_price * 0.008)
        if last_price - 1.55 * risk <= last_price * 0.25:
            stop_loss = last_price * 1.04
            risk = stop_loss - last_price
        min_tp1 = last_price - 1.55 * risk
        tp1 = swing_low if swing_low <= min_tp1 else min_tp1
        tp2 = max(min(tp1 - 1.1 * risk, last_price - 2.6 * risk), tp1 * 0.75)
        demand_support = tp1
        entry_zone = f"{format_price(last_price)} - {format_price(min(supply_resistance, last_price + 0.45 * atr))}"
        assert tp2 < tp1 < last_price < stop_loss

    reward = abs(tp1 - last_price)
    rr_ratio = round(reward / risk, 2)

    return {
        "symbol": symbol,
        "base_coin": base_coin,
        "cashtag": f"${base_coin}",
        "timeframe": timeframe.upper(),
        "last_price": last_price,
        "change_24h": change_24h,
        "high_24h": high_24h,
        "low_24h": low_24h,
        "quote_vol_24h": quote_vol_24h,
        "ema20": ema20,
        "rsi14": rsi14,
        "rvol": rvol,
        "bid_pct": bid_pct,
        "funding_pct": deriv["funding_pct"],
        "oi_4h_pct": deriv["oi_4h_pct"],
        "ls_ratio": deriv["ls_ratio"],
        "bias": bias,
        "support": demand_support,
        "resistance": supply_resistance,
        "stop_loss": stop_loss,
        "tp1": tp1,
        "tp2": tp2,
        "entry_zone": entry_zone,
        "rr_ratio": rr_ratio,
        "opens": opens,
        "highs": highs,
        "lows": lows,
        "closes": closes,
        "volumes": volumes,
        "ema20_series": ema20_series.tolist(),
        "ema50_series": ema50_series.tolist(),
        "rsi_series": rsi_series.tolist(),
    }


def pick_top_movers(recent_coins: List[str], count: int = 1, min_abs_change: float = 4.0) -> List[dict]:
    pool, _ = get_active_market_pool()
    fresh = [t for t in pool if t["symbol"][:-4] not in recent_coins]
    if len(fresh) < count:
        fresh = pool

    # হাই-মোমেন্টাম মুভার্স অগ্রাধিকার পাবে
    hot = [t for t in fresh if abs(float(t.get("priceChangePercent", 0.0))) >= min_abs_change]
    candidates = hot if len(hot) >= count else fresh
    candidates.sort(key=lambda x: abs(float(x.get("priceChangePercent", 0.0))), reverse=True)

    # শীর্ষ ৮টির মধ্যে থেকে বাছাই যাতে বারবার একই কয়েন না আসে
    top_slice = candidates[: max(count * 3, 8)]
    if count == 1:
        # ৬০% সময় শীর্ষ ৩ হাই-ভোলাটিলিটি মুভার, ৪০% সময় শীর্ষ ৮ থেকে র‍্যান্ডম
        pick_from = top_slice[:3] if random.random() < 0.6 else top_slice
        return [random.choice(pick_from)]
    return top_slice[:count]


# ---------------------------------------------------------------------------
# 24H FRESH CRYPTO-ONLY RSS NEWS ENGINE
# ---------------------------------------------------------------------------

def detect_coin_from_text(text: str) -> str:
    lower_t = text.lower()
    for kw, ticker in NEWS_COIN_KEYWORDS.items():
        if re.search(rf"\b{re.escape(kw)}\b", lower_t):
            return ticker
    return "BTC"


def fetch_fresh_crypto_news(recent_hashes: List[str]) -> Optional[Dict[str, str]]:
    """গত ২৪ ঘণ্টার ভেতর প্রকাশিত শুধুমাত্র যাচাইকৃত ক্রিপ্টো-ক্যাটালিস্ট নিউজ সংগ্রহ করে।"""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    feeds = list(CRYPTO_RSS_FEEDS)
    random.shuffle(feeds)
    collected: List[Dict[str, str]] = []

    for source_name, feed_url in feeds:
        xml_data = http_get_raw(feed_url, timeout=10)
        if not xml_data:
            continue
        try:
            root = ET.fromstring(xml_data)
            for item in root.findall(".//item")[:10]:
                title_el = item.find("title")
                desc_el = item.find("description")
                pub_el = item.find("pubDate")
                if title_el is None or not title_el.text:
                    continue

                # ২৪ ঘণ্টার ফ্রেশনেস চেক
                if pub_el is not None and pub_el.text:
                    try:
                        pub_dt = email.utils.parsedate_to_datetime(pub_el.text.strip())
                        if pub_dt.tzinfo is None:
                            pub_dt = pub_dt.replace(tzinfo=datetime.timezone.utc)
                        if (now_utc - pub_dt).total_seconds() > 86400:
                            continue
                    except Exception:
                        pass

                title = html.unescape(title_el.text).strip()
                desc_raw = html.unescape(desc_el.text).strip() if (desc_el is not None and desc_el.text) else ""
                desc_clean = re.sub(r"<[^>]+>", " ", desc_raw)
                desc_clean = re.sub(r"\s+", " ", desc_clean).strip()[:320]
                combined_lower = f"{title} {desc_clean}".lower()

                if any(bad in combined_lower for bad in NON_CRYPTO_NOISE_BLOCKLIST):
                    continue
                if not any(req in combined_lower for req in CRYPTO_CATALYST_REQUIRED_TERMS):
                    continue

                title_hash = hashlib.md5(title.lower().encode("utf-8")).hexdigest()[:12]
                if title_hash in recent_hashes:
                    continue

                coin = detect_coin_from_text(combined_lower)
                collected.append({
                    "source": source_name,
                    "title": title,
                    "summary": desc_clean,
                    "coin": coin,
                    "hash": title_hash,
                })
        except Exception:
            continue

    if not collected:
        return None
    return random.choice(collected[:5])


def fetch_single_coin_snapshot(base_coin: str) -> Dict[str, object]:
    symbol = f"{base_coin.upper()}USDT"
    ticker = fetch_binance_spot_json(f"/api/v3/ticker/24hr?symbol={symbol}", timeout=10)
    if isinstance(ticker, dict) and "lastPrice" in ticker:
        return {
            "symbol": symbol,
            "base_coin": base_coin.upper(),
            "cashtag": f"${base_coin.upper()}",
            "last_price": float(ticker["lastPrice"]),
            "change_24h": float(ticker.get("priceChangePercent", 0.0)),
            "quote_vol_24h": float(ticker.get("quoteVolume", 0.0)),
        }
    return {
        "symbol": "BTCUSDT", "base_coin": "BTC", "cashtag": "$BTC",
        "last_price": 0.0, "change_24h": 0.0, "quote_vol_24h": 0.0,
    }


# ---------------------------------------------------------------------------
# VISUAL GENERATORS (100% COVERAGE ACROSS ALL PILLARS)
# ---------------------------------------------------------------------------

def build_seo_image_filename(base_coin: str, pillar: str, suffix: str = "visual") -> str:
    date_slug = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d-%H%M")
    return f"{base_coin.lower()}-{pillar.lower().replace('_', '-')}-{suffix}-{date_slug}.png"


def generate_orderflow_setup_chart(
    data: Dict[str, object],
    session_info: Dict[str, object],
    output_path: str,
) -> str:
    """প্রো ট্রেডিং টার্মিনাল স্টাইল চার্ট: ক্যান্ডেল, EMA20, Entry/SL/TP জোন + লাইভ অর্ডারফ্লো ব্যাজ।"""
    bg_dark = "#0B0E11"
    panel_bg = "#131722"
    grid_color = "#1E222D"
    text_primary = "#EAECEF"
    text_muted = "#848E9C"
    bull_green = "#0ECB81"
    bear_red = "#F6465D"
    gold = "#F0B90B"

    opens, highs, lows, closes = data["opens"], data["highs"], data["lows"], data["closes"]
    ema20, rsi_series = data["ema20_series"], data["rsi_series"]
    n = len(closes)
    x = np.arange(n)

    fig = plt.figure(figsize=(12, 7.4), dpi=150, facecolor=bg_dark)
    gs = GridSpec(2, 1, height_ratios=[3.9, 1.05], hspace=0.08, left=0.05, right=0.89, top=0.83, bottom=0.07)
    ax_p = fig.add_subplot(gs[0], facecolor=panel_bg)
    ax_r = fig.add_subplot(gs[1], facecolor=panel_bg, sharex=ax_p)

    chg = float(data["change_24h"])
    last_p = float(data["last_price"])
    is_bull = data["bias"] == "BULLISH"
    accent = bull_green if is_bull else bear_red
    tf = str(data["timeframe"])

    fig.text(
        0.05, 0.93,
        f"{data['base_coin']}USDT  •  {tf} ORDERFLOW SETUP  •  {session_info['name'].upper()}",
        color=text_primary, fontsize=15, fontweight="bold",
    )
    fig.text(
        0.05, 0.885,
        f"Price: {format_price(last_p)} ({chg:+.2f}%)   |   24h Vol: ${float(data['quote_vol_24h'])/1e6:,.1f}M   |   "
        f"R:R {data['rr_ratio']}x   |   Bias: {data['bias']}",
        color=accent, fontsize=10.5, fontweight="bold",
    )

    # ডানপাশের লাইভ মেট্রিক ব্যাজ (ফিউচার্স ডেটা পেলে OI/Funding, না পেলে RVOL/Orderbook)
    badges = []
    if data["funding_pct"] is not None:
        badges.append(f"Funding: {float(data['funding_pct']):+.3f}%")
    if data["oi_4h_pct"] is not None:
        badges.append(f"OI 4H: {float(data['oi_4h_pct']):+.1f}%")
    if data["ls_ratio"] is not None:
        badges.append(f"L/S: {float(data['ls_ratio']):.2f}")
    if len(badges) < 2:
        badges = [
            f"RVOL: {data['rvol']:.1f}x",
            f"Bids: {float(data['bid_pct']):.0f}%",
            f"RSI: {float(data['rsi14']):.1f}",
        ]
    badge_str = "   |   ".join(badges)
    fig.text(
        0.89, 0.93, badge_str,
        color=gold, fontsize=10, fontweight="bold", ha="right",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#1E2329", edgecolor="#2B3139", linewidth=1.0),
    )

    candle_w = 0.64
    for i in range(n):
        o, h, l, c = opens[i], highs[i], lows[i], closes[i]
        col = bull_green if c >= o else bear_red
        ax_p.plot([i, i], [l, h], color=col, linewidth=1.1, zorder=2)
        rect = mpatches.Rectangle(
            (i - candle_w / 2.0, min(o, c)), candle_w, max(abs(c - o), (h - l) * 0.035),
            facecolor=col, edgecolor=col, zorder=3,
        )
        ax_p.add_patch(rect)

    ax_p.plot(x, ema20, color=gold, linewidth=1.6, zorder=4)

    tp1, sl = float(data["tp1"]), float(data["stop_loss"])
    ax_p.axhline(tp1, color=bull_green, linestyle="--", linewidth=1.1, alpha=0.8)
    ax_p.axhline(sl, color=bear_red, linestyle="--", linewidth=1.1, alpha=0.8)

    # Risk/Reward বক্স
    box_x, box_w = n - 1.5, 6.2
    if is_bull:
        p_box = mpatches.Rectangle((box_x, last_p), box_w, tp1 - last_p, facecolor=bull_green, edgecolor=bull_green, alpha=0.22, zorder=5)
        s_box = mpatches.Rectangle((box_x, sl), box_w, last_price_diff(last_p, sl), facecolor=bear_red, edgecolor=bear_red, alpha=0.22, zorder=5)
    else:
        p_box = mpatches.Rectangle((box_x, tp1), box_w, last_p - tp1, facecolor=bull_green, edgecolor=bull_green, alpha=0.22, zorder=5)
        s_box = mpatches.Rectangle((box_x, last_p), box_w, sl - last_p, facecolor=bear_red, edgecolor=bear_red, alpha=0.22, zorder=5)
    ax_p.add_patch(p_box)
    ax_p.add_patch(s_box)

    ax_p.text(box_x + box_w * 0.5, tp1, f"TP1 {format_price(tp1)}", color="#FFFFFF", fontsize=8.5, fontweight="bold",
              ha="center", va="bottom" if is_bull else "top",
              bbox=dict(boxstyle="round,pad=0.22", facecolor=bull_green, edgecolor="none", alpha=0.9), zorder=8)
    ax_p.text(box_x + box_w * 0.5, sl, f"SL {format_price(sl)}", color="#FFFFFF", fontsize=8.5, fontweight="bold",
              ha="center", va="top" if is_bull else "bottom",
              bbox=dict(boxstyle="round,pad=0.22", facecolor=bear_red, edgecolor="none", alpha=0.9), zorder=8)

    all_y = lows + highs + [tp1, sl]
    y_span = max(max(all_y) - min(all_y), last_p * 0.03)
    ax_p.set_ylim(min(all_y) - y_span * 0.12, max(all_y) + y_span * 0.12)
    ax_p.set_xlim(-1, n + 6.5)

    ax_r.plot(x, rsi_series, color="#B2B5BE", linewidth=1.4)
    ax_r.axhline(70, color=bear_red, linestyle=":", linewidth=0.9)
    ax_r.axhline(30, color=bull_green, linestyle=":", linewidth=0.9)
    ax_r.set_ylim(15, 85)
    ax_r.set_ylabel("RSI", color=text_muted, fontsize=8.5)

    for ax in (ax_p, ax_r):
        ax.grid(True, color=grid_color, linestyle="-", linewidth=0.6, alpha=0.8)
        ax.tick_params(colors=text_muted, labelsize=8.5)
        ax.yaxis.tick_right()
        for spine in ax.spines.values():
            spine.set_color(grid_color)
    plt.setp(ax_p.get_xticklabels(), visible=False)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def last_price_diff(a: float, b: float) -> float:
    return max(abs(a - b), 1e-12)


def generate_top3_radar_card(
    items: List[Dict[str, object]],
    session_info: Dict[str, object],
    output_path: str,
) -> str:
    """শীর্ষ ৩টি হাই-মোমেন্টাম কয়েনের ডার্ক-মোড টার্মিনাল টেবিল কার্ড।"""
    bg_dark = "#0B0E11"
    card_bg = "#141821"
    row_bg = "#1A1F2B"
    gold = "#F0B90B"
    bull_green = "#0ECB81"
    bear_red = "#F6465D"
    text_white = "#F3F4F6"
    text_muted = "#848E9C"

    fig = plt.figure(figsize=(11, 6.4), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    card = mpatches.FancyBboxPatch(
        (0.03, 0.05), 0.94, 0.90,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor=card_bg, edgecolor="#2B3139", linewidth=1.8,
    )
    ax.add_patch(card)

    ax.text(0.06, 0.87, "BINANCE MOMENTUM & ORDERFLOW RADAR", color=gold, fontsize=16, fontweight="bold")
    ax.text(0.94, 0.87, session_info["name"].upper(), color=text_muted, fontsize=11, fontweight="bold", ha="right")
    ax.text(0.06, 0.815, "Top 3 High-Liquidity Movers  •  Live 4H Structure & Volume Velocity", color=text_muted, fontsize=10.5)

    # কলাম হেডার
    has_funding = any(it["funding_pct"] is not None for it in items)
    col_5_title = "FUNDING / OI" if has_funding else "BID BOOK / RSI"
    headers = [("ASSET", 0.07), ("PRICE", 0.26), ("24H MOVE", 0.44), ("4H RVOL", 0.60), (col_5_title, 0.76)]
    for title, xpos in headers:
        ax.text(xpos, 0.73, title, color=text_muted, fontsize=10, fontweight="bold")

    y_positions = [0.54, 0.34, 0.14]
    for idx, it in enumerate(items[:3]):
        y = y_positions[idx]
        chg = float(it["change_24h"])
        chg_col = bull_green if chg >= 0 else bear_red
        bias_col = bull_green if it["bias"] == "BULLISH" else bear_red

        row_box = mpatches.FancyBboxPatch(
            (0.055, y - 0.03), 0.89, 0.155,
            boxstyle="round,pad=0.01,rounding_size=0.018",
            facecolor=row_bg, edgecolor="#2B3139", linewidth=1.0,
        )
        ax.add_patch(row_box)

        ax.text(0.07, y + 0.06, f"${it['base_coin']}", color=text_white, fontsize=17, fontweight="bold")
        ax.text(0.07, y + 0.005, f"Vol ${float(it['quote_vol_24h'])/1e6:,.0f}M", color=text_muted, fontsize=9.5)

        ax.text(0.26, y + 0.05, format_price(float(it["last_price"])), color=text_white, fontsize=14, fontweight="bold")
        ax.text(0.26, y + 0.005, f"Key: {format_price(float(it['tp1']))}", color=bias_col, fontsize=9.5, fontweight="bold")

        ax.text(0.44, y + 0.04, f"{chg:+.2f}%", color=chg_col, fontsize=15, fontweight="bold")
        ax.text(0.60, y + 0.04, f"{float(it['rvol']):.1f}x", color=gold, fontsize=14, fontweight="bold")

        if has_funding and it["funding_pct"] is not None:
            oi_txt = f" | OI {float(it['oi_4h_pct']):+.1f}%" if it["oi_4h_pct"] is not None else ""
            ax.text(0.76, y + 0.05, f"{float(it['funding_pct']):+.3f}%{oi_txt}", color=text_white, fontsize=11.5, fontweight="bold")
        else:
            ax.text(0.76, y + 0.05, f"Bids {float(it['bid_pct']):.0f}% | RSI {float(it['rsi14']):.0f}", color=text_white, fontsize=11.5, fontweight="bold")
        ax.text(0.76, y + 0.005, f"BIAS: {it['bias']}", color=bias_col, fontsize=9.5, fontweight="bold")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def generate_news_editorial_card(
    news_item: Dict[str, str],
    coin_snap: Dict[str, object],
    output_path: str,
) -> str:
    bg_dark, card_bg = "#0B0E11", "#141821"
    gold, bull_green, bear_red = "#F0B90B", "#0ECB81", "#F6465D"
    text_white, text_muted = "#F3F4F6", "#848E9C"

    chg = float(coin_snap.get("change_24h", 0.0))
    last_p = float(coin_snap.get("last_price", 0.0))
    accent = bull_green if chg >= 0 else bear_red

    fig = plt.figure(figsize=(10, 6.2), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch(
        (0.04, 0.06), 0.92, 0.88,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=card_bg, edgecolor="#2B3139", linewidth=1.8,
    ))
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.07, 0.82), 0.27, 0.065,
        boxstyle="round,pad=0.008,rounding_size=0.015",
        facecolor=gold, edgecolor="none",
    ))
    ax.text(0.205, 0.852, "CRYPTO CATALYST", color="#0B0E11", fontsize=11, fontweight="bold", ha="center", va="center")
    ax.text(0.93, 0.852, f"SOURCE: {news_item['source'].upper()}", color=text_muted, fontsize=10, fontweight="bold", ha="right", va="center")

    ax.text(0.07, 0.72, textwrap.fill(news_item["title"], width=36), color=text_white, fontsize=22, fontweight="bold", va="top", linespacing=1.35)

    if last_p > 0:
        ax.add_patch(mpatches.FancyBboxPatch(
            (0.07, 0.13), 0.86, 0.16,
            boxstyle="round,pad=0.012,rounding_size=0.02",
            facecolor="#0B0E11", edgecolor=accent, linewidth=1.4,
        ))
        ax.text(0.10, 0.21, f"LIVE TAPE:  {coin_snap['cashtag']} / USDT", color=text_muted, fontsize=11, fontweight="bold", va="center")
        ax.text(0.90, 0.21, f"{format_price(last_p)}   ({chg:+.2f}% 24h)", color=accent, fontsize=16, fontweight="bold", ha="right", va="center")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def generate_debate_battle_card(
    data: Dict[str, object],
    output_path: str,
) -> str:
    """হাই-ভোলাটিলিটি ডেবেট পোস্টের জন্য ক্লিন Bull vs Bear Battle Card।"""
    bg_dark, card_bg = "#0B0E11", "#141821"
    gold, bull_green, bear_red = "#F0B90B", "#0ECB81", "#F6465D"
    text_white, text_muted = "#FFFFFF", "#848E9C"

    chg = float(data["change_24h"])
    accent = bull_green if chg >= 0 else bear_red

    fig = plt.figure(figsize=(10, 6.2), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch(
        (0.04, 0.06), 0.92, 0.88,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=card_bg, edgecolor=accent, linewidth=2.0,
    ))
    ax.text(0.08, 0.84, "BULLS vs BEARS  •  LIVE BATTLEGROUND", color=gold, fontsize=12, fontweight="bold")
    ax.text(0.08, 0.71, f"{data['cashtag']}  {format_price(float(data['last_price']))}", color=text_white, fontsize=28, fontweight="bold")
    ax.text(0.92, 0.72, f"{chg:+.2f}%", color=accent, fontsize=24, fontweight="bold", ha="right")

    # Bull Box
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.08, 0.18), 0.39, 0.38,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#0E221B", edgecolor=bull_green, linewidth=1.5,
    ))
    ax.text(0.11, 0.47, "[A] BULL BREAKOUT", color=bull_green, fontsize=12, fontweight="bold")
    ax.text(0.11, 0.35, format_price(float(data["resistance"])), color=text_white, fontsize=21, fontweight="bold")
    ax.text(0.11, 0.24, "Reclaim & Hold Supply", color=text_muted, fontsize=10.5)

    # Bear Box
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.53, 0.18), 0.39, 0.38,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#261218", edgecolor=bear_red, linewidth=1.5,
    ))
    ax.text(0.56, 0.47, "[B] BEAR FLUSH", color=bear_red, fontsize=12, fontweight="bold")
    ax.text(0.56, 0.35, format_price(float(data["support"])), color=text_white, fontsize=21, fontweight="bold")
    ax.text(0.56, 0.24, "Sweep Demand Liquidity", color=text_muted, fontsize=10.5)

    ax.text(0.50, 0.105, f"24H VOL: ${float(data['quote_vol_24h'])/1e6:,.1f}M   •   4H RVOL: {data['rvol']:.1f}x   •   DROP A, B OR C",
            color=text_muted, fontsize=10, fontweight="bold", ha="center")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


# ---------------------------------------------------------------------------
# DUAL-BRAIN STRUCTURED JSON LLM ENGINE + ZERO-LEAK SANITIZER
# ---------------------------------------------------------------------------

def sanitize_human_post_text(raw_text: str) -> str:
    text = str(raw_text).strip()
    text = re.sub(r"(?m)^\s*[\*\-]\s+", "▸ ", text)
    text = re.sub(r"(?m)^#{1,4}\s+", "", text)

    # সব লিকড এআই লেবেল মুছে ফেলা
    label_pattern = (
        r"(?mi)^\s*(?:\*{0,2})?(?:"
        r"blunt\s+hook|bold\s+hook|opening\s+hook|hook|observation|psychological\s+trap|"
        r"catalyst|headline|title|post|analysis|hot\s+take|setup|verdict|summary|"
        r"line\s*\d+|paragraph\s*\d+|para\s*\d+|section\s*\d+|body|closing\s+question|question"
        r")(?:\*{0,2})?\s*[:\-—]\s*"
    )
    for _ in range(3):
        text = re.sub(label_pattern, "", text)

    text = re.sub(
        r"^(?:Hey|Hi|Hello|Yo|What's up|Greetings)\s+"
        r"(?:guys|friends|traders|everyone|squad|fam|team|folks|crypto fam)[\s,!.\-—👋👀🔥]*",
        "", text, flags=re.IGNORECASE,
    )
    text = re.sub(
        r"\b(?:Furthermore|Moreover|In conclusion|To summarize|As we can see|It is worth noting|In summary|Delving into),?\s*",
        "", text, flags=re.IGNORECASE,
    )
    text = text.replace("**", "").replace("__", "").replace("```", "").replace("`", "").replace("*", "").replace('"', "")
    text = re.sub(r"(\$[A-Z0-9]{2,10})\s+([,.:;!?])", r"\1\2", text)
    text = re.sub(r"(\$[A-Z0-9]{2,10})\s*/\s*USDT", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def make_clean_x_text(candidate: str, fallback_post: str, max_len: int = 210) -> str:
    """টুইটারের জন্য ২২০ ক্যারেক্টারের নিচে পূর্ণ বাক্য তৈরি করে (কোনো ব্রোকেন লিংক বা কাটা শব্দ ছাড়া)।"""
    txt = sanitize_human_post_text(candidate or fallback_post)
    txt = re.sub(r"https?://\S+", "", txt)
    txt = re.sub(r"\[[^\]]+\]\([^\)]+\)", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()

    if len(txt) <= max_len:
        return txt

    # পূর্ণ বাক্যের শেষ খুঁজবে
    clipped = txt[:max_len]
    for sep in (". ", "? ", "! "):
        pos = clipped.rfind(sep)
        if pos >= 90:
            return clipped[: pos + 1].strip()
    last_space = clipped.rfind(" ")
    return (clipped[:last_space].rstrip(",;:-") + ".").strip()


def parse_llm_json_response(raw_text: str) -> Optional[Tuple[str, str]]:
    cleaned = raw_text.strip()
    m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if m:
        try:
            obj = json.loads(m.group(0))
            sq = str(obj.get("square_post", "")).strip()
            xt = str(obj.get("x_text", "")).strip()
            if len(sq) >= 50:
                return sanitize_human_post_text(sq), make_clean_x_text(xt, sq)
        except Exception:
            pass
    return None


def generate_structured_copy_llm(system_prompt: str, user_prompt: str) -> Optional[Tuple[str, str]]:
    """প্রাইমারি: Gemini 2.5/2.0 Flash (JSON Mode) -> ব্যাকআপ: Cloudflare Llama-3.3-70B।"""
    today_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%B %d, %Y")
    full_system = (
        f"Today's date is {today_utc}. NEVER invent old years or unverified facts.\n"
        f"{system_prompt}\n"
        'Return ONLY valid JSON with exactly two string keys: {"square_post": "...", "x_text": "..."}. '
        '"x_text" must be a punchy, complete-sentence tweet under 195 characters (no URLs, no hashtags).'
    )

    # ১. Google Gemini API (Primary - x-goog-api-key header for AQ. keys)
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        for model in GEMINI_MODELS:
            try:
                url = f"{GEMINI_API_BASE}/{model}:generateContent"
                payload = json.dumps({
                    "systemInstruction": {"parts": [{"text": full_system}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {
                        "temperature": 0.72,
                        "maxOutputTokens": 650,
                        "responseMimeType": "application/json",
                    },
                }).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=payload,
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": gemini_key,
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=22) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    txt = res["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = parse_llm_json_response(txt)
                    if parsed:
                        print(f"[LLM] Success via Gemini ({model})")
                        return parsed
            except urllib.error.HTTPError as exc:
                err_body = exc.read().decode("utf-8", errors="ignore")[:250]
                print(f"[WARN] Gemini ({model}) HTTP {exc.code}: {err_body}")
                continue
            except Exception as exc:
                print(f"[WARN] Gemini ({model}) skipped: {exc}")
                continue

    # ২. Cloudflare Workers AI (70B Secondary)
    acc_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if acc_id and token:
        for model in CF_TEXT_MODELS:
            try:
                url = clean_url(f"{CF_API_HOST}/client/v4/accounts/{acc_id}/ai/run/{model}")
                payload = json.dumps({
                    "messages": [
                        {"role": "system", "content": full_system},
                        {"role": "user", "content": user_prompt},
                    ],
                    "max_tokens": 600,
                    "temperature": 0.72,
                }).encode("utf-8")
                req = urllib.request.Request(
                    url, data=payload,
                    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=25) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    raw = ((res.get("result") or {}).get("response") or "").strip()
                    parsed = parse_llm_json_response(raw)
                    if parsed:
                        return parsed
            except Exception as exc:
                print(f"[WARN] Cloudflare ({model}) skipped: {exc}")
                continue

    return None


def inject_cashtag_naturally(text: str, base_coin: str) -> str:
    tag = f"${base_coin.upper()}"
    if tag in text:
        return text
    full_name = COIN_DISPLAY_NAMES.get(base_coin.upper())
    if full_name and re.search(rf"\b{re.escape(full_name)}\b", text, flags=re.IGNORECASE):
        return re.sub(rf"\b{re.escape(full_name)}\b", tag, text, count=1, flags=re.IGNORECASE)
    return f"{tag} — {text}"


# ---------------------------------------------------------------------------
# PILLAR COPYWRITERS (FACT-LOCKED)
# ---------------------------------------------------------------------------

def build_orderflow_setup_copy(data: Dict[str, object], session_info: Dict[str, object]) -> Tuple[str, str]:
    tag = str(data["cashtag"])
    base = str(data["base_coin"])
    tf = str(data["timeframe"])
    p_str = format_price(float(data["last_price"]))
    sup = format_price(float(data["support"]))
    res = format_price(float(data["resistance"]))
    sl = format_price(float(data["stop_loss"]))
    tp1 = format_price(float(data["tp1"]))
    tp2 = format_price(float(data["tp2"]))
    chg = float(data["change_24h"])
    vol_m = float(data["quote_vol_24h"]) / 1e6

    extra_metrics = []
    if data["funding_pct"] is not None:
        extra_metrics.append(f"Funding Rate: {float(data['funding_pct']):+.4f}%")
    if data["oi_4h_pct"] is not None:
        extra_metrics.append(f"4H Open Interest Change: {float(data['oi_4h_pct']):+.2f}%")
    if data["ls_ratio"] is not None:
        extra_metrics.append(f"Long/Short Ratio: {float(data['ls_ratio']):.2f}")
    extra_metrics.append(f"4H Closed-Candle RVOL: {data['rvol']:.2f}x")
    extra_metrics.append(f"Orderbook Bid Pressure: {float(data['bid_pct']):.1f}%")

    fact_sheet = json.dumps({
        "asset": tag,
        "timeframe": tf,
        "direction_bias_LOCKED": data["bias"],
        "current_price": p_str,
        "24h_change": f"{chg:+.2f}%",
        "24h_volume_usd": f"${vol_m:,.1f}M",
        "entry_zone": data["entry_zone"],
        "lower_support_demand": sup,
        "higher_resistance_supply": res,
        "invalidation_stop_loss": sl,
        "target_1": tp1,
        "target_2": tp2,
        "risk_reward": f"{data['rr_ratio']}x",
        "orderflow_metrics": extra_metrics,
        "session": session_info["name"],
    }, indent=2)

    system_prompt = (
        "You are a sharp, institutional crypto futures orderflow trader writing directly on Binance Square. "
        "Write a crisp 90-125 word post based STRICTLY on the provided JSON fact sheet. "
        "CRITICAL RULES:\n"
        "1. First 2 lines (<155 chars) MUST hook traders with the cashtag, exact % move or RVOL/OI metric, and immediate tension so they click View More.\n"
        "2. NEVER contradict direction_bias_LOCKED. Demand/Support is ALWAYS the lower price; Supply/Resistance is ALWAYS the higher price.\n"
        "3. Include clean ▸ bullet points for Entry Zone, Invalidation (SL), and TP1/TP2.\n"
        "4. Mention ONLY the single given cashtag. End with one sharp trading question. ZERO labels like 'Hook:', ZERO asterisks, ZERO hashtags."
    )
    user_prompt = f"LOCKED FACT SHEET:\n{fact_sheet}\n\nGenerate JSON with square_post and x_text:"

    llm_out = generate_structured_copy_llm(system_prompt, user_prompt)
    if llm_out:
        sq, xt = llm_out
        sq = re.sub(r"(?:\s*#[A-Za-z0-9_]+)+\s*$", "", sq).strip()
        sq = inject_cashtag_naturally(sq, base)
        return sanitize_human_post_text(f"{sq}\n\n#{base}"), xt

    # ডিটারমিনিস্টিক হাই-গ্রেড ফলব্যাক
    metric_line = (
        f"Funding sits at {float(data['funding_pct']):+.3f}% with {data['rvol']:.1f}x relative volume."
        if data["funding_pct"] is not None
        else f"Closed-candle volume is running at {data['rvol']:.1f}x average with {float(data['bid_pct']):.0f}% bid book weight."
    )
    sq = (
        f"{tag} just moved {chg:+.2f}% to {p_str} on ${vol_m:,.1f}M volume — here is the exact {tf} {data['bias'].lower()} map.\n\n"
        f"{metric_line} Chasing mid-range candles gets traders chopped up, so I am watching clean execution levels:\n"
        f"▸ Entry Zone: {data['entry_zone']}\n"
        f"▸ Invalidation (SL): {sl}\n"
        f"▸ Targets: {tp1} / {tp2} ({data['rr_ratio']}R)\n\n"
        f"Are you playing the {data['bias'].lower()} continuation on {tag} or waiting for a sweep first?\n\n#{base}"
    )
    xt = make_clean_x_text(
        f"{tag} ({chg:+.2f}%) at {p_str} on {data['rvol']:.1f}x RVOL. {tf} {data['bias']} setup: SL {sl}, TP1 {tp1}.",
        sq,
    )
    return sanitize_human_post_text(sq), xt


def build_top3_radar_copy(items: List[Dict[str, object]], session_info: Dict[str, object]) -> Tuple[str, str]:
    radar_facts = []
    tags = []
    for it in items[:3]:
        tags.append(str(it["cashtag"]))
        radar_facts.append({
            "coin": it["cashtag"],
            "price": format_price(float(it["last_price"])),
            "24h_change": f"{float(it['change_24h']):+.2f}%",
            "volume_usd": f"${float(it['quote_vol_24h'])/1e6:,.1f}M",
            "rvol": f"{it['rvol']:.1f}x",
            "bias": it["bias"],
            "key_target": format_price(float(it["tp1"])),
            "invalidation": format_price(float(it["stop_loss"])),
            "funding": f"{float(it['funding_pct']):+.3f}%" if it["funding_pct"] is not None else "spot-led",
        })

    system_prompt = (
        "You are a Binance Futures desk analyst posting a 'Top 3 Movers Radar' on Binance Square. "
        "Write an ultra-scannable 95-130 word post covering ONLY the 3 given coins. "
        "Line 1 must hook readers on where liquidity is rotating right now. "
        "Then give 3 crisp ▸ bullet lines (one per coin with its cashtag, exact price, % move, and key trigger level). "
        "End by asking which of the 3 coins has the cleanest setup today. "
        "ZERO extra coins, ZERO labels like 'Hook:', ZERO asterisks, ZERO hashtags."
    )
    user_prompt = f"SESSION: {session_info['name']}\nTOP 3 LIVE MOVERS:\n{json.dumps(radar_facts, indent=2)}\n\nGenerate JSON:"

    llm_out = generate_structured_copy_llm(system_prompt, user_prompt)
    footer = " ".join(f"#{it['base_coin']}" for it in items[:3])
    if llm_out:
        sq, xt = llm_out
        sq = re.sub(r"(?:\s*#[A-Za-z0-9_]+)+\s*$", "", sq).strip()
        return sanitize_human_post_text(f"{sq}\n\n{footer}"), xt

    bullets = "\n".join(
        f"▸ {it['cashtag']} ({float(it['change_24h']):+.2f}% at {format_price(float(it['last_price']))}) — "
        f"{it['rvol']:.1f}x RVOL, {it['bias'].lower()} bias toward {format_price(float(it['tp1']))} (SL {format_price(float(it['stop_loss']))})"
        for it in items[:3]
    )
    sq = (
        f"Liquidity is rotating fast in the {session_info['name']} — these 3 Binance pairs are dominating orderflow right now:\n\n"
        f"{bullets}\n\n"
        f"Which one of {' / '.join(tags)} is on your active watchlist today?\n\n{footer}"
    )
    xt = make_clean_x_text(
        f"Top 3 Binance orderflow movers right now: {', '.join(tags)}. High RVOL breakouts active in the {session_info['name']}.",
        sq,
    )
    return sanitize_human_post_text(sq), xt


def build_news_catalyst_copy(news_item: Dict[str, str], coin_snap: Dict[str, object]) -> Tuple[str, str]:
    tag = str(coin_snap["cashtag"])
    base = str(coin_snap["base_coin"])
    p_str = format_price(float(coin_snap["last_price"])) if float(coin_snap["last_price"]) > 0 else "current levels"
    chg = float(coin_snap["change_24h"])

    system_prompt = (
        "You are a sharp crypto market analyst reacting to a fresh (<24h) breaking crypto catalyst on Binance Square. "
        "Write 95-125 words: start with one bold contrarian hook containing the cashtag, follow with two crisp paragraphs "
        "connecting the exact headline to real trader positioning and live price action, and finish with a polarizing comment question. "
        "STRICT: Stick ONLY to facts in the headline/summary. Never invent dates, years, or extra news. ZERO labels, ZERO asterisks, ZERO hashtags."
    )
    user_prompt = (
        f"Source: {news_item['source']}\nHeadline: {news_item['title']}\n"
        f"Summary: {news_item['summary']}\nLive Price: {tag} at {p_str} ({chg:+.2f}% 24h)\n\nGenerate JSON:"
    )

    llm_out = generate_structured_copy_llm(system_prompt, user_prompt)
    if llm_out:
        sq, xt = llm_out
        sq = re.sub(r"(?:\s*#[A-Za-z0-9_]+)+\s*$", "", sq).strip()
        sq = inject_cashtag_naturally(sq, base)
        return sanitize_human_post_text(f"{sq}\n\n#{base}"), xt

    sq = (
        f"Most traders are underestimating how this {tag} catalyst shifts short-term positioning.\n\n"
        f"{news_item['title']}.\n\n"
        f"With {tag} trading at {p_str} ({chg:+.2f}% in 24h), initial headline reactions often shake out impatient leverage "
        f"before spot liquidity dictates the real trend.\n\n"
        f"Are you positioning around this {tag} catalyst, or is it already priced in?\n\n#{base}"
    )
    xt = make_clean_x_text(f"{tag} catalyst: {news_item['title']} — live at {p_str} ({chg:+.2f}%).", sq)
    return sanitize_human_post_text(sq), xt


def build_debate_copy(data: Dict[str, object]) -> Tuple[str, str]:
    tag = str(data["cashtag"])
    base = str(data["base_coin"])
    p_str = format_price(float(data["last_price"]))
    sup = format_price(float(data["support"]))
    res = format_price(float(data["resistance"]))
    chg = float(data["change_24h"])

    system_prompt = (
        "You are a crypto trader sparking a sharp Bull-vs-Bear debate on Binance Square. "
        "Write 45-65 words with a punchy opening sentence mentioning the cashtag and exact % move, "
        "followed by a short question and three choices strictly on separate lines: [A], [B], [C]. "
        "Use ONLY the single given cashtag. ZERO labels, ZERO asterisks, ZERO hashtags."
    )
    user_prompt = (
        f"Coin: {tag} at {p_str} ({chg:+.2f}% 24h, RVOL {data['rvol']:.1f}x). "
        f"Bull breakout above {res}, Bear flush to {sup}.\nGenerate JSON:"
    )

    llm_out = generate_structured_copy_llm(system_prompt, user_prompt)
    if llm_out:
        sq, xt = llm_out
        sq = re.sub(r"(?:\s*#[A-Za-z0-9_]+)+\s*$", "", sq).strip()
        sq = inject_cashtag_naturally(sq, base)
        # নিশ্চিত করা যে [A], [B], [C] আলাদা লাইনে আছে
        sq = re.sub(r"\s*(\[[ABC]\])", r"\n\1", sq)
        return sanitize_human_post_text(f"{sq}\n\n#{base}"), xt

    sq = (
        f"{tag} just ripped {chg:+.2f}% to {p_str} on {data['rvol']:.1f}x volume — bulls and bears are locked in a battle.\n\n"
        f"Which level hits first before daily close?\n"
        f"[A] Clean breakout above {res}\n"
        f"[B] Liquidity flush down to {sup}\n"
        f"[C] Fakeout both sides to wreck leverage\n\n"
        f"Drop A, B, or C below.\n\n#{base}"
    )
    xt = make_clean_x_text(f"{tag} moved {chg:+.2f}% to {p_str}. Breakout above {res} or flush to {sup}? Vote A, B, or C.", sq)
    return sanitize_human_post_text(sq), xt


# ---------------------------------------------------------------------------
# PUBLISHING & CROSS-PLATFORM DISTRIBUTION
# ---------------------------------------------------------------------------

def get_current_global_session() -> Dict[str, object]:
    hour = datetime.datetime.now(datetime.timezone.utc).hour
    for key, session in GLOBAL_SESSIONS.items():
        start_h, end_h = session["utc_hours"]
        if start_h <= hour < end_h:
            return {"key": key, **session}
    return {"key": "ASIA_PEAK", **GLOBAL_SESSIONS["ASIA_PEAK"]}


def find_square_skill_scripts_dir(custom_path: Optional[str] = None) -> Optional[Path]:
    candidates = []
    if custom_path:
        candidates.extend([Path(custom_path), Path(custom_path) / "scripts"])
    candidates.extend([Path("square-post"), Path("square-post/scripts"), Path.cwd() / "square-post/scripts"])
    for c in candidates:
        if (c / "post-image.mjs").exists():
            return c
        if (c / "scripts/post-image.mjs").exists():
            return c / "scripts"
    return None


def extract_urls_from_publish_result(pub_result: Dict[str, object]) -> Tuple[Optional[str], str]:
    """সব ধরনের stdout/JSON ফরম্যাট থেকে সরাসরি পোস্ট URL এবং CDN ইমেজ URL বের করে।"""
    image_url: Optional[str] = None
    post_url: Optional[str] = pub_result.get("post_url") if isinstance(pub_result, dict) else None
    stdout = str(pub_result.get("stdout", "")) if isinstance(pub_result, dict) else ""

    for line in stdout.splitlines():
        if not image_url and ("Ready:" in line or "bnbstatic.com" in line) and "http" in line:
            m_img = re.search(r"(https?://[^\s\"'<>]+)", line)
            if m_img:
                image_url = clean_url(m_img.group(1))
        if not post_url and "binance.com" in line and "/square/post/" in line:
            m_post = re.search(r"(https?://[^\s\"'<>]+/square/post/\d+)", line)
            if m_post:
                post_url = clean_url(m_post.group(1))

    if not post_url and stdout:
        m_id = re.search(
            r'(?:(?:^|\s)ID\s*:\s*|/cpos/|"(?:id|contentId|postId)"\s*:\s*"?)(\d{10,25})',
            stdout,
            re.IGNORECASE | re.MULTILINE,
        )
        if m_id:
            post_url = f"{SQUARE_POST_BASE_URL}{m_id.group(1)}"
        else:
            m_link = re.search(r"Link\s*:\s*(https?://[^\s\"'<>]+)", stdout, re.IGNORECASE)
            if m_link:
                post_url = clean_url(m_link.group(1))

    final_post_url = (
        clean_url(post_url)
        if (post_url and "unavailable" not in str(post_url) and "DRY_RUN" not in str(post_url))
        else PROFILE_FALLBACK_URL
    )
    return image_url, final_post_url

def publish_to_binance_square(
    post_text: str,
    image_paths: List[str],
    square_skill_dir: Optional[str] = None,
    dry_run: bool = False,
) -> Dict[str, object]:
    if dry_run:
        return {"status": "DRY_RUN_SUCCESS", "post_url": f"{SQUARE_POST_BASE_URL}DRY_RUN", "images": image_paths}

    api_key = os.environ.get("BINANCE_SQUARE_OPENAPI_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing BINANCE_SQUARE_OPENAPI_KEY!")

    scripts_dir = find_square_skill_scripts_dir(square_skill_dir)
    if scripts_dir:
        env = {**os.environ, "BINANCE_SQUARE_OPENAPI_KEY": api_key}
        resolved = [str(Path(p).resolve()) for p in image_paths if Path(p).exists()]
        if resolved:
            cmd = ["node", str(scripts_dir / "post-image.mjs"), "--text", post_text, "--images", ",".join(resolved)]
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=65)
            if proc.returncode == 0:
                return {"status": "PUBLISHED_WITH_IMAGES", "stdout": proc.stdout.strip(), "images": resolved}
            print(f"[WARN] post-image.mjs failed ({proc.stderr}), falling back to text OpenAPI.")
        else:
            cmd = ["node", str(scripts_dir / "post-text.mjs"), "--text", post_text]
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=45)
            if proc.returncode == 0:
                return {"status": "PUBLISHED_PURE_TEXT", "stdout": proc.stdout.strip(), "images": []}

    payload = json.dumps({"bodyTextOnly": post_text}).encode("utf-8")
    req = urllib.request.Request(
        clean_url(BINANCE_SQUARE_OPENAPI_URL),
        data=payload,
        headers={"X-Square-OpenAPI-Key": api_key, "Content-Type": "application/json", "clienttype": "binanceSkill"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    if result.get("code") == "000000":
        cid = (result.get("data") or {}).get("id", "unavailable")
        return {"status": "PUBLISHED_OPENAPI_TEXT", "post_url": f"{SQUARE_POST_BASE_URL}{cid}", "images": image_paths}
    raise RuntimeError(f"Binance Square API Error: {result}")


def broadcast_to_telegram(post_text: str, image_path: Optional[str], square_url: str) -> bool:
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not (bot_token and chat_id):
        return False
    full_msg = f"{post_text}\n\n🔗 View on Binance Square:\n{square_url}"
    try:
        if image_path and Path(image_path).exists():
            url = clean_url(f"{TG_API_HOST}/bot{bot_token}/sendPhoto")
            boundary = "----WebKitFormBoundary" + hex(int(time.time() * 1000))[2:]
            body = bytearray()
            body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode())
            body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{full_msg[:1015]}\r\n".encode())
            body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{Path(image_path).name}\"\r\nContent-Type: image/png\r\n\r\n".encode())
            body.extend(Path(image_path).read_bytes())
            body.extend(f"\r\n--{boundary}--\r\n".encode())
            req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
            with urllib.request.urlopen(req, timeout=20) as resp:
                return bool(json.loads(resp.read().decode("utf-8")).get("ok"))

        url = clean_url(f"{TG_API_HOST}/bot{bot_token}/sendMessage")
        payload = json.dumps({"chat_id": chat_id, "text": full_msg[:4090]}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            return bool(json.loads(resp.read().decode("utf-8")).get("ok"))
    except Exception as exc:
        print(f"[WARN] Telegram skipped: {exc}")
        return False


def broadcast_to_webhook(
    post_text: str,
    x_text: str,
    image_url: Optional[str],
    square_url: str,
    coin: str,
) -> bool:
    webhook_url = os.environ.get("MAKE_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return False
    payload = {
        "text": post_text.strip(),
        "x_text": make_clean_x_text(x_text, post_text),
        "image_url": image_url or "",
        "has_image": bool(image_url),
        "square_url": clean_url(square_url),
        "coin": coin,
    }
    try:
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status in (200, 201, 204)
    except Exception as exc:
        print(f"[WARN] Make.com webhook error: {exc}")
        return False


# ---------------------------------------------------------------------------
# MAIN CYCLE
# ---------------------------------------------------------------------------

def run_single_cycle(
    output_dir: str,
    memory_file: str = "./bot_memory.json",
    force_format: Optional[str] = None,
    square_skill_dir: Optional[str] = None,
    dry_run: bool = False,
) -> Dict[str, object]:
    session_info = get_current_global_session()
    memory = load_bot_memory(memory_file)
    pillar = choose_next_pillar(memory["recent_pillars"], force_format=force_format)

    image_list: List[str] = []
    used_coins: List[str] = []
    news_hash: Optional[str] = None
    subtype: Optional[str] = None
    post_text, x_text = "", ""

    if pillar == "TOP3_MARKET_RADAR":
        movers = pick_top_movers(memory["recent_coins"], count=3, min_abs_change=3.0)
        analyzed: List[Dict[str, object]] = []
        for m in movers:
            try:
                analyzed.append(build_locked_coin_analysis(m, timeframe="4h"))
            except Exception:
                continue
        if len(analyzed) >= 3:
            used_coins = [str(a["base_coin"]) for a in analyzed[:3]]
            post_text, x_text = build_top3_radar_copy(analyzed[:3], session_info)
            img = generate_top3_radar_card(
                analyzed[:3], session_info,
                str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, "top3-radar")),
            )
            image_list.append(img)
        else:
            pillar = "FUTURES_ORDERFLOW_SETUP"

    if pillar == "CATALYST_OR_DEBATE":
        last_sub = memory["recent_subtypes"][-1] if memory["recent_subtypes"] else ""
        want_news = (last_sub != "NEWS") and (random.random() < 0.55)
        news_item = fetch_fresh_crypto_news(memory["recent_news_hashes"]) if want_news else None

        if news_item:
            subtype = "NEWS"
            news_hash = news_item["hash"]
            base_coin = news_item["coin"]
            used_coins = [base_coin]
            snap = fetch_single_coin_snapshot(base_coin)
            post_text, x_text = build_news_catalyst_copy(news_item, snap)
            img = generate_news_editorial_card(
                news_item, snap,
                str(Path(output_dir) / build_seo_image_filename(base_coin, pillar, "catalyst")),
            )
            image_list.append(img)
        else:
            subtype = "DEBATE"
            mover = pick_top_movers(memory["recent_coins"], count=1, min_abs_change=6.0)[0]
            data = build_locked_coin_analysis(mover, timeframe="4h")
            used_coins = [str(data["base_coin"])]
            post_text, x_text = build_debate_copy(data)
            img = generate_debate_battle_card(
                data,
                str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, "battle")),
            )
            image_list.append(img)

    if pillar == "FUTURES_ORDERFLOW_SETUP":
        tf = random.choice(["4h", "4h", "1h"])
        mover = pick_top_movers(memory["recent_coins"], count=1, min_abs_change=4.0)[0]
        data = build_locked_coin_analysis(mover, timeframe=tf)
        used_coins = [str(data["base_coin"])]
        post_text, x_text = build_orderflow_setup_copy(data, session_info)
        img = generate_orderflow_setup_chart(
            data, session_info,
            str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, f"{tf}-orderflow")),
        )
        image_list.append(img)

    pub_result = publish_to_binance_square(
        post_text=post_text,
        image_paths=image_list,
        square_skill_dir=square_skill_dir,
        dry_run=dry_run,
    )
    img_url, sq_url = extract_urls_from_publish_result(pub_result)
    first_img = image_list[0] if image_list else None
    primary_coin = used_coins[0] if used_coins else "BTC"

    tg_ok = False if dry_run else broadcast_to_telegram(post_text, first_img, sq_url)
    wh_ok = False if dry_run else broadcast_to_webhook(post_text, x_text, img_url, sq_url, primary_coin)

    if not dry_run:
        save_bot_memory(memory_file, memory, used_coins, pillar, news_hash=news_hash, subtype=subtype)

    return {
        "pillar": pillar,
        "coins": used_coins,
        "session": session_info["name"],
        "images": image_list,
        "image_url": img_url,
        "square_url": sq_url,
        "post_text": post_text,
        "x_text": x_text,
        "publish_result": pub_result,
        "telegram_synced": tg_ok,
        "webhook_synced": wh_ok,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Binance Square V6.1 Production Audited Auto-Bot")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--format",
        choices=["FUTURES_ORDERFLOW_SETUP", "TOP3_MARKET_RADAR", "CATALYST_OR_DEBATE"],
    )
    parser.add_argument("--output-dir", default="./generated_charts")
    parser.add_argument("--memory-file", default="./bot_memory.json")
    parser.add_argument("--square-skill-dir", default=os.environ.get("SQUARE_SKILL_DIR", ""))
    args = parser.parse_args()

    res = run_single_cycle(
        output_dir=args.output_dir,
        memory_file=args.memory_file,
        force_format=args.format,
        square_skill_dir=args.square_skill_dir or None,
        dry_run=args.dry_run,
    )
    print("=" * 78)
    print(f"[PILLAR]  {res['pillar']} | [COINS] {res['coins']} | [SESSION] {res['session']}")
    print(f"[FILES]   {res['images']}")
    print(f"[IMG URL] {res['image_url']}")
    print(f"[SQ URL]  {res['square_url']}")
    print("-" * 78)
    print("BINANCE SQUARE POST:\n" + str(res["post_text"]))
    print("-" * 78)
    print(f"X/TWITTER TEXT ({len(str(res['x_text']))} chars):\n{res['x_text']}")
    print("-" * 78)
    print(f"[STATUS] {res['publish_result']} | [TG] {res['telegram_synced']} | [MAKE] {res['webhook_synced']}")
    print("=" * 78)


if __name__ == "__main__":
    main()
