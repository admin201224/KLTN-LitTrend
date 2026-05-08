import json
import sqlite3
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse

from backend.app.services import run_store, rag

router = APIRouter()

@router.get("/runs")
async def list_history():
    """List all past analysis runs."""
    runs = await run_store.list_runs()
    return runs

@router.get("/runs/{run_id}")
async def get_run_history(run_id: str):
    """Get full details of a specific analysis run."""
    run = await run_store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail={"message": "Run not found", "code": "RUN_NOT_FOUND"})
    return run


def _get_token_counts_sync(run_id: str) -> dict:
    db_path = "data/runs.db"
    if not Path(db_path).exists():
        return {}
    conn = sqlite3.connect(db_path)
    cur = conn.execute(
        "SELECT node_name, SUM(token_count) FROM node_token_counts WHERE run_id=? GROUP BY node_name",
        (run_id,)
    )
    result = {r[0]: r[1] for r in cur.fetchall()}
    conn.close()
    return result


def _build_txt(run: dict, result: dict, tokens: dict) -> str:
    fr = result.get("forecast_result", {})
    ar = result.get("analysis_result", {})
    scenes = fr.get("scenarios", [])
    debate = result.get("debate_messages", [])
    created = run.get("created_at", "")[:19].replace("T", " ")

    lines = [
        "╔══════════════════════════════════════════════════════════════╗",
        "║          LITTREND AI — BÁO CÁO PHÂN TÍCH VĂN HỌC MẠNG      ║",
        "║          Hệ thống Multi-Agent Literary Intelligence           ║",
        "╚══════════════════════════════════════════════════════════════╝",
        "",
        f"  Mã phiên  : {run.get('run_id', '—')}",
        f"  Thời gian : {created} UTC",
        f"  Nguồn URL : {run.get('input_url', '—')}",
        f"  Temperature: {run.get('temperature', 0.7)}  |  Top-P: {run.get('top_p', 1.0)}",
        "",
        "──────────────────────────────────────────────────────────────",
        "  CHỈ SỐ TỔNG QUAN",
        "──────────────────────────────────────────────────────────────",
        f"  Thể loại             : {ar.get('genre', '—')}",
        f"  Điểm IP Potential    : {fr.get('ip_score', '—')} / 10",
        f"  Độ phù hợp thị trường: {fr.get('market_fit', '—')}",
        f"  Tốc độ tăng trưởng   : +{fr.get('yoy_growth_estimate', '—')}% (YoY)",
        "",
    ]

    sent = ar.get("sentiment_scores", {})
    if sent:
        lines += ["──────────────────────────────────────────────────────────────",
                  "  PHÂN TÍCH CẢM XÚC", "──────────────────────────────────────────────────────────────"]
        labels = {"joy": "Vui Vẻ", "tension": "Kịch Tính", "melancholy": "Nỗi Buồn", "hope": "Hy Vọng", "fear": "Sợ Hãi"}
        for k, v in sent.items():
            bar = "█" * int((v or 0) * 20)
            lines.append(f"  {labels.get(k, k):<14} [{bar:<20}] {v:.2f}")
        lines.append("")

    if ar.get("writing_style"):
        lines += [f"  Phong cách: {ar['writing_style']}", ""]
    if ar.get("themes"):
        lines += [f"  Chủ đề    : {' · '.join(ar['themes'])}", ""]

    lines += ["──────────────────────────────────────────────────────────────",
              "  DỰ BÁO THỊ TRƯỜNG — 3 KỊCH BẢN (5 NĂM)",
              "──────────────────────────────────────────────────────────────"]
    for s in scenes:
        proj = s.get("projections", [])
        proj_str = " → ".join([f"{p:.1f}" for p in proj]) if proj else "—"
        lines += [f"  [{s.get('label', '?')}]  {s.get('revenue_potential', '—')}",
                  f"  Tin cậy: {int((s.get('confidence', 0)) * 100)}%  |  {proj_str} (Tỷ VNĐ)",
                  f"  {s.get('rationale', '')}", ""]

    if fr.get("findings"):
        lines += ["──────────────────────────────────────────────────────────────",
                  "  PHÁT HIỆN CHÍNH", "──────────────────────────────────────────────────────────────"]
        for i, f in enumerate(fr["findings"], 1):
            lines.append(f"  {i}. {f}")
        lines.append("")

    if fr.get("recommendations"):
        lines += ["──────────────────────────────────────────────────────────────",
                  "  ĐỀ XUẤT CHIẾN LƯỢC", "──────────────────────────────────────────────────────────────"]
        for i, r in enumerate(fr["recommendations"], 1):
            lines.append(f"  {i}. {r}")
        lines.append("")

    if fr.get("suggested_works"):
        lines += ["──────────────────────────────────────────────────────────────",
                  "  TÁC PHẨM GỢI Ý", "──────────────────────────────────────────────────────────────"]
        for w in fr["suggested_works"]:
            lines.append(f"  >>> {w}")
        lines.append("")

    if debate:
        lines += ["──────────────────────────────────────────────────────────────",
                  f"  LỊCH SỬ DEBATE ({len(debate)} tin nhắn)",
                  "──────────────────────────────────────────────────────────────"]
        for msg in debate:
            ts = msg.get("timestamp", "")[:19].replace("T", " ")
            lines += [f"  [{msg.get('agent', '?')} | Round {msg.get('round', '?')} | {ts}]",
                      f"  {msg.get('content', '')}", ""]

    # Nguồn dữ liệu (market grounding)
    data_sources = fr.get("data_sources", [])
    market_used = fr.get("market_context_used", False)
    data_badge = "✅ Dự báo dựa trên dữ liệu thị trường thực tế" if market_used else "⚠️  Dự báo dựa trên kiến thức nền LLM (không có market data)"
    lines += ["──────────────────────────────────────────────────────────────",
              "  NGUỒN DỮ LIỆU & ĐỘ TIN CẬY",
              "──────────────────────────────────────────────────────────────",
              f"  {data_badge}"]
    if data_sources:
        lines.append("  Các nguồn được trích dẫn:")
        for ds in data_sources:
            lines.append(f"    [•] {ds}")
    lines.append("")

    if tokens:
        lines += ["──────────────────────────────────────────────────────────────",
                  "  THỐNG KÊ API TOKENS", "──────────────────────────────────────────────────────────────"]
        total = 0
        for node, count in tokens.items():
            lines.append(f"  {node:<20}: {count:>8,}")
            total += count
        lines.append(f"  {'TỔNG':<20}: {total:>8,}")
        lines.append("")

    lines += ["══════════════════════════════════════════════════════════════",
              "  Xuất bởi LitTrend AI — Multi-Agent Literary Intelligence",
              f"  {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC",
              "══════════════════════════════════════════════════════════════"]
    return "\n".join(lines)


def _build_quickchart_url(chart_config: dict) -> str:
    """Encode a Chart.js config as a QuickChart.io image URL."""
    config_str = json.dumps(chart_config, ensure_ascii=False)
    encoded = urllib.parse.quote(config_str)
    return f"https://quickchart.io/chart?w=480&h=260&bkg=white&c={encoded}"


def _build_radar_chart_url(sentiment: dict) -> str:
    """Build QuickChart radar chart URL for sentiment scores."""
    labels = ["Vui Vẻ", "Kịch Tính", "Nỗi Buồn", "Hy Vọng", "Sợ Hãi"]
    values = [
        round((sentiment.get("joy", 0) or 0) * 100),
        round((sentiment.get("tension", 0) or 0) * 100),
        round((sentiment.get("melancholy", 0) or 0) * 100),
        round((sentiment.get("hope", 0) or 0) * 100),
        round((sentiment.get("fear", 0) or 0) * 100),
    ]
    config = {
        "type": "radar",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": "Cảm xúc",
                "data": values,
                "backgroundColor": "rgba(0,212,255,0.18)",
                "borderColor": "#00d4ff",
                "borderWidth": 2,
                "pointBackgroundColor": "#9d50bb",
                "pointRadius": 4
            }]
        },
        "options": {
            "plugins": {"legend": {"display": False}},
            "scales": {"r": {"min": 0, "max": 100, "ticks": {"stepSize": 25}}}
        }
    }
    return _build_quickchart_url(config)


def _build_forecast_chart_url(scenarios: list) -> str:
    """Build QuickChart line chart URL for 5-year forecast scenarios."""
    years = ["Năm 1", "Năm 2", "Năm 3", "Năm 4", "Năm 5"]
    colors = {"Lạc Quan": "#10b981", "Cơ Sở": "#0ea5e9", "Bi Quan": "#f43f5e"}
    datasets = []
    for s in scenarios:
        proj = s.get("projections", [])
        if not proj:
            continue
        label = s.get("label", "?")
        color = next((v for k, v in colors.items() if k in label), "#9d50bb")
        datasets.append({
            "label": label,
            "data": proj[:5],
            "borderColor": color,
            "backgroundColor": color.replace("#", "rgba(") + ",0.08)",
            "borderWidth": 2,
            "fill": False,
            "tension": 0.4,
            "pointRadius": 4
        })
    config = {
        "type": "line",
        "data": {"labels": years, "datasets": datasets},
        "options": {
            "plugins": {"legend": {"position": "top"}},
            "scales": {
                "y": {"title": {"display": True, "text": "Tỷ VNĐ"}}
            }
        }
    }
    return _build_quickchart_url(config)


def _make_cover_svg(genre_val: str, ip_val, ip_pct: int, ip_color: str) -> str:
    year = datetime.now(timezone.utc).year
    return f"""<svg xmlns='http://www.w3.org/2000/svg' width='160' height='220' viewBox='0 0 160 220'>
  <defs>
    <linearGradient id='cg' x1='0' y1='0' x2='1' y2='1'>
      <stop offset='0%' stop-color='#0d1420'/><stop offset='100%' stop-color='#1e1b4b'/>
    </linearGradient>
    <linearGradient id='ag' x1='0' y1='0' x2='1' y2='0'>
      <stop offset='0%' stop-color='#00d4ff'/><stop offset='100%' stop-color='#9d50bb'/>
    </linearGradient>
  </defs>
  <rect width='160' height='220' rx='8' fill='url(#cg)'/>
  <rect x='0' y='0' width='160' height='4' rx='2' fill='url(#ag)'/>
  <text x='80' y='58' text-anchor='middle' font-family='Inter,sans-serif' font-size='36' fill='url(#ag)'>📖</text>
  <rect x='16' y='76' width='128' height='1' fill='rgba(255,255,255,0.1)'/>
  <text x='80' y='100' text-anchor='middle' font-family='Inter,sans-serif' font-size='11' font-weight='700' fill='#e2e8f0'>{genre_val[:18]}</text>
  <text x='80' y='118' text-anchor='middle' font-family='Inter,sans-serif' font-size='9' fill='#64748b'>PHÂN TÍCH THƯƠNG MẠI</text>
  <rect x='16' y='130' width='128' height='1' fill='rgba(255,255,255,0.08)'/>
  <text x='80' y='156' text-anchor='middle' font-family='Inter,sans-serif' font-size='28' font-weight='900' fill='{ip_color}'>{ip_val}</text>
  <text x='80' y='170' text-anchor='middle' font-family='Inter,sans-serif' font-size='8' fill='#64748b'>IP SCORE / 10</text>
  <rect x='20' y='182' width='120' height='8' rx='4' fill='rgba(255,255,255,0.08)'/>
  <rect x='20' y='182' width='{ip_pct}' height='8' rx='4' fill='url(#ag)'/>
  <text x='80' y='208' text-anchor='middle' font-family='Inter,sans-serif' font-size='7' fill='#475569'>LitTrend AI © {year}</text>
</svg>"""


def _build_html(run: dict, result: dict, tokens: dict, page_meta: dict | None = None) -> str:
    fr = result.get("forecast_result", {})
    ar = result.get("analysis_result", {})
    scenes = fr.get("scenarios", [])
    created = run.get("created_at", "")[:19].replace("T", " ")
    debate = result.get("debate_messages", [])

    sent = ar.get("sentiment_scores", {})
    # Normalize: sent is always a plain dict from JSON
    if not isinstance(sent, dict):
        sent = {k: getattr(sent, k, 0) for k in ["joy","tension","melancholy","hope","fear"]}

    sent_rows = ""
    for k, v in sent.items():
        label = {"joy": "Vui Vẻ 😊", "tension": "Kịch Tính ⚡", "melancholy": "Nỗi Buồn 😢",
                 "hope": "Hy Vọng 🌟", "fear": "Sợ Hãi 😱"}.get(k, k)
        pct = int((v or 0) * 100)
        color = "#00d4ff" if pct > 60 else "#9d50bb" if pct > 40 else "#64748b"
        sent_rows += f"""<tr>
            <td style="width:120px;font-weight:500">{label}</td>
            <td><div class="bar-bg"><div class="bar-fill" style="width:{pct}%;background:{color}"></div></div></td>
            <td style="text-align:right;font-weight:700;color:{color};width:50px">{v:.2f}</td>
        </tr>"""

    s_colors = {"Lạc Quan": "#10b981", "Cơ Sở": "#0ea5e9", "Bi Quan": "#f43f5e"}
    scenario_cards = ""
    for s in scenes:
        c = next((v for k, v in s_colors.items() if k in s.get("label", "")), "#9d50bb")
        proj = s.get("projections", [])
        max_val = max(proj) if proj else 1
        # Build inline bar chart for projections
        bars_html = ""
        years = ["N1", "N2", "N3", "N4", "N5"]
        for yi, (yr, pv) in enumerate(zip(years, proj)):
            pct = int(pv / max_val * 100) if max_val else 0
            bars_html += f"""<div style="display:flex;align-items:center;gap:6px;margin-bottom:3px">
              <span style="font-size:0.65rem;color:#64748b;width:18px">{yr}</span>
              <div style="flex:1;background:#f1f5f9;border-radius:3px;height:10px;overflow:hidden">
                <div style="width:{pct}%;height:100%;background:{c};border-radius:3px;transition:width 0.4s"></div>
              </div>
              <span style="font-size:0.68rem;font-weight:700;color:{c};width:36px;text-align:right">{pv:.1f}B</span>
            </div>"""
        scenario_cards += f"""<div class="sc" style="border-left:4px solid {c};border-top:2px solid {c}">
            <div style="font-size:0.65rem;font-weight:800;text-transform:uppercase;color:{c};margin-bottom:6px;letter-spacing:1px">{s.get('label', '?')}</div>
            <div style="font-size:0.9rem;font-weight:700;margin-bottom:4px;color:#0f172a">{s.get('revenue_potential', '—')}</div>
            <div style="font-size:0.72rem;color:#64748b;margin-bottom:8px">Độ tin cậy: <strong style="color:{c}">{int((s.get('confidence', 0)) * 100)}%</strong></div>
            <div style="margin-bottom:8px">{bars_html}</div>
            <div style="font-size:0.75rem;color:#64748b;border-top:1px solid #f1f5f9;padding-top:6px">{s.get('rationale', '')}</div>
        </div>"""

    findings_li = "".join(f"<li>{f}</li>" for f in fr.get("findings", []))
    recs_li = "".join(f"<li>{r}</li>" for r in fr.get("recommendations", []))
    works_html = "".join(f'<div class="work">📚 {w}</div>' for w in fr.get("suggested_works", []))
    themes_html = "".join(f'<span class="tag">{t}</span>' for t in ar.get("themes", []))

    debate_html = ""
    if debate:
        msgs = ""
        for msg in debate:
            ts = msg.get("timestamp", "")[:19].replace("T", " ")
            agent = msg.get("agent", "?")
            c = "#a78bfa" if "forecaster" in agent.lower() else "#2dd4bf"
            msgs += f"""<div style="border-left:3px solid {c};padding:8px 12px;margin-bottom:8px;background:#f8fafc;border-radius:4px">
                <div style="font-size:0.72rem;color:#64748b;margin-bottom:4px"><strong style="color:{c}">{agent}</strong> · Round {msg.get('round', '?')} · {ts}</div>
                <div style="font-size:0.82rem">{msg.get('content', '')}</div>
            </div>"""
        debate_html = f"""<div class="section"><div class="st">💬 Lịch sử Debate Agent ({len(debate)} tin nhắn)</div>{msgs}</div>"""

    # Sources section
    data_sources = fr.get("data_sources", [])
    market_used = fr.get("market_context_used", False)
    badge_color = "#10b981" if market_used else "#f59e0b"
    badge_icon = "✅" if market_used else "⚠️"
    badge_text = "Dự báo dựa trên dữ liệu thị trường thực tế" if market_used else "Dự báo dựa trên kiến thức nền LLM"
    sources_li = "".join(f"<li style='list-style:disc;margin-left:16px;font-size:0.79rem;color:#475569'>{ds}</li>" for ds in data_sources)
    sources_html = f"""
    <div class="section">
      <div class="st">📋 Nguồn Dữ liệu & Độ tin cậy</div>
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;padding:8px 12px;background:{'rgba(16,185,129,0.08)' if market_used else 'rgba(245,158,11,0.08)'};border-radius:6px;border-left:3px solid {badge_color}">
        <span style="font-size:1.1rem">{badge_icon}</span>
        <span style="font-size:0.82rem;font-weight:600;color:{badge_color}">{badge_text}</span>
      </div>
      {f'<div style="font-size:0.78rem;font-weight:600;color:#475569;margin-bottom:6px">Nguồn trích dẫn:</div><ul style="padding:0;margin:0">{sources_li}</ul>' if sources_li else ''}
    </div>"""

    token_rows = ""
    total_tok = 0
    for node, count in tokens.items():
        token_rows += f"<tr><td>{node}</td><td>{count:,}</td></tr>"
        total_tok += count
    if total_tok:
        token_rows += f"<tr style='font-weight:700;border-top:2px solid #e2e8f0'><td>TỔNG</td><td>{total_tok:,}</td></tr>"

    # ── Cover image: thực từ og:image → fallback về SVG ──
    genre_val = ar.get('genre', 'Novel')
    ip_val = fr.get('ip_score', 0)
    ip_pct = int(ip_val * 10) if ip_val else 0
    ip_color = '#10b981' if ip_val >= 8.5 else '#0ea5e9' if ip_val >= 7.0 else '#f59e0b'

    real_cover_url = (page_meta or {}).get("cover_image", "")
    page_title     = (page_meta or {}).get("title", "") or run.get("input_url", "").split("/")[-1]
    page_site      = (page_meta or {}).get("site_name", "") or ""
    page_desc      = (page_meta or {}).get("description", "")

    if real_cover_url:
        # Hiển thị ảnh bìa thực
        cover_html = f"""<img src="{real_cover_url}" alt="Bìa truyện"
          style="width:160px;height:220px;object-fit:cover;border-radius:8px;
                 box-shadow:0 8px 32px rgba(0,0,0,0.5);display:block;"
          onerror="this.style.display='none';document.getElementById('cover-fallback').style.display='block'" />
        <div id="cover-fallback" style="display:none">{_make_cover_svg(genre_val, ip_val, ip_pct, ip_color)}</div>"""
    else:
        cover_html = f"<div id='cover-fallback'>{_make_cover_svg(genre_val, ip_val, ip_pct, ip_color)}</div>"

    # ── QuickChart images ──
    radar_url    = _build_radar_chart_url(sent) if sent else ""
    forecast_url = _build_forecast_chart_url(scenes) if scenes else ""

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>LitTrend AI — Báo cáo {run.get('run_id','')[:8]}</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Inter',sans-serif;background:#f0f4f8;color:#1e293b;font-size:13px;line-height:1.6}}
.page{{max-width:960px;margin:0 auto;padding:32px 28px}}
.hdr{{background:linear-gradient(135deg,#020408 0%,#0d1420 60%,#1e1b4b 100%);color:#fff;border-radius:16px;padding:28px 32px;margin-bottom:20px;display:flex;align-items:flex-start;gap:24px}}
.hdr-cover{{flex-shrink:0;box-shadow:0 8px 32px rgba(0,0,0,0.5);border-radius:8px;overflow:hidden}}
.hdr-info{{flex:1}}
.brand{{display:flex;align-items:center;gap:10px;margin-bottom:14px}}
.logo{{width:32px;height:32px;background:linear-gradient(135deg,#00d4ff,#9d50bb);border-radius:8px;display:grid;place-items:center;font-size:16px;flex-shrink:0}}
.brand-name{{font-size:1.2rem;font-weight:900}}
.brand-name span{{background:linear-gradient(135deg,#00d4ff,#f010a0);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}}
.brand-sub{{font-size:0.58rem;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-top:1px}}
.meta{{display:grid;grid-template-columns:1fr 1fr;gap:5px;font-size:0.76rem;color:#94a3b8}}
.meta strong{{color:#e2e8f0}}
.kpi-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}}
.kpi{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,0.06)}}
.kpi.hl{{background:linear-gradient(135deg,rgba(0,212,255,0.06),rgba(157,80,187,0.06));border-color:rgba(0,212,255,0.25)}}
.kl{{font-size:0.6rem;text-transform:uppercase;letter-spacing:1px;color:#64748b;margin-bottom:4px}}
.kv{{font-size:1.25rem;font-weight:900;color:#0f172a}}
.kv.blue{{color:#0ea5e9}}.kv.green{{color:#10b981}}.kv.purple{{color:#9d50bb}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}}
.section{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:18px 20px;margin-bottom:16px;box-shadow:0 1px 4px rgba(0,0,0,0.05)}}
.st{{font-size:0.83rem;font-weight:700;color:#0f172a;margin-bottom:12px;padding-bottom:8px;border-bottom:2px solid #f1f5f9;display:flex;align-items:center;gap:6px}}
table{{width:100%;border-collapse:collapse}}
td{{padding:5px 6px;vertical-align:middle}}
.bar-bg{{background:#f1f5f9;border-radius:4px;height:9px;overflow:hidden}}
.bar-fill{{height:100%;border-radius:4px}}
.tag{{display:inline-block;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:20px;padding:2px 10px;font-size:0.72rem;margin:2px;color:#475569}}
.scenarios{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.sc{{background:#f8fafc;border-radius:10px;padding:14px}}
ul{{padding-left:0;list-style:none}}
li{{padding:8px 8px 8px 28px;border-radius:6px;margin-bottom:5px;position:relative;font-size:0.81rem;background:#f8fafc;border:1px solid #f1f5f9}}
.findings-list li::before{{content:'🔑';position:absolute;left:6px;font-size:0.85rem}}
.recs-list li::before{{content:'→';position:absolute;left:8px;color:#9d50bb;font-weight:700;font-size:1rem}}
.works{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
.work{{background:#f8fafc;border:1px solid #e2e8f0;border-left:3px solid #00d4ff;padding:8px 12px;border-radius:6px;font-size:0.81rem}}
.tok-table td{{font-size:0.77rem;border-bottom:1px solid #f1f5f9}}
.tok-table td:last-child{{text-align:right;font-family:monospace}}
.ip-gauge{{text-align:center;padding:10px 0}}
.ip-num{{font-size:2.4rem;font-weight:900;color:#0ea5e9;line-height:1}}
.footer{{text-align:center;font-size:0.68rem;color:#94a3b8;margin-top:24px;padding-top:14px;border-top:1px solid #e2e8f0}}
@media print{{
  .page{{padding:16px}}
  .section,.kpi{{break-inside:avoid;box-shadow:none}}
  body{{background:#fff}}
}}
</style>
</head>
<body>
<div class="page">
  <div class="hdr">
    <div class="hdr-cover">{cover_html}</div>
    <div class="hdr-info">
      <div class="brand">
        <div class="logo">📊</div>
        <div><div class="brand-name">LitTrend <span>AI</span></div><div class="brand-sub">Multi-Agent Literary Intelligence</div></div>
      </div>
      <div class="meta">
        <div>Mã phiên: <strong>{run.get('run_id','')[:8]}...</strong></div>
        <div>Thời gian: <strong>{created} UTC</strong></div>
        {'<div style="grid-column:span 2"><strong style="color:#e2e8f0;font-size:0.88rem">' + page_title[:80] + '</strong><br><span style="font-size:0.72rem;color:#64748b">' + page_site + '</span></div>' if page_title else ''}
        {'<div style="grid-column:span 2;font-size:0.75rem;color:#94a3b8;margin-top:4px">' + page_desc + '</div>' if page_desc else ''}
        <div style="grid-column:span 2">URL: <strong style="word-break:break-all">{run.get('input_url','—')}</strong></div>
      </div>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi"><div class="kl">Thể loại</div><div class="kv" style="font-size:0.95rem">{ar.get('genre','—')}</div></div>
    <div class="kpi hl"><div class="kl">Điểm IP</div><div class="kv blue">{fr.get('ip_score','—')}<small style="font-size:0.65rem;color:#64748b">/10</small></div></div>
    <div class="kpi"><div class="kl">Market Fit</div><div class="kv purple" style="font-size:0.82rem">{fr.get('market_fit','—')}</div></div>
    <div class="kpi"><div class="kl">YoY Growth</div><div class="kv green">+{fr.get('yoy_growth_estimate','—')}%</div></div>
  </div>

  <div class="section">
    <div class="st">😊 Phân tích Cảm xúc</div>
    <div style="display:flex;gap:20px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:200px">
        <table>{sent_rows}</table>
        {'<div style="margin-top:10px;font-size:0.82rem"><strong>Phong cách:</strong> ' + ar.get('writing_style','') + '</div>' if ar.get('writing_style') else ''}
        {'<div style="margin-top:8px">' + themes_html + '</div>' if themes_html else ''}
      </div>
      {('<img src="' + radar_url + '" alt="Biểu đồ cảm xúc radar" style="width:240px;height:170px;object-fit:contain;border-radius:8px;border:1px solid #f1f5f9" loading="lazy">') if radar_url else ''}
    </div>
  </div>

  <div class="section">
    <div class="st">🔮 Dự báo Thị trường — 3 Kịch bản (5 năm)</div>
    {('<img src="' + forecast_url + '" alt="Biểu đồ dự báo 5 năm" style="width:100%;max-width:560px;height:auto;border-radius:8px;border:1px solid #e2e8f0;margin-bottom:14px;display:block" loading="lazy">') if forecast_url else ''}
    <div class="scenarios">{scenario_cards}</div>
  </div>

  <div class="section">
    <div class="st">🔑 Phát hiện Chính</div>
    <ul class="findings-list">{findings_li}</ul>
  </div>

  <div class="section">
    <div class="st">🎯 Đề xuất Chiến lược</div>
    <ul class="recs-list">{recs_li}</ul>
  </div>

  {'<div class="section"><div class="st">📚 Tác phẩm Gợi ý</div><div class="works">' + works_html + '</div></div>' if works_html else ''}

  {debate_html}

  {sources_html}

  {'<div class="section"><div class="st">⚙️ Thống kê API Tokens</div><table class="tok-table">' + token_rows + '</table></div>' if token_rows else ''}

  <div class="footer">
    Xuất bởi LitTrend AI — Multi-Agent Literary Intelligence<br>
    {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC
  </div>
</div>
</body>
</html>"""


@router.get("/runs/{run_id}/report", response_class=HTMLResponse)
async def get_run_report_html(run_id: str):
    """Serve a printable HTML report for a run (Ctrl+P → Save as PDF)."""
    run = await run_store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    result_json = run.get("result_json")
    if not result_json:
        raise HTTPException(status_code=422, detail="Run has no result yet")
    result = json.loads(result_json)
    tokens = _get_token_counts_sync(run_id)
    # Fetch real cover image and page metadata from the source URL
    input_url = run.get("input_url", "")
    page_meta = {}
    if input_url:
        try:
            page_meta = await rag.fetch_page_metadata(input_url)
        except Exception:
            page_meta = {}
    html = _build_html(run, result, tokens, page_meta)
    return HTMLResponse(content=html)


@router.get("/runs/{run_id}/report.txt", response_class=PlainTextResponse)
async def get_run_report_txt(run_id: str):
    """Download a plain-text report for a run."""
    run = await run_store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    result_json = run.get("result_json")
    if not result_json:
        raise HTTPException(status_code=422, detail="Run has no result yet")
    result = json.loads(result_json)
    tokens = _get_token_counts_sync(run_id)
    txt = _build_txt(run, result, tokens)
    return PlainTextResponse(
        content=txt,
        headers={"Content-Disposition": f'attachment; filename="littrend-report-{run_id[:8]}.txt"'}
    )


@router.get("/runs/latest/report", response_class=HTMLResponse)
async def get_latest_report_html():
    """Serve HTML report for the most recent completed run."""
    runs = await run_store.list_runs()
    done = [r for r in runs if r.get("status") == "done"]
    if not done:
        raise HTTPException(status_code=404, detail="No completed runs found")
    return await get_run_report_html(done[0]["run_id"])


@router.get("/runs/latest/report.txt", response_class=PlainTextResponse)
async def get_latest_report_txt():
    """Download TXT report for the most recent completed run."""
    runs = await run_store.list_runs()
    done = [r for r in runs if r.get("status") == "done"]
    if not done:
        raise HTTPException(status_code=404, detail="No completed runs found")
    return await get_run_report_txt(done[0]["run_id"])
