#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BINANCE SQUARE WRITE-TO-EARN AUTO-BOT V7.4 (HARDENED ZERO-MANUAL PRODUCTION EDITION)
- Geo-Block Proof Hybrid Market Engine (Futures OI/Funding + Unblocked Vision Orderbook/RVOL)
- ATR-Protected Deterministic Fact-Lock Math (Zero Hallucination, Zero Parabolic Crashes)
- Dual-Brain Structured JSON LLM (Gemini 3.8 Flash / 3.5 Flash Lite / 4 Hydrogen -> Cloudflare Llama-3.3-70B -> Fallback)
- 5-Pillar High-Conversion Daily Mix:
    1. FUTURES_ORDERFLOW_SETUP (40%) — 4H/1H Institutional Setup + Chart
    2. TOP3_MARKET_RADAR (20%)       — Top 3 High-Liquidity Movers Table
    3. WATCHLIST_TRACKER (15%)       — 30-Day 4H Institutional Watchlist (Day X)
    4. MEME_POST (15%)               — 4-Style Varied Market-Triggered Meme Cards
    5. CATALYST_OR_DEBATE (10%)      — 24h Fresh Crypto News / Bull vs Bear Battle Card
- 4-Format Auto-Rotating Remotion 9:16 Reel Exporter (`--format REEL_PACKAGE`):
    TOP3_COUNTDOWN | BREAKING_NEWS | PSYCHOLOGY_VS | SNIPER_4H
  with Native Gemini API TTS (`gemini-3.8-flash-tts`, temp 0.8-1.0)
"""

import argparse
import base64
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
import wave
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
    "gemini-4-hydrogen",
]
GEMINI_TTS_MODELS = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts",
    "gemini-2.5-flash-tts",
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

PILLAR_WEIGHTS = [
    ("FUTURES_ORDERFLOW_SETUP", 40),
    ("TOP3_MARKET_RADAR", 20),
    ("WATCHLIST_TRACKER", 15),
    ("MEME_POST", 15),
    ("CATALYST_OR_DEBATE", 10),
]

REEL_FORMATS = ["TOP3_COUNTDOWN", "BREAKING_NEWS", "PSYCHOLOGY_VS", "SNIPER_4H"]

GLOBAL_SESSIONS = {
    "ASIA_PEAK": {"name": "Asian Session", "utc_hours": (0, 8)},
    "EUROPE_LONDON_PEAK": {"name": "London Session", "utc_hours": (8, 13)},
    "US_EUROPE_OVERLAP_PEAK": {"name": "US & London Overlap", "utc_hours": (13, 21)},
    "LATE_US_PACIFIC": {"name": "Daily Close", "utc_hours": (21, 24)},
}


# ---------------------------------------------------------------------------
# MEMORY & PILLAR / REEL FORMAT ROTATION
# ---------------------------------------------------------------------------

def load_bot_memory(memory_file: str) -> Dict[str, object]:
    path = Path(memory_file)
    default_mem: Dict[str, object] = {
        "recent_coins": [],
        "recent_pillars": [],
        "recent_news_hashes": [],
        "recent_subtypes": [],
        "challenge_day": 0,
        "last_challenge_date": "",
        "recent_memes": [],
        "recent_meme_styles": [],
        "recent_reel_formats": [],
    }
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return {
                "recent_coins": list(data.get("recent_coins", []))[-12:],
                "recent_pillars": list(data.get("recent_pillars", []))[-8:],
                "recent_news_hashes": list(data.get("recent_news_hashes", []))[-40:],
                "recent_subtypes": list(data.get("recent_subtypes", []))[-4:],
                "challenge_day": int(data.get("challenge_day", 0)),
                "last_challenge_date": str(data.get("last_challenge_date", "")),
                "recent_memes": list(data.get("recent_memes", []))[-12:],
                "recent_meme_styles": list(data.get("recent_meme_styles", []))[-4:],
                "recent_reel_formats": list(data.get("recent_reel_formats", []))[-4:],
            }
        except Exception:
            pass
    return default_mem


def save_bot_memory(
    memory_file: str,
    memory: Dict[str, object],
    coins: List[str],
    pillar: str,
    news_hash: Optional[str] = None,
    subtype: Optional[str] = None,
    meme_id: Optional[str] = None,
    meme_style: Optional[str] = None,
    reel_format: Optional[str] = None,
) -> None:
    memory["recent_coins"] = (list(memory.get("recent_coins", [])) + coins)[-12:]
    memory["recent_pillars"] = (list(memory.get("recent_pillars", [])) + [pillar])[-8:]
    if news_hash:
        memory["recent_news_hashes"] = (list(memory.get("recent_news_hashes", [])) + [news_hash])[-40:]
    if subtype:
        memory["recent_subtypes"] = (list(memory.get("recent_subtypes", [])) + [subtype])[-4:]
    if meme_id:
        memory["recent_memes"] = (list(memory.get("recent_memes", [])) + [meme_id])[-12:]
    if meme_style:
        memory["recent_meme_styles"] = (list(memory.get("recent_meme_styles", [])) + [meme_style])[-4:]
    if reel_format:
        memory["recent_reel_formats"] = (list(memory.get("recent_reel_formats", [])) + [reel_format])[-4:]
    path = Path(memory_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(memory, indent=2), encoding="utf-8")


def choose_next_pillar(recent_pillars: List[str], force_format: Optional[str] = None) -> str:
    valid_formats = {p for p, _ in PILLAR_WEIGHTS} | {"REEL_PACKAGE"}
    if force_format and force_format in valid_formats:
        return force_format
    last_two = recent_pillars[-2:]
    if len(last_two) == 2 and last_two[0] == last_two[1]:
        candidates = [(p, w) for p, w in PILLAR_WEIGHTS if p != last_two[-1]]
    elif recent_pillars and recent_pillars[-1] in ("MEME_POST", "WATCHLIST_TRACKER"):
        candidates = [(p, w) for p, w in PILLAR_WEIGHTS if p != recent_pillars[-1]]
    else:
        candidates = list(PILLAR_WEIGHTS)
    return random.choices([c[0] for c in candidates], weights=[c[1] for c in candidates], k=1)[0]


def choose_next_reel_format(recent_formats: List[str], force_reel: Optional[str] = None) -> str:
    if force_reel and force_reel in REEL_FORMATS:
        return force_reel
    # Strict rotation: avoid repeating the last 2 formats
    last_two = set(recent_formats[-2:])
    candidates = [f for f in REEL_FORMATS if f not in last_two] or REEL_FORMATS
    return candidates[0] if len(recent_formats) == 0 else random.choice(candidates)


# ---------------------------------------------------------------------------
# HTTP & BINANCE HYBRID DATA ENGINE
# ---------------------------------------------------------------------------

def http_get_raw(url: str, timeout: int = 10, retries: int = 2) -> Optional[str]:
    cleaned = clean_url(url)
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                cleaned,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "application/json, application/rss+xml, application/xml, text/xml, */*",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except Exception:
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None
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
    if futures_symbols:
        return symbol in futures_symbols
    if base.endswith("B") and base not in HIGH_LIQUIDITY_CRYPTOS:
        return False
    return True


def fetch_futures_derivatives_snapshot(symbol: str) -> Dict[str, Optional[float]]:
    out: Dict[str, Optional[float]] = {"funding_pct": None, "oi_4h_pct": None, "ls_ratio": None}
    prem = http_get_json(f"{BINANCE_FUTURES_BASE}/fapi/v1/premiumIndex?symbol={symbol}", timeout=6)
    if isinstance(prem, dict) and "lastFundingRate" in prem:
        try:
            out["funding_pct"] = float(prem["lastFundingRate"]) * 100.0
        except ValueError:
            pass
    else:
        return out

    oi_hist = http_get_json(
        f"{BINANCE_FUTURES_BASE}/futures/data/openInterestHist?symbol={symbol}&period=1h&limit=5", timeout=6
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
        f"{BINANCE_FUTURES_BASE}/futures/data/globalLongShortAccountRatio?symbol={symbol}&period=1h&limit=2", timeout=6
    )
    if isinstance(ls_data, list) and ls_data:
        try:
            out["ls_ratio"] = float(ls_data[-1]["longShortRatio"])
        except Exception:
            pass
    return out


def fetch_spot_orderbook_imbalance(symbol: str) -> float:
    depth = fetch_binance_spot_json(f"/api/v3/depth?symbol={symbol}&limit=20", timeout=8)
    if isinstance(depth, dict):
        bids, asks = depth.get("bids") or [], depth.get("asks") or []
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
        upval, downval = max(delta, 0.0), -min(delta, 0.0)
        up = (up * (period - 1) + upval) / period
        down = (down * (period - 1) + downval) / period
        rs = up / down if down != 0 else 100.0
        rsi[i] = 100.0 - 100.0 / (1.0 + rs)
    return rsi


def compute_atr(highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> float:
    if len(closes) < 3:
        return closes[-1] * 0.02
    trs = [
        max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
        for i in range(1, len(closes))
    ]
    recent_trs = trs[-period:] if len(trs) >= period else trs
    return max(float(np.mean(recent_trs)), closes[-1] * 0.012)


def get_active_market_pool(min_quote_vol: float = 30_000_000.0) -> Tuple[List[dict], set]:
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
            if float(t.get("quoteVolume", 0.0)) < min_quote_vol:
                continue
            if not is_valid_crypto_symbol(sym, futures_symbols if futures_symbols else None):
                continue
            pool.append(t)

    if len(pool) < 5 and isinstance(spot_tickers, list):
        for t in spot_tickers:
            sym = str(t.get("symbol", ""))
            if float(t.get("quoteVolume", 0.0)) >= 12_000_000 and is_valid_crypto_symbol(sym, None):
                pool.append(t)

    return pool, futures_symbols


def build_locked_coin_analysis(ticker_info: dict, timeframe: str = "4h") -> Dict[str, object]:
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

    recent_closed_vol = float(np.mean(volumes[-4:-1])) if len(volumes) >= 24 else float(np.mean(volumes[-3:]))
    baseline_vol = float(np.mean(volumes[-24:-4])) if len(volumes) >= 24 else float(np.mean(volumes[:-3]))
    rvol = round(recent_closed_vol / max(baseline_vol, 1e-9), 2)

    bid_pct = fetch_spot_orderbook_imbalance(symbol)
    deriv = fetch_futures_derivatives_snapshot(symbol)

    is_bullish = (
        (last_price >= ema20 and change_24h >= -1.0 and rsi14 < 76)
        or (rsi14 <= 32)
        or (change_24h >= 4.0 and last_price >= ema20 and rsi14 < 80)
    )
    bias = "BULLISH" if is_bullish else "BEARISH"

    swing_low, swing_high = min(lows[-16:]), max(highs[-16:])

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
        if not (stop_loss < last_price < tp1 < tp2):
            stop_loss = last_price * 0.96
            tp1 = last_price * 1.062
            tp2 = last_price * 1.11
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
        if not (tp2 < tp1 < last_price < stop_loss):
            stop_loss = last_price * 1.04
            tp1 = last_price * 0.938
            tp2 = last_price * 0.89

    rr_ratio = round(abs(tp1 - last_price) / risk, 2)

    return {
        "symbol": symbol, "base_coin": base_coin, "cashtag": f"${base_coin}",
        "timeframe": timeframe.upper(), "last_price": last_price, "change_24h": change_24h,
        "high_24h": high_24h, "low_24h": low_24h, "quote_vol_24h": quote_vol_24h,
        "ema20": ema20, "rsi14": rsi14, "rvol": rvol, "bid_pct": bid_pct,
        "funding_pct": deriv["funding_pct"], "oi_4h_pct": deriv["oi_4h_pct"], "ls_ratio": deriv["ls_ratio"],
        "bias": bias, "support": demand_support, "resistance": supply_resistance,
        "stop_loss": stop_loss, "tp1": tp1, "tp2": tp2, "entry_zone": entry_zone, "rr_ratio": rr_ratio,
        "opens": opens, "highs": highs, "lows": lows, "closes": closes, "volumes": volumes,
        "ema20_series": ema20_series.tolist(), "ema50_series": ema50_series.tolist(), "rsi_series": rsi_series.tolist(),
    }


def pick_top_movers(recent_coins: List[str], count: int = 1, min_abs_change: float = 4.0) -> List[dict]:
    pool, _ = get_active_market_pool()
    fresh = [t for t in pool if t["symbol"][:-4] not in recent_coins]
    if len(fresh) < count:
        fresh = pool
    hot = [t for t in fresh if abs(float(t.get("priceChangePercent", 0.0))) >= min_abs_change]
    candidates = hot if len(hot) >= count else fresh
    candidates.sort(key=lambda x: abs(float(x.get("priceChangePercent", 0.0))), reverse=True)
    top_slice = candidates[: max(count * 3, 8)]
    if count == 1:
        pick_from = top_slice[:3] if random.random() < 0.6 else top_slice
        return [random.choice(pick_from)]
    return top_slice[:count]


def detect_market_mood() -> Tuple[str, Dict[str, object]]:
    btc = fetch_single_coin_snapshot("BTC")
    chg = float(btc.get("change_24h", 0.0))
    if chg >= 3.0:
        return "PUMP", btc
    if chg <= -2.5:
        return "DUMP", btc
    return "CHOP", btc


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
                title_el, desc_el, pub_el = item.find("title"), item.find("description"), item.find("pubDate")
                if title_el is None or not title_el.text:
                    continue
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
                desc_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", desc_raw)).strip()[:320]
                combined_lower = f"{title} {desc_clean}".lower()

                if any(bad in combined_lower for bad in NON_CRYPTO_NOISE_BLOCKLIST):
                    continue
                if not any(req in combined_lower for req in CRYPTO_CATALYST_REQUIRED_TERMS):
                    continue
                title_hash = hashlib.md5(title.lower().encode("utf-8")).hexdigest()[:12]
                if title_hash in recent_hashes:
                    continue
                collected.append({
                    "source": source_name, "title": title, "summary": desc_clean,
                    "coin": detect_coin_from_text(combined_lower), "hash": title_hash,
                })
        except Exception:
            continue

    return random.choice(collected[:5]) if collected else None


def fetch_single_coin_snapshot(base_coin: str) -> Dict[str, object]:
    symbol = f"{base_coin.upper()}USDT"
    ticker = fetch_binance_spot_json(f"/api/v3/ticker/24hr?symbol={symbol}", timeout=10)
    if isinstance(ticker, dict) and "lastPrice" in ticker:
        return {
            "symbol": symbol, "base_coin": base_coin.upper(), "cashtag": f"${base_coin.upper()}",
            "last_price": float(ticker["lastPrice"]),
            "change_24h": float(ticker.get("priceChangePercent", 0.0)),
            "quote_vol_24h": float(ticker.get("quoteVolume", 0.0)),
        }
    return {"symbol": "BTCUSDT", "base_coin": "BTC", "cashtag": "$BTC", "last_price": 0.0, "change_24h": 0.0, "quote_vol_24h": 0.0}


# ---------------------------------------------------------------------------
# VISUAL GENERATORS (CHARTS + RADAR + TRACKER + 4-STYLE VARIED MEMES)
# ---------------------------------------------------------------------------

def build_seo_image_filename(base_coin: str, pillar: str, suffix: str = "visual") -> str:
    date_slug = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d-%H%M")
    return f"{base_coin.lower()}-{pillar.lower().replace('_', '-')}-{suffix}-{date_slug}.png"


def last_price_diff(a: float, b: float) -> float:
    return max(abs(a - b), 1e-12)


def generate_orderflow_setup_chart(data: Dict[str, object], session_info: Dict[str, object], output_path: str) -> str:
    bg_dark, panel_bg, grid_color = "#0B0E11", "#131722", "#1E222D"
    text_primary, text_muted = "#EAECEF", "#848E9C"
    bull_green, bear_red, gold = "#0ECB81", "#F6465D", "#F0B90B"

    opens, highs, lows, closes = data["opens"], data["highs"], data["lows"], data["closes"]
    ema20, rsi_series = data["ema20_series"], data["rsi_series"]
    n = len(closes)
    x = np.arange(n)

    fig = plt.figure(figsize=(12, 7.4), dpi=150, facecolor=bg_dark)
    gs = GridSpec(2, 1, height_ratios=[3.9, 1.05], hspace=0.08, left=0.05, right=0.89, top=0.83, bottom=0.07)
    ax_p = fig.add_subplot(gs[0], facecolor=panel_bg)
    ax_r = fig.add_subplot(gs[1], facecolor=panel_bg, sharex=ax_p)

    chg, last_p = float(data["change_24h"]), float(data["last_price"])
    is_bull = data["bias"] == "BULLISH"
    accent = bull_green if is_bull else bear_red
    tf = str(data["timeframe"])

    fig.text(0.05, 0.93, f"{data['base_coin']}USDT  •  {tf} ORDERFLOW SETUP  •  @AlphaPulseDesk", color=text_primary, fontsize=15, fontweight="bold")
    fig.text(0.05, 0.885, f"Price: {format_price(last_p)} ({chg:+.2f}%)   |   24h Vol: ${float(data['quote_vol_24h'])/1e6:,.1f}M   |   R:R {data['rr_ratio']}x   |   Bias: {data['bias']}", color=accent, fontsize=10.5, fontweight="bold")

    badges = []
    if data["funding_pct"] is not None:
        badges.append(f"Funding: {float(data['funding_pct']):+.3f}%")
    if data["oi_4h_pct"] is not None:
        badges.append(f"OI 4H: {float(data['oi_4h_pct']):+.1f}%")
    if data["ls_ratio"] is not None:
        badges.append(f"L/S: {float(data['ls_ratio']):.2f}")
    if len(badges) < 2:
        badges = [f"RVOL: {data['rvol']:.1f}x", f"Bids: {float(data['bid_pct']):.0f}%", f"RSI: {float(data['rsi14']):.1f}"]
    fig.text(0.89, 0.93, "   |   ".join(badges), color=gold, fontsize=10, fontweight="bold", ha="right",
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#1E2329", edgecolor="#2B3139", linewidth=1.0))

    candle_w = 0.64
    for i in range(n):
        o, h, l, c = opens[i], highs[i], lows[i], closes[i]
        col = bull_green if c >= o else bear_red
        ax_p.plot([i, i], [l, h], color=col, linewidth=1.1, zorder=2)
        ax_p.add_patch(mpatches.Rectangle((i - candle_w / 2.0, min(o, c)), candle_w, max(abs(c - o), (h - l) * 0.035), facecolor=col, edgecolor=col, zorder=3))

    ax_p.plot(x, ema20, color=gold, linewidth=1.6, zorder=4)
    tp1, sl = float(data["tp1"]), float(data["stop_loss"])
    ax_p.axhline(tp1, color=bull_green, linestyle="--", linewidth=1.1, alpha=0.8)
    ax_p.axhline(sl, color=bear_red, linestyle="--", linewidth=1.1, alpha=0.8)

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
              ha="center", va="bottom" if is_bull else "top", bbox=dict(boxstyle="round,pad=0.22", facecolor=bull_green, edgecolor="none", alpha=0.9), zorder=8)
    ax_p.text(box_x + box_w * 0.5, sl, f"SL {format_price(sl)}", color="#FFFFFF", fontsize=8.5, fontweight="bold",
              ha="center", va="top" if is_bull else "bottom", bbox=dict(boxstyle="round,pad=0.22", facecolor=bear_red, edgecolor="none", alpha=0.9), zorder=8)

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


def generate_top3_radar_card(items: List[Dict[str, object]], session_info: Dict[str, object], output_path: str) -> str:
    bg_dark, card_bg, row_bg = "#0B0E11", "#141821", "#1A1F2B"
    gold, bull_green, bear_red = "#F0B90B", "#0ECB81", "#F6465D"
    text_white, text_muted = "#F3F4F6", "#848E9C"

    fig = plt.figure(figsize=(11, 6.4), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch((0.03, 0.05), 0.94, 0.90, boxstyle="round,pad=0.015,rounding_size=0.025", facecolor=card_bg, edgecolor="#2B3139", linewidth=1.8))
    ax.text(0.06, 0.87, "ALPHAPULSE MOMENTUM & ORDERFLOW RADAR", color=gold, fontsize=15.5, fontweight="bold")
    ax.text(0.94, 0.87, session_info["name"].upper(), color=text_muted, fontsize=11, fontweight="bold", ha="right")
    ax.text(0.06, 0.815, "Top 3 High-Liquidity Movers  •  Live 4H Structure & Volume Velocity", color=text_muted, fontsize=10.5)

    has_funding = any(it["funding_pct"] is not None for it in items)
    col_5_title = "FUNDING / OI" if has_funding else "BID BOOK / RSI"
    for title, xpos in [("ASSET", 0.07), ("PRICE", 0.26), ("24H MOVE", 0.44), ("4H RVOL", 0.60), (col_5_title, 0.76)]:
        ax.text(xpos, 0.73, title, color=text_muted, fontsize=10, fontweight="bold")

    for idx, it in enumerate(items[:3]):
        y = [0.54, 0.34, 0.14][idx]
        chg = float(it["change_24h"])
        chg_col = bull_green if chg >= 0 else bear_red
        bias_col = bull_green if it["bias"] == "BULLISH" else bear_red

        ax.add_patch(mpatches.FancyBboxPatch((0.055, y - 0.03), 0.89, 0.155, boxstyle="round,pad=0.01,rounding_size=0.018", facecolor=row_bg, edgecolor="#2B3139", linewidth=1.0))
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


def generate_watchlist_tracker_card(day_num: int, items: List[Dict[str, object]], output_path: str) -> str:
    bg_dark, card_bg, row_bg = "#05080F", "#0F1522", "#161E2E"
    emerald, crimson, amber = "#10B981", "#F43F5E", "#F59E0B"
    text_white, text_muted = "#F8FAFC", "#94A3B8"

    fig = plt.figure(figsize=(11, 6.4), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch((0.03, 0.05), 0.94, 0.90, boxstyle="round,pad=0.015,rounding_size=0.025", facecolor=card_bg, edgecolor="#1E293B", linewidth=1.8))
    ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.83), 0.28, 0.07, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor=emerald, edgecolor="none"))
    ax.text(0.20, 0.865, f"30-DAY TRACKER  •  DAY {day_num}/30", color="#05080F", fontsize=11, fontweight="bold", ha="center", va="center")
    ax.text(0.94, 0.865, "@AlphaPulseDesk", color=amber, fontsize=11.5, fontweight="bold", ha="right", va="center")

    ax.text(0.06, 0.75, "4H Institutional Watchlist & Liquidity Map", color=text_white, fontsize=18, fontweight="bold")
    ax.text(0.06, 0.695, "Rules: 01 Clean Sweep  →  02 4H Candle Close  →  03 Expanding RVOL", color=text_muted, fontsize=10.5)

    bar_w = 0.88
    fill_w = max(0.03, bar_w * min(day_num, 30) / 30.0)
    ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.635), bar_w, 0.022, boxstyle="round,pad=0.002,rounding_size=0.01", facecolor="#1E293B", edgecolor="none"))
    ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.635), fill_w, 0.022, boxstyle="round,pad=0.002,rounding_size=0.01", facecolor=emerald, edgecolor="none"))

    for idx, it in enumerate(items[:2]):
        y = [0.38, 0.14][idx]
        col = emerald if it["bias"] == "BULLISH" else crimson
        ax.add_patch(mpatches.FancyBboxPatch((0.06, y), 0.88, 0.20, boxstyle="round,pad=0.01,rounding_size=0.018", facecolor=row_bg, edgecolor=col, linewidth=1.3))
        ax.text(0.085, y + 0.13, f"${it['base_coin']}  ({float(it['change_24h']):+.2f}%)", color=text_white, fontsize=16, fontweight="bold")
        ax.text(0.085, y + 0.045, f"Bias: {it['bias']}  |  RVOL: {float(it['rvol']):.1f}x  |  R:R {it['rr_ratio']}x", color=col, fontsize=11, fontweight="bold")
        ax.text(0.54, y + 0.135, f"Entry: {it['entry_zone']}", color=text_white, fontsize=11.5, fontweight="bold")
        ax.text(0.54, y + 0.075, f"TP1: {format_price(float(it['tp1']))}   |   TP2: {format_price(float(it['tp2']))}", color=emerald, fontsize=11, fontweight="bold")
        ax.text(0.54, y + 0.02, f"Invalidation (SL): {format_price(float(it['stop_loss']))}", color=crimson, fontsize=10.5, fontweight="bold")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def _draw_cartoon_character(ax, char_type: str, cx: float = 0.25, cy: float = 0.45) -> None:
    """Draws expressive, funny vector crypto-trader cartoon characters (100% headless, zero external assets)."""
    if char_type == "CARTOON_SWEATING":
        # Sweating 50x Leverage Wojak face
        ax.add_patch(mpatches.Circle((cx, cy), 0.145, facecolor="#F5E6D3", edgecolor="#1E293B", linewidth=3.0, zorder=4))
        # Wide panicked eyes
        ax.add_patch(mpatches.Circle((cx - 0.05, cy + 0.03), 0.028, facecolor="#FFFFFF", edgecolor="#0F172A", linewidth=2.2, zorder=5))
        ax.add_patch(mpatches.Circle((cx + 0.05, cy + 0.03), 0.028, facecolor="#FFFFFF", edgecolor="#0F172A", linewidth=2.2, zorder=5))
        ax.add_patch(mpatches.Circle((cx - 0.05, cy + 0.03), 0.008, facecolor="#0F172A", zorder=6))
        ax.add_patch(mpatches.Circle((cx + 0.05, cy + 0.03), 0.008, facecolor="#0F172A", zorder=6))
        # Raised worried eyebrows
        ax.plot([cx - 0.085, cx - 0.02], [cy + 0.075, cy + 0.095], color="#0F172A", linewidth=3.0, zorder=6)
        ax.plot([cx + 0.02, cx + 0.085], [cy + 0.095, cy + 0.075], color="#0F172A", linewidth=3.0, zorder=6)
        # Wavy stressed mouth
        mx = np.linspace(cx - 0.055, cx + 0.055, 25)
        my = cy - 0.055 + 0.012 * np.sin((mx - cx) * 90)
        ax.plot(mx, my, color="#0F172A", linewidth=3.0, zorder=6)
        # Sweat drops
        for sx, sy in [(cx + 0.11, cy + 0.08), (cx - 0.115, cy + 0.04), (cx + 0.125, cy - 0.01)]:
            ax.add_patch(mpatches.Ellipse((sx, sy), 0.022, 0.042, facecolor="#38BDF8", edgecolor="#0284C7", linewidth=1.2, zorder=7))
        # Red crash candle reflection badge
        ax.add_patch(mpatches.FancyBboxPatch((cx - 0.08, cy - 0.21), 0.16, 0.055, boxstyle="round,pad=0.006,rounding_size=0.012", facecolor="#F43F5E", edgecolor="none", zorder=7))
        ax.text(cx, cy - 0.182, "50X LONG", color="#FFFFFF", fontsize=10, fontweight="bold", ha="center", va="center", zorder=8)

    elif char_type == "CARTOON_REKT":
        # Crying Wojak (Stop Loss Hunted)
        ax.add_patch(mpatches.Circle((cx, cy), 0.145, facecolor="#EAD8C0", edgecolor="#1E293B", linewidth=3.0, zorder=4))
        # Sad eyes + waterfalls of tears
        ax.add_patch(mpatches.Rectangle((cx - 0.072, cy - 0.11), 0.036, 0.135, facecolor="#38BDF8", alpha=0.85, zorder=5))
        ax.add_patch(mpatches.Rectangle((cx + 0.036, cy - 0.11), 0.036, 0.135, facecolor="#38BDF8", alpha=0.85, zorder=5))
        ax.plot([cx - 0.075, cx - 0.03], [cy + 0.03, cy + 0.015], color="#0F172A", linewidth=3.2, zorder=6)
        ax.plot([cx + 0.03, cx + 0.075], [cy + 0.015, cy + 0.03], color="#0F172A", linewidth=3.2, zorder=6)
        # Open crying mouth
        ax.add_patch(mpatches.Ellipse((cx, cy - 0.06), 0.075, 0.048, facecolor="#7F1D1D", edgecolor="#0F172A", linewidth=2.5, zorder=6))
        ax.add_patch(mpatches.FancyBboxPatch((cx - 0.09, cy - 0.21), 0.18, 0.055, boxstyle="round,pad=0.006,rounding_size=0.012", facecolor="#F59E0B", edgecolor="none", zorder=7))
        ax.text(cx, cy - 0.182, "STOP HUNTED", color="#05080F", fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=8)

    else:  # CARTOON_SMART_FROG
        # Smug Green Smart-Money Frog wearing cool sunglasses
        ax.add_patch(mpatches.Ellipse((cx, cy - 0.01), 0.29, 0.24, facecolor="#22C55E", edgecolor="#052E16", linewidth=3.0, zorder=4))
        # Frog eye bumps
        ax.add_patch(mpatches.Circle((cx - 0.06, cy + 0.095), 0.052, facecolor="#22C55E", edgecolor="#052E16", linewidth=2.5, zorder=4))
        ax.add_patch(mpatches.Circle((cx + 0.06, cy + 0.095), 0.052, facecolor="#22C55E", edgecolor="#052E16", linewidth=2.5, zorder=4))
        # Cool dark sunglasses
        ax.add_patch(mpatches.FancyBboxPatch((cx - 0.115, cy + 0.055), 0.095, 0.058, boxstyle="round,pad=0.005,rounding_size=0.012", facecolor="#0F172A", edgecolor="#F59E0B", linewidth=2.0, zorder=6))
        ax.add_patch(mpatches.FancyBboxPatch((cx + 0.02, cy + 0.055), 0.095, 0.058, boxstyle="round,pad=0.005,rounding_size=0.012", facecolor="#0F172A", edgecolor="#F59E0B", linewidth=2.0, zorder=6))
        ax.plot([cx - 0.02, cx + 0.02], [cy + 0.085, cy + 0.085], color="#F59E0B", linewidth=3.0, zorder=6)
        # Confident smirk
        smx = np.linspace(cx - 0.075, cx + 0.085, 25)
        smy = cy - 0.045 + 0.028 * ((smx - cx) / 0.08) ** 2
        ax.plot(smx, smy, color="#052E16", linewidth=3.2, zorder=6)
        ax.add_patch(mpatches.FancyBboxPatch((cx - 0.09, cy - 0.21), 0.18, 0.055, boxstyle="round,pad=0.006,rounding_size=0.012", facecolor="#10B981", edgecolor="none", zorder=7))
        ax.text(cx, cy - 0.182, "4H SNIPER", color="#05080F", fontsize=10, fontweight="bold", ha="center", va="center", zorder=8)


def generate_varied_meme_card(meme: Dict[str, object], mood: str, coin_tag: str, output_path: str) -> str:
    """
    Hybrid 2-Tier Meme Generator (Funny Cartoon Memes + Clean Dark-Mode Branded Cards):
      Cartoon Styles (~60%): CARTOON_SWEATING, CARTOON_REKT, CARTOON_SMART_FROG
      Branded Cards (~40%):  SPLIT_VS, EXPECTATION_REALITY, EMOTION_BARS, TERMINAL_QUOTE
    """
    style = str(meme.get("style", "SPLIT_VS"))
    bg_dark, card_bg = "#05080F", "#0F1522"
    crimson, emerald, amber, violet, cyan = "#F43F5E", "#10B981", "#F59E0B", "#8B5CF6", "#06B6D4"
    text_white, text_muted = "#F8FAFC", "#94A3B8"

    fig = plt.figure(figsize=(10.5, 6.8), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    border_col = {
        "CARTOON_SWEATING": crimson,
        "CARTOON_REKT": amber,
        "CARTOON_SMART_FROG": emerald,
        "SPLIT_VS": amber,
        "EXPECTATION_REALITY": violet,
        "EMOTION_BARS": cyan,
        "TERMINAL_QUOTE": crimson,
    }.get(style, amber)

    ax.add_patch(mpatches.FancyBboxPatch((0.03, 0.04), 0.94, 0.92, boxstyle="round,pad=0.015,rounding_size=0.028", facecolor=card_bg, edgecolor=border_col, linewidth=2.2))

    # Top Header
    ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.84), 0.36, 0.068, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor=border_col, edgecolor="none"))
    ax.text(0.24, 0.874, f"{meme.get('badge', 'TRADER MEME')}  •  {mood}", color="#05080F", fontsize=10.5, fontweight="bold", ha="center", va="center")
    ax.text(0.94, 0.874, f"@AlphaPulseDesk  |  {coin_tag}", color=text_muted, fontsize=11, fontweight="bold", ha="right", va="center")

    if style.startswith("CARTOON_"):
        # Left side: Expressive Cartoon Character inside spotlight panel
        ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.22), 0.36, 0.56, boxstyle="round,pad=0.012,rounding_size=0.024", facecolor="#131B2E", edgecolor=border_col, linewidth=1.6))
        _draw_cartoon_character(ax, style, cx=0.24, cy=0.53)

        # Right side: Comic Speech / Caption Box
        ax.add_patch(mpatches.FancyBboxPatch((0.46, 0.22), 0.48, 0.56, boxstyle="round,pad=0.015,rounding_size=0.024", facecolor="#161E2E", edgecolor="#2B364A", linewidth=1.5))
        ax.text(0.495, 0.71, str(meme.get("left_t", "POV:")).upper(), color=border_col, fontsize=13, fontweight="bold")
        ax.text(0.495, 0.52, textwrap.fill(str(meme["top"]), width=26), color=text_white, fontsize=18.5, fontweight="bold", va="center", linespacing=1.42)
        ax.text(0.495, 0.28, textwrap.fill(str(meme.get("right_b", "")), width=36), color=text_muted, fontsize=12, fontweight="bold", va="center")

    elif style == "SPLIT_VS":
        ax.text(0.50, 0.76, textwrap.fill(str(meme["top"]), width=48), color=text_white, fontsize=17, fontweight="bold", ha="center", va="center")
        ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.24), 0.41, 0.42, boxstyle="round,pad=0.015,rounding_size=0.022", facecolor="#231017", edgecolor=crimson, linewidth=1.8))
        ax.text(0.265, 0.59, str(meme["left_t"]).upper(), color=crimson, fontsize=12.5, fontweight="bold", ha="center")
        ax.text(0.265, 0.42, textwrap.fill(str(meme["left_b"]), width=26), color=text_white, fontsize=13.5, fontweight="bold", ha="center", va="center", linespacing=1.45)

        ax.add_patch(mpatches.Circle((0.50, 0.45), 0.038, facecolor=amber, edgecolor=bg_dark, linewidth=2.0, zorder=5))
        ax.text(0.50, 0.45, "VS", color="#05080F", fontsize=11.5, fontweight="bold", ha="center", va="center", zorder=6)

        ax.add_patch(mpatches.FancyBboxPatch((0.53, 0.24), 0.41, 0.42, boxstyle="round,pad=0.015,rounding_size=0.022", facecolor="#0B221B", edgecolor=emerald, linewidth=1.8))
        ax.text(0.735, 0.59, str(meme["right_t"]).upper(), color=emerald, fontsize=12.5, fontweight="bold", ha="center")
        ax.text(0.735, 0.42, textwrap.fill(str(meme["right_b"]), width=26), color=text_white, fontsize=13.5, fontweight="bold", ha="center", va="center", linespacing=1.45)

    elif style == "EXPECTATION_REALITY":
        ax.text(0.50, 0.76, textwrap.fill(str(meme["top"]), width=50), color=text_white, fontsize=17, fontweight="bold", ha="center", va="center")
        ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.48), 0.88, 0.20, boxstyle="round,pad=0.012,rounding_size=0.02", facecolor="#151D33", edgecolor=cyan, linewidth=1.6))
        ax.text(0.09, 0.62, "EXPECTATION:", color=cyan, fontsize=12, fontweight="bold")
        ax.text(0.09, 0.53, textwrap.fill(str(meme["left_b"]), width=58), color=text_white, fontsize=13.5, fontweight="bold")
        ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.23), 0.88, 0.20, boxstyle="round,pad=0.012,rounding_size=0.02", facecolor="#261119", edgecolor=crimson, linewidth=1.6))
        ax.text(0.09, 0.37, "ACTUAL MARKET REALITY:", color=crimson, fontsize=12, fontweight="bold")
        ax.text(0.09, 0.28, textwrap.fill(str(meme["right_b"]), width=58), color=text_white, fontsize=13.5, fontweight="bold")

    elif style == "EMOTION_BARS":
        ax.text(0.06, 0.75, str(meme["top"]), color=text_white, fontsize=17.5, fontweight="bold")
        bars = meme.get("bars", [
            ("Watching 1m charts all night", 95, crimson),
            ("Moving SL 'just a little lower'", 84, amber),
            ("Actually waiting for 4H close", 12, emerald),
        ])
        for idx, (lbl, pct, col) in enumerate(bars[:3]):
            by = 0.57 - idx * 0.145
            ax.text(0.06, by + 0.055, f"{lbl}  ({pct}%)", color=text_white, fontsize=12.5, fontweight="bold")
            ax.add_patch(mpatches.FancyBboxPatch((0.06, by), 0.88, 0.036, boxstyle="round,pad=0.003,rounding_size=0.012", facecolor="#1E293B", edgecolor="none"))
            ax.add_patch(mpatches.FancyBboxPatch((0.06, by), 0.88 * (pct / 100.0), 0.036, boxstyle="round,pad=0.003,rounding_size=0.012", facecolor=col, edgecolor="none"))

    else:  # TERMINAL_QUOTE
        ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.24), 0.88, 0.52, boxstyle="round,pad=0.015,rounding_size=0.024", facecolor="#131926", edgecolor="#2B364A", linewidth=1.5))
        ax.text(0.50, 0.65, "“", color=crimson, fontsize=48, fontweight="bold", ha="center", va="center")
        ax.text(0.50, 0.47, textwrap.fill(str(meme["top"]), width=34), color=text_white, fontsize=22, fontweight="bold", ha="center", va="center", linespacing=1.4)

    # Punchline Footer
    ax.add_patch(mpatches.FancyBboxPatch((0.06, 0.085), 0.88, 0.10, boxstyle="round,pad=0.01,rounding_size=0.018", facecolor="#161E2E", edgecolor="#2B364A", linewidth=1.2))
    ax.text(0.50, 0.135, textwrap.fill(str(meme["punch"]), width=64), color=amber, fontsize=12, fontweight="bold", ha="center", va="center")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def generate_news_editorial_card(news_item: Dict[str, str], coin_snap: Dict[str, object], output_path: str) -> str:
    bg_dark, card_bg = "#0B0E11", "#141821"
    gold, bull_green, bear_red = "#F0B90B", "#0ECB81", "#F6465D"
    text_white, text_muted = "#F3F4F6", "#848E9C"

    chg, last_p = float(coin_snap.get("change_24h", 0.0)), float(coin_snap.get("last_price", 0.0))
    accent = bull_green if chg >= 0 else bear_red

    fig = plt.figure(figsize=(10, 6.2), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch((0.04, 0.06), 0.92, 0.88, boxstyle="round,pad=0.02,rounding_size=0.03", facecolor=card_bg, edgecolor="#2B3139", linewidth=1.8))
    ax.add_patch(mpatches.FancyBboxPatch((0.07, 0.82), 0.27, 0.065, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor=gold, edgecolor="none"))
    ax.text(0.205, 0.852, "CRYPTO CATALYST", color="#0B0E11", fontsize=11, fontweight="bold", ha="center", va="center")
    ax.text(0.93, 0.852, f"SOURCE: {news_item['source'].upper()}", color=text_muted, fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(0.07, 0.72, textwrap.fill(news_item["title"], width=36), color=text_white, fontsize=22, fontweight="bold", va="top", linespacing=1.35)

    if last_p > 0:
        ax.add_patch(mpatches.FancyBboxPatch((0.07, 0.13), 0.86, 0.16, boxstyle="round,pad=0.012,rounding_size=0.02", facecolor="#0B0E11", edgecolor=accent, linewidth=1.4))
        ax.text(0.10, 0.21, f"LIVE TAPE:  {coin_snap['cashtag']} / USDT", color=text_muted, fontsize=11, fontweight="bold", va="center")
        ax.text(0.90, 0.21, f"{format_price(last_p)}   ({chg:+.2f}% 24h)", color=accent, fontsize=16, fontweight="bold", ha="right", va="center")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


def generate_debate_battle_card(data: Dict[str, object], output_path: str) -> str:
    bg_dark, card_bg = "#0B0E11", "#141821"
    gold, bull_green, bear_red = "#F0B90B", "#0ECB81", "#F6465D"
    text_white, text_muted = "#FFFFFF", "#848E9C"

    chg = float(data["change_24h"])
    accent = bull_green if chg >= 0 else bear_red

    fig = plt.figure(figsize=(10, 6.2), dpi=150, facecolor=bg_dark)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg_dark)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch((0.04, 0.06), 0.92, 0.88, boxstyle="round,pad=0.02,rounding_size=0.03", facecolor=card_bg, edgecolor=accent, linewidth=2.0))
    ax.text(0.08, 0.84, "BULLS vs BEARS  •  LIVE BATTLEGROUND", color=gold, fontsize=12, fontweight="bold")
    ax.text(0.08, 0.71, f"{data['cashtag']}  {format_price(float(data['last_price']))}", color=text_white, fontsize=28, fontweight="bold")
    ax.text(0.92, 0.72, f"{chg:+.2f}%", color=accent, fontsize=24, fontweight="bold", ha="right")

    ax.add_patch(mpatches.FancyBboxPatch((0.08, 0.18), 0.39, 0.38, boxstyle="round,pad=0.015,rounding_size=0.02", facecolor="#0E221B", edgecolor=bull_green, linewidth=1.5))
    ax.text(0.11, 0.47, "[A] BULL BREAKOUT", color=bull_green, fontsize=12, fontweight="bold")
    ax.text(0.11, 0.35, format_price(float(data["resistance"])), color=text_white, fontsize=21, fontweight="bold")
    ax.text(0.11, 0.24, "Reclaim & Hold Supply", color=text_muted, fontsize=10.5)

    ax.add_patch(mpatches.FancyBboxPatch((0.53, 0.18), 0.39, 0.38, boxstyle="round,pad=0.015,rounding_size=0.02", facecolor="#261218", edgecolor=bear_red, linewidth=1.5))
    ax.text(0.56, 0.47, "[B] BEAR FLUSH", color=bear_red, fontsize=12, fontweight="bold")
    ax.text(0.56, 0.35, format_price(float(data["support"])), color=text_white, fontsize=21, fontweight="bold")
    ax.text(0.56, 0.24, "Sweep Demand Liquidity", color=text_muted, fontsize=10.5)

    ax.text(0.50, 0.105, f"24H VOL: ${float(data['quote_vol_24h'])/1e6:,.1f}M   •   4H RVOL: {data['rvol']:.1f}x   •   DROP A, B OR C", color=text_muted, fontsize=10, fontweight="bold", ha="center")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=bg_dark, metadata={"Software": ""})
    plt.close(fig)
    return str(out.resolve())


# ---------------------------------------------------------------------------
# DUAL-BRAIN LLM + NATIVE GEMINI TTS ENGINE
# ---------------------------------------------------------------------------

def sanitize_human_post_text(raw_text: str) -> str:
    text = str(raw_text).strip()
    text = re.sub(r"(?m)^\s*[\*\-]\s+", "▸ ", text)
    text = re.sub(r"(?m)^#{1,4}\s+", "", text)
    label_pattern = (
        r"(?mi)^\s*(?:\*{0,2})?(?:"
        r"blunt\s+hook|bold\s+hook|opening\s+hook|hook|observation|psychological\s+trap|"
        r"catalyst|headline|title|post|analysis|hot\s+take|setup|verdict|summary|"
        r"line\s*\d+|paragraph\s*\d+|para\s*\d+|section\s*\d+|body|closing\s+question|question"
        r")(?:\*{0,2})?\s*[:\-—]\s*"
    )
    for _ in range(3):
        text = re.sub(label_pattern, "", text)
    text = re.sub(r"^(?:Hey|Hi|Hello|Yo|What's up|Greetings)\s+(?:guys|friends|traders|everyone|squad|fam|team|folks|crypto fam)[\s,!.\-—👋👀🔥]*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(?:Furthermore|Moreover|In conclusion|To summarize|As we can see|It is worth noting|In summary|Delving into),?\s*", "", text, flags=re.IGNORECASE)
    text = text.replace("**", "").replace("__", "").replace("```", "").replace("`", "").replace("*", "").replace('"', "")
    text = re.sub(r"(\$[A-Z0-9]{2,10})\s+([,.:;!?])", r"\1\2", text)
    text = re.sub(r"(\$[A-Z0-9]{2,10})\s*/\s*USDT", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def make_clean_x_text(candidate: str, fallback_post: str, max_len: int = 210) -> str:
    txt = sanitize_human_post_text(candidate or fallback_post)
    txt = re.sub(r"https?://\S+", "", txt)
    txt = re.sub(r"\[[^\]]+\]\([^\)]+\)", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) <= max_len:
        return txt
    clipped = txt[:max_len]
    for sep in (". ", "? ", "! "):
        pos = clipped.rfind(sep)
        if pos >= 90:
            return clipped[: pos + 1].strip()
    last_space = clipped.rfind(" ")
    return (clipped[:last_space].rstrip(",;:-") + ".").strip()


def parse_llm_json_response(raw_text: str) -> Optional[Tuple[str, str]]:
    m = re.search(r"\{.*\}", raw_text.strip(), flags=re.DOTALL)
    if m:
        try:
            obj = json.loads(m.group(0))
            sq, xt = str(obj.get("square_post", "")).strip(), str(obj.get("x_text", "")).strip()
            if len(sq) >= 40:
                return sanitize_human_post_text(sq), make_clean_x_text(xt, sq)
        except Exception:
            pass
    return None


def generate_structured_copy_llm(system_prompt: str, user_prompt: str) -> Optional[Tuple[str, str]]:
    today_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%B %d, %Y")
    full_system = (
        f"Today's date is {today_utc}. NEVER invent old years or unverified facts.\n"
        f"{system_prompt}\n"
        'Return ONLY valid JSON with exactly two string keys: {"square_post": "...", "x_text": "..."}. '
        '"square_post" must stay under 540 characters. '
        '"x_text" must be a punchy, complete-sentence tweet under 195 characters (no URLs, no hashtags).'
    )

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        for model in GEMINI_MODELS:
            try:
                url = f"{GEMINI_API_BASE}/{model}:generateContent"
                payload = json.dumps({
                    "systemInstruction": {"parts": [{"text": full_system}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"temperature": 0.72, "maxOutputTokens": 650, "responseMimeType": "application/json"},
                }).encode("utf-8")
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "x-goog-api-key": gemini_key}, method="POST")
                with urllib.request.urlopen(req, timeout=22) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    parsed = parse_llm_json_response(res["candidates"][0]["content"]["parts"][0]["text"])
                    if parsed:
                        print(f"[LLM] Success via Gemini ({model})")
                        return parsed
            except Exception as exc:
                print(f"[WARN] Gemini ({model}) skipped: {exc}")
                continue

    acc_id, token = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip(), os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if acc_id and token:
        for model in CF_TEXT_MODELS:
            try:
                url = clean_url(f"{CF_API_HOST}/client/v4/accounts/{acc_id}/ai/run/{model}")
                payload = json.dumps({
                    "messages": [{"role": "system", "content": full_system}, {"role": "user", "content": user_prompt}],
                    "max_tokens": 600, "temperature": 0.72,
                }).encode("utf-8")
                req = urllib.request.Request(url, data=payload, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=25) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    parsed = parse_llm_json_response(((res.get("result") or {}).get("response") or "").strip())
                    if parsed:
                        return parsed
            except Exception as exc:
                print(f"[WARN] Cloudflare ({model}) skipped: {exc}")
                continue
    return None


def generate_gemini_tts_wav(
    script_text: str,
    output_wav_path: str,
    voice_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> Optional[str]:
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not gemini_key:
        print("[WARN] Missing GEMINI_API_KEY for TTS generation.")
        return None

    chosen_voice = voice_name or os.environ.get("GEMINI_TTS_VOICE", "Charon")
    chosen_temp = max(0.8, min(1.0, float(temperature if temperature is not None else os.environ.get("GEMINI_TTS_TEMP", "0.85"))))

    styled_prompt = (
        "Speak as a seasoned, calm, institutional crypto futures desk analyst. "
        "Use a warm, deep, natural human cadence at 1.0x conversational speed—never robotic, never rushed. "
        "Add subtle micro-pauses before key price levels and ticker names, with grounded confidence:\n\n"
        f"{script_text}"
    )

    for model in GEMINI_TTS_MODELS:
        try:
            url = f"{GEMINI_API_BASE}/{model}:generateContent"
            payload = json.dumps({
                "contents": [{"role": "user", "parts": [{"text": styled_prompt}]}],
                "generationConfig": {
                    "temperature": chosen_temp,
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": chosen_voice}}},
                },
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "x-goog-api-key": gemini_key}, method="POST")
            with urllib.request.urlopen(req, timeout=45) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                for p in res["candidates"][0]["content"]["parts"]:
                    b64_audio = (p.get("inlineData") or {}).get("data")
                    if b64_audio:
                        raw_bytes = base64.b64decode(b64_audio)
                        out = Path(output_wav_path)
                        out.parent.mkdir(parents=True, exist_ok=True)
                        if raw_bytes[:4] == b"RIFF":
                            out.write_bytes(raw_bytes)
                        else:
                            with wave.open(str(out), "wb") as wf:
                                wf.setnchannels(1)
                                wf.setsampwidth(2)
                                wf.setframerate(24000)
                                wf.writeframes(raw_bytes)
                        print(f"[TTS] Success via {model} (voice={chosen_voice}, temp={chosen_temp}) -> {out}")
                        return str(out.resolve())
        except Exception as exc:
            print(f"[WARN] Gemini TTS ({model}) skipped: {exc}")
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
# PILLAR COPYWRITERS & 4-STYLE VARIED MEME BANK
# ---------------------------------------------------------------------------

def build_orderflow_setup_copy(data: Dict[str, object], session_info: Dict[str, object]) -> Tuple[str, str]:
    tag, base, tf = str(data["cashtag"]), str(data["base_coin"]), str(data["timeframe"])
    p_str, sl, tp1, tp2 = format_price(float(data["last_price"])), format_price(float(data["stop_loss"])), format_price(float(data["tp1"])), format_price(float(data["tp2"]))
    chg, vol_m = float(data["change_24h"]), float(data["quote_vol_24h"]) / 1e6

    fact_sheet = json.dumps({
        "asset": tag, "timeframe": tf, "direction_bias_LOCKED": data["bias"],
        "current_price": p_str, "24h_change": f"{chg:+.2f}%", "24h_volume_usd": f"${vol_m:,.1f}M",
        "entry_zone": data["entry_zone"], "invalidation_stop_loss": sl, "target_1": tp1, "target_2": tp2,
        "risk_reward": f"{data['rr_ratio']}x", "rvol": f"{data['rvol']:.2f}x", "session": session_info["name"],
    }, indent=2)

    system_prompt = (
        "You are a sharp institutional crypto futures orderflow trader writing on Binance Square. "
        "Write an ultra-scannable 75-105 word post strictly under 520 characters based ONLY on the JSON fact sheet. "
        "Include clean ▸ bullets for Entry Zone, SL, and TP1/TP2. Mention ONLY the given cashtag. "
        "End with a short CTA pointing to the live chart below. ZERO labels, ZERO asterisks, ZERO hashtags."
    )
    llm_out = generate_structured_copy_llm(system_prompt, f"LOCKED FACT SHEET:\n{fact_sheet}\n\nGenerate JSON:")
    if llm_out:
        sq, xt = llm_out
        sq = inject_cashtag_naturally(re.sub(r"(?:\s*#[A-Za-z0-9_]+)+\s*$", "", sq).strip(), base)
        return sanitize_human_post_text(f"{sq}\n\n#{base}"), xt

    sq = (
        f"{tag} moved {chg:+.2f}% to {p_str} on {data['rvol']:.1f}x RVOL — clean {tf} {data['bias'].lower()} map:\n\n"
        f"▸ Entry Zone: {data['entry_zone']}\n"
        f"▸ Target 1 / 2: {tp1} / {tp2} ({data['rr_ratio']}R)\n"
        f"▸ Invalidation (SL): {sl}\n\n"
        f"Check the live {tf} structure on {tag} below before entering. Sweep or continuation?\n\n#{base}"
    )
    xt = make_clean_x_text(f"{tag} ({chg:+.2f}%) at {p_str} on {data['rvol']:.1f}x RVOL. {tf} {data['bias']} map: SL {sl}, TP1 {tp1}.", sq)
    return sanitize_human_post_text(sq), xt


def build_top3_radar_copy(items: List[Dict[str, object]], session_info: Dict[str, object]) -> Tuple[str, str]:
    tags = [str(it["cashtag"]) for it in items[:3]]
    footer = " ".join(f"#{it['base_coin']}" for it in items[:3])
    bullets = "\n".join(
        f"▸ {it['cashtag']} ({float(it['change_24h']):+.2f}% at {format_price(float(it['last_price']))}) — "
        f"{it['rvol']:.1f}x RVOL, {it['bias'].lower()} toward {format_price(float(it['tp1']))}"
        for it in items[:3]
    )
    sq = (
        f"Liquidity is rotating fast in the {session_info['name']} — top 3 Binance pairs on our radar:\n\n"
        f"{bullets}\n\n"
        f"Which of {' / '.join(tags)} has the cleanest 4H setup right now?\n\n{footer}"
    )
    xt = make_clean_x_text(f"Top 3 Binance orderflow movers: {', '.join(tags)}. High RVOL active in the {session_info['name']}.", sq)
    return sanitize_human_post_text(sq), xt


def build_watchlist_tracker_copy(day_num: int, items: List[Dict[str, object]]) -> Tuple[str, str]:
    c1, c2 = items[0], items[1]
    sq = (
        f"30-Day 4H Institutional Watchlist — Day {day_num}/30\n\n"
        f"No hype, no random leverage calls. Tracking high-probability 4H sweeps & RVOL setups transparently every day:\n\n"
        f"▸ {c1['cashtag']} ({c1['bias']}) — Entry {c1['entry_zone']} | TP1 {format_price(float(c1['tp1']))} | SL {format_price(float(c1['stop_loss']))}\n"
        f"▸ {c2['cashtag']} ({c2['bias']}) — Entry {c2['entry_zone']} | TP1 {format_price(float(c2['tp1']))} | SL {format_price(float(c2['stop_loss']))}\n\n"
        f"Rule: Wait for the 4H candle close confirmation. Which ticker are you tracking for Day {day_num}?\n\n#{c1['base_coin']} #{c2['base_coin']}"
    )
    xt = make_clean_x_text(f"30-Day 4H Watchlist — Day {day_num}/30. Top focus today: {c1['cashtag']} & {c2['cashtag']}. Waiting for 4H close + RVOL.", sq)
    return sanitize_human_post_text(sq), xt


def build_varied_meme_post(
    mood: str,
    btc_snap: Dict[str, object],
    recent_memes: List[str],
    recent_styles: List[str],
) -> Tuple[Dict[str, object], str, str]:
    """বিভিন্ন ধরনের ৪টি মেমে স্টাইল অটো-রোটেট করে (Split VS, Expectation vs Reality, Emotion Bars, Terminal Quote)।"""
    meme_library = [
        # 0. FUNNY CARTOON MEMES (High-Engagement Reaction Characters)
        {
            "id": "cartoon_sweat_1", "mood": "ANY", "style": "CARTOON_SWEATING", "badge": "TRADER MEME",
            "left_t": "POV: 50X LEVERAGE",
            "top": "When you open a 50x long and the 1-minute candle instantly turns red",
            "right_b": "Heart rate: 180 BPM  |  Stop Loss: 'Mental'",
            "punch": "If a 0.5% wick makes you sweat, your position size is too big.",
        },
        {
            "id": "cartoon_sweat_2", "mood": "PUMP", "style": "CARTOON_SWEATING", "badge": "FOMO ALERT",
            "left_t": "POV: CHASING GREEN",
            "top": "Buying a +14% vertical green candle right into 4H supply resistance",
            "right_b": "Market makers: 'Thank you for the exit liquidity.'",
            "punch": "Never buy the top of a breakout without a clean retest.",
        },
        {
            "id": "cartoon_rekt_1", "mood": "DUMP", "style": "CARTOON_REKT", "badge": "LIQUIDITY SWEEP",
            "left_t": "EVERY SINGLE TIME:",
            "top": "Price hits my stop loss to the exact penny, then immediately pumps +12%",
            "right_b": "Your stop loss was sitting right inside the obvious retail pool.",
            "punch": "Wait for the sweep FIRST, then enter on the 4H reclaim.",
        },
        {
            "id": "cartoon_rekt_2", "mood": "CHOP", "style": "CARTOON_REKT", "badge": "CHOP VICTIM",
            "left_t": "SIDEWAYS MARKET:",
            "top": "Getting stopped out on a long AND a short inside the exact same 1% range",
            "right_b": "Low volume chop exists solely to drain impatient accounts.",
            "punch": "No clean RVOL expansion = no trade. Protect your capital.",
        },
        {
            "id": "cartoon_frog_1", "mood": "ANY", "style": "CARTOON_SMART_FROG", "badge": "SMART MONEY",
            "left_t": "DISCIPLINED DESK:",
            "top": "Calmly sipping coffee while waiting for the 4H candle close & 1.5x RVOL",
            "right_b": "Zero stress. Defined invalidation. Clean Risk-to-Reward.",
            "punch": "Patience transfers margin from panicked retail to calm desks.",
        },
        {
            "id": "cartoon_frog_2", "mood": "PUMP", "style": "CARTOON_SMART_FROG", "badge": "4H SNIPER",
            "left_t": "STRUCTURE > HYPE:",
            "top": "Everyone yelling 'TO THE MOON' on 5m charts while you already took TP1",
            "right_b": "Plan the trade before the move, execute without emotion.",
            "punch": "Boring execution builds the most exciting equity curve.",
        },
        # 1. SPLIT_VS
        {
            "id": "vs_pump_1", "mood": "PUMP", "style": "SPLIT_VS", "badge": "RETAIL vs DESK",
            "top": "When a 15m green candle pumps +8% straight into 4H resistance",
            "left_t": "Retail 50x Long", "left_b": "Market buys the absolute top because 'it will never pull back'",
            "right_t": "Institutional Desk", "right_b": "Waits for the liquidity sweep & 4H reclaim on rising RVOL",
            "punch": "Green candles feel safest right before they turn into exit liquidity.",
        },
        {
            "id": "vs_chop_1", "mood": "CHOP", "style": "SPLIT_VS", "badge": "CHOP SURVIVAL",
            "top": "Low-volume sideways chop is built for one thing only",
            "left_t": "Over-Trader", "left_b": "Forces 12 trades inside a 1% range and gets stopped both ways",
            "right_t": "Disciplined Desk", "right_b": "Protects capital in thin chop and strikes when RVOL > 1.5x",
            "punch": "Sitting on your hands during thin volume is an active position.",
        },
        # 2. EXPECTATION_REALITY
        {
            "id": "exp_lev_1", "mood": "ANY", "style": "EXPECTATION_REALITY", "badge": "EXPECTATION vs REALITY",
            "top": "Opening a 50x futures position right before a major session open",
            "left_b": "Turning $100 into $10,000 in one clean vertical candle before dinner.",
            "right_b": "Getting wicked out by 0.6% in 45 seconds right before price hits your exact TP.",
            "punch": "Right direction + wrong leverage = donated margin.",
        },
        {
            "id": "exp_sl_1", "mood": "DUMP", "style": "EXPECTATION_REALITY", "badge": "STOP LOSS MEME",
            "top": "Removing your stop loss because 'it looks like a fakeout'",
            "left_b": "Price bounces immediately from my entry and I look like a genius.",
            "right_b": "Watching a -1% scalp turn into a 'long-term community investment'.",
            "punch": "A small stop loss is a business expense; no stop loss is an account reset.",
        },
        # 3. EMOTION_BARS
        {
            "id": "bars_habits_1", "mood": "ANY", "style": "EMOTION_BARS", "badge": "TRADER STATS",
            "top": "Where retail futures traders actually spend their energy:",
            "bars": [
                ("Staring at 1-minute candles at 3 AM", 96, "#F43F5E"),
                ("Moving stop loss 'just a tiny bit lower'", 82, "#F59E0B"),
                ("Actually waiting for the 4H candle close", 11, "#10B981"),
            ],
            "punch": "Less screen stress, higher timeframe structure, cleaner PnL.",
        },
        {
            "id": "bars_liq_1", "mood": "DUMP", "style": "EMOTION_BARS", "badge": "LIQUIDATION METER",
            "top": "Why most breakout trades fail in crypto futures:",
            "bars": [
                ("Entering mid-range with zero RVOL check", 91, "#F43F5E"),
                ("Ignoring higher-timeframe liquidity sweeps", 79, "#F59E0B"),
                ("Waiting for sweep + reclaim confirmation", 14, "#10B981"),
            ],
            "punch": "The market hunts stops first, then rewards the patient second.",
        },
        # 4. TERMINAL_QUOTE
        {
            "id": "quote_wick_1", "mood": "CHOP", "style": "TERMINAL_QUOTE", "badge": "DESK TRUTH",
            "top": "Wicks are designed to liquidate impatient leverage. 4H candle closes reveal real intent.",
            "punch": "Never marry a 5-minute wick in a 4-hour structure.",
        },
        {
            "id": "quote_fomo_1", "mood": "PUMP", "style": "TERMINAL_QUOTE", "badge": "FOMO CHECK",
            "top": "Missing a trade costs you $0. Chasing a green candle costs you your week.",
            "punch": "There is always another clean liquidity setup tomorrow.",
        },
    ]

    # 3-Way Weekly Rotation:
    # 1) Cartoon Memes (CARTOON_*)
    # 2) Comparison / Dual-Block Memes (SPLIT_VS, EXPECTATION_REALITY)
    # 3) Dark-Mode Branded Cards (EMOTION_BARS, TERMINAL_QUOTE)
    def _meme_tier(st: str) -> str:
        if st.startswith("CARTOON_"):
            return "CARTOON"
        if st in ("SPLIT_VS", "EXPECTATION_REALITY"):
            return "DUAL_COMIC"
        return "DARK_BRANDED"

    last_style = recent_styles[-1] if recent_styles else ""
    last_tier = _meme_tier(last_style) if last_style else ""
    pool = [m for m in meme_library if m["mood"] in (mood, "ANY") and m["id"] not in recent_memes]

    # Pick tier least used recently (or different from last_tier)
    recent_tiers = [_meme_tier(s) for s in recent_styles[-3:]]
    all_tiers = ["CARTOON", "DUAL_COMIC", "DARK_BRANDED"]
    unused_or_rare = [t for t in all_tiers if t != last_tier] or all_tiers
    target_tier = min(unused_or_rare, key=lambda t: recent_tiers.count(t))

    preferred = [m for m in pool if _meme_tier(str(m["style"])) == target_tier and m["style"] != last_style]
    diff_style = [m for m in pool if m["style"] != last_style]
    picked = random.choice(preferred or diff_style or pool or meme_library)

    raw_btc_p = float(btc_snap.get("last_price", 0.0))
    btc_chg = float(btc_snap.get("change_24h", 0.0))
    if raw_btc_p > 0:
        btc_p = format_price(raw_btc_p)
        btc_ctx = f"With $BTC at {btc_p} ({btc_chg:+.2f}%), discipline beats adrenaline every single session."
        xt_raw = f"{picked['punch']} $BTC at {btc_p} ({btc_chg:+.2f}%). Relatable?"
    else:
        btc_ctx = "In every crypto session, discipline beats adrenaline."
        xt_raw = f"{picked['punch']} Discipline beats adrenaline. Relatable?"
    sq = (
        f"{picked['punch']}\n\n"
        f"{btc_ctx} "
        f"Wait for the sweep, wait for the 4H close, and respect your invalidation.\n\n"
        f"Be honest — how relatable is this right now? 👇\n\n#BTC #ETH"
    )
    xt = make_clean_x_text(xt_raw, sq)
    return picked, sanitize_human_post_text(sq), xt


def build_news_catalyst_copy(news_item: Dict[str, str], coin_snap: Dict[str, object]) -> Tuple[str, str]:
    tag, base = str(coin_snap["cashtag"]), str(coin_snap["base_coin"])
    p_str = format_price(float(coin_snap["last_price"])) if float(coin_snap["last_price"]) > 0 else "current levels"
    chg = float(coin_snap["change_24h"])
    sq = (
        f"Most traders are underestimating how this {tag} catalyst shifts short-term positioning.\n\n"
        f"{news_item['title'].rstrip('.')}.\n\n"
        f"With {tag} trading at {p_str} ({chg:+.2f}% in 24h), initial headline reactions often shake out impatient leverage "
        f"before spot liquidity dictates the real trend.\n\n"
        f"Are you positioning around this {tag} catalyst, or is it already priced in?\n\n#{base}"
    )
    xt = make_clean_x_text(f"{tag} catalyst: {news_item['title']} — live at {p_str} ({chg:+.2f}%).", sq)
    return sanitize_human_post_text(sq), xt


def build_debate_copy(data: Dict[str, object]) -> Tuple[str, str]:
    tag, base = str(data["cashtag"]), str(data["base_coin"])
    p_str, sup, res = format_price(float(data["last_price"])), format_price(float(data["support"])), format_price(float(data["resistance"]))
    chg = float(data["change_24h"])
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
# 4-FORMAT AUTO-ROTATING REMOTION REEL EXPORTER
# ---------------------------------------------------------------------------

def export_4format_remotion_reel_package(
    reel_format: str,
    primary_data: Dict[str, object],
    top3_items: List[Dict[str, object]],
    news_item: Optional[Dict[str, str]],
    session_info: Dict[str, object],
    output_dir: str,
) -> Dict[str, object]:
    """
    Exports props JSON + Gemini 3.8 Flash TTS WAV for all 4 dynamic Remotion formats:
      - TOP3_COUNTDOWN
      - BREAKING_NEWS
      - PSYCHOLOGY_VS
      - SNIPER_4H
    """
    base = str(primary_data["base_coin"])
    p_str = format_price(float(primary_data["last_price"]))
    tp1 = format_price(float(primary_data["tp1"]))
    sl = format_price(float(primary_data["stop_loss"]))
    chg = float(primary_data["change_24h"])

    if reel_format == "TOP3_COUNTDOWN" and len(top3_items) >= 3:
        m1, m2, m3 = top3_items[0], top3_items[1], top3_items[2]
        reel_script = (
            f"Here are the top three high-volume crypto movers rotating liquidity right now. "
            f"Number three, {m3['base_coin']}, moving {float(m3['change_24h']):+.1f} percent with {m3['rvol']:.1f}x volume. "
            f"Number two, {m2['base_coin']}, pushing {float(m2['change_24h']):+.1f} percent near {format_price(float(m2['last_price']))}. "
            f"And number one on our radar, {m1['base_coin']}, ripping {float(m1['change_24h']):+.1f} percent with strong orderflow. "
            f"Which of these three are you watching next?"
        )
    elif reel_format == "BREAKING_NEWS" and news_item:
        reel_script = (
            f"Breaking crypto catalyst hitting the tape right now. "
            f"{news_item['title']}. "
            f"While retail reacts emotionally to the headline, {base} is trading near {p_str} with {abs(chg):.1f} percent volatility. "
            f"Watch how liquidity behaves around {tp1} and {sl} before taking any leverage. "
            f"Is this catalyst bullish continuation or a classic liquidity trap?"
        )
    elif reel_format == "PSYCHOLOGY_VS":
        reel_script = (
            f"Here is why ninety-five percent of retail futures traders lose at fifty-x leverage. "
            f"Retail chases green candles right into resistance and places tight stops inside obvious liquidity pools. "
            f"Institutional desks wait for those stops to get swept first, then enter only after a clean four-hour close and rising volume. "
            f"Stop donating margin. Are you trading structure or emotion?"
        )
    else:
        reel_format = "SNIPER_4H"
        reel_script = (
            f"{base} just moved {abs(chg):.1f} percent during the {session_info['name']}, trapping impatient futures traders mid-range. "
            f"On the four-hour chart near {p_str}, relative volume is running at {primary_data['rvol']:.1f} times average. "
            f"Wait for three confirmations: a clean liquidity sweep, a decisive four-hour candle close, and expanding volume. "
            f"Key target sits at {tp1}, with strict invalidation at {sl}. Sweep or reclaim?"
        )

    reel_dir = Path(output_dir) / "remotion_package"
    reel_dir.mkdir(parents=True, exist_ok=True)
    wav_path = str(reel_dir / "voiceover.wav")
    generated_wav = generate_gemini_tts_wav(reel_script, wav_path)

    duration_in_frames = 960  # Default 32s @ 30fps
    if generated_wav and Path(generated_wav).exists():
        try:
            with wave.open(generated_wav, "rb") as wf:
                dur_sec = wf.getnframes() / float(max(wf.getframerate(), 1))
                duration_in_frames = max(300, int((dur_sec + 1.5) * 30))
        except Exception:
            pass

    props = {
        "format": reel_format,
        "durationInFrames": duration_in_frames,
        "brand": "AlphaPulse Insights",
        "handle": "@AlphaPulseDesk",
        "session": session_info["name"],
        "symbol": f"{base}USDT",
        "cashtag": f"${base}",
        "price": p_str,
        "change24h": f"{chg:+.2f}%",
        "bias": primary_data["bias"],
        "rvol": f"{primary_data['rvol']:.2f}x",
        "entryZone": primary_data["entry_zone"],
        "tp1": tp1,
        "sl": sl,
        "script": reel_script,
        "audioFile": "voiceover.wav" if generated_wav else "",
        "top3": [
            {
                "rank": idx + 1,
                "coin": str(it["base_coin"]),
                "price": format_price(float(it["last_price"])),
                "change": f"{float(it['change_24h']):+.1f}%",
                "rvol": f"{it['rvol']:.1f}x",
            }
            for idx, it in enumerate(top3_items[:3])
        ],
        "news": {
            "source": news_item["source"] if news_item else "Market Tape",
            "headline": news_item["title"] if news_item else f"{base} Liquidity Shock Hits Major 4H Level",
        },
        "psychology": {
            "hook": "WHY 95% OF TRADERS LOSE AT 50X",
            "retail": "FOMO buys green candles right into 4H supply & gets swept.",
            "pro": "Waits for stop sweep + 4H candle close + expanding RVOL.",
            "verdict": "Patience transfers margin from retail to disciplined desks.",
        },
        "candles": [
            {"o": o, "h": h, "l": l, "c": c}
            for o, h, l, c in zip(primary_data["opens"][-16:], primary_data["highs"][-16:], primary_data["lows"][-16:], primary_data["closes"][-16:])
        ],
    }
    props_path = reel_dir / "reel_props.json"
    props_path.write_text(json.dumps(props, indent=2), encoding="utf-8")
    return {"format": reel_format, "props_path": str(props_path.resolve()), "wav_path": generated_wav, "script": reel_script}


# ---------------------------------------------------------------------------
# PUBLISHING & DISTRIBUTION
# ---------------------------------------------------------------------------

def get_current_global_session() -> Dict[str, object]:
    hour = datetime.datetime.now(datetime.timezone.utc).hour
    for key, session in GLOBAL_SESSIONS.items():
        if session["utc_hours"][0] <= hour < session["utc_hours"][1]:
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
        m_id = re.search(r'(?:(?:^|\s)ID\s*:\s*|/cpos/|"(?:id|contentId|postId)"\s*:\s*"?)(\d{10,25})', stdout, re.IGNORECASE | re.MULTILINE)
        if m_id:
            post_url = f"{SQUARE_POST_BASE_URL}{m_id.group(1)}"
        else:
            m_link = re.search(r"Link\s*:\s*(https?://[^\s\"'<>]+)", stdout, re.IGNORECASE)
            if m_link:
                post_url = clean_url(m_link.group(1))

    final_post_url = clean_url(post_url) if (post_url and "unavailable" not in str(post_url) and "DRY_RUN" not in str(post_url)) else PROFILE_FALLBACK_URL
    return image_url, final_post_url


def publish_to_binance_square(post_text: str, image_paths: List[str], square_skill_dir: Optional[str] = None, dry_run: bool = False) -> Dict[str, object]:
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
            proc = subprocess.run(["node", str(scripts_dir / "post-image.mjs"), "--text", post_text, "--images", ",".join(resolved)], env=env, capture_output=True, text=True, timeout=65)
            if proc.returncode == 0:
                return {"status": "PUBLISHED_WITH_IMAGES", "stdout": proc.stdout.strip(), "images": resolved}
            print(f"[WARN] post-image.mjs failed ({proc.stderr}), falling back to text OpenAPI.")
        else:
            proc = subprocess.run(["node", str(scripts_dir / "post-text.mjs"), "--text", post_text], env=env, capture_output=True, text=True, timeout=45)
            if proc.returncode == 0:
                return {"status": "PUBLISHED_PURE_TEXT", "stdout": proc.stdout.strip(), "images": []}

    payload = json.dumps({"bodyTextOnly": post_text}).encode("utf-8")
    req = urllib.request.Request(clean_url(BINANCE_SQUARE_OPENAPI_URL), data=payload, headers={"X-Square-OpenAPI-Key": api_key, "Content-Type": "application/json", "clienttype": "binanceSkill"}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    if result.get("code") == "000000":
        cid = (result.get("data") or {}).get("id", "unavailable")
        return {"status": "PUBLISHED_OPENAPI_TEXT", "post_url": f"{SQUARE_POST_BASE_URL}{cid}", "images": image_paths}
    raise RuntimeError(f"Binance Square API Error: {result}")


def broadcast_to_telegram(post_text: str, image_path: Optional[str], square_url: str) -> bool:
    bot_token, chat_id = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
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
        req = urllib.request.Request(url, data=json.dumps({"chat_id": chat_id, "text": full_msg[:4090]}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            return bool(json.loads(resp.read().decode("utf-8")).get("ok"))
    except Exception as exc:
        print(f"[WARN] Telegram skipped: {exc}")
        return False


def broadcast_to_webhook(post_text: str, x_text: str, image_url: Optional[str], square_url: str, coin: str, pillar: str = "SETUP") -> bool:
    webhook_url = os.environ.get("MAKE_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return False
    payload = {
        "pillar": pillar, "text": post_text.strip(), "x_text": make_clean_x_text(x_text, post_text),
        "image_url": image_url or "", "has_image": bool(image_url), "square_url": clean_url(square_url), "coin": coin,
    }
    for attempt in range(3):
        try:
            req = urllib.request.Request(webhook_url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=20) as resp:
                if resp.status in (200, 201, 204):
                    return True
        except Exception as exc:
            if attempt < 2:
                time.sleep(2.0 * (attempt + 1))
                continue
            print(f"[WARN] Make.com webhook error: {exc}")
    return False


# ---------------------------------------------------------------------------
# MAIN CYCLE
# ---------------------------------------------------------------------------

def run_single_cycle(
    output_dir: str,
    memory_file: str = "./bot_memory.json",
    force_format: Optional[str] = None,
    force_reel_format: Optional[str] = None,
    square_skill_dir: Optional[str] = None,
    dry_run: bool = False,
) -> Dict[str, object]:
    session_info = get_current_global_session()
    memory = load_bot_memory(memory_file)
    pillar = choose_next_pillar(list(memory["recent_pillars"]), force_format=force_format)

    image_list, used_coins = [], []
    news_hash, subtype, meme_id, meme_style, reel_fmt = None, None, None, None, None
    reel_pkg = None
    post_text, x_text = "", ""

    if pillar == "WATCHLIST_TRACKER":
        today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
        day_num = int(memory.get("challenge_day", 0))
        if memory.get("last_challenge_date") != today_str:
            day_num = (day_num % 30) + 1
            memory["challenge_day"], memory["last_challenge_date"] = day_num, today_str
        elif day_num == 0:
            day_num = 1
            memory["challenge_day"] = 1

        analyzed = []
        for m in pick_top_movers(list(memory["recent_coins"]), count=2, min_abs_change=3.0):
            try:
                analyzed.append(build_locked_coin_analysis(m, timeframe="4h"))
            except Exception:
                continue
        if len(analyzed) >= 2:
            used_coins = [str(a["base_coin"]) for a in analyzed[:2]]
            post_text, x_text = build_watchlist_tracker_copy(day_num, analyzed[:2])
            image_list.append(generate_watchlist_tracker_card(day_num, analyzed[:2], str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, f"day-{day_num}"))))
        else:
            pillar = "FUTURES_ORDERFLOW_SETUP"

    if pillar == "MEME_POST":
        mood, btc_snap = detect_market_mood()
        picked, post_text, x_text = build_varied_meme_post(mood, btc_snap, list(memory.get("recent_memes", [])), list(memory.get("recent_meme_styles", [])))
        meme_id, meme_style = str(picked["id"]), str(picked["style"])
        used_coins = ["BTC"]
        image_list.append(generate_varied_meme_card(picked, mood, "$BTC", str(Path(output_dir) / build_seo_image_filename("btc", pillar, f"{meme_style.lower()}-{mood.lower()}"))))

    if pillar == "TOP3_MARKET_RADAR":
        analyzed = []
        for m in pick_top_movers(list(memory["recent_coins"]), count=3, min_abs_change=3.0):
            try:
                analyzed.append(build_locked_coin_analysis(m, timeframe="4h"))
            except Exception:
                continue
        if len(analyzed) >= 3:
            used_coins = [str(a["base_coin"]) for a in analyzed[:3]]
            post_text, x_text = build_top3_radar_copy(analyzed[:3], session_info)
            image_list.append(generate_top3_radar_card(analyzed[:3], session_info, str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, "top3-radar"))))
        else:
            pillar = "FUTURES_ORDERFLOW_SETUP"

    if pillar == "CATALYST_OR_DEBATE":
        recent_subs = list(memory["recent_subtypes"])
        want_news = (not recent_subs or recent_subs[-1] != "NEWS") and (random.random() < 0.55)
        news_item = fetch_fresh_crypto_news(list(memory["recent_news_hashes"])) if want_news else None
        if news_item:
            subtype, news_hash, base_coin = "NEWS", news_item["hash"], news_item["coin"]
            used_coins = [base_coin]
            snap = fetch_single_coin_snapshot(base_coin)
            post_text, x_text = build_news_catalyst_copy(news_item, snap)
            image_list.append(generate_news_editorial_card(news_item, snap, str(Path(output_dir) / build_seo_image_filename(base_coin, pillar, "catalyst"))))
        else:
            subtype = "DEBATE"
            movers_d = pick_top_movers(list(memory["recent_coins"]), count=1, min_abs_change=6.0)
            if not movers_d:
                btc_t = fetch_binance_spot_json("/api/v3/ticker/24hr?symbol=BTCUSDT", timeout=10)
                movers_d = [btc_t] if isinstance(btc_t, dict) else []
            if movers_d:
                data = build_locked_coin_analysis(movers_d[0], timeframe="4h")
                used_coins = [str(data["base_coin"])]
                post_text, x_text = build_debate_copy(data)
                image_list.append(generate_debate_battle_card(data, str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, "battle"))))
            else:
                pillar = "MEME_POST"

    if pillar in ("FUTURES_ORDERFLOW_SETUP", "REEL_PACKAGE"):
        tf = "4h" if pillar == "REEL_PACKAGE" else random.choice(["4h", "4h", "1h"])
        top3_raw = pick_top_movers(list(memory["recent_coins"]), count=3, min_abs_change=3.0)
        analyzed_top3 = []
        for m in top3_raw:
            try:
                analyzed_top3.append(build_locked_coin_analysis(m, timeframe=tf))
            except Exception:
                continue
        if not analyzed_top3:
            btc_t = fetch_binance_spot_json("/api/v3/ticker/24hr?symbol=BTCUSDT", timeout=10)
            if isinstance(btc_t, dict):
                analyzed_top3.append(build_locked_coin_analysis(btc_t, timeframe=tf))
        if not analyzed_top3:
            raise RuntimeError("Unable to fetch live Binance market data after retries.")
        data = analyzed_top3[0]
        used_coins = [str(data["base_coin"])]
        post_text, x_text = build_orderflow_setup_copy(data, session_info)
        image_list.append(generate_orderflow_setup_chart(data, session_info, str(Path(output_dir) / build_seo_image_filename(used_coins[0], pillar, f"{tf}-orderflow"))))

        if pillar == "REEL_PACKAGE":
            reel_fmt = choose_next_reel_format(list(memory.get("recent_reel_formats", [])), force_reel=force_reel_format)
            news_for_reel = fetch_fresh_crypto_news(list(memory["recent_news_hashes"])) if reel_fmt == "BREAKING_NEWS" else None
            reel_pkg = export_4format_remotion_reel_package(reel_fmt, data, analyzed_top3, news_for_reel, session_info, output_dir)

    pub_result = publish_to_binance_square(post_text=post_text, image_paths=image_list, square_skill_dir=square_skill_dir, dry_run=dry_run)
    img_url, sq_url = extract_urls_from_publish_result(pub_result)
    first_img = image_list[0] if image_list else None
    primary_coin = used_coins[0] if used_coins else "BTC"

    tg_ok = False if dry_run else broadcast_to_telegram(post_text, first_img, sq_url)
    wh_ok = False if dry_run else broadcast_to_webhook(post_text, x_text, img_url, sq_url, primary_coin, pillar=pillar)

    if not dry_run:
        save_bot_memory(memory_file, memory, used_coins, pillar, news_hash=news_hash, subtype=subtype, meme_id=meme_id, meme_style=meme_style, reel_format=reel_fmt)

    return {
        "pillar": pillar, "coins": used_coins, "session": session_info["name"],
        "images": image_list, "image_url": img_url, "square_url": sq_url,
        "post_text": post_text, "x_text": x_text, "reel_package": reel_pkg,
        "publish_result": pub_result, "telegram_synced": tg_ok, "webhook_synced": wh_ok,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Binance Square V7.3 Auto-Bot (5 Posts/Day + 4-Style Memes + 4-Format Remotion Reels)")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--format", choices=["FUTURES_ORDERFLOW_SETUP", "TOP3_MARKET_RADAR", "WATCHLIST_TRACKER", "MEME_POST", "CATALYST_OR_DEBATE", "REEL_PACKAGE"])
    parser.add_argument("--reel-format", choices=REEL_FORMATS, default=None)
    parser.add_argument("--output-dir", default="./generated_charts")
    parser.add_argument("--memory-file", default="./bot_memory.json")
    parser.add_argument("--square-skill-dir", default=os.environ.get("SQUARE_SKILL_DIR", ""))
    args = parser.parse_args()

    res = run_single_cycle(
        output_dir=args.output_dir, memory_file=args.memory_file, force_format=args.format,
        force_reel_format=args.reel_format, square_skill_dir=args.square_skill_dir or None, dry_run=args.dry_run,
    )
    print("=" * 78)
    print(f"[PILLAR]  {res['pillar']} | [COINS] {res['coins']} | [SESSION] {res['session']}")
    print(f"[FILES]   {res['images']}")
    print(f"[IMG URL] {res['image_url']}")
    print(f"[SQ URL]  {res['square_url']}")
    if res.get("reel_package"):
        print(f"[REEL]    {res['reel_package']}")
    print("-" * 78)
    print("BINANCE SQUARE POST:\n" + str(res["post_text"]))
    print("-" * 78)
    print(f"X/TWITTER TEXT ({len(str(res['x_text']))} chars):\n{res['x_text']}")
    print("-" * 78)
    print(f"[STATUS] {res['publish_result']} | [TG] {res['telegram_synced']} | [MAKE] {res['webhook_synced']}")
    print("=" * 78)


if __name__ == "__main__":
    main()
