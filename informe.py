"""
quant_scan.py

v1: Escáner diario de mercado cripto usando:
- CoinGecko (spot + OHLC)
- Santiment (MVRV 30d)
- Coinglass (funding)
- pandas para SMA/RSI/ROC/ATR

Requiere variables de entorno:
- COINGECKO_API_KEY
- SANTIMENT_API_KEY
- COINGLASS_API_KEY
"""

import os
import math
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import json
import hashlib

import requests
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta, timezone

# Cargar variables de entorno desde `.env` si está disponible
try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=Path(__file__).parent / '.env')
except Exception:
    # python-dotenv no está instalado o error al cargar; seguiremos usando os.getenv
    pass

# -----------------------------------------
# CONFIG & LOGGING
# -----------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

COINGECKO_PRO_BASE_URL = "https://pro-api.coingecko.com/api/v3"
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY", "")

SANTIMENT_API_URL = "https://api.santiment.net/graphql"
SANTIMENT_API_KEY = os.getenv("SANTIMENT_API_KEY", "")
# Santiment cache TTL (seconds). Can be configured in `.env` as SANTIMENT_CACHE_TTL
try:
    SANTIMENT_CACHE_TTL = int(os.getenv("SANTIMENT_CACHE_TTL", str(6 * 3600)))
except Exception:
    SANTIMENT_CACHE_TTL = 6 * 3600

COINGLASS_BASE_URL = "https://open-api.coinglass.com/api/pro/v1"
COINGLASS_API_KEY = os.getenv("COINGLASS_API_KEY", "")

# -----------------------------------------
# UNIVERSE & MAPPINGS
# -----------------------------------------

UNIVERSE = [
    "BTCUSDT", "ETHUSDT",
    "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT",
    "DOTUSDT", "LINKUSDT", "LTCUSDT", "NEARUSDT", "AVAXUSDT",
    "UNIUSDT", "PEPEUSDT", "SHIBUSDT", "BCHUSDT", "TRXUSDT",
]

EXCHANGE_TO_COINGECKO_ID: Dict[str, str] = {
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum",
    "BNBUSDT": "binancecoin",
    "SOLUSDT": "solana",
    "XRPUSDT": "ripple",
    "ADAUSDT": "cardano",
    "DOGEUSDT": "dogecoin",
    "DOTUSDT": "polkadot",
    "LINKUSDT": "chainlink",
    "LTCUSDT": "litecoin",
    "NEARUSDT": "near",
    "AVAXUSDT": "avalanche-2",
    "UNIUSDT": "uniswap",
    "PEPEUSDT": "pepe",
    "SHIBUSDT": "shiba-inu",
    "BCHUSDT": "bitcoin-cash",
    "TRXUSDT": "tron",
    "USDCUSDT": "usd-coin",
}

EXCHANGE_TO_SANTIMENT_SLUG: Dict[str, str] = {
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum",
    "BNBUSDT": "binancecoin",
    "SOLUSDT": "solana",
    "XRPUSDT": "ripple",
    "ADAUSDT": "cardano",
    "DOGEUSDT": "dogecoin",
    "DOTUSDT": "polkadot",
    "LINKUSDT": "chainlink",
    "LTCUSDT": "litecoin",
    "NEARUSDT": "near",
    "AVAXUSDT": "avalanche",
    "UNIUSDT": "uniswap",
    "PEPEUSDT": "pepe",
    "SHIBUSDT": "shiba-inu",
    "BCHUSDT": "bitcoin-cash",
    "TRXUSDT": "tron",
}

EXCHANGE_TO_COINGLASS_SYMBOL: Dict[str, str] = {
    "BTCUSDT": "BTC",
    "ETHUSDT": "ETH",
    "BNBUSDT": "BNB",
    "SOLUSDT": "SOL",
    "XRPUSDT": "XRP",
    "ADAUSDT": "ADA",
    "DOGEUSDT": "DOGE",
    "DOTUSDT": "DOT",
    "LINKUSDT": "LINK",
    "LTCUSDT": "LTC",
    "NEARUSDT": "NEAR",
    "AVAXUSDT": "AVAX",
    "UNIUSDT": "UNI",
    "PEPEUSDT": "PEPE",
    "SHIBUSDT": "SHIB",
    "BCHUSDT": "BCH",
    "TRXUSDT": "TRX",
}

# -----------------------------------------
# HTTP HELPERS
# -----------------------------------------

def coingecko_headers() -> Dict[str, str]:
    h: Dict[str, str] = {}
    if COINGECKO_API_KEY:
        h["x-cg-pro-api-key"] = COINGECKO_API_KEY
    return h

def santiment_headers() -> Dict[str, str]:
    return {
        "Content-Type": "application/json",
        "Authorization": f"Apikey {SANTIMENT_API_KEY}",
    }

def coinglass_headers() -> Dict[str, str]:
    return {
        "coinglassSecret": COINGLASS_API_KEY
    }


# -----------------------------------------
# Simple file cache for KLINES/OHLC
# -----------------------------------------

CACHE_DIR = Path(__file__).parent / ".cache" / "klines"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _cache_key_to_path(key: str) -> Path:
    h = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{h}.json"


def cache_set(key: str, data: Any) -> None:
    p = _cache_key_to_path(key)
    try:
        payload = {"ts": int(time.time()), "data": data}
        p.write_text(json.dumps(payload), encoding="utf-8")
    except Exception:
        logger.debug("Failed to write cache for %s", key)


def cache_get(key: str, ttl_seconds: int) -> Optional[Any]:
    p = _cache_key_to_path(key)
    try:
        if not p.exists():
            return None
        txt = p.read_text(encoding="utf-8")
        payload = json.loads(txt)
        created = int(payload.get("ts", 0))
        if time.time() - created > ttl_seconds:
            return None
        return payload.get("data")
    except Exception:
        return None


def _ttl_for_days(days: int) -> int:
    # Shorter TTL for short windows, longer for long history
    if days >= 90:
        return 24 * 3600  # 24h
    return 6 * 3600  # 6h

# -----------------------------------------
# COINGECKO: SPOT & OHLC
# -----------------------------------------

def get_spot_snapshot(symbols: List[str]) -> Dict[str, Dict[str, Any]]:
    # Primary source: Binance public endpoints per-symbol (lighter and more reliable for USDT pairs)
    sorted_univ = ",".join(sorted(symbols))
    cache_key = f"binance_markets::{sorted_univ}"
    ttl = 120  # seconds
    cached = cache_get(cache_key, ttl)
    if cached is not None:
        return cached

    out: Dict[str, Dict[str, Any]] = {}
    for sym in symbols:
        try:
            if sym.endswith("USDT"):
                url = "https://api.binance.com/api/v3/ticker/24hr"
                r = requests.get(url, params={"symbol": sym}, timeout=10)
                r.raise_for_status()
                j = r.json()
                price = None
                try:
                    price = float(j.get("lastPrice") or j.get("lastQty") or j.get("weightedAvgPrice") or 0)
                except Exception:
                    price = None
                # quoteVolume sometimes present, otherwise approximate using price*volume
                vol = None
                try:
                    vol = float(j.get("quoteVolume") or j.get("volume") or 0)
                except Exception:
                    vol = None
                price_change = None
                try:
                    price_change = float(j.get("priceChangePercent") or 0)
                except Exception:
                    price_change = None

                out[sym] = {
                    "price": price,
                    "market_cap": None,
                    "volume_24h": vol,
                    "price_change_24h": price_change,
                }
                continue
        except Exception as e:
            logger.debug("Binance markets failed for %s: %s", sym, e)

    # If any symbols missing prices, fall back to CoinGecko markets (and cache that result)
    missing = [s for s in symbols if s not in out or out[s].get("price") is None]
    if missing:
        ids = [EXCHANGE_TO_COINGECKO_ID[s] for s in missing if s in EXCHANGE_TO_COINGECKO_ID]
        if ids:
            cg_cache_key = "coingecko_markets::" + ",".join(sorted(ids))
            cg_cached = cache_get(cg_cache_key, 120)
            data = None
            if cg_cached is not None:
                data = cg_cached
            else:
                preferred_roots = [COINGECKO_PRO_BASE_URL, COINGECKO_BASE_URL] if COINGECKO_API_KEY else [COINGECKO_BASE_URL]
                params = {
                    "vs_currency": "usd",
                    "ids": ",".join(ids),
                    "order": "market_cap_desc",
                    "per_page": len(ids),
                    "page": 1,
                    "price_change_percentage": "24h",
                }
                for root in preferred_roots:
                    try:
                        r = requests.get(f"{root}/coins/markets", params=params, headers=coingecko_headers(), timeout=15)
                        r.raise_for_status()
                        data = r.json()
                        cache_set(cg_cache_key, data)
                        break
                    except Exception:
                        logger.debug("CoinGecko markets fallback failed for ids %s", ids)
            if data:
                id_to_symbol = {v: k for k, v in EXCHANGE_TO_COINGECKO_ID.items()}
                for item in data:
                    cid = item.get("id")
                    sym = id_to_symbol.get(cid)
                    if not sym:
                        continue
                    out[sym] = {
                        "price": item.get("current_price"),
                        "market_cap": item.get("market_cap"),
                        "volume_24h": item.get("total_volume"),
                        "price_change_24h": item.get("price_change_percentage_24h"),
                    }

    # Cache and return
    cache_set(cache_key, out)
    return out

def get_ohlc(symbol: str, days: int = 30) -> pd.DataFrame:
    """
    OHLC genérico desde CoinGecko.
    Granularidad: hasta 90 días devuelve barras 4h, etc.
    Lo usaremos como base y re-samplearemos a 1d/1h/4h si hace falta.
    """
    coin_id = EXCHANGE_TO_COINGECKO_ID.get(symbol)
    if not coin_id:
        raise ValueError(f"Sin mapping CoinGecko para {symbol}")

    # Usar el host público de CoinGecko para v1 (evitar endpoints PRO que requieren plan)
    # First, try Binance KLINES for USDT pairs (more reliable for limited set of symbols)
    try:
        if symbol.endswith("USDT"):
            # Choose interval to keep number of candles <= 1000
            if days <= 7:
                interval = "1h"
                limit = min(1000, days * 24)
            elif days <= 90:
                interval = "4h"
                limit = min(1000, math.ceil(days * 24 / 4))
            else:
                interval = "1d"
                limit = min(1000, days)

            k_url = "https://api.binance.com/api/v3/klines"
            params = {"symbol": symbol, "interval": interval, "limit": limit}
            # Check cache first
            cache_key = f"binance_klines::{symbol}::{interval}::{limit}::{days}"
            ttl = _ttl_for_days(days)
            cached = cache_get(cache_key, ttl)
            if cached is not None:
                kdata = cached
            else:
                r = requests.get(k_url, params=params, timeout=20)
                r.raise_for_status()
                kdata = r.json()
                cache_set(cache_key, kdata)
            # kdata rows: [openTime, open, high, low, close, ...]
            df = pd.DataFrame(kdata, columns=[
                "ts", "open", "high", "low", "close", "volume",
                "close_time", "quote_av", "trades", "tb_base_vol", "tb_quote_vol", "ignore"
            ])
            df = df[["ts", "open", "high", "low", "close"]]
            df["ts"] = pd.to_datetime(df["ts"], unit="ms")
            df["open"] = df["open"].astype(float)
            df["high"] = df["high"].astype(float)
            df["low"] = df["low"].astype(float)
            df["close"] = df["close"].astype(float)
            df.set_index("ts", inplace=True)
            return df
    except Exception:
        # Fall back to CoinGecko approach if Binance fails
        logger.debug("Binance klines failed for %s; falling back to CoinGecko OHLC", symbol)

    # Try dynamic root selection for CoinGecko as before
    preferred_roots = [COINGECKO_PRO_BASE_URL, COINGECKO_BASE_URL] if COINGECKO_API_KEY else [COINGECKO_BASE_URL]
    params = {"vs_currency": "usd", "days": days}
    raw = None
    last_exc = None
    tried = set()
    for root in preferred_roots:
        if root in tried:
            continue
        tried.add(root)
        url = f"{root}/coins/{coin_id}/ohlc"
        # simple retry per root
        for attempt in range(1, 4):
            try:
                # Check cache first
                cache_key = f"coingecko_ohlc::{coin_id}::{days}"
                ttl = _ttl_for_days(days)
                cached = cache_get(cache_key, ttl)
                if cached is not None:
                    raw = cached
                    last_exc = None
                    break

                r = requests.get(url, params=params, headers=coingecko_headers(), timeout=20)
                r.raise_for_status()
                raw = r.json()
                cache_set(cache_key, raw)
                last_exc = None
                break
            except requests.HTTPError as e:
                last_exc = e
                try:
                    body = r.text
                except Exception:
                    body = ""
                body_lower = body.lower()
                # If API tells us to change root, break outer loop to try alternate root immediately
                if "change your root url from pro-api.coingecko.com to api.coingecko.com" in body_lower or "demo api key" in body_lower:
                    # try next root
                    break
                if "change your root url from api.coingecko.com to pro-api.coingecko.com" in body_lower or "pro api key" in body_lower:
                    break
                if attempt == 3:
                    logger.error("CoinGecko OHLC error: %s | url=%s | params=%s | body=%s", e, url, params, body)
                    # move to next root
            time.sleep(1 * (2 ** (attempt - 1)))
        if raw is not None:
            break

    if raw is None:
        # re-raise last exception if any
        if last_exc:
            raise last_exc
        raise RuntimeError("Failed to fetch OHLC from CoinGecko or Binance")

    df = pd.DataFrame(raw, columns=["ts", "open", "high", "low", "close"])
    df["ts"] = pd.to_datetime(df["ts"], unit="ms")
    df.set_index("ts", inplace=True)
    return df

# -----------------------------------------
# SANTIMENT: MVRV
# -----------------------------------------

def get_mvrv_30d(symbol: str) -> Optional[float]:
    # Use Santiment new schema: call getMetric(metric: ...) { timeseriesData(...) }
    slug = EXCHANGE_TO_SANTIMENT_SLUG.get(symbol)
    if not slug:
        return None

    to_dt = datetime.now(timezone.utc)
    from_dt = to_dt - timedelta(days=30)
    from_iso = from_dt.isoformat()
    to_iso = to_dt.isoformat()

    cache_key = f"santiment_mvrv::{slug}::{from_iso}::{to_iso}"
    ttl = SANTIMENT_CACHE_TTL
    cached = cache_get(cache_key, ttl)
    if cached is not None:
        try:
            vals = cached
            if not vals:
                return None
            last = float(vals[-1])
            mean = float(sum(vals) / len(vals))
            return {"last": last, "mean": mean}
        except Exception:
            return None

    # try candidate metrics in order of preference
    candidates = ["mvrv_usd_30d", "mvrv_usd", "mvrv_usd_intraday_30d", "mvrv_usd_intraday"]
    for metric in candidates:
        query = ('query { getMetric(metric: "%s") { timeseriesData(from: "%s", to: "%s", interval: "1d", slug: "%s") { datetime value } } }' % (metric, from_iso, to_iso, slug))
        try:
            r = requests.post(SANTIMENT_API_URL, json={"query": query}, headers=santiment_headers(), timeout=20)
            r.raise_for_status()
            j = r.json()
            if j.get("errors"):
                logger.debug("Santiment metric %s returned errors for %s: %s", metric, symbol, j.get("errors"))
                continue
            data = j.get("data", {}).get("getMetric", {}).get("timeseriesData")
            if not data:
                logger.debug("Santiment metric %s returned empty timeseries for %s", metric, symbol)
                continue
            values = [float(d.get("value")) for d in data if d.get("value") is not None]
            if not values:
                continue
            last = values[-1]
            mean = float(sum(values) / len(values))
            try:
                cache_set(cache_key, values)
            except Exception:
                pass
            return {"last": float(last), "mean": mean}
        except Exception as e:
            logger.debug("Santiment fetch failed for metric %s %s: %s", metric, symbol, e)
            continue
    return None

# -----------------------------------------
# COINGLASS: FUNDING
# -----------------------------------------

def get_funding_rate(symbol: str, contract_type: str = "U") -> Optional[float]:
    # Intentar obtener funding rate desde Binance Futures público (no requiere key)
    # Para símbolos tipo BTCUSDT/ETHUSDT usamos el endpoint fapi
    try:
        binance_symbol = symbol
        url = f"https://fapi.binance.com/fapi/v1/fundingRate"
        params = {"symbol": binance_symbol, "limit": 1}
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list) and data:
            last = data[-1]
            rate_raw = last.get("fundingRate")
            if rate_raw is None:
                return None
            return float(rate_raw)
    except Exception as e:
        logger.debug("Binance funding fetch failed for %s: %s", symbol, e)
    # Fallback: None
    return None

# -----------------------------------------
# TA HELPERS (RSI, ROC, ATR)
# -----------------------------------------

def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def compute_roc(series: pd.Series, n: int = 3) -> pd.Series:
    return (series - series.shift(n)) / series.shift(n) * 100

def compute_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high = df["high"]
    low = df["low"]
    close = df["close"]
    prev_close = close.shift(1)
    tr = pd.concat([
        (high - low),
        (high - prev_close).abs(),
        (low - prev_close).abs()
    ], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    return atr

# -----------------------------------------
# BUILD STATE FOR SYMBOL
# -----------------------------------------

def build_symbol_state(symbol: str, spot_all: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    logger.info("Procesando %s", symbol)

    # Spot + basic (recibido desde run_scan para evitar llamadas repetidas)
    spot = spot_all.get(symbol, {})

    # MVRV (may return dict with last/mean) & funding
    mvrv_data = get_mvrv_30d(symbol)
    funding = get_funding_rate(symbol)

    # OHLC 30d (4h granularity típico) y 7d (más denso para intradía)
    # Además intentamos obtener 200d para SMA200 (proxy MVRV)
    try:
        ohlc_30d = get_ohlc(symbol, days=30)
    except Exception as e:
        logger.warning("OHLC 30d failed for %s: %s — using fallback from spot", symbol, e)
        last_price = spot.get("price") or 1.0
        idx = pd.date_range(end=datetime.now(timezone.utc), periods=30, freq='D')
        ohlc_30d = pd.DataFrame({"open": [last_price]*30, "high": [last_price]*30, "low": [last_price]*30, "close": [last_price]*30}, index=idx)

    try:
        ohlc_7d = get_ohlc(symbol, days=7)
    except Exception as e:
        logger.warning("OHLC 7d failed for %s: %s — using fallback from spot", symbol, e)
        last_price = spot.get("price") or 1.0
        idx = pd.date_range(end=datetime.now(timezone.utc), periods=7*24, freq='H')
        ohlc_7d = pd.DataFrame({"open": [last_price]*len(idx), "high": [last_price]*len(idx), "low": [last_price]*len(idx), "close": [last_price]*len(idx)}, index=idx)

    # Intentar obtener 200d OHLC (solo para SMA200). Si falla, seguiremos sin proxy.
    ohlc_200d = None
    try:
        ohlc_200d = get_ohlc(symbol, days=200)
    except Exception:
        ohlc_200d = None

    # Re-sample a 1d para SMAs diarias
    df_d = ohlc_30d.resample("1D").agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"
    }).dropna()

    df_d["sma9"] = df_d["close"].rolling(9).mean()
    df_d["sma20"] = df_d["close"].rolling(20).mean()
    df_d["sma50"] = df_d["close"].rolling(50).mean()
    # SMA200 si tenemos suficientes datos en ohlc_200d
    sma200_d = None
    if ohlc_200d is not None:
        try:
            df_200d = ohlc_200d.resample("1D").agg({
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last"
            }).dropna()
            df_200d["sma200"] = df_200d["close"].rolling(200).mean()
            sma200_d = float(df_200d["sma200"].iloc[-1]) if not df_200d["sma200"].isna().all() else None
        except Exception:
            sma200_d = None

    price_d = float(df_d["close"].iloc[-1])
    sma9_d = float(df_d["sma9"].iloc[-1])
    sma20_d = float(df_d["sma20"].iloc[-1])
    sma50_d = float(df_d["sma50"].iloc[-1])

    # Re-sample intradía desde 7d OHLC (4h granularity → 1h/4h si hace falta)
    # Si los datos ya vienen en ≤4h, hacemos:
    df_4h = ohlc_7d  # asumimos 4h
    df_1h = ohlc_7d.resample("1h").agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"
    }).dropna()

    # RSI / ROC / ATR
    df_1h["rsi"] = compute_rsi(df_1h["close"], 14)
    df_4h["rsi"] = compute_rsi(df_4h["close"], 14)

    df_1h["roc"] = compute_roc(df_1h["close"], 3)
    df_4h["roc"] = compute_roc(df_4h["close"], 3)

    df_1h["atr"] = compute_atr(df_1h, 14)
    df_4h["atr"] = compute_atr(df_4h, 14)

    last_1h = df_1h.iloc[-1]
    last_4h = df_4h.iloc[-1]

    price_1h = float(last_1h["close"])
    price_4h = float(last_4h["close"])

    rsi_1h = float(last_1h["rsi"])
    rsi_4h = float(last_4h["rsi"])
    roc_1h = float(last_1h["roc"])
    roc_4h = float(last_4h["roc"])
    atr_1h = float(last_1h["atr"])
    atr_4h = float(last_4h["atr"])

    vol_24h = float(spot.get("volume_24h") or 0)

    dist_sma20_usd = price_d - sma20_d
    dist_sma50_usd = price_d - sma50_d
    dist_sma20_pct = dist_sma20_usd / sma20_d * 100 if sma20_d else None
    dist_sma50_pct = dist_sma50_usd / sma50_d * 100 if sma50_d else None
    atr1h_pct = atr_1h / price_1h * 100 if price_1h else None
    atr4h_pct = atr_4h / price_4h * 100 if price_4h else None

    # Determine mvrv used: prefer Santiment mean, fall back to last, otherwise proxy from SMA200
    mvrv_last = None
    mvrv_mean = None
    if isinstance(mvrv_data, dict):
        mvrv_last = mvrv_data.get("last")
        mvrv_mean = mvrv_data.get("mean")

    proxy_mvrv = None
    if mvrv_mean is None and sma200_d:
        try:
            proxy_mvrv = price_d / sma200_d if sma200_d else None
            if proxy_mvrv is not None:
                mvrv_used = proxy_mvrv
            else:
                mvrv_used = None
        except Exception:
            mvrv_used = None
    else:
        # Use mean when available, otherwise last
        mvrv_used = mvrv_mean if mvrv_mean is not None else mvrv_last

    state: Dict[str, Any] = {
        "symbol": symbol,
        "time_generated": datetime.now(timezone.utc).isoformat(),
        "prices": {
            "price_1h": price_1h,
            "price_4h": price_4h,
            "price_d": price_d,
        },
        "sma": {
            "sma9_d": sma9_d,
            "sma20_d": sma20_d,
            "sma50_d": sma50_d,
        },
        "ta": {
            "rsi_1h": rsi_1h,
            "rsi_4h": rsi_4h,
            "roc_1h": roc_1h,
            "roc_4h": roc_4h,
            "atr_1h": atr_1h,
            "atr_4h": atr_4h,
        },
        "volume": {
            "vol_24h_usd": vol_24h,
        },
        "onchain": {
            "mvrv_30d": mvrv_used,
            "mvrv_30d_mean": mvrv_mean,
            "mvrv_30d_last": mvrv_last,
            "mvrv_30d_proxy": proxy_mvrv,
        },
        "derivatives": {
            "funding_rate": funding,
        },
        "derived": {
            "dist_sma20_usd": dist_sma20_usd,
            "dist_sma50_usd": dist_sma50_usd,
            "dist_sma20_pct": dist_sma20_pct,
            "dist_sma50_pct": dist_sma50_pct,
            "atr1h_pct": atr1h_pct,
            "atr4h_pct": atr4h_pct,
        },
        "flags": {},
        "trade_plan": {},
        "scores": {},
    }

    apply_rules_and_trade_plan(state)
    return state

# -----------------------------------------
# RULES & TRADE PLAN
# -----------------------------------------

def apply_rules_and_trade_plan(state: Dict[str, Any]) -> None:
    price_d = state["prices"]["price_d"]
    sma20 = state["sma"]["sma20_d"]
    sma50 = state["sma"]["sma50_d"]
    mvrv = state["onchain"]["mvrv_30d"]
    funding = state["derivatives"]["funding_rate"]
    rsi_4h = state["ta"]["rsi_4h"]
    roc_4h = state["ta"]["roc_4h"]
    roc_1h = state["ta"]["roc_1h"]

    dist_pct = state["derived"]["dist_sma20_pct"]

    # Parámetros v1 (ajustados para tuning)
    value_max_dist_pct = 8.0
    mvrv_max = 1.20
    funding_normal_max = 0.05
    funding_extreme = 0.50

    is_value = False
    if dist_pct is not None:
        # if we don't have a real mvrv, accept proxy/None as pass for v1
        if mvrv is None:
            if abs(dist_pct) <= value_max_dist_pct:
                is_value = True
        else:
            if abs(dist_pct) <= value_max_dist_pct and mvrv <= mvrv_max:
                is_value = True

    is_momentum = False
    if not math.isnan(rsi_4h) and not math.isnan(roc_4h) and not math.isnan(roc_1h):
        if 50 <= rsi_4h <= 70 and roc_4h > 0 and roc_1h <= 3:
            is_momentum = True

    is_funding_ok = False
    risk_tag = "normal"
    if funding is not None:
        if abs(funding) <= funding_normal_max:
            is_funding_ok = True
        if abs(funding) >= funding_extreme:
            risk_tag = "extremo"
        elif funding_normal_max < abs(funding) < funding_extreme:
            risk_tag = "alto"

    is_convergent = is_value and is_momentum and is_funding_ok

    state["flags"] = {
        "is_value": is_value,
        "is_momentum": is_momentum,
        "is_funding_ok": is_funding_ok,
        "is_convergent": is_convergent,
        "risk_tag": risk_tag,
    }

    # Trade plan muy básico (entry = precio diario)
    entry = price_d
    # SL = por debajo de SMA50 un ATR4h, como ejemplo simple
    atr4h = state["ta"]["atr_4h"]
    sl = entry - 1.0 * atr4h
    # TP1 = 1.3R, TP2 = 3R
    risk = entry - sl
    tp1 = entry + 1.3 * risk
    tp2 = entry + 3.0 * risk

    rr1 = (tp1 - entry) / risk if risk > 0 else None
    rr2 = (tp2 - entry) / risk if risk > 0 else None

    state["trade_plan"] = {
        "entry_long": entry,
        "stop_loss": sl,
        "take_profit_1": tp1,
        "take_profit_2": tp2,
        "risk_per_unit": risk,
        "rr1": rr1,
        "rr2": rr2,
    }

    # Scores muy simplificados
    value_score = 1.0 if is_value else 0.0
    momentum_score = 1.0 if is_momentum else 0.0
    risk_score = 1.0 if risk_tag == "normal" else 0.5 if risk_tag == "alto" else 0.0
    total_score = value_score * 0.4 + momentum_score * 0.4 + risk_score * 0.2

    state["scores"] = {
        "value_score": value_score,
        "momentum_score": momentum_score,
        "risk_score": risk_score,
        "total_score": total_score * 10,  # escala 0–10
    }

# -----------------------------------------
# MAIN
# -----------------------------------------

def run_scan() -> List[Dict[str, Any]]:
    # Obtener snapshot spot para todo el universo en una sola llamada (evita 429)
    spot_all = get_spot_snapshot(UNIVERSE)

    results: List[Dict[str, Any]] = []
    for sym in UNIVERSE:
        try:
            s = build_symbol_state(sym, spot_all=spot_all)
            results.append(s)
        except Exception as e:
            logger.error("Error en %s: %s", sym, e)
    # ordenar por score total descendente
    results.sort(key=lambda x: x["scores"].get("total_score", 0), reverse=True)
    return results

if __name__ == "__main__":
    states = run_scan()
    # print resumen rápido por consola
    for st in states:
        sym = st["symbol"]
        price = st["prices"]["price_d"]
        score = st["scores"]["total_score"]
        flags = st["flags"]
        print(
            f"{sym}: price={price:.4f}, score={score:.2f}, "
            f"value={flags['is_value']}, mom={flags['is_momentum']}, "
            f"conv={flags['is_convergent']}, funding_ok={flags['is_funding_ok']}"
        )
