# -*- coding: utf-8 -*-
"""Generate 12 annotated Web App UI mockups for FitCore Gym & Fitness.

Uses an inline DOM-based collision-free callout layout engine executed inside
headless Chrome so EVERY numbered badge and leader line anchors accurately to
its real UI element (`data-pin`) and crosses ZERO text nodes (`collisions == 0`).
"""
import html
import re
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
HTML_DIR = ROOT / "assets" / "html_tmp"
OUT_DIR = ROOT / "assets" / "mockups"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

HTML_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

MENU_ITEMS = [
    ("home", "Trang chủ", "⌂"),
    ("packages", "Gói tập", "◆"),
    ("members", "Hội viên", "◉"),
    ("billing", "Đăng ký & Thu phí", "▣"),
    ("checkin", "Check-in / Điểm danh", "✓"),
    ("requests", "Gia hạn / Bảo lưu / Lớp", "↺"),
    ("violations", "Quản lý vi phạm", "⚠"),
    ("search", "Tra cứu", "⌕"),
    ("reports", "Thống kê, Báo cáo", "▤"),
    ("rbac", "Tài khoản & Phân quyền", "⛨"),
    ("classes", "Lớp học & HLV", "▦"),
]

CALLOUT_JS = r"""
(function() {
  const W = 1440, H = 860;
  const svg = document.getElementById('callout-overlay');
  const SVG_NS = 'http://www.w3.org/2000/svg';

  function mk(tag, attrs) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    return el;
  }

  // 1. Collect bounding boxes of ALL visible text nodes (outside svg/script)
  const textRects = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
      const p = node.parentElement;
      if (!p) return NodeFilter.FILTER_REJECT;
      const tag = p.tagName.toLowerCase();
      if (tag === 'script' || tag === 'style' || p.closest('svg')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }
  });
  let tn;
  while ((tn = walker.nextNode())) {
    const range = document.createRange();
    range.selectNodeContents(tn);
    const rects = range.getClientRects();
    for (const r of rects) {
      if (r.width > 1 && r.height > 1) {
        const pad = 3.5;
        textRects.push({
          l: r.left - pad,
          t: r.top - pad,
          r: r.right + pad,
          b: r.bottom + pad
        });
      }
    }
  }
  // Also protect SVG bar-chart text labels inside the app window (not the overlay)
  for (const st of document.querySelectorAll('.window svg text')) {
    const r = st.getBoundingClientRect();
    if (r.width > 1 && r.height > 1) {
      textRects.push({ l: r.left - 3.5, t: r.top - 3.5, r: r.right + 3.5, b: r.bottom + 3.5 });
    }
  }
  // Protect progress bars and bar-chart fills so leader lines do not cross colored bars
  for (const bar of document.querySelectorAll('.window div[style*="height:18px"], .window svg rect')) {
    const r = bar.getBoundingClientRect();
    if (r.width > 1 && r.height > 1) {
      textRects.push({ l: r.left - 2.5, t: r.top - 2.5, r: r.right + 2.5, b: r.bottom + 2.5 });
    }
  }
  // Protect sidebar icons and avatars from getting crossed
  for (const ic of document.querySelectorAll('.ico, .avatar, .brand-logo')) {
    const r = ic.getBoundingClientRect();
    if (r.width > 1 && r.height > 1) {
      textRects.push({ l: r.left - 2.5, t: r.top - 2.5, r: r.right + 2.5, b: r.bottom + 2.5 });
    }
  }

  function pointInRect(x, y, rc) {
    return x >= rc.l && x <= rc.r && y >= rc.t && y <= rc.b;
  }

  function circleHitsRect(cx, cy, rad, rc) {
    const nx = Math.max(rc.l, Math.min(cx, rc.r));
    const ny = Math.max(rc.t, Math.min(cy, rc.b));
    const dx = cx - nx, dy = cy - ny;
    return (dx * dx + dy * dy) < (rad * rad);
  }

  // Exact Liang-Barsky segment vs axis-aligned rectangle intersection
  function segHitsRect(x1, y1, x2, y2, rc) {
    let t0 = 0, t1 = 1;
    const dx = x2 - x1, dy = y2 - y1;
    const p = [-dx, dx, -dy, dy];
    const q = [x1 - rc.l, rc.r - x1, y1 - rc.t, rc.b - y1];
    for (let i = 0; i < 4; i++) {
      if (Math.abs(p[i]) < 1e-9) {
        if (q[i] < 0) return false;
      } else {
        const t = q[i] / p[i];
        if (p[i] < 0) {
          if (t > t1) return false;
          if (t > t0) t0 = t;
        } else {
          if (t < t0) return false;
          if (t < t1) t1 = t;
        }
      }
    }
    return t0 <= t1;
  }

  function segDistToPoint(x1, y1, x2, y2, px, py) {
    const dx = x2 - x1, dy = y2 - y1;
    const l2 = dx * dx + dy * dy;
    if (l2 < 1e-9) return Math.hypot(px - x1, py - y1);
    const t = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / l2));
    return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
  }

  function segsIntersect(a, b, c, d, e, f, g, h) {
    function ccw(p1x, p1y, p2x, p2y, p3x, p3y) {
      return (p3y - p1y) * (p2x - p1x) > (p2y - p1y) * (p3x - p1x);
    }
    return ccw(a, b, e, f, g, h) !== ccw(c, d, e, f, g, h) &&
           ccw(a, b, c, d, e, f) !== ccw(a, b, c, d, g, h);
  }

  const placed = []; // {num, lx, ly, tx, ty, r}

  function countTextHits(lx, ly, tx, ty, rBadge) {
    let hits = 0;
    for (const rc of textRects) {
      if (circleHitsRect(lx, ly, rBadge + 1.5, rc)) hits++;
      if (circleHitsRect(tx, ty, 4.2, rc)) hits++;
      if (segHitsRect(lx, ly, tx, ty, rc)) hits++;
    }
    return hits;
  }

  function countOtherHits(lx, ly, tx, ty, rBadge) {
    let hits = 0;
    for (const p of placed) {
      if (Math.hypot(lx - p.lx, ly - p.ly) < (rBadge + p.r + 5)) hits++;
      if (segDistToPoint(p.lx, p.ly, p.tx, p.ty, lx, ly) < (rBadge + 4)) hits++;
      if (segDistToPoint(lx, ly, tx, ty, p.lx, p.ly) < (p.r + 4)) hits++;
      if (segsIntersect(lx, ly, tx, ty, p.lx, p.ly, p.tx, p.ty)) hits++;
    }
    return hits;
  }

  function insideCanvas(lx, ly, rBadge) {
    const m = rBadge + 4;
    return lx >= m && lx <= (W - m) && ly >= m && ly <= (H - m);
  }

  function getAnchor(rc, side, frac) {
    if (side === 'right')  return [rc.right, rc.top + rc.height * frac];
    if (side === 'left')   return [rc.left,  rc.top + rc.height * frac];
    if (side === 'top')    return [rc.left + rc.width * frac, rc.top];
    if (side === 'bottom') return [rc.left + rc.width * frac, rc.bottom];
    return [rc.right, rc.top + rc.height * 0.5];
  }

  function buildCandidates(el, prefer) {
    const rc = el.getBoundingClientRect();
    const order = [];
    const prefList = (prefer || 'right,top,bottom,left').split(',').map(s => s.trim()).filter(Boolean);
    for (const s of prefList) if (!order.includes(s)) order.push(s);
    for (const s of ['right', 'top', 'bottom', 'left']) if (!order.includes(s)) order.push(s);

    const fracs = [0.5, 0.25, 0.75, 0.14, 0.86, 0.06, 0.94, 0.38, 0.62];
    const cands = [];

    // Tier 1: Clean straight outer-margin leaders (r=12)
    for (const side of order) {
      for (const f of fracs) {
        const [tx, ty] = getAnchor(rc, side, f);
        for (const off of [0, -18, 18, -36, 36, -54, 54]) {
          let lx = tx, ly = ty;
          if (side === 'right')  { lx = 1408; ly = ty + off; }
          if (side === 'left')   { lx = 32;   ly = ty + off; }
          if (side === 'top')    { lx = tx + off; ly = 26; }
          if (side === 'bottom') { lx = tx + off; ly = 834; }
          if (insideCanvas(lx, ly, 12)) {
            cands.push({ tier: 1, lx, ly, tx, ty, r: 12 });
          }
        }
      }
    }

    // Tier 2: Short clean whitespace-gap leaders (14px..36px stem, r=10.5)
    for (const dist of [16, 20, 26, 34, 44]) {
      for (const side of order) {
        for (const f of [0.92, 0.8, 0.5, 0.2, 0.08, 0.65, 0.35]) {
          const [tx, ty] = getAnchor(rc, side, f);
          let lx = tx, ly = ty;
          if (side === 'right')  lx = tx + dist;
          if (side === 'left')   lx = tx - dist;
          if (side === 'top')    ly = ty - dist;
          if (side === 'bottom') ly = ty + dist;
          if (insideCanvas(lx, ly, 10.5)) {
            cands.push({ tier: 2, lx, ly, tx, ty, r: 10.5 });
          }
        }
      }
      // 45-degree corner diagonals
      const corners = [
        [rc.right, rc.top, 1, -1],
        [rc.left, rc.top, -1, -1],
        [rc.right, rc.bottom, 1, 1],
        [rc.left, rc.bottom, -1, 1],
      ];
      for (const [cx, cy, sx, sy] of corners) {
        const d = dist * 0.72;
        const lx = cx + sx * d, ly = cy + sy * d;
        if (insideCanvas(lx, ly, 10.5)) {
          cands.push({ tier: 2, lx, ly, tx: cx, ty: cy, r: 10.5 });
        }
      }
    }

    // Tier 3: Border-flush / empty internal corner badge (r=10, short 6px tick or direct dot)
    for (const side of order) {
      for (const f of [0.96, 0.88, 0.04, 0.12, 0.5, 0.72, 0.28]) {
        const [tx, ty] = getAnchor(rc, side, f);
        for (const inset of [0, 12, -12, 24, -24]) {
          let lx = tx, ly = ty;
          if (side === 'right')  lx = tx + inset;
          if (side === 'left')   lx = tx - inset;
          if (side === 'top')    ly = ty - inset;
          if (side === 'bottom') ly = ty + inset;
          if (insideCanvas(lx, ly, 10)) {
            cands.push({ tier: 3, lx, ly, tx, ty, r: 10 });
          }
        }
      }
    }

    // Tier 4: Fine scan inside the right/bottom empty padding of the target box
    if (rc.width > 60 && rc.height > 26) {
      for (let gx = rc.right - 14; gx >= rc.left + 14; gx -= 22) {
        for (let gy = rc.bottom - 13; gy >= rc.top + 13; gy -= 18) {
          cands.push({ tier: 4, lx: gx, ly: gy, tx: gx, ty: gy, r: 10 });
        }
      }
    }

    return cands;
  }

  // Sort pins so outer/prefer-edge pins claim clean margin slots first
  const pinEls = Array.from(document.querySelectorAll('[data-pin]'))
    .sort((a, b) => Number(a.dataset.pin) - Number(b.dataset.pin));

  // First pass: check outer-margin clear matches for all pins cleanly; then interior
  let collisions = 0;
  const details = [];

  for (const el of pinEls) {
    const num = Number(el.dataset.pin);
    const prefer = el.dataset.prefer || '';
    const cands = buildCandidates(el, prefer);

    let chosen = null;
    for (const c of cands) {
      const th = countTextHits(c.lx, c.ly, c.tx, c.ty, c.r);
      const oh = countOtherHits(c.lx, c.ly, c.tx, c.ty, c.r);
      if (th === 0 && oh === 0) {
        chosen = c;
        break;
      }
    }
    if (!chosen) {
      // Fallback: pick minimal collision candidate and record collision
      let bestScore = Infinity;
      for (const c of cands) {
        const th = countTextHits(c.lx, c.ly, c.tx, c.ty, c.r);
        const oh = countOtherHits(c.lx, c.ly, c.tx, c.ty, c.r);
        const score = th * 100 + oh * 20 + c.tier;
        if (score < bestScore) { bestScore = score; chosen = c; }
      }
      collisions++;
      details.push({ num, reason: 'collision', bestScore });
    } else {
      details.push({ num, tier: chosen.tier });
    }
    placed.push({ num, ...chosen });
  }

  // Render SVG overlay cleanly (white halo under dark leader lines & badges)
  for (const p of placed) {
    const dist = Math.hypot(p.lx - p.tx, p.ly - p.ty);
    if (dist > 3) {
      svg.appendChild(mk('line', {
        x1: p.lx.toFixed(1), y1: p.ly.toFixed(1),
        x2: p.tx.toFixed(1), y2: p.ty.toFixed(1),
        stroke: '#ffffff', 'stroke-width': 3.4, 'stroke-linecap': 'round'
      }));
      svg.appendChild(mk('line', {
        x1: p.lx.toFixed(1), y1: p.ly.toFixed(1),
        x2: p.tx.toFixed(1), y2: p.ty.toFixed(1),
        stroke: '#0f172a', 'stroke-width': 1.6, 'stroke-linecap': 'round'
      }));
      svg.appendChild(mk('circle', {
        cx: p.tx.toFixed(1), cy: p.ty.toFixed(1), r: 3.8,
        fill: '#059669', stroke: '#ffffff', 'stroke-width': 1.4
      }));
    }
  }
  for (const p of placed) {
    svg.appendChild(mk('circle', {
      cx: p.lx.toFixed(1), cy: p.ly.toFixed(1), r: (p.r + 1.4).toFixed(1),
      fill: 'none', stroke: '#ffffff', 'stroke-width': 2.0
    }));
    svg.appendChild(mk('circle', {
      cx: p.lx.toFixed(1), cy: p.ly.toFixed(1), r: p.r.toFixed(1),
      fill: '#012d1d', stroke: '#10b981', 'stroke-width': 1.8
    }));
    const t = mk('text', {
      x: p.lx.toFixed(1), y: p.ly.toFixed(1),
      'text-anchor': 'middle', 'dominant-baseline': 'central',
      'font-size': p.r >= 11.5 ? 11.5 : 10,
      'font-weight': 700, fill: '#ffffff',
      'font-family': 'Segoe UI, Arial, sans-serif'
    });
    t.textContent = String(p.num);
    svg.appendChild(t);
  }

  svg.setAttribute('data-placed', String(placed.length));
  svg.setAttribute('data-collisions', String(collisions));
  svg.setAttribute('data-details', JSON.stringify(details));
})();
"""


def esc(s: str) -> str:
    return html.escape(str(s))


def render_mockup(
    name: str,
    active_key: str,
    page_title: str,
    subtitle: str,
    body_html: str,
    expected_pins: int,
    user_name="Nguyễn Minh Quản",
    user_role="Quản lý phòng tập",
    is_login=False,
    sidebar_pin=False,
    date_pin=None,
    live_pin=None,
):
    W, H = 1440, 860
    sidebar_html = ""
    if not is_login:
        items_html = []
        for k, lbl, ico in MENU_ITEMS:
            cls = "nav-item active" if k == active_key else "nav-item"
            items_html.append(f'<div class="{cls}"><span class="ico">{ico}</span><span>{esc(lbl)}</span></div>')
        sp_attr = ' data-pin="1" data-prefer="left"' if sidebar_pin else ""
        sidebar_html = f"""
        <aside class="sidebar"{sp_attr}>
          <div class="brand">
            <div class="brand-logo">FC</div>
            <div>
              <div class="brand-name">FitCore Gym</div>
              <div class="brand-sub">Management System</div>
            </div>
          </div>
          <div class="nav-label">ĐIỀU HƯỚNG CHÍNH</div>
          <nav>{''.join(items_html)}</nav>
          <div class="sidebar-foot">
            <div class="avatar">{esc(user_name[:2].upper())}</div>
            <div>
              <div class="u-name">{esc(user_name)}</div>
              <div class="u-role">{esc(user_role)}</div>
            </div>
          </div>
        </aside>"""

    date_attr = f' data-pin="{date_pin}" data-prefer="top"' if date_pin else ""
    live_attr = f' data-pin="{live_pin}" data-prefer="right,top"' if live_pin else ""

    main_html = body_html if is_login else f"""
      <div class="main">
        <header class="topbar">
          <div>
            <div class="page-title">{esc(page_title)}</div>
            <div class="page-sub">{esc(subtitle)}</div>
          </div>
          <div class="top-actions">
            <span class="pill-date"{date_attr}>📅 Thứ Năm, 24/12/2026</span>
            <span class="badge-live"{live_attr}>● Hệ thống sẵn sàng</span>
          </div>
        </header>
        <section class="content">{body_html}</section>
      </div>"""

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {W}px; height: {H}px; overflow: hidden;
    background: #ffffff;
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
  }}
  .stage {{ position: relative; width: {W}px; height: {H}px; }}
  .window {{
    position: absolute; left: 68px; top: 56px; width: 1304px; height: 748px;
    border-radius: 12px; overflow: hidden;
    border: 1.5px solid #cbd5e1;
    box-shadow: 0 12px 32px rgba(1,45,29,0.12);
    background: #f6f9f7;
    display: flex; flex-direction: column;
  }}
  .win-chrome {{
    height: 30px; background: #012d1d; color: #d1fae5;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 14px; font-size: 11px; flex-shrink: 0;
  }}
  .dots {{ display: flex; gap: 6px; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; }}
  .dot.r {{ background: #ef4444; }} .dot.y {{ background: #f59e0b; }} .dot.g {{ background: #10b981; }}
  .app-body {{ flex: 1; display: flex; overflow: hidden; }}
  .sidebar {{
    width: 220px; background: #012d1d; color: #e2e8f0;
    display: flex; flex-direction: column; padding: 14px 10px; flex-shrink: 0;
  }}
  .brand {{ display: flex; align-items: center; gap: 10px; padding: 4px 8px 14px; border-bottom: 1px solid rgba(255,255,255,0.12); }}
  .brand-logo {{
    width: 36px; height: 36px; border-radius: 9px; background: #10b981; color: #012d1d;
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 14px;
  }}
  .brand-name {{ font-size: 14.5px; font-weight: 700; color: #ffffff; }}
  .brand-sub {{ font-size: 10px; color: #a7f3d0; }}
  .nav-label {{ font-size: 9.5px; font-weight: 700; color: #6ee7b7; letter-spacing: 0.6px; margin: 12px 10px 6px; }}
  nav {{ display: flex; flex-direction: column; gap: 3px; flex: 1; }}
  .nav-item {{
    display: flex; align-items: center; gap: 9px; padding: 8px 10px; border-radius: 7px;
    font-size: 11.8px; color: #d1fae5; border-left: 3px solid transparent;
  }}
  .nav-item .ico {{ width: 16px; text-align: center; font-size: 12px; opacity: 0.9; }}
  .nav-item.active {{ background: #065f46; color: #ffffff; font-weight: 700; border-left-color: #10b981; }}
  .sidebar-foot {{
    display: flex; align-items: center; gap: 9px; padding: 10px 8px 2px;
    border-top: 1px solid rgba(255,255,255,0.12);
  }}
  .avatar {{
    width: 32px; height: 32px; border-radius: 50%; background: #059669; color: #fff;
    display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700;
  }}
  .u-name {{ font-size: 11.5px; font-weight: 700; color: #fff; }}
  .u-role {{ font-size: 9.8px; color: #a7f3d0; }}
  .main {{ flex: 1; display: flex; flex-direction: column; overflow: hidden; }}
  .topbar {{
    height: 62px; background: #ffffff; border-bottom: 1px solid #e2e8f0;
    padding: 0 22px; display: flex; align-items: center; justify-content: space-between; flex-shrink: 0;
  }}
  .page-title {{ font-size: 18px; font-weight: 700; color: #012d1d; }}
  .page-sub {{ font-size: 11.2px; color: #64748b; margin-top: 1px; }}
  .top-actions {{ display: flex; gap: 10px; align-items: center; }}
  .pill-date {{ font-size: 11px; color: #334155; background: #f1f5f9; padding: 5px 10px; border-radius: 20px; border: 1px solid #e2e8f0; }}
  .badge-live {{ font-size: 11px; font-weight: 600; color: #047857; background: #e8f5ee; padding: 5px 10px; border-radius: 20px; border: 1px solid #a7f3d0; }}
  .content {{ flex: 1; padding: 16px 20px; display: flex; flex-direction: column; gap: 16px; overflow: hidden; }}
  .row {{ display: flex; gap: 16px; }}
  .card {{
    background: #ffffff; border: 1px solid #dce5df; border-radius: 10px;
    padding: 14px 16px; box-shadow: 0 1px 3px rgba(15,23,42,0.04);
  }}
  .card-title {{ font-size: 12.8px; font-weight: 700; color: #012d1d; margin-bottom: 9px; display: flex; justify-content: space-between; align-items: center; }}
  .kpi {{ flex: 1; padding: 12px 14px; border-left: 4px solid #059669; }}
  .kpi.blue {{ border-left-color: #1F4E79; }}
  .kpi.amber {{ border-left-color: #d97706; }}
  .kpi.red {{ border-left-color: #dc2626; }}
  .kpi-lbl {{ font-size: 10.8px; color: #64748b; font-weight: 600; }}
  .kpi-val {{ font-size: 20px; font-weight: 800; color: #012d1d; margin: 4px 0 2px; }}
  .kpi-sub {{ font-size: 10.2px; color: #059669; font-weight: 600; }}
  .kpi-sub.warn {{ color: #b45309; }}
  .btn {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 7px 13px; border-radius: 7px; font-size: 11.4px; font-weight: 700;
    background: #059669; color: #ffffff; border: 1px solid #047857;
  }}
  .btn.sec {{ background: #ffffff; color: #012d1d; border: 1px solid #cbd5e1; }}
  .btn.navy {{ background: #1F4E79; border-color: #163a5a; }}
  .btn.danger {{ background: #fee2e2; color: #b91c1c; border-color: #fca5a5; }}
  .btn.amber {{ background: #fef3c7; color: #92400e; border-color: #fcd34d; }}
  .input, .select {{
    height: 33px; padding: 0 10px; border: 1px solid #cbd5e1; border-radius: 6px;
    background: #ffffff; font-size: 11.4px; color: #0f172a; display: flex; align-items: center;
  }}
  .lbl {{ font-size: 10.5px; font-weight: 700; color: #334155; margin-bottom: 4px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 11px; }}
  th {{
    background: #e8f5ee; color: #012d1d; font-weight: 700; text-align: left;
    padding: 7px 9px; border-bottom: 1.5px solid #a7f3d0; font-size: 10.6px;
  }}
  td {{ padding: 6.5px 9px; border-bottom: 1px solid #eef2ef; color: #1e293b; }}
  tr:nth-child(even) td {{ background: #fafcfb; }}
  .badge {{
    display: inline-block; padding: 2.5px 8px; border-radius: 12px; font-size: 9.8px; font-weight: 700;
  }}
  .b-green {{ background: #d1fae5; color: #065f46; }}
  .b-amber {{ background: #fef3c7; color: #92400e; }}
  .b-red {{ background: #fee2e2; color: #991b1b; }}
  .b-blue {{ background: #dbeafe; color: #1e40af; }}
  .b-gray {{ background: #e2e8f0; color: #334155; }}
  .tabs {{ display: flex; gap: 6px; border-bottom: 2px solid #e2e8f0; padding-bottom: 0; }}
  .tab {{
    padding: 8px 14px; font-size: 11.5px; font-weight: 600; color: #64748b;
    border-bottom: 2.5px solid transparent; margin-bottom: -2px;
  }}
  .tab.active {{ color: #059669; border-bottom-color: #059669; font-weight: 700; }}
  .overlay {{ position: absolute; inset: 0; pointer-events: none; }}
</style>
</head>
<body>
<div class="stage">
  <div class="window">
    <div class="win-chrome">
      <div class="dots"><div class="dot r"></div><div class="dot y"></div><div class="dot g"></div></div>
      <div>FitCore Gym &amp; Fitness — Hệ thống Quản lý Phòng Gym (Thiết kế Giao diện Mẫu)</div>
      <div>v1.0 • Thiết kế PTTK HTTT</div>
    </div>
    <div class="app-body">
      {sidebar_html}
      {main_html}
    </div>
  </div>
  <svg id="callout-overlay" class="overlay" viewBox="0 0 {W} {H}" width="{W}" height="{H}"></svg>
</div>
<script>{CALLOUT_JS}</script>
</body>
</html>"""

    html_path = HTML_DIR / f"{name}.html"
    png_path = OUT_DIR / f"{name}.png"
    html_path.write_text(doc, encoding="utf-8")
    url = "file:///" + str(html_path).replace("\\", "/")

    # 1. Dump DOM (with identical --hide-scrollbars viewport) to verify ZERO collisions
    dump_cmd = [
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        f"--window-size={W},{H}", "--dump-dom", url,
    ]
    dres = subprocess.run(dump_cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=60)
    m_pl = re.search(r'data-placed="(\d+)"', dres.stdout)
    m_co = re.search(r'data-collisions="(\d+)"', dres.stdout)
    m_dt = re.search(r'data-details="([^"]*)"', dres.stdout)
    m_svg = re.search(r'<svg id="callout-overlay".*?</svg>', dres.stdout, re.S)
    placed_n = int(m_pl.group(1)) if m_pl else -1
    coll_n = int(m_co.group(1)) if m_co else -1
    details = html.unescape(m_dt.group(1)) if m_dt else ""
    if placed_n != expected_pins or not m_svg:
        raise RuntimeError(f"{name}: expected {expected_pins} pins, placed {placed_n}. DOM details: {details}")

    # Freeze exact audited SVG into HTML so screenshot matches collision audit 1:1
    frozen_doc = doc.replace(
        f'<svg id="callout-overlay" class="overlay" viewBox="0 0 {W} {H}" width="{W}" height="{H}"></svg>',
        m_svg.group(0),
    ).replace(f"<script>{CALLOUT_JS}</script>", "")
    html_path.write_text(frozen_doc, encoding="utf-8")

    # 2. Capture crisp 2x PNG screenshot of the frozen audited HTML
    shot_cmd = [
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=2", f"--window-size={W},{H}",
        f"--screenshot={png_path}", url,
    ]
    sres = subprocess.run(shot_cmd, capture_output=True, text=True, timeout=60)
    if sres.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Failed rendering {name}: {sres.stderr}")
    return png_path, coll_n, details


# ============================================================
# 1. DANG NHAP (2.5.1)
# ============================================================
def ui_1_login():
    body = """
    <div style="flex:1; display:flex; width:100%;">
      <div style="flex:1.1; background:linear-gradient(135deg,#012d1d 0%,#065f46 65%,#059669 100%); color:#fff; padding:64px 56px; display:flex; flex-direction:column; justify-content:space-between;">
        <div>
          <div style="display:flex; align-items:center; gap:14px; margin-bottom:48px;">
            <div style="width:52px;height:52px;border-radius:14px;background:#10b981;color:#012d1d;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:20px;">FC</div>
            <div>
              <div style="font-size:24px;font-weight:800;">FitCore Gym &amp; Fitness</div>
              <div style="font-size:13px;color:#a7f3d0;">Hệ thống Quản lý Hội viên, Gói tập &amp; Lớp học</div>
            </div>
          </div>
          <div style="font-size:32px;font-weight:800;line-height:1.25;margin-bottom:18px;">Vận hành phòng tập hiện đại,<br/>chính xác và dễ dùng</div>
          <div style="font-size:14px;color:#d1fae5;line-height:1.7;max-width:440px;">
            Hỗ trợ đồng bộ 4 vai trò: Chủ phòng/Quản lý, Nhân viên Lễ tân, Huấn luyện viên (PT/Lớp nhóm) và Hội viên trên cùng một cơ sở dữ liệu tập trung.
          </div>
        </div>
        <div style="display:flex; gap:18px;">
          <div style="background:rgba(255,255,255,0.1);padding:14px 18px;border-radius:10px;border:1px solid rgba(255,255,255,0.15);">
            <div style="font-size:20px;font-weight:800;">650+</div>
            <div style="font-size:11px;color:#a7f3d0;">Hội viên hoạt động</div>
          </div>
          <div style="background:rgba(255,255,255,0.1);padding:14px 18px;border-radius:10px;border:1px solid rgba(255,255,255,0.15);">
            <div style="font-size:20px;font-weight:800;">18 lớp</div>
            <div style="font-size:11px;color:#a7f3d0;">Mở mỗi ngày</div>
          </div>
          <div style="background:rgba(255,255,255,0.1);padding:14px 18px;border-radius:10px;border:1px solid rgba(255,255,255,0.15);">
            <div style="font-size:20px;font-weight:800;">QR 2s</div>
            <div style="font-size:11px;color:#a7f3d0;">Check-in nhanh</div>
          </div>
        </div>
      </div>
      <div style="flex:0.9; background:#f8faf9; display:flex; align-items:center; justify-content:center; padding:40px;">
        <div class="card" style="width:400px; padding:34px 32px; border-radius:14px;">
          <div style="font-size:22px;font-weight:800;color:#012d1d;margin-bottom:4px;">Đăng nhập hệ thống</div>
          <div style="font-size:12px;color:#64748b;margin-bottom:20px;">Vui lòng chọn cổng và nhập thông tin tài khoản</div>
          <div class="lbl">Cổng truy cập</div>
          <div data-pin="1" data-prefer="right" style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:16px;">
            <div style="padding:8px;border-radius:7px;background:#e8f5ee;border:1.8px solid #059669;font-size:11.5px;font-weight:700;color:#012d1d;text-align:center;">Quản lý / Lễ tân</div>
            <div style="padding:8px;border-radius:7px;background:#ffffff;border:1px solid #cbd5e1;font-size:11.5px;font-weight:600;color:#475569;text-align:center;">HLV / Hội viên</div>
          </div>
          <div class="lbl">Tên đăng nhập / Số điện thoại</div>
          <div data-pin="2" data-prefer="right" class="input" style="height:40px;margin-bottom:14px;border-color:#059669;">quanly.fitcore</div>
          <div class="lbl">Mật khẩu</div>
          <div data-pin="3" data-prefer="right" class="input" style="height:40px;margin-bottom:14px;justify-content:space-between;"><span>••••••••••••</span><span style="color:#64748b;">Hiện</span></div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;font-size:11.5px;">
            <label style="display:flex;align-items:center;gap:6px;color:#334155;"><span style="display:inline-block;width:14px;height:14px;border-radius:3px;background:#059669;color:#fff;text-align:center;line-height:14px;font-size:10px;">✓</span>Ghi nhớ đăng nhập</label>
            <span data-pin="4" data-prefer="right" style="color:#059669;font-weight:600;padding:2px 8px;margin-right:-8px;">Quên mật khẩu?</span>
          </div>
          <div data-pin="5" data-prefer="right" class="btn" style="width:100%;height:42px;justify-content:center;font-size:13.5px;">Đăng nhập vào hệ thống</div>
          <div data-pin="6" data-prefer="right,bottom" style="margin-top:16px;padding:10px;border-radius:7px;background:#f1f5f9;font-size:10.5px;color:#475569;text-align:center;">Bảo mật phân quyền RBAC 4 vai trò • Phiên làm việc tự động đăng xuất sau 30 phút không thao tác</div>
        </div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_1_dang_nhap", "", "", "", body, 6, is_login=True)


# ============================================================
# 2. TRANG CHU / DASHBOARD (2.5.2)
# ============================================================
def ui_2_dashboard():
    bars = [38, 52, 84, 70, 44, 58, 96, 100, 88, 62]
    hrs = ["6h", "7h", "8h", "10h", "12h", "14h", "17h", "18h", "19h", "20h"]
    bar_svg = []
    for i, b in enumerate(bars):
        bx = 16 + i * 54
        bh = int(b * 1.45)
        col = "#059669" if b >= 80 else "#6ee7b7"
        bar_svg.append(f'<rect x="{bx}" y="{162-bh}" width="32" height="{bh}" rx="4" fill="{col}"/>')
        bar_svg.append(f'<text x="{bx+16}" y="178" text-anchor="middle" font-size="10" fill="#475569">{hrs[i]}</text>')
    body = f"""
    <div class="row">
      <div data-pin="2" data-prefer="top" class="card kpi"><div class="kpi-lbl">DOANH THU THÁNG 12</div><div class="kpi-val">284.500.000đ</div><div class="kpi-sub">↑ 12,4% so với tháng trước</div></div>
      <div class="card kpi blue"><div class="kpi-lbl">HỘI VIÊN ĐANG HOẠT ĐỘNG</div><div class="kpi-val">648</div><div class="kpi-sub">42 đăng ký mới trong tháng</div></div>
      <div class="card kpi amber"><div class="kpi-lbl">CHECK-IN HÔM NAY</div><div class="kpi-val">187 lượt</div><div class="kpi-sub">48 hội viên đang tập trong phòng</div></div>
      <div class="card kpi red"><div class="kpi-lbl">GÓI SẮP HẾT HẠN (7 NGÀY)</div><div class="kpi-val">23 gói</div><div class="kpi-sub warn">Cần lễ tân nhắc gia hạn sớm</div></div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div data-pin="4" data-prefer="bottom,top" class="card" style="flex:1.25; display:flex; flex-direction:column;">
        <div class="card-title"><span>Lưu lượng Check-in theo khung giờ (Hôm nay)</span><span class="badge b-green">Giờ cao điểm: 17h–19h</span></div>
        <svg viewBox="0 0 560 190" style="width:100%; height:195px;">
          <line x1="8" y1="162" x2="552" y2="162" stroke="#cbd5e1" stroke-width="1"/>
          {''.join(bar_svg)}
        </svg>
        <div data-pin="6" data-prefer="top,bottom" style="margin-top:auto; display:flex; gap:10px; padding-top:10px; border-top:1px solid #eef2ef;">
          <div class="btn">✓ Check-in nhanh (QR)</div>
          <div class="btn navy">+ Đăng ký gói mới</div>
          <div class="btn sec">↺ Xử lý bảo lưu / gia hạn</div>
        </div>
      </div>
      <div data-pin="5" data-prefer="right" class="card" style="flex:1; display:flex; flex-direction:column;">
        <div class="card-title"><span>Lớp nhóm sắp diễn ra hôm nay</span><span class="badge b-blue">Studio A &amp; B</span></div>
        <table>
          <thead><tr><th>Giờ</th><th>Tên lớp</th><th>HLV</th><th>Sĩ số</th><th>TT</th></tr></thead>
          <tbody>
            <tr><td>17:30</td><td><b>Zumba Cardio</b></td><td>HLV Ngọc Ánh</td><td>24/25</td><td><span class="badge b-amber">Gần đầy</span></td></tr>
            <tr><td>18:00</td><td><b>Boxing Cơ bản</b></td><td>HLV Hoàng Nam</td><td>18/18</td><td><span class="badge b-red">Hàng chờ (3)</span></td></tr>
            <tr><td>18:30</td><td><b>Yoga Phục hồi</b></td><td>HLV Thanh Thảo</td><td>14/20</td><td><span class="badge b-green">Còn 6 chỗ</span></td></tr>
            <tr><td>19:30</td><td><b>Cycling Đốt mỡ</b></td><td>HLV Quốc Bảo</td><td>20/20</td><td><span class="badge b-red">Hàng chờ (2)</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <div class="card-title"><span>Cảnh báo cần xử lý ngay</span><span data-pin="7" data-prefer="right" style="font-size:11px;color:#059669;font-weight:600;padding:2px 8px;margin-right:-8px;">Xem tất cả →</span></div>
      <table>
        <thead><tr><th>Mã HV</th><th>Họ và tên</th><th>Gói tập</th><th>Nội dung cảnh báo</th><th>Hạn xử lý</th><th>Hành động</th></tr></thead>
        <tbody>
          <tr><td>HV0124</td><td>Trần Thị Mai Linh</td><td>Tự do 3 tháng</td><td>Còn <b>3 ngày</b> hết hạn — đủ điều kiện giảm 5% gia hạn sớm</td><td>27/12/2026</td><td><span class="badge b-green">Nhắc gia hạn</span></td></tr>
          <tr><td>HV0289</td><td>Lê Minh Khang</td><td>Combo Gym + Lớp</td><td>Tích lũy <b>3 lần hủy muộn</b> trong tháng 12 → tạm khóa đặt lớp 7 ngày</td><td>31/12/2026</td><td><span class="badge b-red">Đang tạm khóa</span></td></tr>
          <tr><td>HV0351</td><td>Phạm Hoàng Yến</td><td>PT 1-1 (24 buổi)</td><td>Đang <b>bảo lưu</b> (còn 5 ngày) — dự kiến quay lại 29/12/2026</td><td>29/12/2026</td><td><span class="badge b-amber">Bảo lưu</span></td></tr>
        </tbody>
      </table>
    </div>"""
    return render_mockup(
        "ui_2_5_2_trang_chu", "home",
        "Trang chủ Tổng quan", "Bảng điều khiển vận hành hàng ngày tại FitCore Gym & Fitness",
        body, 8, sidebar_pin=True, live_pin=3, date_pin=8,
    )


# ============================================================
# 3. QUAN LY GOI TAP (2.5.3)
# ============================================================
def ui_3_packages():
    body = """
    <div class="card" style="padding:11px 14px; display:flex; align-items:center; justify-content:space-between;">
      <div style="display:flex; gap:10px; align-items:center;">
        <div data-pin="1" data-prefer="top" class="input" style="width:240px;">⌕ Tìm tên gói hoặc mã gói...</div>
        <div data-pin="2" data-prefer="top" style="display:flex; gap:10px; align-items:center;">
          <div class="select" style="width:170px;">Loại gói: Tất cả ▾</div>
          <div class="select" style="width:165px;">Trạng thái: Đang bán ▾</div>
        </div>
      </div>
      <div data-pin="3" data-prefer="top,right" class="btn">+ Thêm gói tập mới</div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div data-pin="4" data-prefer="bottom" class="card" style="flex:1.65;">
        <div class="card-title"><span>Danh mục gói tập hiện hành (8 gói)</span><span class="badge b-green">Áp dụng toàn phòng</span></div>
        <table>
          <thead><tr><th>Mã</th><th>Tên gói tập</th><th>Phân loại</th><th>Giá bán</th><th>Thời hạn / Buổi</th><th>Bảo lưu tối đa</th><th>Trạng thái</th></tr></thead>
          <tbody>
            <tr><td>GT01</td><td><b>Basic 1 Tháng</b></td><td><span class="badge b-blue">Thời hạn</span></td><td>550.000đ</td><td>30 ngày</td><td>0 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT02</td><td><b>Standard 3 Tháng</b></td><td><span class="badge b-blue">Thời hạn</span></td><td>1.450.000đ</td><td>90 ngày</td><td>15 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT03</td><td><b>VIP All-Class 6 Tháng</b></td><td><span class="badge b-blue">Thời hạn</span></td><td>2.690.000đ</td><td>180 ngày</td><td>30 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT04</td><td><b>Annual Gold 12 Tháng</b></td><td><span class="badge b-blue">Thời hạn</span></td><td>4.890.000đ</td><td>365 ngày</td><td>45 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT05</td><td><b>Flex 10 Buổi</b></td><td><span class="badge b-amber">Theo buổi</span></td><td>690.000đ</td><td>10 buổi (hạn 60 ngày)</td><td>10 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT06</td><td><b>PT 1-1 Starter (12B)</b></td><td><span class="badge b-gray">PT 1-1</span></td><td>4.200.000đ</td><td>12 buổi (hạn 90 ngày)</td><td>20 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT07</td><td><b>PT 1-1 Pro (24B)</b></td><td><span class="badge b-gray">PT 1-1</span></td><td>7.680.000đ</td><td>24 buổi (hạn 150 ngày)</td><td>30 ngày</td><td><span class="badge b-green">Đang bán</span></td></tr>
            <tr><td>GT08</td><td><b>Hè Năng Động (Cũ)</b></td><td><span class="badge b-blue">Thời hạn</span></td><td>990.000đ</td><td>60 ngày</td><td>7 ngày</td><td><span class="badge b-red">Ngưng bán</span></td></tr>
          </tbody>
        </table>
      </div>
      <div data-pin="5" data-prefer="right" class="card" style="flex:0.85; display:flex; flex-direction:column; gap:10px;">
        <div class="card-title"><span>Chỉnh sửa nhanh: GT03</span><span class="badge b-green">Đang chọn</span></div>
        <div><div class="lbl">Tên gói tập</div><div class="input">VIP All-Class 6 Tháng</div></div>
        <div class="row">
          <div style="flex:1;"><div class="lbl">Loại gói</div><div class="select">Thời hạn ▾</div></div>
          <div style="flex:1;"><div class="lbl">Giá bán (VNĐ)</div><div class="input">2.690.000</div></div>
        </div>
        <div data-pin="6" data-prefer="right" class="row">
          <div style="flex:1;"><div class="lbl">Số ngày hiệu lực</div><div class="input">180 ngày</div></div>
          <div style="flex:1;"><div class="lbl">Số ngày bảo lưu tối đa</div><div class="input">30 ngày</div></div>
        </div>
        <div><div class="lbl">Quyền lợi đi kèm</div><div class="input" style="height:56px;align-items:flex-start;padding-top:7px;">Tập tự do không giới hạn + Tham gia toàn bộ lớp nhóm Zumba, Yoga, Boxing, Cycling + Tủ đồ miễn phí.</div></div>
        <div data-pin="7" data-prefer="right,bottom" style="display:flex; gap:8px; margin-top:auto;">
          <div class="btn" style="flex:1;justify-content:center;">Lưu thay đổi</div>
          <div class="btn danger">Ngưng bán</div>
        </div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_3_quan_ly_goi_tap", "packages", "Quản lý Gói tập", "Thiết lập gói theo thời hạn, theo số buổi, gói PT 1-1 và hạn mức bảo lưu", body, 7)


# ============================================================
# 4. QUAN LY HOI VIEN (2.5.4)
# ============================================================
def ui_4_members():
    body = """
    <div class="card" style="padding:11px 14px; display:flex; align-items:center; justify-content:space-between;">
      <div style="display:flex; gap:10px; align-items:center;">
        <div data-pin="1" data-prefer="top" class="input" style="width:280px;">⌕ Tìm theo mã HV, họ tên, số điện thoại...</div>
        <div data-pin="2" data-prefer="top" style="display:flex; gap:10px; align-items:center;">
          <div class="select" style="width:175px;">Trạng thái: Tất cả ▾</div>
          <div class="select" style="width:170px;">Loại gói: Có PT 1-1 ▾</div>
        </div>
      </div>
      <div data-pin="3" data-prefer="top,right" class="btn">+ Thêm hội viên mới</div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div data-pin="4" data-prefer="bottom" class="card" style="flex:1.45;">
        <div class="card-title"><span>Danh sách hội viên (648 hồ sơ)</span><span class="badge b-blue">Hiển thị trang 1/65</span></div>
        <table>
          <thead><tr><th>Mã HV</th><th>Họ và tên</th><th>Số điện thoại</th><th>Gói đang sở hữu</th><th>Trạng thái</th></tr></thead>
          <tbody>
            <tr style="background:#e8f5ee;"><td><b>HV0042</b></td><td><b>Nguyễn Hoàng An</b></td><td>0908 451 223</td><td>2 gói (VIP 6T + PT 24B)</td><td><span class="badge b-green">Hoạt động</span></td></tr>
            <tr><td>HV0124</td><td>Trần Thị Mai Linh</td><td>0913 778 902</td><td>1 gói (Standard 3T)</td><td><span class="badge b-amber">Sắp hết hạn</span></td></tr>
            <tr><td>HV0289</td><td>Lê Minh Khang</td><td>0987 112 654</td><td>1 gói (Flex 10B)</td><td><span class="badge b-red">Khóa đặt lớp</span></td></tr>
            <tr><td>HV0351</td><td>Phạm Hoàng Yến</td><td>0932 664 118</td><td>1 gói (PT 24B)</td><td><span class="badge b-amber">Bảo lưu</span></td></tr>
            <tr><td>HV0412</td><td>Võ Đức Thịnh</td><td>0976 340 881</td><td>2 gói (Annual + PT 12B)</td><td><span class="badge b-green">Hoạt động</span></td></tr>
            <tr><td>HV0518</td><td>Đặng Ngọc Trâm</td><td>0945 201 990</td><td>1 gói (Basic 1T)</td><td><span class="badge b-gray">Hết hạn</span></td></tr>
          </tbody>
        </table>
      </div>
      <div class="card" style="flex:1; display:flex; flex-direction:column; gap:10px;">
        <div style="display:flex; gap:12px; align-items:center; padding-bottom:10px; border-bottom:1px solid #eef2ef;">
          <div style="width:52px;height:52px;border-radius:12px;background:#012d1d;color:#10b981;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;">HA</div>
          <div style="flex:1;">
            <div style="font-size:15px;font-weight:800;color:#012d1d;">Nguyễn Hoàng An</div>
            <div style="font-size:11px;color:#64748b;">Mã: HV0042 • Nam • Sinh 14/05/1998 • 0908 451 223</div>
            <div style="font-size:10.8px;color:#059669;font-weight:600;margin-top:2px;">Mục tiêu: Giảm mỡ &amp; tăng cơ toàn thân</div>
          </div>
          <div data-pin="5" data-prefer="right" style="width:50px;height:50px;border:1.5px solid #012d1d;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:9px;font-weight:800;background:#fff;">QR<br/>HV0042</div>
        </div>
        <div class="card-title" style="margin-bottom:2px;"><span>Các gói tập đang sở hữu song song (1–n)</span></div>
        <div data-pin="6" data-prefer="right" style="padding:10px;border-radius:8px;background:#e8f5ee;border:1px solid #a7f3d0;">
          <div style="display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:#012d1d;"><span>1. VIP All-Class 6 Tháng</span><span class="badge b-green">Đang hoạt động</span></div>
          <div style="font-size:10.8px;color:#334155;margin-top:3px;">Hiệu lực: 01/10/2026 – 30/03/2027 • Còn 96 ngày • Đã bảo lưu: 0/30 ngày</div>
        </div>
        <div data-pin="7" data-prefer="right" style="padding:10px;border-radius:8px;background:#f0f9ff;border:1px solid #bae6fd;">
          <div style="display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:#1F4E79;"><span>2. PT 1-1 Pro (24 buổi)</span><span class="badge b-blue">Đang hoạt động</span></div>
          <div style="font-size:10.8px;color:#334155;margin-top:3px;">HLV phụ trách: HLV Hoàng Nam • Còn lại: <b>16/24 buổi</b> • Hạn: 15/04/2027</div>
        </div>
        <div data-pin="8" data-prefer="right,bottom" style="display:flex; gap:8px; margin-top:auto;">
          <div class="btn" style="flex:1;justify-content:center;">Sửa hồ sơ</div>
          <div class="btn navy" style="flex:1;justify-content:center;">Xem lịch sử tập</div>
          <div class="btn sec">In thẻ</div>
        </div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_4_quan_ly_hoi_vien", "members", "Quản lý Hội viên", "Hồ sơ chi tiết và theo dõi hội viên sở hữu đồng thời nhiều gói tập", body, 8)


# ============================================================
# 5. DANG KY GOI TAP VA THANH TOAN (2.5.5)
# ============================================================
def ui_5_billing():
    body = """
    <div class="row" style="flex:1; min-height:0;">
      <div class="card" style="flex:1.25; display:flex; flex-direction:column; gap:12px;">
        <div class="card-title"><span>Thông tin đăng ký gói tập mới</span><span class="badge b-blue">Mã HĐ dự kiến: HD2026-0842</span></div>
        <div class="row">
          <div data-pin="1" data-prefer="top" style="flex:1.2;"><div class="lbl">Chọn hội viên</div><div class="input">HV0042 – Nguyễn Hoàng An (0908 451 223)</div></div>
          <div data-pin="2" data-prefer="top" style="flex:0.8;"><div class="lbl">Ngày bắt đầu kích hoạt</div><div class="input">24/12/2026</div></div>
        </div>
        <div data-pin="3" data-prefer="top,bottom" class="row">
          <div style="flex:1.2;"><div class="lbl">Chọn gói tập</div><div class="select">GT03 – VIP All-Class 6 Tháng (2.690.000đ) ▾</div></div>
          <div style="flex:0.8;"><div class="lbl">Ngày hết hạn dự kiến</div><div class="input" style="background:#e8f5ee;font-weight:700;color:#012d1d;">22/06/2027 (180 ngày)</div></div>
        </div>
        <div class="row">
          <div data-pin="4" data-prefer="bottom,top" style="flex:1;"><div class="lbl">Mã ưu đãi / Chính sách giảm</div><div class="input">NOEL2026 – Giảm 10% mùa lễ hội</div></div>
          <div style="flex:1;"><div class="lbl">HLV tư vấn (nếu là gói PT)</div><div class="select">Không áp dụng ▾</div></div>
        </div>
        <div data-pin="5" data-prefer="bottom,top">
          <div class="lbl">Phương thức thanh toán</div>
          <div style="display:flex; gap:10px;">
            <div style="flex:1;padding:10px;border-radius:8px;border:1.8px solid #059669;background:#e8f5ee;font-weight:700;font-size:11.5px;text-align:center;color:#012d1d;">✓ Chuyển khoản (QR)</div>
            <div style="flex:1;padding:10px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;font-size:11.5px;text-align:center;">Tiền mặt tại quầy</div>
            <div style="flex:1;padding:10px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;font-size:11.5px;text-align:center;">Thẻ POS</div>
          </div>
        </div>
        <div style="padding:12px 14px;border-radius:9px;background:#f8fafc;border:1px solid #dce5df;display:flex;flex-direction:column;gap:5px;">
          <div style="display:flex;justify-content:space-between;font-size:11.8px;"><span>Giá niêm yết gói tập:</span><span>2.690.000đ</span></div>
          <div style="display:flex;justify-content:space-between;font-size:11.8px;color:#059669;"><span>Chiết khấu ưu đãi (10%):</span><span>− 269.000đ</span></div>
          <div style="display:flex;justify-content:space-between;font-size:16px;font-weight:800;color:#012d1d;padding-top:6px;border-top:1px dashed #94a3b8;"><span>TỔNG THANH TOÁN:</span><span>2.421.000đ</span></div>
        </div>
        <div style="display:flex; gap:10px; margin-top:auto;">
          <div data-pin="6" data-prefer="bottom" class="btn" style="flex:1;justify-content:center;height:38px;font-size:12.5px;">✓ Xác nhận thanh toán &amp; Kích hoạt gói</div>
          <div class="btn sec" style="height:38px;">Hủy bỏ</div>
        </div>
      </div>
      <div data-pin="7" data-prefer="right" class="card" style="flex:0.85; display:flex; flex-direction:column; background:#fafcfb;">
        <div class="card-title"><span>Xem trước Phiếu thu / Hợp đồng</span><span class="badge b-green">Bản in A5</span></div>
        <div style="flex:1; background:#ffffff; border:1.5px dashed #94a3b8; border-radius:8px; padding:18px 20px; display:flex; flex-direction:column; gap:8px; font-size:11.2px;">
          <div style="text-align:center; border-bottom:1.5px solid #012d1d; padding-bottom:8px;">
            <div style="font-size:14px;font-weight:800;color:#012d1d;">FITCORE GYM &amp; FITNESS</div>
            <div style="font-size:10px;color:#475569;">PHIẾU THU DỊCH VỤ &amp; XÁC NHẬN GÓI TẬP</div>
            <div style="font-size:10px;color:#64748b;">Số: HD2026-0842 • Ngày: 24/12/2026 14:35</div>
          </div>
          <div><b>Hội viên:</b> Nguyễn Hoàng An (HV0042)</div>
          <div><b>Điện thoại:</b> 0908 451 223</div>
          <div><b>Gói đăng ký:</b> VIP All-Class 6 Tháng</div>
          <div><b>Thời hạn:</b> 24/12/2026 – 22/06/2027</div>
          <div><b>Hạn mức bảo lưu:</b> Tối đa 30 ngày</div>
          <div><b>Hình thức thu:</b> Chuyển khoản ngân hàng</div>
          <div style="margin:6px 0;padding:8px;background:#e8f5ee;border-radius:6px;display:flex;justify-content:space-between;font-weight:800;color:#012d1d;"><span>ĐÃ THU:</span><span>2.421.000đ</span></div>
          <div style="display:flex;justify-content:space-between;margin-top:auto;font-size:10.3px;color:#334155;padding-top:16px;">
            <div style="text-align:center;"><b>Hội viên ký tên</b><br/><br/>(Đã xác nhận)</div>
            <div style="text-align:center;"><b>Lễ tân thu phí</b><br/><br/>Lê Thảo Vy</div>
          </div>
        </div>
        <div data-pin="8" data-prefer="bottom,right" class="btn navy" style="margin-top:10px;justify-content:center;">⎙ In phiếu thu / Xuất PDF</div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_5_dang_ky_thanh_toan", "billing", "Đăng ký Gói tập & Thanh toán", "Bán gói tập mới, tự động tính ngày hết hạn, áp ưu đãi và xuất phiếu thu", body, 8, "Lê Thảo Vy", "Nhân viên Lễ tân")


# ============================================================
# 6. CHECK-IN, CHECK-OUT VA DIEM DANH (2.5.6)
# ============================================================
def ui_6_checkin():
    body = """
    <div class="card" style="padding:12px 16px; display:flex; align-items:center; gap:12px; background:#e8f5ee; border-color:#6ee7b7;">
      <div style="font-weight:800;font-size:12.5px;color:#012d1d;">QUÉT MÃ QR / THẺ:</div>
      <div data-pin="1" data-prefer="top" class="input" style="flex:1; height:38px; border:2px solid #059669; font-weight:700; font-size:13px;">HV0042 — Nguyễn Hoàng An (Đã nhận diện qua QR lúc 17:42:15)</div>
      <div data-pin="2" data-prefer="top" class="btn" style="height:38px;">✓ Check-in</div>
      <div data-pin="3" data-prefer="right,top" class="btn sec" style="height:38px;">↩ Check-out</div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div class="card" style="flex:1; display:flex; flex-direction:column; gap:10px;">
        <div class="card-title"><span>Hồ sơ vừa quét &amp; Xét gói hợp lệ</span><span class="badge b-green">Hợp lệ vào tập</span></div>
        <div data-pin="4" data-prefer="bottom,top" style="display:flex;gap:12px;align-items:center;">
          <div style="width:54px;height:54px;border-radius:12px;background:#012d1d;color:#10b981;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:19px;">HA</div>
          <div>
            <div style="font-size:16px;font-weight:800;color:#012d1d;">Nguyễn Hoàng An (HV0042)</div>
            <div style="font-size:11px;color:#475569;">SĐT: 0908 451 223 • Lịch hẹn hôm nay: <b>PT 1-1 lúc 18:00</b></div>
            <div style="font-size:10.6px;color:#059669;font-weight:700;">Vi phạm tháng 12: 0 lần • Đủ điều kiện ra/vào</div>
          </div>
        </div>
        <div class="lbl" style="margin-top:4px;">Hội viên có 2 gói đang hoạt động — Vui lòng chọn đúng gói check-in:</div>
        <div data-pin="5" data-prefer="bottom,top" style="padding:10px 12px;border-radius:8px;border:2px solid #059669;background:#e8f5ee;display:flex;justify-content:space-between;align-items:center;">
          <div>
            <div style="font-weight:800;font-size:12px;color:#012d1d;">◉ PT 1-1 Pro (24 buổi) — Tự động trừ 1 buổi</div>
            <div style="font-size:10.5px;color:#334155;">Còn lại: <b>16 → 15 buổi</b> sau check-in • HLV Hoàng Nam</div>
          </div>
          <span class="badge b-blue">Đã chọn</span>
        </div>
        <div style="padding:10px 12px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;display:flex;justify-content:space-between;align-items:center;">
          <div>
            <div style="font-weight:700;font-size:12px;color:#334155;">○ VIP All-Class 6 Tháng — Không trừ buổi</div>
            <div style="font-size:10.5px;color:#64748b;">Hạn đến 30/03/2027 • Được vào tự do &amp; lớp nhóm</div>
          </div>
          <span class="badge b-green">Hợp lệ</span>
        </div>
        <div data-pin="6" data-prefer="bottom" style="margin-top:auto;padding:9px 12px;border-radius:7px;background:#fef2f2;border:1px solid #fecaca;font-size:10.8px;color:#991b1b;">
          <b>Cơ chế an toàn:</b> Gói đang <i>Bảo lưu</i> hoặc <i>Hết hạn</i> sẽ bị khóa tự động và báo màu đỏ tại quầy.
        </div>
      </div>
      <div data-pin="8" data-prefer="right,bottom" class="card" style="flex:1.25; display:flex; flex-direction:column;">
        <div class="card-title"><span>Nhật ký Check-in / Check-out hôm nay (187 lượt)</span><span data-pin="7" data-prefer="right" class="badge b-amber">Đang trong phòng: 48</span></div>
        <table>
          <thead><tr><th>Giờ vào</th><th>Giờ ra</th><th>Hội viên</th><th>Gói đã dùng</th><th>Hình thức</th><th>TT</th></tr></thead>
          <tbody>
            <tr><td>17:42</td><td>--:--</td><td><b>Nguyễn Hoàng An</b></td><td>PT 1-1 (−1B)</td><td>QR</td><td><span class="badge b-green">Đang tập</span></td></tr>
            <tr><td>17:30</td><td>--:--</td><td>Trần Thị Mai Linh</td><td>Standard 3T</td><td>Thẻ từ</td><td><span class="badge b-green">Đang tập</span></td></tr>
            <tr><td>17:15</td><td>--:--</td><td>Võ Đức Thịnh</td><td>Annual Gold</td><td>QR</td><td><span class="badge b-green">Đang tập</span></td></tr>
            <tr><td>16:05</td><td>17:28</td><td>Ngô Quỳnh Chi</td><td>Flex 10B (−1B)</td><td>QR</td><td><span class="badge b-gray">Đã ra</span></td></tr>
            <tr><td>15:50</td><td>17:10</td><td>Bùi Tuấn Kiệt</td><td>Basic 1T</td><td>Thẻ từ</td><td><span class="badge b-gray">Đã ra</span></td></tr>
            <tr><td>15:20</td><td>16:45</td><td>Đỗ Lan Phương</td><td>VIP 6T</td><td>QR</td><td><span class="badge b-gray">Đã ra</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>"""
    return render_mockup("ui_2_5_6_checkin_diem_danh", "checkin", "Check-in, Check-out & Điểm danh", "Quét mã QR/thẻ nhanh, xét đúng gói hợp lệ khi hội viên có nhiều gói song song", body, 8, "Lê Thảo Vy", "Nhân viên Lễ tân")


# ============================================================
# 7. GIA HAN, BAO LUU, CHUYEN NHUONG & DAT CHO LOP (2.5.7)
# ============================================================
def ui_7_requests():
    body = """
    <div class="card" style="padding:0 16px;">
      <div class="tabs">
        <div data-pin="1" data-prefer="top" class="tab">Gia hạn gói tập</div>
        <div class="tab active">Bảo lưu gói tập</div>
        <div data-pin="2" data-prefer="top" class="tab">Chuyển nhượng / Nâng cấp</div>
        <div data-pin="3" data-prefer="top" class="tab">Đặt chỗ lớp &amp; Hàng chờ</div>
      </div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div class="card" style="flex:1; display:flex; flex-direction:column; gap:10px;">
        <div class="card-title"><span>Tạo phiếu bảo lưu gói tập</span><span class="badge b-amber">Hạn mức còn lại: 20/30 ngày</span></div>
        <div><div class="lbl">Hội viên &amp; gói cần bảo lưu</div><div class="input">HV0351 – Phạm Hoàng Yến | PT 1-1 Pro (24 buổi)</div></div>
        <div data-pin="4" data-prefer="bottom,top" class="row">
          <div style="flex:1;"><div class="lbl">Bảo lưu từ ngày</div><div class="input">25/12/2026</div></div>
          <div style="flex:1;"><div class="lbl">Đến hết ngày</div><div class="input">08/01/2027 (15 ngày)</div></div>
        </div>
        <div><div class="lbl">Ngày hết hạn sau khi dời tự động</div><div class="input" style="background:#e8f5ee;font-weight:700;color:#012d1d;">02/05/2027 → 17/05/2027 (+15 ngày)</div></div>
        <div data-pin="5" data-prefer="bottom,top"><div class="lbl">Lý do bảo lưu (bắt buộc)</div><div class="input" style="height:52px;align-items:flex-start;padding-top:7px;">Đi công tác dài ngày tại Đà Nẵng theo giấy xác nhận công ty.</div></div>
        <div style="padding:8px 11px;border-radius:7px;background:#fffbeb;border:1px solid #fcd34d;font-size:10.6px;color:#92400e;">
          Trong thời gian bảo lưu (25/12/2026 – 08/01/2027), hệ thống tự động <b>khóa check-in</b> và không tính trừ ngày.
        </div>
        <div data-pin="6" data-prefer="bottom" style="display:flex;gap:8px;margin-top:auto;">
          <div class="btn" style="flex:1;justify-content:center;">Xác nhận bảo lưu</div>
          <div class="btn sec">In phiếu bảo lưu</div>
        </div>
      </div>
      <div class="card" style="flex:1.15; display:flex; flex-direction:column; gap:10px;">
        <div class="card-title"><span>Hàng chờ lớp học (Tự động đôn người khi có hủy)</span><span class="badge b-red">Boxing 18:00 — 18/18</span></div>
        <table data-pin="7" data-prefer="right">
          <thead><tr><th>STT</th><th>Hội viên trong hàng chờ</th><th>Thời điểm đăng ký</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
          <tbody>
            <tr><td><b>#1</b></td><td>Nguyễn Thu Hà (HV0190)</td><td>24/12 10:12</td><td><span class="badge b-amber">Chờ ưu tiên</span></td><td><span class="badge b-green">Đôn lên lớp</span></td></tr>
            <tr><td><b>#2</b></td><td>Đoàn Quốc Huy (HV0215)</td><td>24/12 11:04</td><td><span class="badge b-amber">Đang chờ</span></td><td><span class="badge b-gray">Chờ lượt</span></td></tr>
            <tr><td><b>#3</b></td><td>Lý Bảo Ngọc (HV0402)</td><td>24/12 12:38</td><td><span class="badge b-amber">Đang chờ</span></td><td><span class="badge b-gray">Chờ lượt</span></td></tr>
          </tbody>
        </table>
        <div class="card-title" style="margin-top:6px;"><span>Phiếu gia hạn / bảo lưu gần đây</span></div>
        <table data-pin="8" data-prefer="right,bottom">
          <thead><tr><th>Mã phiếu</th><th>Hội viên</th><th>Nghiệp vụ</th><th>Chi tiết</th><th>TT</th></tr></thead>
          <tbody>
            <tr><td>BL-104</td><td>Phạm Hoàng Yến</td><td>Bảo lưu</td><td>15 ngày (+dời hạn)</td><td><span class="badge b-amber">Chờ duyệt</span></td></tr>
            <tr><td>GH-218</td><td>Trần Minh Tuấn</td><td>Gia hạn sớm</td><td>−5% • +90 ngày</td><td><span class="badge b-green">Hoàn tất</span></td></tr>
            <tr><td>CN-042</td><td>Võ Hải Yến</td><td>Chuyển nhượng</td><td>Phí 200.000đ</td><td><span class="badge b-green">Hoàn tất</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>"""
    return render_mockup("ui_2_5_7_gia_han_bao_luu_dat_cho", "requests", "Gia hạn, Bảo lưu, Chuyển nhượng & Đặt chỗ lớp", "Xử lý biến động vòng đời gói tập và điều phối hàng chờ lớp nhóm tự động", body, 8)


# ============================================================
# 8. QUAN LY VI PHAM (2.5.8)
# ============================================================
def ui_8_violations():
    body = """
    <div class="row">
      <div data-pin="1" data-prefer="top" class="card kpi red"><div class="kpi-lbl">VI PHẠM THÁNG 12</div><div class="kpi-val">19 lượt</div><div class="kpi-sub warn">11 hủy muộn • 8 vắng không báo</div></div>
      <div data-pin="2" data-prefer="top" class="card kpi amber"><div class="kpi-lbl">ĐANG TẠM KHÓA ĐẶT LỚP</div><div class="kpi-val">4 hội viên</div><div class="kpi-sub warn">Áp dụng ngưỡng ≥ 3 lần / tháng</div></div>
      <div class="card kpi blue"><div class="kpi-lbl">SẮP MỞ KHÓA TỰ ĐỘNG</div><div class="kpi-val">2 hội viên</div><div class="kpi-sub">Trong vòng 48 giờ tới</div></div>
    </div>
    <div data-pin="3" data-prefer="top,bottom" class="card" style="padding:11px 14px; display:flex; align-items:center; justify-content:space-between;">
      <div style="display:flex; gap:10px; align-items:center;">
        <div class="input" style="width:240px;">⌕ Tìm theo mã HV / tên hội viên...</div>
        <div class="select" style="width:190px;">Loại VP: Tất cả ▾</div>
        <div class="select" style="width:185px;">Trạng thái: Đang khóa ▾</div>
      </div>
      <div data-pin="4" data-prefer="right" class="btn amber">+ Ghi nhận vi phạm thủ công</div>
    </div>
    <div data-pin="5" data-prefer="bottom" class="card" style="flex:1;">
      <div class="card-title"><span>Danh sách vi phạm hủy muộn &amp; vắng không báo</span><span data-pin="7" data-prefer="right" class="badge b-red">Quy tắc: Hủy &lt; 4h trước lớp</span></div>
      <table>
        <thead><tr><th>Mã VP</th><th>Hội viên</th><th>Buổi học vi phạm</th><th>Loại vi phạm</th><th>Số lần T12</th><th>Khóa đặt lớp đến</th><th>Trạng thái</th><th>Hành động</th></tr></thead>
        <tbody>
          <tr><td>VP019</td><td><b>Lê Minh Khang</b> (HV0289)</td><td>Boxing 24/12 18:00</td><td><span class="badge b-amber">Hủy muộn (1h)</span></td><td><b>3/3</b></td><td>31/12/2026</td><td><span class="badge b-red">Tạm khóa 7 ngày</span></td><td><span data-pin="6" data-prefer="right" class="btn sec" style="padding:3px 8px;font-size:10px;">Mở khóa sớm</span></td></tr>
          <tr><td>VP018</td><td><b>Ngô Thanh Tú</b> (HV0156)</td><td>Zumba 23/12 17:30</td><td><span class="badge b-red">Vắng không báo</span></td><td><b>3/3</b></td><td>30/12/2026</td><td><span class="badge b-red">Tạm khóa 7 ngày</span></td><td><span class="btn sec" style="padding:3px 8px;font-size:10px;">Mở khóa sớm</span></td></tr>
          <tr><td>VP017</td><td><b>Trần Gia Bảo</b> (HV0304)</td><td>Cycling 22/12 19:30</td><td><span class="badge b-red">Vắng không báo</span></td><td>2/3</td><td>—</td><td><span class="badge b-amber">Cảnh báo</span></td><td><span class="badge b-gray">Theo dõi</span></td></tr>
          <tr><td>VP016</td><td><b>Phan Khánh Linh</b> (HV0418)</td><td>Yoga 20/12 18:30</td><td><span class="badge b-amber">Hủy muộn (2h)</span></td><td>1/3</td><td>—</td><td><span class="badge b-green">Đã nhắc nhở</span></td><td><span class="badge b-gray">Hoàn tất</span></td></tr>
          <tr><td>VP015</td><td><b>Vũ Hoàng Duy</b> (HV0087)</td><td>Boxing 15/12 18:00</td><td><span class="badge b-red">Vắng không báo</span></td><td>3/3</td><td>22/12/2026</td><td><span class="badge b-green">Đã hết hạn khóa</span></td><td><span class="badge b-gray">Đã mở lại</span></td></tr>
        </tbody>
      </table>
    </div>"""
    return render_mockup("ui_2_5_8_quan_ly_vi_pham", "violations", "Quản lý Vi phạm", "Theo dõi hủy muộn, vắng không báo và tự động tạm khóa quyền đặt lớp", body, 7)


# ============================================================
# 9. TRA CUU DA TIEU CHI (2.5.9)
# ============================================================
def ui_9_search():
    body = """
    <div class="card" style="padding:0 16px;">
      <div class="tabs">
        <div data-pin="1" data-prefer="top" class="tab">Tra cứu gói tập</div>
        <div data-pin="2" data-prefer="top" class="tab active">Tra cứu lịch lớp học</div>
        <div class="tab">Tra cứu lịch sử tập luyện</div>
      </div>
    </div>
    <div class="card" style="padding:14px 16px; display:flex; gap:10px; align-items:flex-end;">
      <div data-pin="3" data-prefer="bottom,top" style="flex:1.4;"><div class="lbl">Từ khóa tìm kiếm</div><div class="input">Boxing / Yoga / Tên HLV...</div></div>
      <div style="flex:0.8;"><div class="lbl">Bộ môn</div><div class="select">Tất cả bộ môn ▾</div></div>
      <div style="flex:0.8;"><div class="lbl">Phòng tập</div><div class="select">Studio A &amp; B ▾</div></div>
      <div style="flex:0.8;"><div class="lbl">Từ ngày</div><div class="input">24/12/2026</div></div>
      <div data-pin="4" data-prefer="top,bottom" class="btn">⌕ Tìm kiếm</div>
      <div data-pin="5" data-prefer="right,top" class="btn sec">↓ Xuất Excel</div>
    </div>
    <div data-pin="6" data-prefer="bottom" class="card" style="flex:1;">
      <div class="card-title"><span>Kết quả tra cứu lịch lớp học (12 buổi phù hợp)</span><span data-pin="7" data-prefer="right" class="badge b-blue">Cập nhật theo thời gian thực</span></div>
      <table>
        <thead><tr><th>Ngày</th><th>Khung giờ</th><th>Tên lớp học</th><th>Bộ môn</th><th>Huấn luyện viên</th><th>Phòng tập</th><th>Sĩ số / Tối đa</th><th>Tình trạng</th></tr></thead>
        <tbody>
          <tr><td>24/12/2026</td><td>17:30 – 18:30</td><td><b>Zumba Cardio</b></td><td>Zumba</td><td>HLV Ngọc Ánh</td><td>Studio A</td><td>24 / 25</td><td><span class="badge b-green">Còn 1 chỗ</span></td></tr>
          <tr><td>24/12/2026</td><td>18:00 – 19:00</td><td><b>Boxing Cơ bản</b></td><td>Boxing</td><td>HLV Hoàng Nam</td><td>Studio B</td><td>18 / 18</td><td><span class="badge b-amber">Hàng chờ (3)</span></td></tr>
          <tr><td>24/12/2026</td><td>18:30 – 19:30</td><td><b>Yoga Phục hồi</b></td><td>Yoga</td><td>HLV Thanh Thảo</td><td>Studio A</td><td>14 / 20</td><td><span class="badge b-green">Còn 6 chỗ</span></td></tr>
          <tr><td>24/12/2026</td><td>19:30 – 20:15</td><td><b>Cycling Đốt mỡ</b></td><td>Cycling</td><td>HLV Quốc Bảo</td><td>Phòng Spin</td><td>20 / 20</td><td><span class="badge b-amber">Hàng chờ (2)</span></td></tr>
          <tr><td>25/12/2026</td><td>07:00 – 08:00</td><td><b>Yoga Buổi sáng</b></td><td>Yoga</td><td>HLV Thanh Thảo</td><td>Studio A</td><td>11 / 20</td><td><span class="badge b-green">Còn 9 chỗ</span></td></tr>
          <tr><td>25/12/2026</td><td>18:00 – 19:00</td><td><b>Boxing Nâng cao</b></td><td>Boxing</td><td>HLV Hoàng Nam</td><td>Studio B</td><td>12 / 16</td><td><span class="badge b-green">Còn 4 chỗ</span></td></tr>
        </tbody>
      </table>
    </div>"""
    return render_mockup("ui_2_5_9_tra_cuu", "search", "Tra cứu Thông tin", "Tìm kiếm nhanh gói tập, lịch lớp học theo phòng/HLV và lịch sử tập luyện", body, 7, "Nguyễn Hoàng An", "Hội viên")


# ============================================================
# 10. THONG KE, BAO CAO (2.5.10)
# ============================================================
def ui_10_reports():
    body = """
    <div class="card" style="padding:11px 14px; display:flex; align-items:center; justify-content:space-between;">
      <div style="display:flex; gap:10px; align-items:center;">
        <div data-pin="1" data-prefer="top" class="select" style="width:230px;">Báo cáo: Doanh thu &amp; Hoa hồng HLV ▾</div>
        <div data-pin="2" data-prefer="top" style="display:flex; gap:8px; align-items:center;">
          <div class="input" style="width:130px;">01/12/2026</div>
          <span style="font-size:12px;">→</span>
          <div class="input" style="width:130px;">31/12/2026</div>
        </div>
        <div data-pin="8" data-prefer="top" class="btn">Lọc dữ liệu</div>
      </div>
      <div data-pin="3" data-prefer="right,top" style="display:flex; gap:8px;">
        <div class="btn sec">↓ Xuất Excel</div>
        <div class="btn navy">⎙ In báo cáo / PDF</div>
      </div>
    </div>
    <div class="row">
      <div data-pin="4" data-prefer="top,bottom" class="card kpi"><div class="kpi-lbl">TỔNG DOANH THU</div><div class="kpi-val">284.500.000đ</div><div class="kpi-sub">↑ 12,4% so với T11/2026</div></div>
      <div class="card kpi blue"><div class="kpi-lbl">TỶ LỆ GIA HẠN ĐÚNG HẠN</div><div class="kpi-val">68,5%</div><div class="kpi-sub">48/70 gói đến hạn đã gia hạn</div></div>
      <div class="card kpi amber"><div class="kpi-lbl">LƯỢT CHECK-IN THÁNG</div><div class="kpi-val">5.412</div><div class="kpi-sub">TB 175 lượt/ngày</div></div>
      <div class="card kpi red"><div class="kpi-lbl">TỔNG HOA HỒNG HLV</div><div class="kpi-val">41.800.000đ</div><div class="kpi-sub">Gồm thưởng vượt chỉ tiêu</div></div>
    </div>
    <div class="row" style="flex:1; min-height:0;">
      <div data-pin="5" data-prefer="bottom" class="card" style="flex:0.95; display:flex; flex-direction:column;">
        <div class="card-title"><span>Cơ cấu doanh thu theo loại gói</span></div>
        <div style="display:flex;flex-direction:column;gap:12px;margin-top:8px;">
          <div>
            <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:4px;"><span><b>Gói theo thời hạn</b> (1–12 tháng)</span><span>148.200.000đ (52%)</span></div>
            <div style="height:18px;background:#e2e8f0;border-radius:6px;overflow:hidden;"><div style="width:52%;height:100%;background:#059669;"></div></div>
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:4px;"><span><b>Gói PT 1-1</b> (12 / 24 buổi)</span><span>102.400.000đ (36%)</span></div>
            <div style="height:18px;background:#e2e8f0;border-radius:6px;overflow:hidden;"><div style="width:36%;height:100%;background:#1F4E79;"></div></div>
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:4px;"><span><b>Gói theo buổi</b> (Flex 10 buổi)</span><span>25.600.000đ (9%)</span></div>
            <div style="height:18px;background:#e2e8f0;border-radius:6px;overflow:hidden;"><div style="width:9%;height:100%;background:#d97706;"></div></div>
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:4px;"><span><b>Phí chuyển nhượng &amp; nâng cấp</b></span><span>8.300.000đ (3%)</span></div>
            <div style="height:18px;background:#e2e8f0;border-radius:6px;overflow:hidden;"><div style="width:3%;height:100%;background:#64748b;"></div></div>
          </div>
        </div>
      </div>
      <div data-pin="6" data-prefer="right" class="card" style="flex:1.25; display:flex; flex-direction:column;">
        <div class="card-title"><span>Bảng tổng hợp hoa hồng &amp; lương HLV (Tháng 12/2026)</span></div>
        <table>
          <thead><tr><th>HLV</th><th>Chuyên môn</th><th>Buổi lớp</th><th>Doanh số PT</th><th>Thưởng KPI</th><th>Tổng thu nhập</th></tr></thead>
          <tbody>
            <tr><td><b>HLV Hoàng Nam</b></td><td>Boxing / PT</td><td>18 buổi</td><td>46.200.000đ</td><td>+2.000.000đ</td><td><b>15.460.000đ</b></td></tr>
            <tr><td><b>HLV Ngọc Ánh</b></td><td>Zumba / Cardio</td><td>24 buổi</td><td>18.500.000đ</td><td>+1.000.000đ</td><td><b>10.700.000đ</b></td></tr>
            <tr><td><b>HLV Thanh Thảo</b></td><td>Yoga Phục hồi</td><td>20 buổi</td><td>15.200.000đ</td><td>—</td><td><b>8.040.000đ</b></td></tr>
            <tr><td><b>HLV Quốc Bảo</b></td><td>Cycling / PT</td><td>16 buổi</td><td>22.500.000đ</td><td>—</td><td><b>7.600.000đ</b></td></tr>
          </tbody>
        </table>
        <div data-pin="7" data-prefer="bottom,right" style="margin-top:auto;padding:8px 10px;border-radius:6px;background:#f8fafc;border:1px solid #e2e8f0;font-size:10.5px;color:#475569;display:flex;justify-content:space-between;">
          <span>Nguồn đối soát: bảng <b>THANH_TOAN</b> &amp; <b>BUOI_PT</b></span>
          <span>Tổng chi trả: <b>41.800.000đ</b></span>
        </div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_10_thong_ke_bao_cao", "reports", "Thống kê & Báo cáo", "Theo dõi doanh thu, tỷ lệ gia hạn, lưu lượng tập luyện và bảng hoa hồng HLV", body, 8)


# ============================================================
# 11. TAI KHOAN & PHAN QUYEN (2.5.11)
# ============================================================
def ui_11_rbac():
    body = """
    <div class="row" style="flex:1; min-height:0;">
      <div class="card" style="flex:1.05; display:flex; flex-direction:column;">
        <div class="card-title"><span>Danh sách tài khoản hệ thống</span><div data-pin="1" data-prefer="top" class="btn" style="padding:5px 10px;font-size:10.5px;">+ Tạo tài khoản</div></div>
        <table data-pin="2" data-prefer="bottom,top">
          <thead><tr><th>Tên đăng nhập</th><th>Họ tên</th><th>Vai trò</th><th>TT</th></tr></thead>
          <tbody>
            <tr><td><b>quanly.fitcore</b></td><td>Nguyễn Minh Quản</td><td><span class="badge b-blue">Quản lý</span></td><td><span class="badge b-green">Mở</span></td></tr>
            <tr><td>letan.vy</td><td>Lê Thảo Vy</td><td><span class="badge b-green">Lễ tân</span></td><td><span class="badge b-green">Mở</span></td></tr>
            <tr><td>hlv.hoangnam</td><td>Trần Hoàng Nam</td><td><span class="badge b-amber">HLV</span></td><td><span class="badge b-green">Mở</span></td></tr>
            <tr><td>hlv.ngocanh</td><td>Phạm Ngọc Ánh</td><td><span class="badge b-amber">HLV</span></td><td><span class="badge b-green">Mở</span></td></tr>
            <tr><td>hv.0042</td><td>Nguyễn Hoàng An</td><td><span class="badge b-gray">Hội viên</span></td><td><span class="badge b-green">Mở</span></td></tr>
            <tr><td>letan.cu</td><td>Bùi Văn Minh</td><td><span class="badge b-green">Lễ tân</span></td><td><span class="badge b-red">Khóa</span></td></tr>
          </tbody>
        </table>
        <div style="display:flex;gap:8px;margin-top:auto;padding-top:10px;border-top:1px solid #eef2ef;">
          <div data-pin="3" data-prefer="bottom" class="btn sec" style="flex:1;justify-content:center;">Đặt lại mật khẩu</div>
          <div data-pin="4" data-prefer="bottom" class="btn danger" style="flex:1;justify-content:center;">Khóa / Mở tài khoản</div>
        </div>
      </div>
      <div class="card" style="flex:1.25; display:flex; flex-direction:column;">
        <div class="card-title"><span>Ma trận phân quyền theo vai trò (RBAC)</span><span data-pin="6" data-prefer="right,top" class="badge b-blue">OWASP Least Privilege</span></div>
        <table data-pin="5" data-prefer="right">
          <thead><tr><th>Nhóm chức năng</th><th style="text-align:center;">Quản lý</th><th style="text-align:center;">Lễ tân</th><th style="text-align:center;">HLV</th><th style="text-align:center;">Hội viên</th></tr></thead>
          <tbody>
            <tr><td>Cấu hình gói tập &amp; giá bán</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Quản lý hồ sơ hội viên</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Đăng ký gói, thu phí, gia hạn</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Check-in / Check-out quầy</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Điểm danh lớp &amp; buổi PT</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Đặt lớp / Hủy lớp / Hàng chờ</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td></tr>
            <tr><td>Xử lý &amp; mở khóa vi phạm</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
            <tr><td>Xem báo cáo doanh thu &amp; phân quyền</td><td style="text-align:center;color:#059669;font-weight:800;">☑</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td><td style="text-align:center;color:#94a3b8;">☐</td></tr>
          </tbody>
        </table>
        <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:auto;">
          <div class="btn sec">Khôi phục mặc định</div>
          <div data-pin="7" data-prefer="bottom,right" class="btn">✓ Lưu cấu hình phân quyền</div>
        </div>
      </div>
    </div>"""
    return render_mockup("ui_2_5_11_tai_khoan_phan_quyen", "rbac", "Quản lý Tài khoản & Phân quyền", "Kiểm soát truy cập theo vai trò (RBAC) cho Quản lý, Lễ tân, HLV và Hội viên", body, 7)


# ============================================================
# 12. LOP HOC VA HUAN LUYEN VIEN (2.5.12)
# ============================================================
def ui_12_classes():
    body = """
    <div class="card" style="padding:0 16px; display:flex; justify-content:space-between; align-items:center;">
      <div class="tabs">
        <div data-pin="1" data-prefer="top" class="tab active">Lịch lớp nhóm theo tuần</div>
        <div data-pin="2" data-prefer="top" class="tab">Hồ sơ Huấn luyện viên</div>
        <div class="tab">Bảng chấm công &amp; Hoa hồng</div>
      </div>
      <div style="display:flex;gap:8px;padding:6px 0;">
        <div class="btn sec" style="padding:5px 10px;">Tuần 52 (21–27/12)</div>
        <div data-pin="3" data-prefer="top,right" class="btn" style="padding:5px 11px;">+ Mở buổi học mới</div>
      </div>
    </div>
    <div class="card" style="flex:1; display:flex; flex-direction:column;">
      <div class="card-title"><span>Thời khóa biểu phòng tập (Kiểm tra chống trùng lịch HLV &amp; Phòng)</span><span data-pin="5" data-prefer="right" class="badge b-green">Không có xung đột lịch</span></div>
      <table data-pin="4" data-prefer="right,bottom">
        <thead><tr><th style="width:90px;">Khung giờ</th><th>Thứ Hai</th><th>Thứ Ba</th><th>Thứ Tư</th><th>Thứ Năm</th><th>Thứ Sáu</th><th>Thứ Bảy</th></tr></thead>
        <tbody>
          <tr><td><b>07:00–08:00</b></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo</small></td><td><span class="badge b-blue">Cycling • Spin</span><br/><small>Quốc Bảo</small></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo</small></td><td><span class="badge b-blue">Cycling • Spin</span><br/><small>Quốc Bảo</small></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo</small></td><td><span class="badge b-amber">Zumba • Studio A</span><br/><small>Ngọc Ánh</small></td></tr>
          <tr><td><b>17:30–18:30</b></td><td><span class="badge b-amber">Zumba • Studio A</span><br/><small>Ngọc Ánh (22/25)</small></td><td><span class="badge b-red">Boxing • Studio B</span><br/><small>Hoàng Nam (18/18)</small></td><td><span class="badge b-amber">Zumba • Studio A</span><br/><small>Ngọc Ánh (24/25)</small></td><td><span class="badge b-amber">Zumba • Studio A</span><br/><small>Ngọc Ánh (24/25)</small></td><td><span class="badge b-red">Boxing • Studio B</span><br/><small>Hoàng Nam (16/18)</small></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo</small></td></tr>
          <tr><td><b>18:30–19:30</b></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo (18/20)</small></td><td><span class="badge b-green">Yoga • Studio A</span><br/><small>Thanh Thảo (15/20)</small></td><td><span class="badge b-blue">Cycling • Spin</span><br/><small>Quốc Bảo (20/20)</small></td><td><span class="badge b-red">Boxing • Studio B</span><br/><small>Hoàng Nam (18/18)</small></td><td><span class="badge b-blue">Cycling • Spin</span><br/><small>Quốc Bảo (17/20)</small></td><td><span class="badge b-gray">PT 1-1 • Khu PT</span><br/><small>Nhiều HLV</small></td></tr>
        </tbody>
      </table>
      <div data-pin="6" data-prefer="right" style="margin-top:10px;padding:8px 12px;border-radius:7px;background:#e8f5ee;border:1px solid #a7f3d0;font-size:10.8px;color:#012d1d;">
        <b>Quy tắc tự động:</b> Khi xếp buổi mới, hệ thống từ chối nếu <i>cùng HLV</i> hoặc <i>cùng phòng tập</i> đã có lớp/buổi PT giao nhau về thời gian.
      </div>
    </div>
    <div data-pin="7" data-prefer="bottom" class="card">
      <div class="card-title"><span>Danh sách huấn luyện viên đang hoạt động (4 HLV)</span></div>
      <table>
        <thead><tr><th>Mã HLV</th><th>Họ và tên</th><th>Chuyên môn chính</th><th>Mức HH lớp nhóm</th><th>Mức HH doanh số PT</th><th>Chỉ tiêu tháng</th><th>Trạng thái</th></tr></thead>
        <tbody>
          <tr><td>HLV01</td><td><b>Trần Hoàng Nam</b></td><td>Boxing, Tăng cơ, PT 1-1</td><td>250.000đ / buổi</td><td>15%</td><td>35.000.000đ</td><td><span data-pin="8" data-prefer="right" class="badge b-green">Đang dạy</span></td></tr>
          <tr><td>HLV02</td><td><b>Phạm Ngọc Ánh</b></td><td>Zumba, Cardio, Giảm mỡ</td><td>250.000đ / buổi</td><td>12%</td><td>25.000.000đ</td><td><span class="badge b-green">Đang dạy</span></td></tr>
          <tr><td>HLV03</td><td><b>Nguyễn Thanh Thảo</b></td><td>Yoga Phục hồi, Giãn cơ</td><td>220.000đ / buổi</td><td>12%</td><td>20.000.000đ</td><td><span class="badge b-green">Đang dạy</span></td></tr>
          <tr><td>HLV04</td><td><b>Lê Quốc Bảo</b></td><td>Cycling, Thể lực, PT 1-1</td><td>220.000đ / buổi</td><td>15%</td><td>25.000.000đ</td><td><span class="badge b-green">Đang dạy</span></td></tr>
        </tbody>
      </table>
    </div>"""
    return render_mockup("ui_2_5_12_lop_hoc_hlv", "classes", "Quản lý Lớp học & Huấn luyện viên", "Xếp thời khóa biểu chống trùng lịch phòng/HLV và cấu hình mức hoa hồng", body, 8)


def main():
    gens = [
        ui_1_login, ui_2_dashboard, ui_3_packages, ui_4_members,
        ui_5_billing, ui_6_checkin, ui_7_requests, ui_8_violations,
        ui_9_search, ui_10_reports, ui_11_rbac, ui_12_classes,
    ]
    total_coll = 0
    for fn in gens:
        out, coll, details = fn()
        total_coll += coll
        status = "OK " if coll == 0 else "WARN"
        print(f"{status} {out.name:40s} {out.stat().st_size:>8d} B | collisions={coll} | {details}")
    print(f"\nDONE: {len(gens)} UI mockups generated. TOTAL_COLLISIONS={total_coll}")
    if total_coll > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
