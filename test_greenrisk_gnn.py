from pathlib import Path
from tempfile import TemporaryDirectory

from greenrisk_gnn import GreenRiskGNN


def test_model_outputs_are_complete() -> None:
    model = GreenRiskGNN(seed=7)
    model.generate_demo_data(240)
    results = model.score_all()

    assert len(results) == 240
    assert all(0 <= item.green_credit_score <= 100 for item in results)
    assert all(item.grade in {"S", "A", "B", "C", "D"} for item in results)
    assert all(len(item.top_risk_reasons) == 3 for item in results)
    assert all(len(item.top_positive_reasons) == 3 for item in results)


def test_high_risk_entities_are_restricted() -> None:
    model = GreenRiskGNN(seed=12)
    model.generate_demo_data(260)
    risky_ids = [
        entity.entity_id
        for entity in model.entities.values()
        if entity.violation_count_12m > 0 or entity.major_incident_flag
    ]
    assert risky_ids

    risky_results = [model.score_entity(entity_id) for entity_id in risky_ids[:20]]
    assert all(item.grade in {"C", "D"} or item.manual_review for item in risky_results)


def test_excellent_entities_receive_financial_incentive() -> None:
    model = GreenRiskGNN(seed=21)
    model.generate_demo_data(320)
    excellent_ids = [
        entity.entity_id
        for entity in model.entities.values()
        if entity.label_green_excellent
    ]
    assert excellent_ids

    excellent_results = [model.score_entity(entity_id) for entity_id in excellent_ids[:20]]
    assert any(item.grade in {"S", "A", "B"} for item in excellent_results)
    assert any(item.interest_discount_bp > 0 for item in excellent_results)


def test_export_files() -> None:
    model = GreenRiskGNN(seed=33)
    model.generate_demo_data(200)
    with TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        model.export(out_dir)
        assert (out_dir / "entities.csv").exists()
        assert (out_dir / "edges.csv").exists()
        assert (out_dir / "scores.csv").exists()
        assert (out_dir / "scores.json").exists()
        assert (out_dir / "report.html").exists()


if __name__ == "__main__":
    test_model_outputs_are_complete()
    test_high_risk_entities_are_restricted()
    test_excellent_entities_receive_financial_incentive()
    test_export_files()
    print("All tests passed.")
