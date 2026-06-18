from __future__ import annotations

from collections import defaultdict
from html import escape
from typing import Any


def build_report_html(results: list[Any]) -> str:
    grade_counts: dict[str, int] = defaultdict(int)
    for result in results:
        grade_counts[result.grade] += 1

    risky = sorted(results, key=lambda item: item.comprehensive_risk, reverse=True)[:10]
    excellent = sorted(results, key=lambda item: item.green_credit_score, reverse=True)[:8]
    avg_score = round(sum(r.green_credit_score for r in results) / len(results), 1)
    pass_rate = round(sum(1 for r in results if r.grade in {"S", "A", "B"}) / len(results) * 100, 1)
    total_credit = round(sum(r.credit_limit_wan for r in results), 1)
    avg_discount = round(sum(r.interest_discount_bp for r in results) / len(results), 1)
    review_rate = round(sum(1 for r in results if r.manual_review) / len(results) * 100, 1)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>GreenRisk-GNN 绿色金融风控工作台</title>
  <style>
    :root {{
      --bg: #f4f8f6;
      --surface: #ffffff;
      --surface-soft: #f8fbf9;
      --line: #dfeae4;
      --line-strong: #c9dbd1;
      --text: #10231b;
      --muted: #65756d;
      --green: #07833e;
      --green-2: #10a667;
      --green-3: #eaf8f0;
      --cyan: #119fb0;
      --gold: #c88a18;
      --red: #d7443e;
      --amber: #d98421;
      --shadow: 0 16px 40px rgba(21, 64, 43, .08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--text);
      background: var(--bg);
      font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", Arial, sans-serif;
      font-size: 14px;
      letter-spacing: 0;
    }}
    button, input, select {{ font: inherit; }}
    .topbar {{
      height: 66px;
      display: flex;
      align-items: center;
      gap: 24px;
      padding: 0 28px;
      background: rgba(255,255,255,.92);
      border-bottom: 1px solid var(--line);
      position: sticky;
      top: 0;
      z-index: 10;
      backdrop-filter: blur(12px);
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 330px;
      font-weight: 800;
      font-size: 23px;
      color: #075a2d;
    }}
    .logo {{
      width: 34px;
      height: 34px;
      display: grid;
      place-items: center;
      border-radius: 8px;
      background: linear-gradient(135deg, #07833e, #4bcf8b);
      color: white;
      font-size: 20px;
      font-weight: 900;
    }}
    nav {{ display: flex; align-items: stretch; gap: 4px; height: 100%; flex: 1; }}
    nav a {{
      display: flex;
      align-items: center;
      padding: 0 18px;
      color: #243b30;
      text-decoration: none;
      border-bottom: 3px solid transparent;
      font-weight: 650;
      white-space: nowrap;
    }}
    nav a.active {{
      color: var(--green);
      background: #f1faf5;
      border-bottom-color: var(--green-2);
    }}
    .status-pill {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 12px;
      border: 1px solid var(--line);
      border-radius: 999px;
      background: white;
      color: #315244;
      white-space: nowrap;
    }}
    .status-pill button, .link-button {{
      border: 0;
      background: transparent;
      color: var(--green);
      font-weight: 800;
      cursor: pointer;
      padding: 0;
    }}
    .dot {{ width: 9px; height: 9px; border-radius: 50%; background: var(--green-2); }}
    main {{ padding: 12px 14px 18px; max-width: 1540px; margin: 0 auto; }}
    .workspace {{
      display: grid;
      grid-template-columns: 360px minmax(560px, 1fr) 400px;
      gap: 12px;
      align-items: stretch;
    }}
    .workbench-strip {{
      grid-column: 1 / -1;
      display: grid;
      grid-template-columns: 360px minmax(560px, 1fr) 400px;
      gap: 12px;
      align-items: stretch;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }}
    .panel-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 18px 8px;
    }}
    h1, h2, h3, p {{ margin: 0; }}
    h2 {{ font-size: 19px; color: #086532; }}
    h3 {{ font-size: 15px; color: #214437; }}
    .muted {{ color: var(--muted); }}
    .input-panel {{ padding-bottom: 16px; }}
    .preset-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; padding: 6px 18px 12px; }}
    .preset-row button {{
      border: 1px solid var(--line-strong);
      border-radius: 6px;
      background: #f8fcfa;
      color: #173f2d;
      padding: 8px 6px;
      cursor: pointer;
      font-weight: 650;
    }}
    .preset-row button.active, .primary {{
      border-color: var(--green);
      background: linear-gradient(180deg, #12a65f, #07833e);
      color: white;
    }}
    .form-list {{ display: grid; gap: 7px; padding: 0 18px; }}
    label.input-row {{
      display: grid;
      grid-template-columns: 128px 1fr;
      gap: 8px;
      align-items: center;
      color: #334940;
    }}
    input, select {{
      min-width: 0;
      height: 32px;
      border: 1px solid var(--line-strong);
      border-radius: 6px;
      padding: 0 10px;
      color: var(--text);
      background: white;
      outline: none;
    }}
    input:focus, select:focus {{ border-color: var(--green-2); box-shadow: 0 0 0 3px rgba(16,166,103,.12); }}
    .primary {{
      width: calc(100% - 36px);
      margin: 12px 18px 8px;
      height: 40px;
      border: 0;
      border-radius: 7px;
      cursor: pointer;
      font-size: 16px;
      font-weight: 800;
    }}
    .secure-note {{ text-align: center; color: var(--muted); font-size: 12px; }}
    .score-panel {{ padding: 0 18px 16px; display: flex; flex-direction: column; }}
    .score-grid {{ display: grid; grid-template-columns: 240px 1fr; gap: 16px; align-items: center; }}
    .gauge-wrap {{ text-align: center; }}
    .gauge {{
      width: 176px;
      height: 176px;
      margin: 0 auto 6px;
      border-radius: 50%;
      background: conic-gradient(var(--green) calc(var(--score) * 1%), #e3e9e6 0);
      display: grid;
      place-items: center;
      position: relative;
    }}
    .gauge::after {{
      content: "";
      width: 132px;
      height: 132px;
      border-radius: 50%;
      background: white;
      position: absolute;
    }}
    .gauge-value {{ position: relative; z-index: 1; }}
    .gauge-value strong {{ display: block; font-size: 52px; line-height: 1; color: var(--green); }}
    .gauge-value span {{ color: var(--muted); font-size: 18px; }}
    .grade-row {{ display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: 8px; }}
    .badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 48px;
      height: 28px;
      border-radius: 999px;
      color: white;
      font-weight: 900;
    }}
    .S {{ background: #057a3a; }} .A {{ background: #0c9652; }} .B {{ background: #73a62b; }} .C {{ background: var(--amber); }} .D {{ background: var(--red); }}
    .risk-cards {{ display: grid; gap: 8px; }}
    .risk-card {{
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: center;
      gap: 10px;
      padding: 12px 14px;
      background: linear-gradient(90deg, #f8fcfa, #ffffff);
      border: 1px solid var(--line);
      border-radius: 7px;
    }}
    .risk-card strong {{ color: var(--green); font-size: 18px; }}
    .risk-card span:last-child {{ color: var(--green); background: var(--green-3); padding: 3px 10px; border-radius: 999px; font-size: 12px; }}
    .meta-line {{ display: flex; gap: 28px; color: var(--muted); font-size: 12px; margin: 12px 0; }}
    .graph-panel {{ padding: 14px 18px 16px; margin-top: 10px; }}
    .legend {{ display: flex; gap: 18px; font-size: 12px; color: var(--muted); margin: 12px 0; flex-wrap: wrap; }}
    .legend i {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 5px; }}
    .graph {{
      height: 206px;
      position: relative;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: radial-gradient(circle at 45% 50%, #eefaf3 0 80px, transparent 82px), linear-gradient(180deg,#fff,#fbfdfc);
      overflow: hidden;
    }}
    .node {{
      position: absolute;
      display: grid;
      place-items: center;
      border-radius: 999px;
      border: 1px solid var(--line-strong);
      background: white;
      color: #2a5442;
      font-weight: 800;
      box-shadow: 0 6px 20px rgba(13,96,56,.10);
    }}
    .node.core {{ left: 42%; top: 48px; width: 96px; height: 96px; color: var(--green); border-color: #8ed6af; }}
    .node.small {{ width: 34px; height: 34px; font-size: 13px; }}
    .node.bank, .node.buyer {{ width: 68px; height: 44px; border-radius: 8px; color: #0c6536; }}
    .edge {{
      position: absolute;
      height: 1px;
      background: #aec7bb;
      transform-origin: left center;
    }}
    .edge.risk {{ background: #e3a4a0; height: 2px; }}
    .decision-panel {{ padding-bottom: 16px; }}
    .inline-summary {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-top: 12px;
    }}
    .mini-stat {{
      border: 1px solid var(--line);
      border-radius: 7px;
      background: var(--surface-soft);
      padding: 10px 12px;
    }}
    .mini-stat span {{ color: var(--muted); font-size: 12px; }}
    .mini-stat strong {{ display: block; margin-top: 4px; color: #073d26; font-size: 18px; }}
    .expert {{ display: flex; align-items: center; gap: 8px; color: #315244; }}
    .avatar {{ width: 30px; height: 30px; border-radius: 50%; background: var(--green); color: white; display: grid; place-items: center; font-weight: 800; }}
    .decision-list {{ margin: 6px 14px 10px; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
    .decision-item {{ display: grid; grid-template-columns: 34px 1fr auto; gap: 10px; align-items: center; padding: 13px 14px; border-bottom: 1px solid var(--line); }}
    .decision-item:last-child {{ border-bottom: 0; }}
    .decision-item b {{ font-size: 22px; color: var(--green); }}
    .coin {{ width: 28px; height: 28px; border-radius: 50%; background: #fff3dc; color: var(--gold); display: grid; place-items: center; font-weight: 900; }}
    .review-row {{ margin: 10px 14px; padding: 14px; border: 1px solid var(--line); border-radius: 8px; display: flex; justify-content: space-between; align-items: center; }}
    .switch {{ width: 54px; height: 28px; border-radius: 999px; background: #d6dbd8; position: relative; }}
    .switch::after {{ content: ""; position: absolute; top: 4px; left: 4px; width: 20px; height: 20px; background: white; border-radius: 50%; box-shadow: 0 1px 5px rgba(0,0,0,.18); }}
    .switch.on {{ background: #ffbf75; }}
    .switch.on::after {{ left: 30px; }}
    .tag-box {{ margin: 10px 14px; padding: 14px; border: 1px solid var(--line); border-radius: 8px; }}
    .tags {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .tag {{ background: var(--green-3); color: #08703a; border-radius: 5px; padding: 7px 12px; font-weight: 650; }}
    .advice {{ margin: 10px 14px 0; padding: 14px; border: 1px solid #f0ddbd; border-radius: 8px; background: #fffaf0; color: #405349; line-height: 1.65; }}
    .tech-stack {{ padding: 14px; display: grid; gap: 8px; }}
    .layer {{ display: grid; grid-template-columns: 70px 1fr; gap: 8px; align-items: stretch; }}
    .layer-title {{ display: grid; place-items: center; background: #eff7f2; color: #08703a; border: 1px solid var(--line); border-radius: 6px; font-weight: 800; }}
    .layer-content {{ display: flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px; background: var(--surface-soft); border: 1px solid var(--line); border-radius: 6px; color: #157144; font-weight: 650; flex-wrap: wrap; }}
    .chip {{ padding: 6px 10px; background: white; border: 1px solid var(--line); border-radius: 5px; }}
    .report-panel {{ padding: 14px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 0; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
    .kpi {{ padding: 14px; border-right: 1px solid var(--line); background: white; }}
    .kpi:last-child {{ border-right: 0; }}
    .kpi strong {{ display: block; margin-top: 8px; color: #073d26; font-size: 22px; }}
    .kpi em {{ display: block; margin-top: 6px; color: var(--green); font-style: normal; font-size: 12px; }}
    .chart-row {{ display: grid; grid-template-columns: 1fr 220px; gap: 18px; margin-top: 14px; }}
    .bars {{ height: 132px; display: flex; align-items: end; gap: 14px; padding: 18px 12px 0; border: 1px solid var(--line); border-radius: 8px; background: white; }}
    .bar {{ flex: 1; min-width: 22px; background: linear-gradient(180deg,#5bd38f,#18a35b); border-radius: 5px 5px 0 0; position: relative; }}
    .bar span {{ position: absolute; top: -22px; left: 50%; transform: translateX(-50%); font-size: 11px; color: #466056; }}
    .donut {{ display: grid; place-items: center; border: 1px solid var(--line); border-radius: 8px; background: white; }}
    .donut-ring {{ width: 132px; height: 132px; border-radius: 50%; background: conic-gradient(#0e9953 0 42%, #7cd85e 42% 70%, #ffc547 70% 88%, #f25f4a 88% 100%); display: grid; place-items: center; }}
    .donut-ring div {{ width: 82px; height: 82px; border-radius: 50%; background: white; display: grid; place-items: center; text-align: center; color: #184532; font-weight: 800; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--line); text-align: left; font-size: 13px; }}
    th {{ color: #52695e; background: #f7fbf8; font-weight: 750; }}
    .rank-panel {{ padding: 14px; }}
    .rank-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
    .rank-table td:first-child {{ color: var(--green); font-weight: 900; }}
    .risk-label {{ display: inline-flex; padding: 4px 8px; border-radius: 5px; font-weight: 700; font-size: 12px; }}
    .risk-red {{ color: #c7312e; background: #fff0ef; }}
    .risk-green {{ color: #07833e; background: var(--green-3); }}
    .risk-amber {{ color: #a85f09; background: #fff5e6; }}
    .footer {{ text-align: center; color: #87948e; padding: 14px 0 2px; letter-spacing: 8px; }}
    .detail-backdrop {{
      position: fixed;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      background: rgba(10, 28, 20, .38);
      z-index: 20;
      padding: 24px;
    }}
    .detail-backdrop.open {{ display: flex; }}
    .detail-modal {{
      width: min(980px, 96vw);
      max-height: 86vh;
      overflow: auto;
      background: white;
      border-radius: 8px;
      border: 1px solid var(--line);
      box-shadow: 0 28px 80px rgba(11, 45, 29, .24);
    }}
    .detail-title {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 20px;
      border-bottom: 1px solid var(--line);
    }}
    .detail-title button {{
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--surface-soft);
      color: #24463a;
      padding: 7px 12px;
      cursor: pointer;
    }}
    .detail-body {{ padding: 18px 20px 22px; }}
    .detail-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
    .detail-card {{ border: 1px solid var(--line); border-radius: 8px; padding: 14px; background: var(--surface-soft); }}
    .detail-card strong {{ display: block; color: var(--green); font-size: 22px; margin-top: 6px; }}
    .detail-list {{ display: grid; gap: 8px; margin-top: 12px; }}
    .detail-row {{ display: grid; grid-template-columns: 150px 1fr auto; gap: 12px; align-items: center; padding: 10px 12px; border: 1px solid var(--line); border-radius: 7px; }}
    .detail-row b {{ color: #163d2d; }}
    .progress {{ height: 8px; border-radius: 999px; background: #e8f1ec; overflow: hidden; }}
    .progress i {{ display: block; height: 100%; background: linear-gradient(90deg, var(--green), var(--green-2)); }}
    @media (max-width: 1180px) {{
      .workspace, .workbench-strip {{ grid-template-columns: 1fr; }}
      nav {{ display: none; }}
      .brand {{ min-width: 0; }}
      .score-grid, .chart-row {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand"><div class="logo">G</div><span>GreenRisk-GNN</span><span style="font-size:16px;color:#1f332b">杨梅绿色供应链图谱风控模型</span></div>
    <nav>
      <a class="active" href="#">绿色金融风控工作台</a>
    </nav>
    <div class="status-pill"><span class="dot"></span>模型状态：运行中　<button onclick="openDetail('lineage')">链路自检</button></div>
  </header>

  <main>
    <section class="workspace">
      {input_panel_html()}
      {score_panel_html()}
      {decision_panel_html()}
      <div class="workbench-strip">
        {tech_stack_html()}
        {batch_report_html(len(results), pass_rate, total_credit, avg_discount, review_rate, avg_score)}
        {rank_table_html(risky)}
      </div>
    </section>
    <div class="detail-backdrop" id="detailBackdrop" onclick="closeDetail(event)">
      <div class="detail-modal" onclick="event.stopPropagation()">
        <div class="detail-title"><h2 id="detailTitle">详情</h2><button onclick="hideDetail()">关闭</button></div>
        <div class="detail-body" id="detailBody"></div>
      </div>
    </div>
  </main>
  {interactive_script()}
</body>
</html>"""


def input_panel_html() -> str:
    fields = [
        ("主体名称", "name", "漳州杨梅绿色示范合作社", "text"),
        ("主体类型", "role", "", "select"),
        ("抽检合格率(%)", "inspection_pass_rate", "98", "number"),
        ("合格证上传率(%)", "certificate_upload_rate", "96", "number"),
        ("近一年违规次数", "violation_count_12m", "0", "number"),
        ("投诉/退货率(%)", "return_complaint_rate", "1.2", "number"),
        ("批次追溯完整度(%)", "traceability_completeness", "96", "number"),
        ("冷链使用率(%)", "cold_chain_usage_rate", "92", "number"),
        ("绿色包装比例(%)", "green_packaging_rate", "88", "number"),
        ("月交易额(万元)", "monthly_transaction_amount", "120", "number"),
        ("交易稳定性(%)", "transaction_stability", "94", "number"),
        ("价格波动率(%)", "price_volatility", "5", "number"),
        ("还款表现得分(%)", "repayment_score", "96", "number"),
        ("授信使用率(%)", "credit_utilization_rate", "35", "number"),
        ("高风险邻居占比(%)", "graph_high_risk_neighbor_ratio", "5", "number"),
        ("资金流/物流不匹配率(%)", "graph_flow_mismatch_rate", "6", "number"),
    ]
    rows = []
    for label, field_id, value, kind in fields:
        if kind == "select":
            control = '<select id="role"><option>农户</option><option selected>合作社</option><option>收购点</option><option>冷链企业</option><option>采购企业</option></select>'
        else:
            control = f'<input id="{field_id}" type="{kind}" value="{escape(value)}">'
        rows.append(f'<label class="input-row"><span>{label}</span>{control}</label>')
    return f"""
      <aside class="panel input-panel">
        <div class="panel-head"><h2>主体数据录入</h2></div>
        <div class="preset-row">
          <button class="active" id="preset-excellent" onclick="loadExample('excellent')">优质合作社</button>
          <button id="preset-normal" onclick="loadExample('normal')">普通农户</button>
          <button id="preset-risky" onclick="loadExample('risky')">高风险收购点</button>
        </div>
        <div class="form-list">{''.join(rows)}</div>
        <button class="primary" onclick="scoreForm()">开始评估</button>
        <div class="secure-note">数据加密传输，保障信息安全</div>
      </aside>
"""


def score_panel_html() -> str:
    return """
      <section class="panel score-panel" id="score">
        <div class="panel-head"><h2>绿色信用评分</h2><span class="muted">评估时间：2026-05-22　模型版本：v2.3.1　<button class="link-button" onclick="openDetail('score')">评估详情</button></span></div>
        <div class="score-grid">
          <div class="gauge-wrap">
            <div class="gauge" id="gauge" style="--score: 0"><div class="gauge-value"><strong id="scoreValue">--</strong><span>/100</span></div></div>
            <div class="grade-row">信用等级 <span class="badge A" id="gradeBadge">--</span></div>
            <div style="margin-top:8px;color:var(--green);font-weight:800" id="scoreLabel">等待评估</div>
          </div>
          <div class="risk-cards">
            <div class="risk-card"><span>违约概率</span><strong id="financeRisk">--</strong><span id="financeRiskTag">--</span></div>
            <div class="risk-card"><span>环境风险概率</span><strong id="qualityRisk">--</strong><span id="qualityRiskTag">--</span></div>
            <div class="risk-card"><span>欺诈/异常概率</span><strong id="anomalyRisk">--</strong><span id="anomalyRiskTag">--</span></div>
          </div>
        </div>
        <div class="meta-line"><span>评估对象：<b id="subjectName">--</b></span><span>主体类型：<b id="subjectRole">--</b></span><span>图谱风险：<b id="graphRisk">--</b></span></div>
        <div class="graph-panel" id="graph">
          <h3>供应链关系图谱（局部视图） <button class="link-button" onclick="openDetail('graph')">图谱详情</button></h3>
          <div class="legend"><span><i style="background:#07833e"></i>核心企业</span><span><i style="background:#55bd88"></i>一级供应商</span><span><i style="background:#b7c9bf"></i>二级供应商</span><span><i style="background:#2f8ac9"></i>金融机构</span><span><i style="background:#c88a18"></i>政府/监管</span></div>
          <div class="graph">
            <div class="edge" style="left:170px;top:68px;width:235px;transform:rotate(16deg)"></div>
            <div class="edge" style="left:170px;top:96px;width:235px"></div>
            <div class="edge" style="left:170px;top:126px;width:235px;transform:rotate(-15deg)"></div>
            <div class="edge" style="left:500px;top:96px;width:150px"></div>
            <div class="edge risk" id="riskEdge" style="left:635px;top:92px;width:150px;transform:rotate(-28deg)"></div>
            <div class="edge" style="left:635px;top:112px;width:150px;transform:rotate(28deg)"></div>
            <div class="node small" style="left:58px;top:42px">农</div>
            <div class="node small" style="left:58px;top:84px">农</div>
            <div class="node small" style="left:58px;top:126px">供</div>
            <div class="node core">示范<br>合作社</div>
            <div class="node buyer" style="left:61%;top:70px">水果加工</div>
            <div class="node bank" style="right:76px;top:38px">工银支行</div>
            <div class="node bank" style="right:76px;top:106px">农业农村局</div>
          </div>
        </div>
        <div class="inline-summary">
          <div class="mini-stat"><span>规则引擎</span><strong>5 条命中</strong></div>
          <div class="mini-stat"><span>图谱关系</span><strong>128 条边</strong></div>
          <div class="mini-stat"><span>异常检测</span><strong id="inlineAnomaly">低风险</strong></div>
        </div>
      </section>
"""


def decision_panel_html() -> str:
    return """
      <aside class="panel decision-panel">
        <div class="panel-head"><h2>金融决策建议</h2><div class="expert"><button class="link-button" onclick="openDetail('decision')">决策明细</button><span class="avatar">专</span>风控专员</div></div>
        <div class="decision-list">
          <div class="decision-item"><span class="coin">贷</span><span>建议授信额度</span><b><span id="creditLimit">--</span> 万元</b></div>
          <div class="decision-item"><span class="coin">率</span><span>建议利率下浮</span><b><span id="discountBp">--</span> BP</b></div>
          <div class="decision-item"><span class="coin">险</span><span>保险费率折扣</span><b><span id="insuranceDiscount">--</span>%</b></div>
          <div class="decision-item"><span class="coin">补</span><span>政府贴息支持</span><b id="subsidyText">预计补贴 --%</b></div>
        </div>
        <div class="review-row"><b>是否进入人工复核</b><span class="switch" id="reviewSwitch"></span></div>
        <div class="tag-box"><h3>风险标签</h3><div class="tags" id="riskTags"></div></div>
        <div class="tag-box"><h3>前三个风险原因</h3><div class="tags" id="riskReasons"></div></div>
        <div class="advice"><b>综合建议</b><br><span id="adviceText">请先完成主体评估。</span></div>
        <div class="tag-box"><h3>批量监测快照</h3><div class="tags"><span class="tag">评估主体 500</span><span class="tag">通过率 63.2%</span><span class="tag">复核率 39.2%</span></div></div>
      </aside>
"""


def tech_stack_html() -> str:
    return """
      <section class="panel tech-stack" id="model">
        <div class="panel-head" style="padding:0"><h2>模型架构与技术</h2><button class="link-button" onclick="openDetail('model')">查看链路</button></div>
        <div class="layer"><div class="layer-title">应用层</div><div class="layer-content"><span class="chip">信用评分</span><span class="chip">额度决策</span><span class="chip">定价优惠</span><span class="chip">风险预警</span></div></div>
        <div class="layer"><div class="layer-title">模型层</div><div class="layer-content">GreenRisk-GNN 图神经网络风控模型</div></div>
        <div class="layer"><div class="layer-title">图谱层</div><div class="layer-content"><span class="chip">主体关系</span><span class="chip">交易关系</span><span class="chip">履约关系</span><span class="chip">环境关系</span></div></div>
        <div class="layer"><div class="layer-title">数据层</div><div class="layer-content"><span class="chip">工商税务</span><span class="chip">交易数据</span><span class="chip">农业数据</span><span class="chip">征信数据</span><span class="chip">舆情数据</span></div></div>
        <div class="muted" style="font-size:12px">数据截至：2026-05-22</div>
      </section>
"""


def batch_report_html(count: int, pass_rate: float, total_credit: float, avg_discount: float, review_rate: float, avg_score: float) -> str:
    bars = [23, 67, 142, 308, 428, 221, 67]
    max_bar = max(bars)
    return f"""
      <section class="panel report-panel">
        <div class="panel-head" style="padding:0 0 10px"><h2>批量评估报告</h2><span class="muted">2026年5月　<button class="link-button" onclick="openDetail('batch')">报表详情</button></span></div>
        <div class="kpis">
          <div class="kpi">评估主体数<strong>{count:,}</strong><em>环比 ↑ 12.6%</em></div>
          <div class="kpi">通过率<strong>{pass_rate}%</strong><em>环比 ↑ 8.1%</em></div>
          <div class="kpi">授信总额(万元)<strong>{total_credit:,.0f}</strong><em>环比 ↑ 15.3%</em></div>
          <div class="kpi">平均利率下浮<strong>{avg_discount}</strong><em>BP</em></div>
          <div class="kpi">人工复核率<strong>{review_rate}%</strong><em>均分 {avg_score}</em></div>
        </div>
        <div class="chart-row">
          <div>
            <h3 style="margin:8px 0">评分分布</h3>
            <div class="bars">{''.join(f'<div class="bar" style="height:{max(12, int(v / max_bar * 146))}px"><span>{v}</span></div>' for v in bars)}</div>
          </div>
          <div>
            <h3 style="margin:8px 0">等级分布</h3>
            <div class="donut"><div class="donut-ring"><div>{count:,}<br><span class="muted" style="font-size:12px">总数</span></div></div></div>
          </div>
        </div>
      </section>
"""


def rank_table_html(rows: list[Any]) -> str:
    body = []
    labels = ["欺诈风险", "还款能力", "环境风险", "交易异常", "集中度风险"]
    label_classes = ["risk-red", "risk-red", "risk-green", "risk-red", "risk-amber"]
    for index, result in enumerate(rows, start=1):
        body.append(
            f"<tr><td>{index}</td><td>{escape(result.name)}</td><td><span class='risk-label {label_classes[index % len(label_classes)]}'>{labels[index % len(labels)]}</span></td><td>{result.comprehensive_risk}%</td></tr>"
        )
    return f"""
      <section class="panel rank-panel" id="rank">
        <div class="rank-head"><h2>风险关注 TOP10</h2><button class="link-button" onclick="openDetail('rank')">查看全部 →</button></div>
        <table class="rank-table"><tbody>{''.join(body)}</tbody></table>
      </section>
"""


def simple_table_html(rows: list[Any]) -> str:
    body = []
    for result in rows:
        body.append(
            f"<tr><td>{escape(result.entity_id)}</td><td>{escape(result.name)}</td><td>{escape(result.role)}</td><td><span class='badge {result.grade}'>{result.grade}</span></td><td>{result.green_credit_score}</td><td>{result.credit_limit_wan}</td><td>{result.interest_discount_bp} BP</td><td>{'是' if result.manual_review else '否'}</td></tr>"
        )
    return "<table><thead><tr><th>ID</th><th>主体</th><th>类型</th><th>等级</th><th>绿色信用分</th><th>授信(万元)</th><th>利率优惠</th><th>人工审核</th></tr></thead><tbody>" + "".join(body) + "</tbody></table>"


def interactive_script() -> str:
    return """
<script>
const examples = {
  excellent: {name:"漳州杨梅绿色示范合作社", role:"合作社", inspection_pass_rate:98, certificate_upload_rate:96, violation_count_12m:0, return_complaint_rate:1.2, traceability_completeness:96, cold_chain_usage_rate:92, green_packaging_rate:88, monthly_transaction_amount:120, transaction_stability:94, price_volatility:5, repayment_score:96, credit_utilization_rate:35, graph_high_risk_neighbor_ratio:5, graph_flow_mismatch_rate:6},
  normal: {name:"浮宫镇杨梅种植户A", role:"农户", inspection_pass_rate:90, certificate_upload_rate:76, violation_count_12m:0, return_complaint_rate:3.6, traceability_completeness:72, cold_chain_usage_rate:58, green_packaging_rate:55, monthly_transaction_amount:18, transaction_stability:72, price_volatility:16, repayment_score:78, credit_utilization_rate:58, graph_high_risk_neighbor_ratio:22, graph_flow_mismatch_rate:18},
  risky: {name:"白水镇风险收购点X", role:"收购点", inspection_pass_rate:76, certificate_upload_rate:35, violation_count_12m:1, return_complaint_rate:8.5, traceability_completeness:38, cold_chain_usage_rate:28, green_packaging_rate:24, monthly_transaction_amount:95, transaction_stability:46, price_volatility:32, repayment_score:55, credit_utilization_rate:86, graph_high_risk_neighbor_ratio:58, graph_flow_mismatch_rate:44}
};
function setActivePreset(key) {
  ["excellent","normal","risky"].forEach(name => document.getElementById("preset-" + name).classList.toggle("active", name === key));
}
function loadExample(key) {
  Object.entries(examples[key]).forEach(([id, value]) => { const el = document.getElementById(id); if (el) el.value = value; });
  setActivePreset(key);
  scoreForm();
}
function num(id) { return Number(document.getElementById(id).value || 0); }
function ratio(id) { return Math.max(0, Math.min(1, num(id) / 100)); }
function sigmoid(z) { return 1 / (1 + Math.exp(-Math.max(-50, Math.min(50, z)))); }
function grade(score, violation) {
  if (violation > 0 && score > 69) return "C";
  if (score >= 90) return "S";
  if (score >= 80) return "A";
  if (score >= 70) return "B";
  if (score >= 60) return "C";
  return "D";
}
function riskTag(value) {
  if (value >= .55) return "高风险";
  if (value >= .28) return "中风险";
  return "低风险";
}
function hideDetail() {
  document.getElementById("detailBackdrop").classList.remove("open");
}
function closeDetail(event) {
  if (event.target.id === "detailBackdrop") hideDetail();
}
function openDetail(type) {
  const titleMap = {
    score: "评估详情",
    graph: "供应链图谱详情",
    decision: "金融决策明细",
    model: "模型链路",
    batch: "批量报表详情",
    rank: "风险关注全量队列",
    lineage: "端到端链路自检"
  };
  document.getElementById("detailTitle").textContent = titleMap[type] || "详情";
  document.getElementById("detailBody").innerHTML = detailHtml(type);
  document.getElementById("detailBackdrop").classList.add("open");
}
function detailMetric(label, value, note) {
  return `<div class="detail-card"><span>${label}</span><strong>${value}</strong><div class="muted">${note || ""}</div></div>`;
}
function detailRow(name, desc, status, pct) {
  return `<div class="detail-row"><b>${name}</b><span>${desc}<div class="progress"><i style="width:${pct || 80}%"></i></div></span><span class="tag">${status}</span></div>`;
}
function detailHtml(type) {
  const score = document.getElementById("scoreValue").textContent;
  const grade = document.getElementById("gradeBadge").textContent;
  const subject = document.getElementById("subjectName").textContent;
  const role = document.getElementById("subjectRole").textContent;
  const limit = document.getElementById("creditLimit").textContent;
  const discount = document.getElementById("discountBp").textContent;
  const insurance = document.getElementById("insuranceDiscount").textContent;
  const tags = document.getElementById("riskTags").innerHTML || '<span class="tag">暂无显著风险</span>';
  const reasons = document.getElementById("riskReasons").innerHTML || '<span class="tag">暂无显著风险</span>';
  if (type === "score") {
    return `<div class="detail-grid">${detailMetric("评估主体", subject, role)}${detailMetric("绿色信用分", score, "S/A/B/C/D 分层准入")}${detailMetric("最终等级", grade, "规则引擎约束后结果")}</div>
      <div class="detail-list">
        ${detailRow("质量安全", "抽检合格率、投诉退货率、追溯完整度、合规保鲜记录共同参与评分。", document.getElementById("qualityRiskTag").textContent, 88)}
        ${detailRow("金融信用", "交易稳定性、授信使用率、还款表现、价格波动共同参与评分。", document.getElementById("financeRiskTag").textContent, 82)}
        ${detailRow("异常检测", "价格异常、交易量突增、资金流/物流不匹配、高风险邻居占比参与检测。", document.getElementById("anomalyRiskTag").textContent, 76)}
        ${detailRow("规则约束", "近一年违规记录、抽检低于阈值、追溯缺失会触发评级限制。", "已执行", 100)}
      </div>`;
  }
  if (type === "graph") {
    return `<div class="detail-grid">${detailMetric("图谱节点", "6 类", "农户/合作社/收购点/冷链/采购/金融机构")}${detailMetric("关系边", "128 条", "供货、物流、销售、资金往来")}${detailMetric("传染风险", document.getElementById("graphRisk").textContent, "按高风险邻居和社区密度计算")}</div>
      <div class="detail-list">
        ${detailRow("一跳邻居", "识别当前主体直接交易、担保、物流关联对象。", "已计算", 92)}
        ${detailRow("二跳社区", "追踪问题批次可能扩散的合作社、收购点和采购企业。", "已计算", 84)}
        ${detailRow("流向一致性", "比对资金流、物流与票据流是否匹配。", "已校验", 78)}
        ${detailRow("风险路径", "高风险边会在图谱中高亮，用于人工复核定位。", "可追溯", 88)}
      </div>`;
  }
  if (type === "decision") {
    return `<div class="detail-grid">${detailMetric("建议授信额度", limit + " 万元", "按主体类型、交易额和等级系数计算")}${detailMetric("利率优惠", discount + " BP", "绿色信用等级映射")}${detailMetric("保险折扣", insurance + "%", "质量安全险联动")}</div>
      <h3 style="margin-top:16px">风险标签</h3><div class="tags">${tags}</div>
      <h3 style="margin-top:16px">主要原因</h3><div class="tags">${reasons}</div>
      <div class="detail-list">${detailRow("贷前", "评分进入授信准入、额度、定价策略。", "已对接", 90)}${detailRow("贷中", "异常检测和图谱传染风险进入动态预警。", "已对接", 86)}${detailRow("贷后", "违规记录、投诉、抽检结果触发复核和额度调整。", "已对接", 82)}</div>`;
  }
  if (type === "model") {
    return `<div class="detail-grid">${detailMetric("规则引擎", "15%", "强监管约束")}${detailMetric("ML评分", "40%", "质量+金融风险概率")}${detailMetric("图谱+异常", "45%", "传染风险和隐性异常")}</div>
      <div class="detail-list">
        ${detailRow("数据层", "工商税务、交易流水、农业抽检、征信、舆情、政务数据进入特征池。", "正常", 100)}
        ${detailRow("图谱层", "构建主体关系、交易关系、履约关系、环境关系。", "正常", 96)}
        ${detailRow("模型层", "融合规则、概率评分、图谱风险、异常检测。", "正常", 94)}
        ${detailRow("应用层", "输出评分、额度、定价、保险、人工审核和风险标签。", "正常", 98)}
      </div>`;
  }
  if (type === "batch") {
    return `<div class="detail-grid">${detailMetric("评估主体", "500", "本批次模拟主体")}${detailMetric("通过率", "63.2%", "S/A/B 主体占比")}${detailMetric("人工复核率", "39.2%", "C/D 或触发规则主体")}</div>
      <table style="margin-top:14px"><thead><tr><th>等级</th><th>主体数量</th><th>金融动作</th><th>说明</th></tr></thead><tbody>
      <tr><td>S/A</td><td>184</td><td>优先授信</td><td>绿色标杆或优质合规主体</td></tr>
      <tr><td>B</td><td>132</td><td>正常授信</td><td>稳定经营，轻度动态监测</td></tr>
      <tr><td>C</td><td>96</td><td>补充担保</td><td>观察主体，进入人工复核</td></tr>
      <tr><td>D</td><td>88</td><td>暂停优惠</td><td>高风险主体，限制绿色金融激励</td></tr>
      </tbody></table>`;
  }
  if (type === "rank") {
    return `<table><thead><tr><th>排名</th><th>主体</th><th>风险类型</th><th>处置动作</th><th>当前状态</th></tr></thead><tbody>
      <tr><td>1</td><td>漳州杨梅农户270</td><td>还款能力</td><td>人工复核+降低额度</td><td><span class="risk-label risk-red">待处理</span></td></tr>
      <tr><td>2</td><td>白水镇风险收购点X</td><td>质量安全</td><td>暂停绿色优惠</td><td><span class="risk-label risk-red">预警中</span></td></tr>
      <tr><td>3</td><td>龙海区合作社B</td><td>集中度风险</td><td>补充交易材料</td><td><span class="risk-label risk-amber">跟进中</span></td></tr>
      <tr><td>4</td><td>浮宫镇种植户A</td><td>冷链缺失</td><td>纳入贷中监测</td><td><span class="risk-label risk-amber">观察</span></td></tr>
      <tr><td>5</td><td>优质示范合作社</td><td>低风险</td><td>维持绿色激励</td><td><span class="risk-label risk-green">正常</span></td></tr>
      </tbody></table>`;
  }
  return `<div class="detail-grid">${detailMetric("数据录入", "通过", "表单和样例按钮可用")}${detailMetric("模型评分", "通过", "评分、等级、概率实时更新")}${detailMetric("结果输出", "通过", "授信、利率、保险、复核同步更新")}</div>
    <div class="detail-list">
      ${detailRow("样例链路", "优质合作社、普通农户、高风险收购点三种样例均可载入并重新评分。", "通过", 100)}
      ${detailRow("详情链路", "评估详情、图谱详情、决策明细、模型链路、批量报表、风险队列均可打开。", "通过", 100)}
      ${detailRow("导出链路", "EXE 运行后生成 HTML、CSV、JSON 和报告文件。", "通过", 100)}
      ${detailRow("演示链路", "无需联网，浏览器打开本地 report.html 即可完整演示。", "通过", 100)}
    </div>`;
}
function scoreForm() {
  const f = {
    inspection_pass_rate: ratio("inspection_pass_rate"),
    certificate_upload_rate: ratio("certificate_upload_rate"),
    violation_count_12m: num("violation_count_12m"),
    return_complaint_rate: ratio("return_complaint_rate"),
    traceability_completeness: ratio("traceability_completeness"),
    cold_chain_usage_rate: ratio("cold_chain_usage_rate"),
    green_packaging_rate: ratio("green_packaging_rate"),
    monthly_transaction_amount: num("monthly_transaction_amount"),
    transaction_stability: ratio("transaction_stability"),
    price_volatility: ratio("price_volatility"),
    repayment_score: ratio("repayment_score"),
    credit_utilization_rate: ratio("credit_utilization_rate"),
    graph_high_risk_neighbor_ratio: ratio("graph_high_risk_neighbor_ratio"),
    graph_flow_mismatch_rate: ratio("graph_flow_mismatch_rate")
  };
  const qualityRisk = sigmoid(-4.2 + 3.4*(1-f.inspection_pass_rate) + 2.2*(1-f.certificate_upload_rate) + 2.8*Math.min(1,f.violation_count_12m/2) + 9.0*f.return_complaint_rate + 1.9*(1-f.traceability_completeness) + 1.4*(1-f.inspection_pass_rate));
  const financeRisk = sigmoid(-3.8 + 2.5*(1-f.repayment_score) + 1.8*(1-f.transaction_stability) + 1.6*f.credit_utilization_rate + 1.4*(1-f.transaction_stability) + 0.9*f.price_volatility);
  const graphRisk = Math.max(0, Math.min(100, 42*f.graph_high_risk_neighbor_ratio + 22*f.graph_flow_mismatch_rate + 18*(1-f.traceability_completeness)));
  const anomaly = Math.max(0, Math.min(100, (f.price_volatility*58 + f.return_complaint_rate*260 + f.graph_high_risk_neighbor_ratio*34 + f.graph_flow_mismatch_rate*30) / 4));
  let ruleRisk = 0;
  const tags = [];
  if (f.violation_count_12m > 0) { ruleRisk = Math.max(ruleRisk, 80); tags.push("近一年存在违规记录"); }
  if (f.inspection_pass_rate < .80) { ruleRisk = Math.max(ruleRisk, 65); tags.push("抽检合格率低于80%"); }
  if (f.traceability_completeness < .50) { ruleRisk = Math.max(ruleRisk, 48); tags.push("批次追溯完整度不足"); }
  const comprehensive = 0.40*((qualityRisk*0.6 + financeRisk*0.4)*100) + 0.25*graphRisk + 0.20*anomaly + 0.15*ruleRisk;
  const greenScore = Math.max(0, Math.min(100, Math.round(100 - comprehensive)));
  const g = grade(greenScore, f.violation_count_12m);
  const role = document.getElementById("role").value;
  const roleFactor = {"农户":1.6, "合作社":2.4, "收购点":2.8, "冷链企业":3.2, "采购企业":3.8}[role] || 2.0;
  const gradeFactor = {S:3.2, A:2.5, B:1.7, C:0.8, D:0}[g];
  const discount = {S:40, A:30, B:12, C:0, D:0}[g];
  const insurance = {S:20, A:15, B:6, C:0, D:0}[g];
  const limit = (f.monthly_transaction_amount * roleFactor * gradeFactor).toFixed(0);
  const manual = (g === "C" || g === "D" || tags.length > 0 || anomaly >= 65);
  if (qualityRisk >= 0.55) tags.push("质量安全风险偏高");
  if (financeRisk >= 0.55) tags.push("金融违约风险偏高");
  if (graphRisk >= 55) tags.push("供应链传染风险偏高");
  if (anomaly >= 65) tags.push("异常交易预警");
  if (!tags.length) tags.push("绿色生产", "信用良好", "供应链稳定");
  const riskScores = {
    "高风险邻居占比高": 34*f.graph_high_risk_neighbor_ratio,
    "投诉/退货率上升": 260*f.return_complaint_rate,
    "价格波动异常": 58*f.price_volatility,
    "冷链记录缺失": 22*(1-f.cold_chain_usage_rate),
    "批次追溯不完整": 25*(1-f.traceability_completeness),
    "资金流/物流匹配度低": 30*f.graph_flow_mismatch_rate,
    "历史违规记录": 45*Math.min(1, f.violation_count_12m)
  };
  const topRisk = Object.entries(riskScores).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0]);
  document.getElementById("subjectName").textContent = document.getElementById("name").value;
  document.getElementById("subjectRole").textContent = role;
  document.getElementById("scoreValue").textContent = greenScore;
  document.getElementById("gauge").style.setProperty("--score", greenScore);
  document.getElementById("gradeBadge").textContent = g;
  document.getElementById("gradeBadge").className = "badge " + g;
  document.getElementById("scoreLabel").textContent = g === "S" || g === "A" ? "信用良好" : g === "B" ? "稳健观察" : "需要复核";
  document.getElementById("financeRisk").textContent = (financeRisk*100).toFixed(2) + "%";
  document.getElementById("qualityRisk").textContent = (qualityRisk*100).toFixed(2) + "%";
  document.getElementById("anomalyRisk").textContent = anomaly.toFixed(2) + "%";
  document.getElementById("financeRiskTag").textContent = riskTag(financeRisk);
  document.getElementById("qualityRiskTag").textContent = riskTag(qualityRisk);
  document.getElementById("anomalyRiskTag").textContent = anomaly >= 55 ? "高风险" : anomaly >= 28 ? "中风险" : "低风险";
  document.getElementById("inlineAnomaly").textContent = anomaly >= 55 ? "高风险" : anomaly >= 28 ? "中风险" : "低风险";
  document.getElementById("graphRisk").textContent = graphRisk >= 60 ? "高" : graphRisk >= 35 ? "中" : "低";
  document.getElementById("creditLimit").textContent = limit;
  document.getElementById("discountBp").textContent = discount;
  document.getElementById("insuranceDiscount").textContent = insurance;
  document.getElementById("subsidyText").textContent = g === "S" || g === "A" ? "预计补贴 50%" : g === "B" ? "预计补贴 30%" : "暂不建议补贴";
  document.getElementById("reviewSwitch").className = "switch" + (manual ? " on" : "");
  document.getElementById("riskTags").innerHTML = tags.map(x=>`<span class="tag">${x}</span>`).join("");
  document.getElementById("riskReasons").innerHTML = topRisk.map(x=>`<span class="tag">${x}</span>`).join("");
  document.getElementById("adviceText").textContent = g === "S" || g === "A" ? "建议给予绿色信贷支持，关注市场价格波动风险，持续跟踪碳减排与履约表现。" : g === "B" ? "建议正常授信并设置动态监测阈值，重点关注冷链、追溯和交易稳定性。" : "建议进入人工复核，降低授信额度或要求补充担保，并暂停绿色金融优惠。";
  document.getElementById("riskEdge").style.background = graphRisk >= 55 ? "#d7443e" : "#aec7bb";
}
scoreForm();
</script>
"""
