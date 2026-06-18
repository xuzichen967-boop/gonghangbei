"""
GreenRisk-GNN: Yangmei green supply-chain risk scoring demo.

This is a dependency-free implementation for contest demos. It keeps the
planned architecture: rule engine, ML-style scoring, graph risk, anomaly
detection, model fusion, and explanation output.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median
from typing import Any


ROLE_NAMES = {
    "farmer": "农户",
    "coop": "合作社",
    "collector": "收购点",
    "cold_chain": "冷链企业",
    "buyer": "采购企业",
}

ROLE_PREFIXES = {
    "farmer": "FA",
    "coop": "CP",
    "collector": "CT",
    "cold_chain": "CC",
    "buyer": "BY",
}


@dataclass
class Entity:
    entity_id: str
    name: str
    role: str
    inspection_pass_rate: float
    certificate_upload_rate: float
    violation_count_12m: int
    major_incident_flag: int
    return_complaint_rate: float
    detection_frequency: float
    traceability_completeness: float
    cold_chain_usage_rate: float
    green_packaging_rate: float
    legal_preservation_rate: float
    loss_rate: float
    carbon_reduction_score: float
    monthly_transaction_amount: float
    transaction_stability: float
    price_volatility: float
    order_fulfillment_rate: float
    receivable_days: float
    repayment_score: float
    credit_utilization_rate: float
    overdue_count_12m: int
    account_flow_stability: float
    night_trade_rate: float
    sudden_volume_growth: float
    public_opinion_risk: float
    label_quality_high_risk: int = 0
    label_finance_high_risk: int = 0
    label_green_excellent: int = 0
    graph_features: dict[str, float] = field(default_factory=dict)

    def feature_dict(self) -> dict[str, float]:
        data = self.__dict__.copy()
        data.pop("graph_features", None)
        for key, value in self.graph_features.items():
            data[f"graph_{key}"] = value
        return {
            key: float(value)
            for key, value in data.items()
            if isinstance(value, (int, float)) and not key.startswith("label_")
        }


@dataclass
class Edge:
    source: str
    target: str
    relation: str
    amount: float
    logistics_match_rate: float
    fund_flow_match_rate: float


@dataclass
class ScoreResult:
    entity_id: str
    name: str
    role: str
    green_credit_score: int
    grade: str
    quality_risk_probability: float
    finance_default_probability: float
    graph_contagion_risk: str
    comprehensive_risk: float
    anomaly_score: float
    rule_risk: float
    credit_limit_wan: float
    interest_discount_bp: int
    insurance_discount_pct: int
    manual_review: bool
    risk_tags: list[str]
    top_risk_reasons: list[str]
    top_positive_reasons: list[str]


class GreenRiskGNN:
    def __init__(self, seed: int = 42) -> None:
        self.random = random.Random(seed)
        self.entities: dict[str, Entity] = {}
        self.edges: list[Edge] = []
        self.neighbors: dict[str, set[str]] = defaultdict(set)
        self.anomaly_baseline: dict[str, tuple[float, float]] = {}

    def generate_demo_data(self, entity_count: int = 500) -> None:
        entity_count = max(200, min(entity_count, 1000))
        role_counts = {
            "farmer": max(20, int(entity_count * 0.58)),
            "coop": max(8, int(entity_count * 0.12)),
            "collector": max(8, int(entity_count * 0.14)),
            "cold_chain": max(5, int(entity_count * 0.08)),
        }
        role_counts["buyer"] = max(5, entity_count - sum(role_counts.values()))

        for role, count in role_counts.items():
            for idx in range(count):
                entity = self._make_entity(role, idx + 1)
                self.entities[entity.entity_id] = entity

        self._make_supply_chain_edges()
        self._derive_labels()
        self._compute_graph_features()
        self._fit_anomaly_baseline()

    def score_all(self) -> list[ScoreResult]:
        return [self.score_entity(entity_id) for entity_id in sorted(self.entities)]

    def score_entity(self, entity_id: str) -> ScoreResult:
        entity = self.entities[entity_id]
        feature_values = entity.feature_dict()
        quality_risk = self._quality_risk_probability(feature_values)
        finance_risk = self._finance_risk_probability(feature_values)
        graph_risk = self._graph_risk(entity)
        anomaly_score = self._anomaly_score(feature_values)
        rule_risk, rule_tags = self._rule_risk(entity)

        comprehensive_risk = (
            0.40 * ((quality_risk * 0.6 + finance_risk * 0.4) * 100)
            + 0.25 * graph_risk
            + 0.20 * anomaly_score
            + 0.15 * rule_risk
        )
        green_credit_score = max(0, min(100, round(100 - comprehensive_risk)))
        grade = self._grade(green_credit_score, entity)
        credit_limit_wan, discount_bp, insurance_discount = self._financial_policy(
            grade, entity.role, feature_values["monthly_transaction_amount"]
        )
        manual_review = grade in {"C", "D"} or bool(rule_tags) or anomaly_score >= 65
        risk_tags = self._risk_tags(entity, quality_risk, finance_risk, graph_risk, anomaly_score, rule_tags)
        top_risk, top_positive = self._explain(feature_values, entity)

        return ScoreResult(
            entity_id=entity.entity_id,
            name=entity.name,
            role=ROLE_NAMES[entity.role],
            green_credit_score=green_credit_score,
            grade=grade,
            quality_risk_probability=round(quality_risk, 3),
            finance_default_probability=round(finance_risk, 3),
            graph_contagion_risk=self._graph_level(graph_risk),
            comprehensive_risk=round(comprehensive_risk, 2),
            anomaly_score=round(anomaly_score, 2),
            rule_risk=round(rule_risk, 2),
            credit_limit_wan=credit_limit_wan,
            interest_discount_bp=discount_bp,
            insurance_discount_pct=insurance_discount,
            manual_review=manual_review,
            risk_tags=risk_tags,
            top_risk_reasons=top_risk,
            top_positive_reasons=top_positive,
        )

    def export(self, out_dir: Path) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        results = self.score_all()
        self._write_entities(out_dir / "entities.csv")
        self._write_edges(out_dir / "edges.csv")
        self._write_results(out_dir / "scores.csv", results)
        self._write_results_json(out_dir / "scores.json", results)
        self._write_html_report(out_dir / "report.html", results)

    def _make_entity(self, role: str, idx: int) -> Entity:
        entity_id = f"{ROLE_PREFIXES[role]}{idx:04d}"
        good = self.random.random()
        if good < 0.16:
            risk_band = "high"
        elif good < 0.48:
            risk_band = "mid"
        else:
            risk_band = "low"

        def beta_scaled(a: float, b: float, lo: float = 0.0, hi: float = 1.0) -> float:
            return lo + (hi - lo) * self.random.betavariate(a, b)

        if risk_band == "low":
            quality = beta_scaled(9, 2, 0.82, 1.0)
            green = beta_scaled(7, 2, 0.65, 1.0)
            credit = beta_scaled(8, 2, 0.70, 1.0)
            violation = 1 if self.random.random() < 0.02 else 0
        elif risk_band == "mid":
            quality = beta_scaled(5, 4, 0.55, 0.95)
            green = beta_scaled(4, 4, 0.35, 0.90)
            credit = beta_scaled(5, 4, 0.45, 0.90)
            violation = 1 if self.random.random() < 0.10 else 0
        else:
            quality = beta_scaled(2, 6, 0.35, 0.82)
            green = beta_scaled(2, 5, 0.15, 0.70)
            credit = beta_scaled(3, 5, 0.20, 0.78)
            violation = self.random.choice([0, 1, 1, 2])

        role_multiplier = {
            "farmer": 0.7,
            "coop": 2.2,
            "collector": 3.2,
            "cold_chain": 4.0,
            "buyer": 7.5,
        }[role]
        monthly_amount = round(self.random.uniform(5, 45) * role_multiplier, 2)
        major_incident = 1 if risk_band == "high" and self.random.random() < 0.05 else 0

        return Entity(
            entity_id=entity_id,
            name=f"漳州杨梅{ROLE_NAMES[role]}{idx:03d}",
            role=role,
            inspection_pass_rate=round(quality, 4),
            certificate_upload_rate=round(max(0, min(1, quality + self.random.uniform(-0.18, 0.10))), 4),
            violation_count_12m=violation,
            major_incident_flag=major_incident,
            return_complaint_rate=round(max(0, 0.12 * (1 - quality) + self.random.uniform(0, 0.035)), 4),
            detection_frequency=round(max(0, min(1, quality + self.random.uniform(-0.15, 0.18))), 4),
            traceability_completeness=round(max(0, min(1, (quality + green) / 2 + self.random.uniform(-0.12, 0.12))), 4),
            cold_chain_usage_rate=round(max(0, min(1, green + self.random.uniform(-0.18, 0.12))), 4),
            green_packaging_rate=round(max(0, min(1, green + self.random.uniform(-0.22, 0.16))), 4),
            legal_preservation_rate=round(max(0, min(1, quality + self.random.uniform(-0.10, 0.12))), 4),
            loss_rate=round(max(0.02, 0.24 * (1 - green) + self.random.uniform(0, 0.06)), 4),
            carbon_reduction_score=round(max(0, min(100, green * 100 + self.random.uniform(-8, 10))), 2),
            monthly_transaction_amount=monthly_amount,
            transaction_stability=round(max(0, min(1, credit + self.random.uniform(-0.12, 0.12))), 4),
            price_volatility=round(max(0.02, 0.34 * (1 - credit) + self.random.uniform(0, 0.08)), 4),
            order_fulfillment_rate=round(max(0, min(1, credit + self.random.uniform(-0.15, 0.10))), 4),
            receivable_days=round(max(3, 75 * (1 - credit) + self.random.uniform(5, 30)), 1),
            repayment_score=round(max(0, min(1, credit + self.random.uniform(-0.10, 0.12))), 4),
            credit_utilization_rate=round(max(0.05, min(1, 0.75 - credit * 0.35 + self.random.uniform(-0.1, 0.16))), 4),
            overdue_count_12m=max(0, int((1 - credit) * 4 + self.random.choice([0, 0, 0, 1]))),
            account_flow_stability=round(max(0, min(1, credit + self.random.uniform(-0.16, 0.10))), 4),
            night_trade_rate=round(max(0, min(1, 0.05 + (1 - quality) * 0.22 + self.random.uniform(0, 0.08))), 4),
            sudden_volume_growth=round(max(0, (1 - credit) * 0.75 + self.random.uniform(0, 0.28)), 4),
            public_opinion_risk=round(max(0, min(1, (1 - quality) * 0.55 + violation * 0.18 + self.random.uniform(0, 0.16))), 4),
        )

    def _make_supply_chain_edges(self) -> None:
        farmers = self._ids_by_role("farmer")
        coops = self._ids_by_role("coop")
        collectors = self._ids_by_role("collector")
        cold_chains = self._ids_by_role("cold_chain")
        buyers = self._ids_by_role("buyer")

        for farmer in farmers:
            coop = self.random.choice(coops)
            self._add_edge(farmer, coop, "供货")
            if self.random.random() < 0.36:
                self._add_edge(farmer, self.random.choice(collectors), "收购")

        for coop in coops:
            for collector in self.random.sample(collectors, k=self.random.randint(1, min(4, len(collectors)))):
                self._add_edge(coop, collector, "收购")
            self._add_edge(coop, self.random.choice(cold_chains), "物流")

        for collector in collectors:
            self._add_edge(collector, self.random.choice(cold_chains), "物流")
            for buyer in self.random.sample(buyers, k=self.random.randint(1, min(3, len(buyers)))):
                self._add_edge(collector, buyer, "销售")

        for cold_chain in cold_chains:
            self._add_edge(cold_chain, self.random.choice(buyers), "配送")

    def _add_edge(self, source: str, target: str, relation: str) -> None:
        source_amount = self.entities[source].monthly_transaction_amount
        target_amount = self.entities[target].monthly_transaction_amount
        amount = round((source_amount + target_amount) * self.random.uniform(0.15, 0.65), 2)
        quality_pair = (
            self.entities[source].traceability_completeness + self.entities[target].traceability_completeness
        ) / 2
        logistics_match = max(0, min(1, quality_pair + self.random.uniform(-0.18, 0.12)))
        fund_match = max(0, min(1, self.entities[target].account_flow_stability + self.random.uniform(-0.18, 0.10)))
        edge = Edge(source, target, relation, amount, round(logistics_match, 4), round(fund_match, 4))
        self.edges.append(edge)
        self.neighbors[source].add(target)
        self.neighbors[target].add(source)

    def _derive_labels(self) -> None:
        for entity in self.entities.values():
            quality_bad = (
                entity.inspection_pass_rate < 0.82
                or entity.violation_count_12m > 0
                or entity.major_incident_flag
                or entity.return_complaint_rate > 0.06
            )
            finance_bad = (
                entity.repayment_score < 0.62
                or entity.overdue_count_12m >= 2
                or entity.transaction_stability < 0.55
                or entity.credit_utilization_rate > 0.82
            )
            green_good = (
                entity.inspection_pass_rate >= 0.94
                and entity.cold_chain_usage_rate >= 0.78
                and entity.traceability_completeness >= 0.84
                and entity.violation_count_12m == 0
                and entity.repayment_score >= 0.78
            )
            entity.label_quality_high_risk = int(quality_bad)
            entity.label_finance_high_risk = int(finance_bad)
            entity.label_green_excellent = int(green_good)

    def _compute_graph_features(self) -> None:
        max_degree = max((len(v) for v in self.neighbors.values()), default=1)
        for entity_id, entity in self.entities.items():
            neighbors = list(self.neighbors[entity_id])
            if neighbors:
                high_risk_neighbors = sum(
                    self.entities[n].label_quality_high_risk or self.entities[n].label_finance_high_risk
                    for n in neighbors
                )
                neighbor_high_risk_ratio = high_risk_neighbors / len(neighbors)
            else:
                neighbor_high_risk_ratio = 0.0

            related_edges = [e for e in self.edges if e.source == entity_id or e.target == entity_id]
            total_amount = sum(e.amount for e in related_edges) or 1.0
            max_amount = max((e.amount for e in related_edges), default=0.0)
            concentration = max_amount / total_amount
            mismatch = 1 - (
                sum((e.logistics_match_rate + e.fund_flow_match_rate) / 2 for e in related_edges)
                / len(related_edges)
                if related_edges
                else 1
            )
            two_hop_risk = self._two_hop_risk(entity_id)
            entity.graph_features = {
                "degree_centrality": len(neighbors) / max_degree,
                "high_risk_neighbor_ratio": neighbor_high_risk_ratio,
                "transaction_concentration": concentration,
                "flow_mismatch_rate": max(0, min(1, mismatch)),
                "community_risk_density": two_hop_risk,
            }

    def _two_hop_risk(self, entity_id: str) -> float:
        seen = {entity_id}
        queue = deque([(entity_id, 0)])
        nodes = []
        while queue:
            current, depth = queue.popleft()
            if depth == 2:
                continue
            for neighbor in self.neighbors[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    nodes.append(neighbor)
                    queue.append((neighbor, depth + 1))
        if not nodes:
            return 0.0
        risk_count = sum(
            self.entities[n].label_quality_high_risk or self.entities[n].label_finance_high_risk for n in nodes
        )
        return risk_count / len(nodes)

    def _fit_anomaly_baseline(self) -> None:
        features = [
            "price_volatility",
            "night_trade_rate",
            "sudden_volume_growth",
            "return_complaint_rate",
            "monthly_transaction_amount",
            "graph_high_risk_neighbor_ratio",
            "graph_flow_mismatch_rate",
        ]
        rows = [entity.feature_dict() for entity in self.entities.values()]
        for feature in features:
            values = [row[feature] for row in rows]
            med = median(values)
            mad = median([abs(value - med) for value in values]) or 1e-6
            self.anomaly_baseline[feature] = (med, mad)

    def _quality_risk_probability(self, f: dict[str, float]) -> float:
        z = (
            -4.2
            + 3.4 * (1 - f["inspection_pass_rate"])
            + 2.2 * (1 - f["certificate_upload_rate"])
            + 2.8 * min(1, f["violation_count_12m"] / 2)
            + 2.2 * f["major_incident_flag"]
            + 9.0 * f["return_complaint_rate"]
            + 1.9 * (1 - f["traceability_completeness"])
            + 1.4 * (1 - f["legal_preservation_rate"])
            + 0.9 * f["public_opinion_risk"]
        )
        return self._sigmoid(z)

    def _finance_risk_probability(self, f: dict[str, float]) -> float:
        z = (
            -3.8
            + 2.5 * (1 - f["repayment_score"])
            + 1.8 * (1 - f["transaction_stability"])
            + 0.035 * f["receivable_days"]
            + 1.6 * f["credit_utilization_rate"]
            + 0.8 * min(1, f["overdue_count_12m"] / 3)
            + 1.4 * (1 - f["account_flow_stability"])
            + 0.9 * f["price_volatility"]
        )
        return self._sigmoid(z)

    def _graph_risk(self, entity: Entity) -> float:
        g = entity.graph_features
        risk = (
            42 * g["high_risk_neighbor_ratio"]
            + 20 * g["transaction_concentration"]
            + 22 * g["flow_mismatch_rate"]
            + 16 * g["community_risk_density"]
        )
        return max(0, min(100, risk))

    def _anomaly_score(self, f: dict[str, float]) -> float:
        weighted_scores = []
        weights = {
            "price_volatility": 1.0,
            "night_trade_rate": 1.25,
            "sudden_volume_growth": 1.15,
            "return_complaint_rate": 1.3,
            "monthly_transaction_amount": 0.65,
            "graph_high_risk_neighbor_ratio": 1.2,
            "graph_flow_mismatch_rate": 1.1,
        }
        for feature, (med, mad) in self.anomaly_baseline.items():
            robust_z = max(0.0, (f[feature] - med) / (1.4826 * mad))
            weighted_scores.append(min(100, robust_z * 18) * weights[feature])
        return max(0, min(100, sum(weighted_scores) / sum(weights.values())))

    def _rule_risk(self, entity: Entity) -> tuple[float, list[str]]:
        risk = 0.0
        tags = []
        if entity.major_incident_flag:
            risk = max(risk, 100)
            tags.append("重大食品安全事件关联")
        if entity.violation_count_12m > 0:
            risk = max(risk, 72 + min(20, entity.violation_count_12m * 8))
            tags.append("近一年存在违规记录")
        if entity.inspection_pass_rate < 0.80:
            risk = max(risk, 65)
            tags.append("抽检合格率低于80%")
        if entity.traceability_completeness < 0.50:
            risk = max(risk, 48)
            tags.append("批次追溯完整度不足")
        if entity.overdue_count_12m >= 3:
            risk = max(risk, 52)
            tags.append("金融逾期次数偏高")
        return risk, tags

    def _grade(self, score: int, entity: Entity) -> str:
        if entity.major_incident_flag:
            return "D"
        if entity.violation_count_12m > 0 and score > 69:
            return "C"
        if score >= 90:
            return "S"
        if score >= 80:
            return "A"
        if score >= 70:
            return "B"
        if score >= 60:
            return "C"
        return "D"

    def _financial_policy(self, grade: str, role: str, monthly_amount: float) -> tuple[float, int, int]:
        role_factor = {"farmer": 1.6, "coop": 2.4, "collector": 2.8, "cold_chain": 3.2, "buyer": 3.8}[role]
        grade_factor = {"S": 3.2, "A": 2.5, "B": 1.7, "C": 0.8, "D": 0.0}[grade]
        limit = round(monthly_amount * role_factor * grade_factor, 1)
        discount = {"S": 40, "A": 30, "B": 12, "C": 0, "D": 0}[grade]
        insurance = {"S": 20, "A": 15, "B": 6, "C": 0, "D": 0}[grade]
        return limit, discount, insurance

    def _risk_tags(
        self,
        entity: Entity,
        quality_risk: float,
        finance_risk: float,
        graph_risk: float,
        anomaly_score: float,
        rule_tags: list[str],
    ) -> list[str]:
        tags = list(rule_tags)
        if quality_risk >= 0.55:
            tags.append("质量安全风险偏高")
        if finance_risk >= 0.55:
            tags.append("金融违约风险偏高")
        if graph_risk >= 55:
            tags.append("供应链传染风险偏高")
        if anomaly_score >= 65:
            tags.append("异常交易预警")
        if entity.public_opinion_risk >= 0.55:
            tags.append("舆情风险预警")
        return tags or ["暂无显著风险"]

    def _explain(self, f: dict[str, float], entity: Entity) -> tuple[list[str], list[str]]:
        risk_reasons = {
            "高风险邻居占比高": 34 * f.get("graph_high_risk_neighbor_ratio", 0),
            "投诉/退货率上升": 260 * f["return_complaint_rate"],
            "价格波动异常": 58 * f["price_volatility"],
            "冷链记录缺失": 22 * (1 - f["cold_chain_usage_rate"]),
            "批次追溯不完整": 25 * (1 - f["traceability_completeness"]),
            "夜间交易占比偏高": 42 * f["night_trade_rate"],
            "资金流/物流匹配度低": 30 * f.get("graph_flow_mismatch_rate", 0),
            "历史违规记录": 45 * min(1, f["violation_count_12m"]),
        }
        positive_reasons = {
            "抽检合格率高": 26 * f["inspection_pass_rate"],
            "交易流水稳定": 20 * f["transaction_stability"],
            "接入溯源系统完整": 22 * f["traceability_completeness"],
            "绿色包装与冷链表现好": 18 * ((f["green_packaging_rate"] + f["cold_chain_usage_rate"]) / 2),
            "还款表现良好": 18 * f["repayment_score"],
            "核心供应链关系稳定": 12 * (1 - f.get("graph_transaction_concentration", 0)),
        }
        if entity.major_incident_flag:
            risk_reasons["重大食品安全事件关联"] = 100
        top_risk = [name for name, _ in sorted(risk_reasons.items(), key=lambda item: item[1], reverse=True)[:3]]
        top_positive = [name for name, _ in sorted(positive_reasons.items(), key=lambda item: item[1], reverse=True)[:3]]
        return top_risk, top_positive

    def _ids_by_role(self, role: str) -> list[str]:
        return [entity_id for entity_id, entity in self.entities.items() if entity.role == role]

    def _graph_level(self, graph_risk: float) -> str:
        if graph_risk >= 60:
            return "高"
        if graph_risk >= 35:
            return "中"
        return "低"

    def _sigmoid(self, z: float) -> float:
        return 1 / (1 + math.exp(-max(-50, min(50, z))))

    def _write_entities(self, path: Path) -> None:
        rows = [entity.feature_dict() | {"entity_id": entity.entity_id, "name": entity.name, "role": ROLE_NAMES[entity.role]} for entity in self.entities.values()]
        self._write_csv(path, rows)

    def _write_edges(self, path: Path) -> None:
        rows = [edge.__dict__ for edge in self.edges]
        self._write_csv(path, rows)

    def _write_results(self, path: Path, results: list[ScoreResult]) -> None:
        rows = [self._result_to_row(result) for result in results]
        self._write_csv(path, rows)

    def _write_results_json(self, path: Path, results: list[ScoreResult]) -> None:
        path.write_text(json.dumps([self._result_to_row(r) for r in results], ensure_ascii=False, indent=2), encoding="utf-8")

    def _write_csv(self, path: Path, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    def _result_to_row(self, result: ScoreResult) -> dict[str, Any]:
        data = result.__dict__.copy()
        data["risk_tags"] = "；".join(result.risk_tags)
        data["top_risk_reasons"] = "；".join(result.top_risk_reasons)
        data["top_positive_reasons"] = "；".join(result.top_positive_reasons)
        return data

    def _write_html_report(self, path: Path, results: list[ScoreResult]) -> None:
        from greenrisk_web_ui import build_report_html

        path.write_text(build_report_html(results), encoding="utf-8")
        return

        grade_counts = defaultdict(int)
        for result in results:
            grade_counts[result.grade] += 1
        risky = sorted(results, key=lambda item: item.comprehensive_risk, reverse=True)[:12]
        excellent = sorted(results, key=lambda item: item.green_credit_score, reverse=True)[:12]
        samples = [risky[0], excellent[0], next(r for r in results if r.grade in {"B", "C"})]
        html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>GreenRisk-GNN 模型演示报告</title>
  <style>
    body {{ margin: 0; font-family: Arial, "Microsoft YaHei", sans-serif; color: #17201b; background: #f6f8f5; }}
    header {{ padding: 34px 46px; background: #0f3d2e; color: white; }}
    main {{ padding: 28px 46px 60px; }}
    h1 {{ margin: 0 0 10px; font-size: 30px; }}
    h2 {{ margin-top: 34px; color: #0f3d2e; }}
    .grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; }}
    .card {{ background: white; border: 1px solid #dfe7df; border-radius: 8px; padding: 16px; }}
    .num {{ font-size: 30px; font-weight: 700; }}
    table {{ width: 100%; border-collapse: collapse; background: white; border: 1px solid #dfe7df; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid #e7eee7; text-align: left; font-size: 14px; }}
    th {{ background: #e9f2ea; color: #173f2d; }}
    .badge {{ display: inline-block; min-width: 32px; text-align: center; padding: 4px 8px; border-radius: 16px; color: white; font-weight: 700; }}
    .S {{ background: #0f7a4a; }} .A {{ background: #3b915e; }} .B {{ background: #8a9b22; }} .C {{ background: #c47b21; }} .D {{ background: #b73535; }}
    .small {{ color: #5b665f; font-size: 13px; }}
    .demo-panel {{ display: grid; grid-template-columns: minmax(420px, 1.15fr) minmax(360px, 0.85fr); gap: 18px; align-items: start; }}
    .form-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px 14px; }}
    label {{ display: grid; gap: 5px; font-size: 13px; color: #314339; }}
    input, select {{ height: 34px; border: 1px solid #cbd8cc; border-radius: 6px; padding: 0 9px; font-size: 14px; background: #fff; }}
    button {{ border: 0; border-radius: 6px; padding: 10px 14px; background: #0f5f3c; color: white; font-weight: 700; cursor: pointer; }}
    button.secondary {{ background: #edf4ee; color: #173f2d; border: 1px solid #cbd8cc; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
    .result-score {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 12px 0; }}
    .metric {{ background: #f6f8f5; border: 1px solid #dfe7df; border-radius: 8px; padding: 12px; }}
    .metric strong {{ display: block; font-size: 24px; margin-top: 5px; }}
    .reason-list {{ margin: 8px 0 0; padding-left: 18px; }}
    @media (max-width: 980px) {{ .demo-panel, .form-grid {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <header>
    <h1>GreenRisk-GNN：杨梅绿色供应链风险识别模型</h1>
    <div>规则引擎 + 机器学习式评分 + 供应链图谱 + 异常检测 + 可解释输出</div>
  </header>
  <main>
    <section class="grid">
      {''.join(f'<div class="card"><div class="small">{grade}级主体</div><div class="num">{grade_counts[grade]}</div></div>' for grade in ["S", "A", "B", "C", "D"])}
    </section>
    <h2>现场输入评分演示</h2>
    {self._interactive_html()}
    <h2>模型输出样例</h2>
    {self._html_table(samples)}
    <h2>高风险主体 Top 12</h2>
    {self._html_table(risky)}
    <h2>绿色标杆主体 Top 12</h2>
    {self._html_table(excellent)}
    <h2>模型融合公式</h2>
    <div class="card">综合风险分 = 机器学习风险概率 40% + 图谱传染风险 25% + 异常检测风险 20% + 规则引擎风险 15%；绿色信用分 = 100 - 综合风险分。</div>
  </main>
  {self._interactive_script()}
</body>
</html>"""
        path.write_text(html, encoding="utf-8")

    def _interactive_html(self) -> str:
        return """
    <section class="demo-panel">
      <div class="card">
        <div class="form-grid">
          <label>主体名称<input id="name" value="漳州杨梅绿色示范合作社"></label>
          <label>主体类型<select id="role"><option>农户</option><option selected>合作社</option><option>收购点</option><option>冷链企业</option><option>采购企业</option></select></label>
          <label>抽检合格率(%)<input id="inspection_pass_rate" type="number" value="98"></label>
          <label>合格证上传率(%)<input id="certificate_upload_rate" type="number" value="96"></label>
          <label>近一年违规次数<input id="violation_count_12m" type="number" value="0"></label>
          <label>是否重大事件关联(0/1)<input id="major_incident_flag" type="number" value="0"></label>
          <label>投诉/退货率(%)<input id="return_complaint_rate" type="number" value="1.2"></label>
          <label>批次追溯完整度(%)<input id="traceability_completeness" type="number" value="96"></label>
          <label>冷链使用率(%)<input id="cold_chain_usage_rate" type="number" value="92"></label>
          <label>绿色包装比例(%)<input id="green_packaging_rate" type="number" value="88"></label>
          <label>合规保鲜比例(%)<input id="legal_preservation_rate" type="number" value="97"></label>
          <label>碳减排积分(0-100)<input id="carbon_reduction_score" type="number" value="92"></label>
          <label>月交易额(万元)<input id="monthly_transaction_amount" type="number" value="120"></label>
          <label>交易稳定性(%)<input id="transaction_stability" type="number" value="94"></label>
          <label>价格波动率(%)<input id="price_volatility" type="number" value="5"></label>
          <label>订单履约率(%)<input id="order_fulfillment_rate" type="number" value="97"></label>
          <label>应收账款周期(天)<input id="receivable_days" type="number" value="12"></label>
          <label>还款表现得分(%)<input id="repayment_score" type="number" value="96"></label>
          <label>授信使用率(%)<input id="credit_utilization_rate" type="number" value="35"></label>
          <label>近一年逾期次数<input id="overdue_count_12m" type="number" value="0"></label>
          <label>账户流水稳定性(%)<input id="account_flow_stability" type="number" value="94"></label>
          <label>夜间交易占比(%)<input id="night_trade_rate" type="number" value="2"></label>
          <label>交易量突增指数(%)<input id="sudden_volume_growth" type="number" value="5"></label>
          <label>舆情风险指数(%)<input id="public_opinion_risk" type="number" value="3"></label>
          <label>高风险邻居占比(%)<input id="graph_high_risk_neighbor_ratio" type="number" value="5"></label>
          <label>交易集中度(%)<input id="graph_transaction_concentration" type="number" value="28"></label>
          <label>资金流/物流不匹配率(%)<input id="graph_flow_mismatch_rate" type="number" value="6"></label>
          <label>社区风险密度(%)<input id="graph_community_risk_density" type="number" value="7"></label>
        </div>
        <div class="actions">
          <button class="secondary" onclick="loadExample('excellent')">优质合作社</button>
          <button class="secondary" onclick="loadExample('normal')">普通农户</button>
          <button class="secondary" onclick="loadExample('risky')">高风险收购点</button>
          <button onclick="scoreForm()">开始评分</button>
        </div>
      </div>
      <div class="card" id="web-result">
        <div class="small">网页端实时评分结果</div>
        <div class="result-score">
          <div class="metric">绿色信用分<strong id="score">--</strong></div>
          <div class="metric">等级<strong id="grade">--</strong></div>
          <div class="metric">人工审核<strong id="review">--</strong></div>
        </div>
        <div id="decision"></div>
        <h3>前三个风险原因</h3>
        <ul class="reason-list" id="risk-reasons"></ul>
        <h3>前三个正向原因</h3>
        <ul class="reason-list" id="positive-reasons"></ul>
      </div>
    </section>
"""

    def _interactive_script(self) -> str:
        return """
<script>
const examples = {
  excellent: {name:"漳州杨梅绿色示范合作社", role:"合作社", inspection_pass_rate:98, certificate_upload_rate:96, violation_count_12m:0, major_incident_flag:0, return_complaint_rate:1.2, traceability_completeness:96, cold_chain_usage_rate:92, green_packaging_rate:88, legal_preservation_rate:97, carbon_reduction_score:92, monthly_transaction_amount:120, transaction_stability:94, price_volatility:5, order_fulfillment_rate:97, receivable_days:12, repayment_score:96, credit_utilization_rate:35, overdue_count_12m:0, account_flow_stability:94, night_trade_rate:2, sudden_volume_growth:5, public_opinion_risk:3, graph_high_risk_neighbor_ratio:5, graph_transaction_concentration:28, graph_flow_mismatch_rate:6, graph_community_risk_density:7},
  normal: {name:"浮宫镇杨梅种植户A", role:"农户", inspection_pass_rate:90, certificate_upload_rate:76, violation_count_12m:0, major_incident_flag:0, return_complaint_rate:3.6, traceability_completeness:72, cold_chain_usage_rate:58, green_packaging_rate:55, legal_preservation_rate:86, carbon_reduction_score:62, monthly_transaction_amount:18, transaction_stability:72, price_volatility:16, order_fulfillment_rate:81, receivable_days:32, repayment_score:78, credit_utilization_rate:58, overdue_count_12m:0, account_flow_stability:73, night_trade_rate:9, sudden_volume_growth:18, public_opinion_risk:16, graph_high_risk_neighbor_ratio:22, graph_transaction_concentration:46, graph_flow_mismatch_rate:18, graph_community_risk_density:24},
  risky: {name:"白水镇风险收购点X", role:"收购点", inspection_pass_rate:76, certificate_upload_rate:35, violation_count_12m:1, major_incident_flag:0, return_complaint_rate:8.5, traceability_completeness:38, cold_chain_usage_rate:28, green_packaging_rate:24, legal_preservation_rate:52, carbon_reduction_score:28, monthly_transaction_amount:95, transaction_stability:46, price_volatility:32, order_fulfillment_rate:61, receivable_days:58, repayment_score:55, credit_utilization_rate:86, overdue_count_12m:2, account_flow_stability:45, night_trade_rate:28, sudden_volume_growth:72, public_opinion_risk:65, graph_high_risk_neighbor_ratio:58, graph_transaction_concentration:72, graph_flow_mismatch_rate:44, graph_community_risk_density:52}
};
function loadExample(key) {
  const row = examples[key];
  Object.entries(row).forEach(([id, value]) => { const el = document.getElementById(id); if (el) el.value = value; });
  scoreForm();
}
function num(id) { return Number(document.getElementById(id).value || 0); }
function ratio(id) { return Math.max(0, Math.min(1, num(id) / 100)); }
function sigmoid(z) { return 1 / (1 + Math.exp(-Math.max(-50, Math.min(50, z)))); }
function grade(score, violation, major) {
  if (major >= 1) return "D";
  if (violation > 0 && score > 69) return "C";
  if (score >= 90) return "S";
  if (score >= 80) return "A";
  if (score >= 70) return "B";
  if (score >= 60) return "C";
  return "D";
}
function scoreForm() {
  const f = {
    inspection_pass_rate: ratio("inspection_pass_rate"),
    certificate_upload_rate: ratio("certificate_upload_rate"),
    violation_count_12m: num("violation_count_12m"),
    major_incident_flag: num("major_incident_flag"),
    return_complaint_rate: ratio("return_complaint_rate"),
    traceability_completeness: ratio("traceability_completeness"),
    cold_chain_usage_rate: ratio("cold_chain_usage_rate"),
    green_packaging_rate: ratio("green_packaging_rate"),
    legal_preservation_rate: ratio("legal_preservation_rate"),
    monthly_transaction_amount: num("monthly_transaction_amount"),
    transaction_stability: ratio("transaction_stability"),
    price_volatility: ratio("price_volatility"),
    receivable_days: num("receivable_days"),
    repayment_score: ratio("repayment_score"),
    credit_utilization_rate: ratio("credit_utilization_rate"),
    overdue_count_12m: num("overdue_count_12m"),
    account_flow_stability: ratio("account_flow_stability"),
    night_trade_rate: ratio("night_trade_rate"),
    sudden_volume_growth: ratio("sudden_volume_growth"),
    public_opinion_risk: ratio("public_opinion_risk"),
    graph_high_risk_neighbor_ratio: ratio("graph_high_risk_neighbor_ratio"),
    graph_transaction_concentration: ratio("graph_transaction_concentration"),
    graph_flow_mismatch_rate: ratio("graph_flow_mismatch_rate"),
    graph_community_risk_density: ratio("graph_community_risk_density")
  };
  const qualityRisk = sigmoid(-4.2 + 3.4*(1-f.inspection_pass_rate) + 2.2*(1-f.certificate_upload_rate) + 2.8*Math.min(1,f.violation_count_12m/2) + 2.2*f.major_incident_flag + 9.0*f.return_complaint_rate + 1.9*(1-f.traceability_completeness) + 1.4*(1-f.legal_preservation_rate) + 0.9*f.public_opinion_risk);
  const financeRisk = sigmoid(-3.8 + 2.5*(1-f.repayment_score) + 1.8*(1-f.transaction_stability) + 0.035*f.receivable_days + 1.6*f.credit_utilization_rate + 0.8*Math.min(1,f.overdue_count_12m/3) + 1.4*(1-f.account_flow_stability) + 0.9*f.price_volatility);
  const graphRisk = Math.max(0, Math.min(100, 42*f.graph_high_risk_neighbor_ratio + 20*f.graph_transaction_concentration + 22*f.graph_flow_mismatch_rate + 16*f.graph_community_risk_density));
  const anomaly = Math.max(0, Math.min(100, (f.price_volatility*58 + f.night_trade_rate*42 + f.sudden_volume_growth*38 + f.return_complaint_rate*260 + f.graph_high_risk_neighbor_ratio*34 + f.graph_flow_mismatch_rate*30) / 6));
  let ruleRisk = 0;
  const tags = [];
  if (f.major_incident_flag >= 1) { ruleRisk = Math.max(ruleRisk, 100); tags.push("重大食品安全事件关联"); }
  if (f.violation_count_12m > 0) { ruleRisk = Math.max(ruleRisk, 72 + Math.min(20, f.violation_count_12m * 8)); tags.push("近一年存在违规记录"); }
  if (f.inspection_pass_rate < 0.80) { ruleRisk = Math.max(ruleRisk, 65); tags.push("抽检合格率低于80%"); }
  if (f.traceability_completeness < 0.50) { ruleRisk = Math.max(ruleRisk, 48); tags.push("批次追溯完整度不足"); }
  if (f.overdue_count_12m >= 3) { ruleRisk = Math.max(ruleRisk, 52); tags.push("金融逾期次数偏高"); }
  const comprehensive = 0.40*((qualityRisk*0.6 + financeRisk*0.4)*100) + 0.25*graphRisk + 0.20*anomaly + 0.15*ruleRisk;
  const greenScore = Math.max(0, Math.min(100, Math.round(100 - comprehensive)));
  const g = grade(greenScore, f.violation_count_12m, f.major_incident_flag);
  const role = document.getElementById("role").value;
  const roleFactor = {"农户":1.6, "合作社":2.4, "收购点":2.8, "冷链企业":3.2, "采购企业":3.8}[role] || 2.0;
  const gradeFactor = {S:3.2, A:2.5, B:1.7, C:0.8, D:0}[g];
  const discount = {S:40, A:30, B:12, C:0, D:0}[g];
  const insurance = {S:20, A:15, B:6, C:0, D:0}[g];
  const limit = (f.monthly_transaction_amount * roleFactor * gradeFactor).toFixed(1);
  const manual = (g === "C" || g === "D" || tags.length > 0 || anomaly >= 65) ? "是" : "否";
  if (qualityRisk >= 0.55) tags.push("质量安全风险偏高");
  if (financeRisk >= 0.55) tags.push("金融违约风险偏高");
  if (graphRisk >= 55) tags.push("供应链传染风险偏高");
  if (anomaly >= 65) tags.push("异常交易预警");
  if (f.public_opinion_risk >= 0.55) tags.push("舆情风险预警");
  const riskScores = {
    "高风险邻居占比高": 34*f.graph_high_risk_neighbor_ratio,
    "投诉/退货率上升": 260*f.return_complaint_rate,
    "价格波动异常": 58*f.price_volatility,
    "冷链记录缺失": 22*(1-f.cold_chain_usage_rate),
    "批次追溯不完整": 25*(1-f.traceability_completeness),
    "夜间交易占比偏高": 42*f.night_trade_rate,
    "资金流/物流匹配度低": 30*f.graph_flow_mismatch_rate,
    "历史违规记录": 45*Math.min(1, f.violation_count_12m)
  };
  const posScores = {
    "抽检合格率高": 26*f.inspection_pass_rate,
    "交易流水稳定": 20*f.transaction_stability,
    "接入溯源系统完整": 22*f.traceability_completeness,
    "绿色包装与冷链表现好": 18*((f.green_packaging_rate + f.cold_chain_usage_rate)/2),
    "还款表现良好": 18*f.repayment_score,
    "核心供应链关系稳定": 12*(1-f.graph_transaction_concentration)
  };
  const top = obj => Object.entries(obj).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0]);
  document.getElementById("score").textContent = greenScore;
  document.getElementById("grade").textContent = g;
  document.getElementById("grade").className = "badge " + g;
  document.getElementById("review").textContent = manual;
  document.getElementById("decision").innerHTML = `<p><b>主体：</b>${document.getElementById("name").value}（${role}）</p><p><b>质量风险：</b>${qualityRisk.toFixed(3)}　<b>违约风险：</b>${financeRisk.toFixed(3)}　<b>图谱风险：</b>${graphRisk >= 60 ? "高" : graphRisk >= 35 ? "中" : "低"}　<b>异常分：</b>${anomaly.toFixed(2)}</p><p><b>建议授信：</b>${limit} 万元　<b>利率优惠：</b>${discount} BP　<b>保险折扣：</b>${insurance}%</p><p><b>风险标签：</b>${tags.length ? tags.join("；") : "暂无显著风险"}</p>`;
  document.getElementById("risk-reasons").innerHTML = top(riskScores).map(x=>`<li>${x}</li>`).join("");
  document.getElementById("positive-reasons").innerHTML = top(posScores).map(x=>`<li>${x}</li>`).join("");
}
scoreForm();
</script>
"""

    def _html_table(self, results: list[ScoreResult]) -> str:
        rows = []
        for result in results:
            rows.append(
                "<tr>"
                f"<td>{result.entity_id}</td>"
                f"<td>{result.name}</td>"
                f"<td>{result.role}</td>"
                f"<td><span class='badge {result.grade}'>{result.grade}</span></td>"
                f"<td>{result.green_credit_score}</td>"
                f"<td>{result.quality_risk_probability}</td>"
                f"<td>{result.finance_default_probability}</td>"
                f"<td>{result.graph_contagion_risk}</td>"
                f"<td>{result.credit_limit_wan}</td>"
                f"<td>{result.interest_discount_bp}</td>"
                f"<td>{'是' if result.manual_review else '否'}</td>"
                f"<td>{'；'.join(result.top_risk_reasons)}</td>"
                "</tr>"
            )
        return (
            "<table><thead><tr><th>ID</th><th>主体</th><th>类型</th><th>等级</th><th>绿色信用分</th>"
            "<th>质量风险</th><th>违约风险</th><th>图谱风险</th><th>授信(万元)</th><th>利率优惠BP</th>"
            "<th>人工审核</th><th>前三风险原因</th></tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )


def run_demo(entity_count: int, out_dir: Path, entity_id: str | None = None) -> None:
    model = GreenRiskGNN(seed=42)
    model.generate_demo_data(entity_count)
    model.export(out_dir)
    if entity_id is None:
        entity_id = sorted(model.entities)[0]
    result = model.score_entity(entity_id)
    print(json.dumps(model._result_to_row(result), ensure_ascii=False, indent=2))
    print(f"\n已生成演示文件：{out_dir.resolve()}")
    print(f"HTML报告：{(out_dir / 'report.html').resolve()}")


def main() -> None:
    parser = argparse.ArgumentParser(description="GreenRisk-GNN demo")
    parser.add_argument("--count", type=int, default=500, help="模拟主体数量，范围 200-1000")
    parser.add_argument("--out", type=Path, default=Path("output"), help="输出目录")
    parser.add_argument("--entity-id", default=None, help="指定主体ID，例如 FA0001")
    args = parser.parse_args()
    run_demo(args.count, args.out, args.entity_id)


if __name__ == "__main__":
    main()
