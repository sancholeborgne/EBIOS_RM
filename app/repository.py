from __future__ import annotations

from collections import Counter
from typing import Any

from .db import get_db
from .guidance import level_to_value

ENTITY_CONFIG = {
    "business_value": {
        "table": "business_values",
        "fields": ["name", "owner", "priority", "description"],
    },
    "supporting_asset": {
        "table": "supporting_assets",
        "fields": [
            "name",
            "asset_type",
            "business_value_id",
            "security_baseline",
            "description",
        ],
    },
    "feared_event": {
        "table": "feared_events",
        "fields": [
            "name",
            "business_value_id",
            "impact_level",
            "description",
            "rationale",
        ],
    },
    "stakeholder": {
        "table": "stakeholders",
        "fields": ["name", "category", "dependency_level", "description"],
    },
    "threat_source": {
        "table": "threat_sources",
        "fields": ["name", "category", "motivation", "resources", "description"],
    },
    "risk_source_objective": {
        "table": "risk_source_objectives",
        "fields": [
            "threat_source_id",
            "target_type",
            "target_name",
            "objective",
            "rationale",
        ],
    },
    "strategic_scenario": {
        "table": "strategic_scenarios",
        "fields": [
            "title",
            "threat_source_id",
            "feared_event_id",
            "likelihood_level",
            "narrative",
            "justification",
        ],
    },
    "operational_scenario": {
        "table": "operational_scenarios",
        "fields": [
            "strategic_scenario_id",
            "title",
            "entry_point",
            "attack_path",
            "impacted_asset_id",
            "existing_controls",
            "likelihood_level",
            "technical_difficulty",
            "comments",
        ],
    },
    "treatment_plan": {
        "table": "treatment_plans",
        "fields": [
            "operational_scenario_id",
            "decision",
            "measures",
            "owner",
            "due_date",
            "residual_likelihood",
            "residual_impact",
        ],
    },
}


def list_studies() -> list[dict[str, Any]]:
    db = get_db()
    return db.execute(
        """
        SELECT
            studies.*,
            (
                SELECT COUNT(*)
                FROM strategic_scenarios
                WHERE strategic_scenarios.study_id = studies.id
            ) AS strategic_count,
            (
                SELECT COUNT(*)
                FROM treatment_plans
                WHERE treatment_plans.study_id = studies.id
            ) AS treatment_count
        FROM studies
        ORDER BY updated_at DESC, created_at DESC
        """
    ).fetchall()


def create_study(data: dict[str, str]) -> int:
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO studies (name, organization, sector, description, scope, assumptions)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["name"],
            data["organization"],
            data.get("sector"),
            data.get("description"),
            data.get("scope"),
            data.get("assumptions"),
        ),
    )
    db.commit()
    return int(cursor.lastrowid)


def update_study(study_id: int, data: dict[str, str]) -> None:
    db = get_db()
    db.execute(
        """
        UPDATE studies
        SET name = ?, organization = ?, sector = ?, description = ?, scope = ?, assumptions = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["name"],
            data["organization"],
            data.get("sector"),
            data.get("description"),
            data.get("scope"),
            data.get("assumptions"),
            study_id,
        ),
    )
    db.commit()


def get_study(study_id: int) -> dict[str, Any] | None:
    db = get_db()
    return db.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()


def save_workshop_note(
    study_id: int, workshop_number: int, summary: str, next_steps: str
) -> None:
    db = get_db()
    db.execute(
        """
        INSERT INTO workshop_notes (study_id, workshop_number, summary, next_steps)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(study_id, workshop_number)
        DO UPDATE SET summary = excluded.summary, next_steps = excluded.next_steps
        """,
        (study_id, workshop_number, summary, next_steps),
    )
    db.execute(
        "UPDATE studies SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (study_id,),
    )
    db.commit()


def create_record(study_id: int, entity: str, raw_data: dict[str, str]) -> None:
    config = ENTITY_CONFIG[entity]
    fields = config["fields"]
    values = []
    for field in fields:
        value = (raw_data.get(field) or "").strip()
        values.append(value or None)

    db = get_db()
    placeholders = ", ".join("?" for _ in fields)
    db.execute(
        f"""
        INSERT INTO {config["table"]} (study_id, {", ".join(fields)})
        VALUES (?, {placeholders})
        """,
        [study_id, *values],
    )
    db.execute(
        "UPDATE studies SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (study_id,),
    )
    db.commit()


def delete_record(study_id: int, entity: str, record_id: int) -> None:
    config = ENTITY_CONFIG[entity]
    db = get_db()
    db.execute(
        f"DELETE FROM {config['table']} WHERE id = ? AND study_id = ?",
        (record_id, study_id),
    )
    db.execute(
        "UPDATE studies SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (study_id,),
    )
    db.commit()


def get_record(study_id: int, entity: str, record_id: int) -> dict[str, Any] | None:
    config = ENTITY_CONFIG[entity]
    db = get_db()
    return db.execute(
        f"SELECT * FROM {config['table']} WHERE id = ? AND study_id = ?",
        (record_id, study_id),
    ).fetchone()


def update_record(
    study_id: int,
    entity: str,
    record_id: int,
    raw_data: dict[str, str],
) -> None:
    config = ENTITY_CONFIG[entity]
    fields = config["fields"]
    values = []
    for field in fields:
        value = (raw_data.get(field) or "").strip()
        values.append(value or None)

    assignments = ", ".join(f"{field} = ?" for field in fields)
    db = get_db()
    db.execute(
        f"""
        UPDATE {config["table"]}
        SET {assignments}
        WHERE id = ? AND study_id = ?
        """,
        [*values, record_id, study_id],
    )
    db.execute(
        "UPDATE studies SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (study_id,),
    )
    db.commit()


def get_workshop_notes(study_id: int) -> dict[int, dict[str, Any]]:
    db = get_db()
    notes = db.execute(
        "SELECT * FROM workshop_notes WHERE study_id = ?",
        (study_id,),
    ).fetchall()
    return {note["workshop_number"]: note for note in notes}


def get_study_bundle(study_id: int) -> dict[str, Any]:
    db = get_db()
    study = get_study(study_id)
    if study is None:
        return {}

    business_values = db.execute(
        "SELECT * FROM business_values WHERE study_id = ? ORDER BY id DESC",
        (study_id,),
    ).fetchall()
    supporting_assets = db.execute(
        """
        SELECT supporting_assets.*, business_values.name AS business_value_name
        FROM supporting_assets
        LEFT JOIN business_values ON business_values.id = supporting_assets.business_value_id
        WHERE supporting_assets.study_id = ?
        ORDER BY supporting_assets.id DESC
        """,
        (study_id,),
    ).fetchall()
    feared_events = db.execute(
        """
        SELECT feared_events.*, business_values.name AS business_value_name
        FROM feared_events
        LEFT JOIN business_values ON business_values.id = feared_events.business_value_id
        WHERE feared_events.study_id = ?
        ORDER BY feared_events.id DESC
        """,
        (study_id,),
    ).fetchall()
    stakeholders = db.execute(
        "SELECT * FROM stakeholders WHERE study_id = ? ORDER BY id DESC",
        (study_id,),
    ).fetchall()
    threat_sources = db.execute(
        "SELECT * FROM threat_sources WHERE study_id = ? ORDER BY id DESC",
        (study_id,),
    ).fetchall()
    risk_source_objectives = db.execute(
        """
        SELECT risk_source_objectives.*, threat_sources.name AS threat_source_name
        FROM risk_source_objectives
        LEFT JOIN threat_sources ON threat_sources.id = risk_source_objectives.threat_source_id
        WHERE risk_source_objectives.study_id = ?
        ORDER BY risk_source_objectives.id DESC
        """,
        (study_id,),
    ).fetchall()
    strategic_scenarios = db.execute(
        """
        SELECT strategic_scenarios.*,
               threat_sources.name AS threat_source_name,
               feared_events.name AS feared_event_name,
               feared_events.impact_level AS impact_level
        FROM strategic_scenarios
        LEFT JOIN threat_sources ON threat_sources.id = strategic_scenarios.threat_source_id
        LEFT JOIN feared_events ON feared_events.id = strategic_scenarios.feared_event_id
        WHERE strategic_scenarios.study_id = ?
        ORDER BY strategic_scenarios.id DESC
        """,
        (study_id,),
    ).fetchall()
    operational_scenarios = db.execute(
        """
        SELECT operational_scenarios.*,
               strategic_scenarios.title AS strategic_scenario_title,
               supporting_assets.name AS impacted_asset_name
        FROM operational_scenarios
        LEFT JOIN strategic_scenarios ON strategic_scenarios.id = operational_scenarios.strategic_scenario_id
        LEFT JOIN supporting_assets ON supporting_assets.id = operational_scenarios.impacted_asset_id
        WHERE operational_scenarios.study_id = ?
        ORDER BY operational_scenarios.id DESC
        """,
        (study_id,),
    ).fetchall()
    treatment_plans = db.execute(
        """
        SELECT treatment_plans.*,
               operational_scenarios.title AS operational_scenario_title
        FROM treatment_plans
        LEFT JOIN operational_scenarios ON operational_scenarios.id = treatment_plans.operational_scenario_id
        WHERE treatment_plans.study_id = ?
        ORDER BY treatment_plans.id DESC
        """,
        (study_id,),
    ).fetchall()

    risk_matrix = build_risk_matrix(strategic_scenarios)
    residual_matrix = build_residual_matrix(treatment_plans)
    scenario_overview = build_scenario_overview(
        strategic_scenarios,
        operational_scenarios,
        treatment_plans,
    )
    ecosystem_map = build_ecosystem_map(
        study,
        stakeholders,
        threat_sources,
        risk_source_objectives,
    )
    treatment_summary = build_treatment_summary(treatment_plans)

    bundle = {
        "study": study,
        "notes": get_workshop_notes(study_id),
        "business_values": business_values,
        "supporting_assets": supporting_assets,
        "feared_events": feared_events,
        "stakeholders": stakeholders,
        "threat_sources": threat_sources,
        "risk_source_objectives": risk_source_objectives,
        "strategic_scenarios": strategic_scenarios,
        "operational_scenarios": operational_scenarios,
        "treatment_plans": treatment_plans,
        "risk_matrix": risk_matrix,
        "residual_matrix": residual_matrix,
        "scenario_overview": scenario_overview,
        "ecosystem_map": ecosystem_map,
        "treatment_summary": treatment_summary,
    }
    bundle["coherence_checks"] = build_coherence_checks(bundle)
    return bundle


def build_risk_matrix(
    strategic_scenarios: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    cells = []
    for likelihood in range(5, 0, -1):
        for impact in range(1, 6):
            scenarios = [
                scenario
                for scenario in strategic_scenarios
                if level_to_value(scenario.get("likelihood_level")) == likelihood
                and level_to_value(scenario.get("impact_level")) == impact
            ]
            cells.append(
                {
                    "likelihood": likelihood,
                    "impact": impact,
                    "scenarios": scenarios,
                    "count": len(scenarios),
                }
            )
    return cells


def build_residual_matrix(
    treatment_plans: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    cells = []
    for likelihood in range(5, 0, -1):
        for impact in range(1, 6):
            items = [
                treatment
                for treatment in treatment_plans
                if level_to_value(treatment.get("residual_likelihood")) == likelihood
                and level_to_value(treatment.get("residual_impact")) == impact
            ]
            cells.append(
                {
                    "likelihood": likelihood,
                    "impact": impact,
                    "items": items,
                    "count": len(items),
                }
            )
    return cells


def build_scenario_overview(
    strategic_scenarios: list[dict[str, Any]],
    operational_scenarios: list[dict[str, Any]],
    treatment_plans: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    operational_by_strategic = Counter(
        item.get("strategic_scenario_id")
        for item in operational_scenarios
        if item.get("strategic_scenario_id")
    )
    operational_index = {item["id"]: item for item in operational_scenarios}
    treatment_by_strategic = Counter()
    for treatment in treatment_plans:
        operational_scenario = operational_index.get(
            treatment.get("operational_scenario_id")
        )
        if operational_scenario and operational_scenario.get("strategic_scenario_id"):
            treatment_by_strategic[operational_scenario["strategic_scenario_id"]] += 1

    overview = []
    for scenario in strategic_scenarios:
        likelihood = level_to_value(scenario.get("likelihood_level"))
        impact = level_to_value(scenario.get("impact_level"))
        risk_score = likelihood * impact
        overview.append(
            {
                **scenario,
                "operational_count": operational_by_strategic.get(scenario["id"], 0),
                "treatment_count": treatment_by_strategic.get(scenario["id"], 0),
                "risk_score": risk_score,
                "risk_band": classify_risk_band(risk_score),
            }
        )

    return sorted(
        overview,
        key=lambda item: (
            item["risk_score"],
            item["operational_count"],
            item["treatment_count"],
        ),
        reverse=True,
    )


def build_ecosystem_map(
    study: dict[str, Any],
    stakeholders: list[dict[str, Any]],
    threat_sources: list[dict[str, Any]],
    risk_source_objectives: list[dict[str, Any]],
) -> dict[str, Any]:
    objective_count = Counter(
        item.get("threat_source_id")
        for item in risk_source_objectives
        if item.get("threat_source_id")
    )

    mapped_stakeholders = [
        {
            "name": stakeholder["name"],
            "meta": stakeholder.get("category") or "Partie prenante",
            "detail": stakeholder.get("dependency_level") or "dependance a preciser",
        }
        for stakeholder in stakeholders[:5]
    ]
    mapped_threat_sources = [
        {
            "name": source["name"],
            "meta": source.get("motivation")
            or source.get("category")
            or "Source de risque",
            "detail": build_threat_source_detail(
                source, objective_count.get(source["id"], 0)
            ),
        }
        for source in threat_sources[:5]
    ]

    return {
        "center_label": study["name"],
        "scope": study.get("scope") or "Perimetre a preciser",
        "stakeholders": mapped_stakeholders,
        "threat_sources": mapped_threat_sources,
        "remaining_stakeholders": max(0, len(stakeholders) - len(mapped_stakeholders)),
        "remaining_threat_sources": max(
            0, len(threat_sources) - len(mapped_threat_sources)
        ),
    }


def build_treatment_summary(treatment_plans: list[dict[str, Any]]) -> dict[str, Any]:
    counter = Counter(item.get("decision") or "a_preciser" for item in treatment_plans)
    decision_counts = [
        {"key": key, "label": decision_label(key), "count": count}
        for key, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    ]

    upcoming_actions = sorted(
        [item for item in treatment_plans if item.get("due_date")],
        key=lambda item: item["due_date"],
    )[:5]

    return {
        "decision_counts": decision_counts,
        "upcoming_actions": upcoming_actions,
        "missing_due_date": sum(
            1 for item in treatment_plans if not item.get("due_date")
        ),
        "missing_residual": sum(
            1
            for item in treatment_plans
            if not item.get("residual_likelihood") or not item.get("residual_impact")
        ),
        "missing_owner": sum(1 for item in treatment_plans if not item.get("owner")),
    }


def build_coherence_checks(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    checks = []

    assets_without_value = [
        asset
        for asset in bundle["supporting_assets"]
        if not asset.get("business_value_id")
    ]
    if assets_without_value:
        checks.append(
            make_check(
                "medium",
                1,
                "Biens supports non relies",
                f"{len(assets_without_value)} bien(s) support ne sont relies a aucune valeur metier.",
            )
        )

    events_without_impact = [
        event for event in bundle["feared_events"] if not event.get("impact_level")
    ]
    if events_without_impact:
        checks.append(
            make_check(
                "high",
                1,
                "Impacts encore a justifier",
                f"{len(events_without_impact)} evenement(s) redoute(s) n'ont pas encore de niveau d'impact.",
            )
        )

    if bundle["threat_sources"] and not bundle["risk_source_objectives"]:
        checks.append(
            make_check(
                "medium",
                2,
                "Couples SR/OV absents",
                "Des sources de risque existent mais aucun couple source de risque / objectif vise n'a encore ete formule.",
            )
        )

    strategic_without_justification = [
        scenario
        for scenario in bundle["strategic_scenarios"]
        if not scenario.get("justification")
    ]
    if strategic_without_justification:
        checks.append(
            make_check(
                "high",
                3,
                "Vraisemblance peu defendable",
                f"{len(strategic_without_justification)} scenario(s) strategique(s) n'ont pas encore de justification de vraisemblance.",
            )
        )

    strategic_without_operational = [
        scenario
        for scenario in bundle["scenario_overview"]
        if scenario["operational_count"] == 0
    ]
    if strategic_without_operational:
        checks.append(
            make_check(
                "medium",
                4,
                "Declinaison operationnelle manquante",
                f"{len(strategic_without_operational)} scenario(s) strategique(s) n'ont pas encore de declinaison operationnelle.",
            )
        )

    treatments_without_residual = [
        item
        for item in bundle["treatment_plans"]
        if not item.get("residual_likelihood") or not item.get("residual_impact")
    ]
    if treatments_without_residual:
        checks.append(
            make_check(
                "medium",
                5,
                "Risque residuel a completer",
                f"{len(treatments_without_residual)} decision(s) de traitement n'ont pas encore de risque residuel qualifie.",
            )
        )

    treatments_without_owner = [
        item for item in bundle["treatment_plans"] if not item.get("owner")
    ]
    if treatments_without_owner:
        checks.append(
            make_check(
                "low",
                5,
                "Responsables non renseignes",
                f"{len(treatments_without_owner)} decision(s) n'ont pas encore de responsable associe.",
            )
        )

    return sorted(checks, key=lambda item: (item["severity_order"], item["workshop"]))


def classify_risk_band(score: int) -> str:
    if score >= 15:
        return "critique"
    if score >= 8:
        return "significatif"
    if score >= 4:
        return "modere"
    return "faible"


def decision_label(key: str) -> str:
    labels = {
        "reduire": "Reduire",
        "eviter": "Eviter",
        "transferer": "Transferer",
        "accepter": "Accepter",
        "a_preciser": "A preciser",
    }
    return labels.get(key, key.replace("_", " ").capitalize())


def build_threat_source_detail(source: dict[str, Any], objective_count: int) -> str:
    if objective_count:
        return f"{objective_count} objectif(s) vise(s)"
    if source.get("resources"):
        return f"Capacites : {source['resources']}"
    return "Objectifs a preciser"


def make_check(level: str, workshop: int, title: str, message: str) -> dict[str, Any]:
    severity_order = {"high": 0, "medium": 1, "low": 2}[level]
    return {
        "level": level,
        "workshop": workshop,
        "title": title,
        "message": message,
        "severity_order": severity_order,
    }


def workshop_completion(bundle: dict[str, Any]) -> dict[int, dict[str, Any]]:
    counts = {
        1: [
            ("valeurs metier", len(bundle["business_values"])),
            ("biens supports", len(bundle["supporting_assets"])),
            ("evenements redoutes", len(bundle["feared_events"])),
        ],
        2: [
            ("parties prenantes", len(bundle["stakeholders"])),
            ("sources de risque", len(bundle["threat_sources"])),
            ("couples SR/OV", len(bundle["risk_source_objectives"])),
        ],
        3: [("scenarios strategiques", len(bundle["strategic_scenarios"]))],
        4: [("scenarios operationnels", len(bundle["operational_scenarios"]))],
        5: [("decisions de traitement", len(bundle["treatment_plans"]))],
    }

    completion = {}
    for workshop_number, metrics in counts.items():
        available = sum(1 for _label, value in metrics if value > 0)
        total = len(metrics)
        completion[workshop_number] = {
            "metrics": metrics,
            "progress": int((available / total) * 100) if total else 0,
        }
    return completion
