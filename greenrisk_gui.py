from __future__ import annotations

import sys
from pathlib import Path
from tkinter import BOTH, END, LEFT, RIGHT, StringVar, Tk, messagebox
from tkinter import ttk

from greenrisk_gnn import Entity, GreenRiskGNN


ROLE_OPTIONS = {
    "农户": "farmer",
    "合作社": "coop",
    "收购点": "collector",
    "冷链企业": "cold_chain",
    "采购企业": "buyer",
}


FIELD_SPECS = [
    ("主体名称", "name", "漳州杨梅示范合作社"),
    ("主体类型", "role_label", "合作社"),
    ("抽检合格率(%)", "inspection_pass_rate", "96"),
    ("合格证上传率(%)", "certificate_upload_rate", "92"),
    ("近一年违规次数", "violation_count_12m", "0"),
    ("是否重大事件关联(0/1)", "major_incident_flag", "0"),
    ("投诉/退货率(%)", "return_complaint_rate", "1.8"),
    ("检测频次得分(%)", "detection_frequency", "88"),
    ("批次追溯完整度(%)", "traceability_completeness", "91"),
    ("冷链使用率(%)", "cold_chain_usage_rate", "86"),
    ("绿色包装比例(%)", "green_packaging_rate", "82"),
    ("合规保鲜比例(%)", "legal_preservation_rate", "94"),
    ("损耗率(%)", "loss_rate", "6"),
    ("碳减排积分(0-100)", "carbon_reduction_score", "86"),
    ("月交易额(万元)", "monthly_transaction_amount", "80"),
    ("交易稳定性(%)", "transaction_stability", "88"),
    ("价格波动率(%)", "price_volatility", "8"),
    ("订单履约率(%)", "order_fulfillment_rate", "93"),
    ("应收账款周期(天)", "receivable_days", "18"),
    ("还款表现得分(%)", "repayment_score", "91"),
    ("授信使用率(%)", "credit_utilization_rate", "42"),
    ("近一年逾期次数", "overdue_count_12m", "0"),
    ("账户流水稳定性(%)", "account_flow_stability", "88"),
    ("夜间交易占比(%)", "night_trade_rate", "4"),
    ("交易量突增指数(%)", "sudden_volume_growth", "9"),
    ("舆情风险指数(%)", "public_opinion_risk", "8"),
    ("高风险邻居占比(%)", "graph_high_risk_neighbor_ratio", "12"),
    ("交易集中度(%)", "graph_transaction_concentration", "35"),
    ("资金流/物流不匹配率(%)", "graph_flow_mismatch_rate", "10"),
    ("社区风险密度(%)", "graph_community_risk_density", "15"),
]


EXAMPLES = {
    "优质合作社": {
        "name": "漳州杨梅绿色示范合作社",
        "role_label": "合作社",
        "inspection_pass_rate": "98",
        "certificate_upload_rate": "96",
        "violation_count_12m": "0",
        "major_incident_flag": "0",
        "return_complaint_rate": "1.2",
        "detection_frequency": "94",
        "traceability_completeness": "96",
        "cold_chain_usage_rate": "92",
        "green_packaging_rate": "88",
        "legal_preservation_rate": "97",
        "loss_rate": "4",
        "carbon_reduction_score": "92",
        "monthly_transaction_amount": "120",
        "transaction_stability": "94",
        "price_volatility": "5",
        "order_fulfillment_rate": "97",
        "receivable_days": "12",
        "repayment_score": "96",
        "credit_utilization_rate": "35",
        "overdue_count_12m": "0",
        "account_flow_stability": "94",
        "night_trade_rate": "2",
        "sudden_volume_growth": "5",
        "public_opinion_risk": "3",
        "graph_high_risk_neighbor_ratio": "5",
        "graph_transaction_concentration": "28",
        "graph_flow_mismatch_rate": "6",
        "graph_community_risk_density": "7",
    },
    "普通农户": {
        "name": "浮宫镇杨梅种植户A",
        "role_label": "农户",
        "inspection_pass_rate": "90",
        "certificate_upload_rate": "76",
        "violation_count_12m": "0",
        "major_incident_flag": "0",
        "return_complaint_rate": "3.6",
        "detection_frequency": "70",
        "traceability_completeness": "72",
        "cold_chain_usage_rate": "58",
        "green_packaging_rate": "55",
        "legal_preservation_rate": "86",
        "loss_rate": "13",
        "carbon_reduction_score": "62",
        "monthly_transaction_amount": "18",
        "transaction_stability": "72",
        "price_volatility": "16",
        "order_fulfillment_rate": "81",
        "receivable_days": "32",
        "repayment_score": "78",
        "credit_utilization_rate": "58",
        "overdue_count_12m": "0",
        "account_flow_stability": "73",
        "night_trade_rate": "9",
        "sudden_volume_growth": "18",
        "public_opinion_risk": "16",
        "graph_high_risk_neighbor_ratio": "22",
        "graph_transaction_concentration": "46",
        "graph_flow_mismatch_rate": "18",
        "graph_community_risk_density": "24",
    },
    "高风险收购点": {
        "name": "白水镇风险收购点X",
        "role_label": "收购点",
        "inspection_pass_rate": "76",
        "certificate_upload_rate": "35",
        "violation_count_12m": "1",
        "major_incident_flag": "0",
        "return_complaint_rate": "8.5",
        "detection_frequency": "42",
        "traceability_completeness": "38",
        "cold_chain_usage_rate": "28",
        "green_packaging_rate": "24",
        "legal_preservation_rate": "52",
        "loss_rate": "22",
        "carbon_reduction_score": "28",
        "monthly_transaction_amount": "95",
        "transaction_stability": "46",
        "price_volatility": "32",
        "order_fulfillment_rate": "61",
        "receivable_days": "58",
        "repayment_score": "55",
        "credit_utilization_rate": "86",
        "overdue_count_12m": "2",
        "account_flow_stability": "45",
        "night_trade_rate": "28",
        "sudden_volume_growth": "72",
        "public_opinion_risk": "65",
        "graph_high_risk_neighbor_ratio": "58",
        "graph_transaction_concentration": "72",
        "graph_flow_mismatch_rate": "44",
        "graph_community_risk_density": "52",
    },
}


class GreenRiskGui:
    def __init__(self) -> None:
        self.model = GreenRiskGNN(seed=42)
        self.model.generate_demo_data(500)
        self.root = Tk()
        self.root.title("GreenRisk-GNN 杨梅绿色供应链图谱风控模型")
        self.root.geometry("1160x760")
        self.variables: dict[str, StringVar] = {}
        self._build_ui()
        self._load_example("优质合作社")

    def run(self) -> None:
        self.root.mainloop()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill=BOTH, expand=True)

        top = ttk.Frame(main)
        top.pack(fill="x")
        ttk.Label(top, text="GreenRisk-GNN 输入演示窗口", font=("Microsoft YaHei", 18, "bold")).pack(side=LEFT)
        ttk.Label(top, text="现场填写数据 -> 立即输出评分、等级、授信和解释", foreground="#46624f").pack(side=RIGHT)

        body = ttk.Frame(main)
        body.pack(fill=BOTH, expand=True, pady=12)
        form = ttk.LabelFrame(body, text="主体输入数据", padding=10)
        form.pack(side=LEFT, fill=BOTH, expand=True)
        output = ttk.LabelFrame(body, text="模型输出结果", padding=10)
        output.pack(side=RIGHT, fill=BOTH, expand=True, padx=(12, 0))

        for idx, (label, key, default) in enumerate(FIELD_SPECS):
            row = idx // 2
            col = (idx % 2) * 2
            ttk.Label(form, text=label).grid(row=row, column=col, sticky="w", padx=4, pady=4)
            var = StringVar(value=default)
            self.variables[key] = var
            if key == "role_label":
                widget = ttk.Combobox(form, textvariable=var, values=list(ROLE_OPTIONS), state="readonly", width=18)
            else:
                widget = ttk.Entry(form, textvariable=var, width=20)
            widget.grid(row=row, column=col + 1, sticky="ew", padx=4, pady=4)
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        buttons = ttk.Frame(form)
        buttons.grid(row=(len(FIELD_SPECS) + 1) // 2, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        for name in EXAMPLES:
            ttk.Button(buttons, text=f"载入{name}", command=lambda n=name: self._load_example(n)).pack(side=LEFT, padx=4)
        ttk.Button(buttons, text="开始评分", command=self._score_current).pack(side=RIGHT, padx=4)

        self.result_text = ttk.Label(output, text="点击“开始评分”后显示结果", justify=LEFT, font=("Microsoft YaHei", 11))
        self.result_text.pack(anchor="nw", fill=BOTH, expand=True)

    def _load_example(self, name: str) -> None:
        for key, value in EXAMPLES[name].items():
            self.variables[key].set(value)
        self._score_current()

    def _score_current(self) -> None:
        try:
            entity = self._entity_from_form()
            self.model.entities[entity.entity_id] = entity
            result = self.model.score_entity(entity.entity_id)
        except Exception as exc:
            messagebox.showerror("输入错误", f"请检查输入数据：\n{exc}")
            return

        manual = "是" if result.manual_review else "否"
        tags = "；".join(result.risk_tags)
        risks = "\n".join(f"  - {item}" for item in result.top_risk_reasons)
        positives = "\n".join(f"  - {item}" for item in result.top_positive_reasons)
        text = f"""主体：{result.name}（{result.role}）

绿色信用评分：{result.green_credit_score} / 100
最终等级：{result.grade}级
质量安全风险概率：{result.quality_risk_probability}
金融违约风险概率：{result.finance_default_probability}
供应链传染风险：{result.graph_contagion_risk}
综合风险分：{result.comprehensive_risk}
异常检测分：{result.anomaly_score}
规则引擎风险：{result.rule_risk}

金融决策建议：
  - 建议授信额度：{result.credit_limit_wan} 万元
  - 利率优惠：{result.interest_discount_bp} BP
  - 保险费率折扣：{result.insurance_discount_pct}%
  - 是否人工审核：{manual}

风险标签：
  {tags}

前三个风险原因：
{risks}

前三个正向原因：
{positives}
"""
        self.result_text.configure(text=text)

    def _entity_from_form(self) -> Entity:
        def text(key: str) -> str:
            return self.variables[key].get().strip()

        def ratio(key: str) -> float:
            value = float(text(key))
            if not 0 <= value <= 100:
                raise ValueError(f"{key} 必须在 0-100 之间")
            return value / 100

        def number(key: str) -> float:
            return float(text(key))

        def integer(key: str) -> int:
            return int(float(text(key)))

        role_label = text("role_label")
        if role_label not in ROLE_OPTIONS:
            raise ValueError("主体类型不正确")

        graph_features = {
            "degree_centrality": 0.45,
            "high_risk_neighbor_ratio": ratio("graph_high_risk_neighbor_ratio"),
            "transaction_concentration": ratio("graph_transaction_concentration"),
            "flow_mismatch_rate": ratio("graph_flow_mismatch_rate"),
            "community_risk_density": ratio("graph_community_risk_density"),
        }

        entity = Entity(
            entity_id="DEMO001",
            name=text("name") or "现场演示主体",
            role=ROLE_OPTIONS[role_label],
            inspection_pass_rate=ratio("inspection_pass_rate"),
            certificate_upload_rate=ratio("certificate_upload_rate"),
            violation_count_12m=integer("violation_count_12m"),
            major_incident_flag=integer("major_incident_flag"),
            return_complaint_rate=ratio("return_complaint_rate"),
            detection_frequency=ratio("detection_frequency"),
            traceability_completeness=ratio("traceability_completeness"),
            cold_chain_usage_rate=ratio("cold_chain_usage_rate"),
            green_packaging_rate=ratio("green_packaging_rate"),
            legal_preservation_rate=ratio("legal_preservation_rate"),
            loss_rate=ratio("loss_rate"),
            carbon_reduction_score=number("carbon_reduction_score"),
            monthly_transaction_amount=number("monthly_transaction_amount"),
            transaction_stability=ratio("transaction_stability"),
            price_volatility=ratio("price_volatility"),
            order_fulfillment_rate=ratio("order_fulfillment_rate"),
            receivable_days=number("receivable_days"),
            repayment_score=ratio("repayment_score"),
            credit_utilization_rate=ratio("credit_utilization_rate"),
            overdue_count_12m=integer("overdue_count_12m"),
            account_flow_stability=ratio("account_flow_stability"),
            night_trade_rate=ratio("night_trade_rate"),
            sudden_volume_growth=ratio("sudden_volume_growth"),
            public_opinion_risk=ratio("public_opinion_risk"),
            graph_features=graph_features,
        )
        return entity


def main() -> None:
    app = GreenRiskGui()
    app.run()


if __name__ == "__main__":
    main()
