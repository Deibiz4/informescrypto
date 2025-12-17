from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path
import json

# Usamos `informe.py` que contiene `run_scan`
from informe import run_scan, EXCHANGE_TO_COINGECKO_ID


def format_float(v, nd=2):
    if v is None:
        return "-"
    try:
        return f"{float(v):.{nd}f}"
    except Exception:
        return str(v)


def format_funding(v) -> str:
    if v is None:
        return "-"
    try:
        fv = float(v)
        if abs(fv) < 1e-6:
            return f"{fv:.2e}"
        return f"{fv:.6f}"
    except Exception:
        return str(v)


def format_mvrv(mean, last, proxy):
    """Mostrar MVRV: prefer mean, fallback to proxy, mostrar '-' si todos null."""
    if mean is not None:
        try:
            return f"{float(mean):.3f}"
        except Exception:
            pass
    if proxy is not None:
        try:
            return f"{float(proxy):.3f}ᵖ"  # 'p' superscript para indicar proxy
        except Exception:
            pass
    return "-"

def build_markdown_report(states: List[Dict[str, Any]]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines: List[str] = []

    lines.append(f"# Informe diario cripto – {now}")
    lines.append("")
    lines.append("## Resumen top oportunidades")
    lines.append("")

    # Ordenar por score descendente
    states_sorted = sorted(states, key=lambda s: s.get("scores", {}).get("total_score", 0), reverse=True)
    # Filtrar sólo activos convergentes (is_convergent == True)
    convergent = [s for s in states_sorted if s.get("flags", {}).get("is_convergent")]
    top = convergent[:10]
    fallback_note = None
    if not top:
        # Si no hay convergentes, mostrar top por score para inspección y avisar
        fallback_note = "(No hay activos convergentes — mostrando top por score)"
        top = states_sorted[:10]

    # Añadimos columnas extra: distancia SMA20 (%) y funding_rate (si se reactiva en el futuro)
    lines.append("| Símbolo | Precio (D) | Score | Dist SMA20 (%) | MVRV | Funding | Value | Momentum | Convergente | RR1 | RR2 |")
    lines.append("|--------|------------|-------|----------------|------|---------|-------|----------|------------|-----|-----|")

    for st in top:
        sym = st.get("symbol", "-")
        p = format_float(st.get("prices", {}).get("price_d"), 2)
        score = format_float(st.get("scores", {}).get("total_score"), 2)
        f = st.get("flags", {})
        tp = st.get("trade_plan", {})
        rr1 = format_float(tp.get("rr1"), 2)
        rr2 = format_float(tp.get("rr2"), 2)
        # columnas extra
        dist_sma20_pct = format_float(st.get("derived", {}).get("dist_sma20_pct"), 2)
        funding = format_funding(st.get("derivatives", {}).get("funding_rate"))
        # MVRV (mean preferred, proxy fallback)
        onchain = st.get("onchain", {})
        mvrv_display = format_mvrv(onchain.get("mvrv_30d_mean"), onchain.get("mvrv_30d_last"), onchain.get("mvrv_30d_proxy"))

        # Mostrar flags como Y/N y RR solo si es convergente
        val_flag = 'Y' if f.get('is_value') else 'N'
        mom_flag = 'Y' if f.get('is_momentum') else 'N'
        conv_flag = 'Y' if f.get('is_convergent') else 'N'
        rr1_disp = rr1 if f.get('is_convergent') else '-'
        rr2_disp = rr2 if f.get('is_convergent') else '-'

        lines.append(
            f"| {sym} | {p} | {score} | {dist_sma20_pct} | {mvrv_display} | {funding} | "
            f"{val_flag} | "
            f"{mom_flag} | "
            f"{conv_flag} | "
            f"{rr1_disp} | {rr2_disp} |"
        )
    if fallback_note:
        lines.append("")
        lines.append(f"*Nota: {fallback_note}*")

    # Mostrar activos no convergentes en sección aparte (con motivo)
    non_convergent = [s for s in states_sorted if not s.get("flags", {}).get("is_convergent")]
    if non_convergent:
        lines.append("")
        lines.append("## Activos no convergentes")
        lines.append("")
        lines.append("| Símbolo | Precio (D) | Score | Dist SMA20 (%) | MVRV | Funding | Value | Momentum | Convergente | Motivo | RR1 | RR2 |")
        lines.append("|--------|------------|-------|----------------|------|---------|-------|----------|------------|--------|-----|-----|")
        for st in non_convergent:
            sym = st.get("symbol", "-")
            p = format_float(st.get("prices", {}).get("price_d"), 2)
            score = format_float(st.get("scores", {}).get("total_score"), 2)
            f = st.get("flags", {})
            tp = st.get("trade_plan", {})
            rr1 = format_float(tp.get("rr1"), 2)
            rr2 = format_float(tp.get("rr2"), 2)
            dist_raw = st.get("derived", {}).get("dist_sma20_pct")
            dist_sma20_pct = format_float(dist_raw, 2)
            funding_raw = st.get("derivatives", {}).get("funding_rate")
            funding = format_funding(funding_raw)
            onchain = st.get("onchain", {})
            mvrv_display = format_mvrv(onchain.get("mvrv_30d_mean"), onchain.get("mvrv_30d_last"), onchain.get("mvrv_30d_proxy"))

            # Motivo breve: listar flags que fallan con valores clave
            reasons = []
            if not f.get('is_value'):
                reasons.append(f"value (dist={format_float(dist_raw,1)}%)")
            if not f.get('is_momentum'):
                rsi4h = st.get("ta", {}).get("rsi_4h")
                reasons.append(f"momentum (rsi4h={format_float(rsi4h,1)})")
            if not f.get('is_funding_ok'):
                reasons.append(f"funding (val={format_funding(funding_raw)})")
            motivo = ", ".join(reasons) if reasons else "-"

            val_flag = 'Y' if f.get('is_value') else 'N'
            mom_flag = 'Y' if f.get('is_momentum') else 'N'
            conv_flag = 'Y' if f.get('is_convergent') else 'N'
            rr1_disp = rr1 if f.get('is_convergent') else '-'
            rr2_disp = rr2 if f.get('is_convergent') else '-'

            lines.append(
                f"| {sym} | {p} | {score} | {dist_sma20_pct} | {mvrv_display} | {funding} | "
                f"{val_flag} | {mom_flag} | {conv_flag} | {motivo} | {rr1_disp} | {rr2_disp} |"
            )

    # Detalle por activo
    lines.append("")
    lines.append("## Detalle por activo")
    lines.append("")

    for st in top:
        sym = st.get("symbol", "-")
        p = st.get("prices", {}).get("price_d")
        sma20 = st.get("sma", {}).get("sma20_d")
        sma50 = st.get("sma", {}).get("sma50_d")
        rsi4h = st.get("ta", {}).get("rsi_4h")
        roc4h = st.get("ta", {}).get("roc_4h")
        flags = st.get("flags", {})
        tp = st.get("trade_plan", {})
        dist_sma20_pct = st.get("derived", {}).get("dist_sma20_pct")
        funding = st.get("derivatives", {}).get("funding_rate")

        lines.append(f"### {sym}")
        lines.append("")
        lines.append(f"- **Precio diario:** {format_float(p, 2)} USD")
        lines.append(f"- **SMA20 / SMA50 (D):** {format_float(sma20, 2)} / {format_float(sma50, 2)}")
        lines.append(f"- **RSI 4h / ROC 4h:** {format_float(rsi4h, 1)} / {format_float(roc4h, 2)}%")
        lines.append(
            f"- **Flags:** value={flags.get('is_value')}, "
            f"momentum={flags.get('is_momentum')}, "
            f"convergente={flags.get('is_convergent')}"
        )
        lines.append(f"- **Distancia SMA20 (%):** {format_float(dist_sma20_pct, 2)} %")
        onchain = st.get('onchain', {})
        mvrv_display = format_mvrv(onchain.get('mvrv_30d_mean'), onchain.get('mvrv_30d_last'), onchain.get('mvrv_30d_proxy'))
        lines.append(f"- **MVRV 30d:** {mvrv_display}")
        lines.append(f"- **Funding rate:** {format_funding(funding)}")
        lines.append("")
        lines.append("**Plan de trading (long v1):**")
        lines.append("")

        # Mostrar plan de trading si existe
        if tp:
            lines.append(f"- Entrada: {format_float(tp.get('entry_long'), 2)} USD")
            lines.append(f"- Stop Loss: {format_float(tp.get('stop_loss'), 2)} USD")
            lines.append(f"- TP1: {format_float(tp.get('take_profit_1'), 2)} USD")
            lines.append(f"- TP2: {format_float(tp.get('take_profit_2'), 2)} USD")
            # Only show RR if convergent; otherwise display '-'
            if flags.get('is_convergent'):
                lines.append(
                    f"- Riesgo por unidad: {format_float(tp.get('risk_per_unit'), 2)} USD "
                    f"(RR1={format_float(tp.get('rr1'), 2)}x, RR2={format_float(tp.get('rr2'), 2)}x)"
                )
            else:
                lines.append(f"- Riesgo por unidad: {format_float(tp.get('risk_per_unit'), 2)} USD (RR1=-, RR2=-)")
        else:
            lines.append("- Plan no disponible")
        lines.append("")

    return "\n".join(lines)


def save_report(markdown: str, out_dir: str = "reports") -> Path:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    path = Path(out_dir) / f"crypto_report_{ts}.md"
    path.write_text(markdown, encoding="utf-8")
    return path


def publish_report_md(md_path: Path, states: List[Dict[str, Any]]) -> None:
    """Copy markdown to web/public/reports and append an entry to web/src/data/reports-index.json."""
    # Ensure public reports dir
    public_dir = Path(__file__).parent / "web" / "public" / "reports"
    public_dir.mkdir(parents=True, exist_ok=True)
    dest = public_dir / md_path.name
    dest.write_text(md_path.read_text(encoding='utf-8'), encoding='utf-8')

    # Also check for a sibling .jsx report and copy it too (prefer .jsx links)
    reports_dir = Path(__file__).parent / "reports"
    jsx_candidate = reports_dir / (md_path.stem + ".jsx")
    used_file = f"/reports/{md_path.name}"
    if jsx_candidate.exists():
        # copy jsx to public reports as well
        dest_jsx = public_dir / jsx_candidate.name
        dest_jsx.write_text(jsx_candidate.read_text(encoding='utf-8'), encoding='utf-8')
        used_file = f"/reports/{jsx_candidate.name}"

    # Build a short summary: top opportunity symbols
    states_sorted = sorted(states, key=lambda s: s.get("scores", {}).get("total_score", 0), reverse=True)
    convergent = [s for s in states_sorted if s.get("flags", {}).get("is_convergent")]
    top_syms = [s.get('symbol') for s in convergent[:6]]
    summary = ", ".join(top_syms) if top_syms else "-"

    # Append to reports-index.json
    index_path = Path(__file__).parent / "web" / "src" / "data" / "reports-index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    if index_path.exists():
        try:
            idx = json.loads(index_path.read_text(encoding='utf-8'))
        except Exception:
            idx = []
    else:
        idx = []

    entry = {
        "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "file": used_file,
        "title": f"Informe diario cripto - {datetime.now().strftime('%Y-%m-%d')}",
        "summary": summary,
        "opportunities": len(top_syms)
    }

    # Newest first
    idx.insert(0, entry)
    index_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding='utf-8')


def _symbol_to_name(symbol: str) -> str:
    # Try to map using EXCHANGE_TO_COINGECKO_ID (values are slugs like 'bitcoin')
    cid = EXCHANGE_TO_COINGECKO_ID.get(symbol)
    if cid:
        return cid.replace('-', ' ').title()
    return symbol.replace('USDT', '')


def save_web_report(states: List[Dict[str, Any]], out_dir: str = "reports") -> Path:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    path = Path(out_dir) / f"crypto_report_{ts}.jsx"

    # Build opportunities (convergent top) and watchlist (non-convergent)
    states_sorted = sorted(states, key=lambda s: s.get("scores", {}).get("total_score", 0), reverse=True)
    convergent = [s for s in states_sorted if s.get("flags", {}).get("is_convergent")]
    top = convergent[:6]
    non_convergent = [s for s in states_sorted if not s.get("flags", {}).get("is_convergent")]

    def to_opportunity(s):
        return {
            "symbol": s.get("symbol"),
            "name": _symbol_to_name(s.get("symbol")),
            "price": round(float(s.get("prices", {}).get("price_d") or 0), 2),
            "score": int(round(s.get("scores", {}).get("total_score", 0))),
            "distSMA": round(float(s.get("derived", {}).get("dist_sma20_pct") or 0), 2),
            "rsi": round(float(s.get("ta", {}).get("rsi_4h") or 0), 1),
            "plan": {
                "entry": round(float(s.get("trade_plan", {}).get("entry_long") or 0), 2),
                "sl": round(float(s.get("trade_plan", {}).get("stop_loss") or 0), 2),
                "tp1": round(float(s.get("trade_plan", {}).get("take_profit_1") or 0), 2),
                "tp2": round(float(s.get("trade_plan", {}).get("take_profit_2") or 0), 2),
                "risk": round(float(s.get("trade_plan", {}).get("risk_per_unit") or 0), 2),
            }
        }

    def to_watchitem(s):
        motivo_parts = []
        f = s.get("flags", {})
        if not f.get('is_value'):
            motivo_parts.append(f"Valor (dist={round(float(s.get('derived',{}).get('dist_sma20_pct') or 0),1)}%)")
        if not f.get('is_momentum'):
            motivo_parts.append(f"Momentum (RSI={round(float(s.get('ta',{}).get('rsi_4h') or 0),1)})")
        if not f.get('is_funding_ok'):
            motivo_parts.append("Funding")
        motivo = ", ".join(motivo_parts) if motivo_parts else "-"
        price = s.get("prices", {}).get("price_d")
        price_display = round(float(price), 2) if price is not None else "-"
        return {
            "symbol": s.get("symbol"),
            "price": price_display,
            "score": int(round(s.get("scores", {}).get("total_score", 0))),
            "reason": motivo,
        }

    opportunities = [to_opportunity(s) for s in top]
    watchlist = [to_watchitem(s) for s in non_convergent]

    # Load template and substitute placeholders
    template_path = Path(__file__).parent / "report_web_template.jsx"
    template_text = template_path.read_text(encoding='utf-8')

    opp_json = json.dumps(opportunities, ensure_ascii=False, indent=2)
    watch_json = json.dumps(watchlist, ensure_ascii=False, indent=2)
    now_str = datetime.now().strftime('%d de %B, %Y - %H:%M')

    # Replace placeholders
    output = template_text.replace(
        "  // OPPORTUNITIES_PLACEHOLDER",
        f"  const opportunities = {opp_json};"
    ).replace(
        "  // WATCHLIST_PLACEHOLDER",
        f"  const watchlist = {watch_json};"
    ).replace(
        "  // DATETIME_PLACEHOLDER",
        f"  const reportDate = '{now_str}';"
    )

    path.write_text(output, encoding='utf-8')
    return path


def save_web_data_json(states: List[Dict[str, Any]]) -> Path:
    """Save data to web/src/data/latest-report.json for React component to load."""
    web_data_dir = Path(__file__).parent / "web" / "src" / "data"
    web_data_dir.mkdir(parents=True, exist_ok=True)
    path = web_data_dir / "latest-report.json"

    # Build opportunities (convergent top) and watchlist (non-convergent)
    states_sorted = sorted(states, key=lambda s: s.get("scores", {}).get("total_score", 0), reverse=True)
    convergent = [s for s in states_sorted if s.get("flags", {}).get("is_convergent")]
    top = convergent[:6]
    non_convergent = [s for s in states_sorted if not s.get("flags", {}).get("is_convergent")]

    def to_opportunity(s):
        return {
            "symbol": s.get("symbol"),
            "name": _symbol_to_name(s.get("symbol")),
            "price": round(float(s.get("prices", {}).get("price_d") or 0), 2),
            "score": int(round(s.get("scores", {}).get("total_score", 0))),
            "distSMA": round(float(s.get("derived", {}).get("dist_sma20_pct") or 0), 2),
            "rsi": round(float(s.get("ta", {}).get("rsi_4h") or 0), 1),
            "plan": {
                "entry": round(float(s.get("trade_plan", {}).get("entry_long") or 0), 2),
                "sl": round(float(s.get("trade_plan", {}).get("stop_loss") or 0), 2),
                "tp1": round(float(s.get("trade_plan", {}).get("take_profit_1") or 0), 2),
                "tp2": round(float(s.get("trade_plan", {}).get("take_profit_2") or 0), 2),
                "risk": round(float(s.get("trade_plan", {}).get("risk_per_unit") or 0), 2),
            }
        }

    def to_watchitem(s):
        motivo_parts = []
        f = s.get("flags", {})
        if not f.get('is_value'):
            motivo_parts.append(f"Valor (dist={round(float(s.get('derived',{}).get('dist_sma20_pct') or 0),1)}%)")
        if not f.get('is_momentum'):
            motivo_parts.append(f"Momentum (RSI={round(float(s.get('ta',{}).get('rsi_4h') or 0),1)})")
        if not f.get('is_funding_ok'):
            motivo_parts.append("Funding")
        motivo = ", ".join(motivo_parts) if motivo_parts else "-"
        price = s.get("prices", {}).get("price_d")
        price_display = round(float(price), 2) if price is not None else "-"
        return {
            "symbol": s.get("symbol"),
            "name": _symbol_to_name(s.get("symbol")),
            "price": price_display,
            "score": int(round(s.get("scores", {}).get("total_score", 0))),
            "motivo": motivo,
        }

    opportunities = [to_opportunity(s) for s in top]
    watchlist = [to_watchitem(s) for s in non_convergent]
    
    report_json = {
        "reportDate": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "opportunities": opportunities,
        "watchlist": watchlist
    }

    path.write_text(json.dumps(report_json, ensure_ascii=False, indent=2), encoding='utf-8')
    return path


if __name__ == "__main__":
    states = run_scan()
    md = build_markdown_report(states)
    path_md = save_report(md)
    # publish markdown to web/public and add index entry
    publish_report_md(path_md, states)
    path_jsx = save_web_report(states)
    path_json = save_web_data_json(states)
    print(f"Informe Markdown generado en: {path_md}")
    print(f"Informe publicado en web/public/reports: /reports/{path_md.name}")
    print(f"Informe React generado en: {path_jsx}")
    print(f"Datos JSON generados en: {path_json}")
