from __future__ import annotations

from typing import Any

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from .forms import build_entity_form, normalize_entity_form, validate_entity_form
from .guidance import LEVELS, WORKSHOPS
from .repository import (
    create_record,
    create_study,
    delete_record,
    get_record,
    get_study_bundle,
    list_studies,
    save_workshop_note,
    update_record,
    update_study,
    workshop_completion,
)

bp = Blueprint("main", __name__)

WORKSHOP_ENTITIES = {
    1: ["business_value", "supporting_asset", "feared_event"],
    2: ["stakeholder", "threat_source", "risk_source_objective"],
    3: ["strategic_scenario"],
    4: ["operational_scenario"],
    5: ["treatment_plan"],
}


@bp.route("/")
def index():
    return render_template("index.html", studies=list_studies())


@bp.route("/studies/new", methods=("GET", "POST"))
def study_create():
    if request.method == "POST":
        data = extract_study_form()
        errors = validate_study_form(data)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("study_form.html", study=data, mode="create")

        study_id = create_study(data)
        flash("Projet cree.", "success")
        return redirect(url_for("main.study_dashboard", study_id=study_id))

    return render_template("study_form.html", study={}, mode="create")


@bp.route("/studies/<int:study_id>/edit", methods=("GET", "POST"))
def study_edit(study_id: int):
    bundle = require_study_bundle(study_id)
    study = bundle["study"]

    if request.method == "POST":
        data = extract_study_form()
        errors = validate_study_form(data)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("study_form.html", study=data, mode="edit")

        update_study(study_id, data)
        flash("Projet mis a jour.", "success")
        return redirect(url_for("main.study_dashboard", study_id=study_id))

    return render_template("study_form.html", study=study, mode="edit")


@bp.route("/studies/<int:study_id>")
def study_dashboard(study_id: int):
    bundle = require_study_bundle(study_id)
    return render_template(
        "study_dashboard.html",
        bundle=bundle,
        workshops=WORKSHOPS,
        completion=workshop_completion(bundle),
    )


@bp.route(
    "/studies/<int:study_id>/workshops/<int:workshop_number>", methods=("GET", "POST")
)
def workshop(study_id: int, workshop_number: int):
    if workshop_number not in WORKSHOPS:
        abort(404)

    bundle = require_study_bundle(study_id)
    edit_entity = request.args.get("edit_entity")
    edit_record_id = request.args.get("record_id", type=int)

    if request.method == "POST":
        action = request.form.get("action")
        if action == "save_note":
            save_workshop_note(
                study_id,
                workshop_number,
                (request.form.get("summary") or "").strip(),
                (request.form.get("next_steps") or "").strip(),
            )
            flash("Synthese enregistree.", "success")
        elif action in WORKSHOP_ENTITIES.get(workshop_number, []):
            data = normalize_entity_form(action, request.form.to_dict())
            errors = validate_entity_form(action, data, bundle)
            if errors:
                for error in errors:
                    flash(error, "error")
                return render_workshop_page(
                    bundle,
                    workshop_number,
                    drafts={action: data},
                    active_modal=f"new:{action}",
                )

            create_record(study_id, action, data)
            flash("Element ajoute.", "success")
        else:
            flash("Action non prise en charge.", "error")

        return redirect(
            url_for(
                "main.workshop",
                study_id=study_id,
                workshop_number=workshop_number,
            )
        )

    return render_workshop_page(
        bundle,
        workshop_number,
        active_modal=(
            f"edit:{edit_entity}:{edit_record_id}"
            if edit_entity in WORKSHOP_ENTITIES.get(workshop_number, [])
            and edit_record_id
            else None
        ),
        edit_entity=edit_entity,
        edit_record_id=edit_record_id,
    )


@bp.route(
    "/studies/<int:study_id>/workshops/<int:workshop_number>/<string:entity>/<int:record_id>/delete",
    methods=("POST",),
)
def item_delete(study_id: int, workshop_number: int, entity: str, record_id: int):
    if entity not in WORKSHOP_ENTITIES.get(workshop_number, []):
        abort(404)

    require_study_bundle(study_id)
    delete_record(study_id, entity, record_id)
    flash("Element supprime.", "success")
    return redirect(
        url_for("main.workshop", study_id=study_id, workshop_number=workshop_number)
    )


@bp.route(
    "/studies/<int:study_id>/workshops/<int:workshop_number>/<string:entity>/<int:record_id>/edit",
    methods=("GET", "POST"),
)
def item_edit(study_id: int, workshop_number: int, entity: str, record_id: int):
    if entity not in WORKSHOP_ENTITIES.get(workshop_number, []):
        abort(404)

    bundle = require_study_bundle(study_id)
    record = get_record(study_id, entity, record_id)
    if record is None:
        abort(404)

    if request.method == "GET":
        return redirect(
            url_for(
                "main.workshop",
                study_id=study_id,
                workshop_number=workshop_number,
                edit_entity=entity,
                record_id=record_id,
            )
        )

    if request.method == "POST":
        data = normalize_entity_form(entity, request.form.to_dict())
        errors = validate_entity_form(entity, data, bundle)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_workshop_page(
                bundle,
                workshop_number,
                active_modal=f"edit:{entity}:{record_id}",
                edit_entity=entity,
                edit_record_id=record_id,
                edit_data=data,
            )

        update_record(study_id, entity, record_id, data)
        flash("Element mis a jour.", "success")
        return redirect(
            url_for("main.workshop", study_id=study_id, workshop_number=workshop_number)
        )


@bp.route("/studies/<int:study_id>/report")
def study_report(study_id: int):
    bundle = require_study_bundle(study_id)
    return render_template(
        "report.html",
        bundle=bundle,
        workshops=WORKSHOPS,
        completion=workshop_completion(bundle),
    )


def require_study_bundle(study_id: int) -> dict[str, Any]:
    bundle = get_study_bundle(study_id)
    if not bundle:
        abort(404)
    return bundle


def render_workshop_page(
    bundle: dict[str, Any],
    workshop_number: int,
    drafts: dict[str, dict[str, str]] | None = None,
    active_modal: str | None = None,
    edit_entity: str | None = None,
    edit_record_id: int | None = None,
    edit_data: dict[str, str] | None = None,
):
    completion_data = workshop_completion(bundle)
    workshop_keys = sorted(WORKSHOPS.keys())
    next_workshop_number = next(
        (number for number in workshop_keys if number > workshop_number),
        None,
    )
    entities = WORKSHOP_ENTITIES.get(workshop_number, [])
    entity_forms = {
        entity: build_entity_form(entity, bundle, (drafts or {}).get(entity))
        for entity in entities
    }
    step_cards = [
        {
            "entity": entity,
            "index": index,
            "anchor": entity_forms[entity].get("anchor", entity),
            "title": entity_forms[entity].get(
                "card_title", entity_forms[entity]["title"]
            ),
        }
        for index, entity in enumerate(entities, start=1)
    ]

    edit_form = None
    if edit_entity in entities and edit_record_id:
        record = get_record(bundle["study"]["id"], edit_entity, edit_record_id)
        if record is not None:
            edit_form = build_entity_form(edit_entity, bundle, edit_data or record)

    current_completion = completion_data[workshop_number]["progress"]
    header_context = {
        "eyebrow": bundle["study"]["name"],
        "title": f"{WORKSHOPS[workshop_number]['title']} · {WORKSHOPS[workshop_number]['subtitle']}",
        "subtitle": (
            f"{current_completion}% de couverture"
            f" · {len(step_cards)} carte{'s' if len(step_cards) > 1 else ''}"
        ),
    }
    header_next = (
        {
            "label": f"Passer a l'atelier {next_workshop_number}",
            "href": url_for(
                "main.workshop",
                study_id=bundle["study"]["id"],
                workshop_number=next_workshop_number,
            ),
        }
        if next_workshop_number
        else {
            "label": "Voir le rapport final",
            "href": url_for("main.study_report", study_id=bundle["study"]["id"]),
        }
    )

    return render_template(
        "workshop.html",
        bundle=bundle,
        study=bundle["study"],
        workshop=WORKSHOPS[workshop_number],
        workshops=WORKSHOPS,
        workshop_number=workshop_number,
        levels=LEVELS,
        completion=completion_data,
        drafts=drafts or {},
        entity_forms=entity_forms,
        step_cards=step_cards,
        active_modal=active_modal,
        edit_form=edit_form,
        edit_entity=edit_entity,
        edit_record_id=edit_record_id,
        header_context=header_context,
        header_next=header_next,
    )


def extract_study_form() -> dict[str, str]:
    return {
        "name": (request.form.get("name") or "").strip(),
        "organization": (request.form.get("organization") or "").strip(),
        "sector": (request.form.get("sector") or "").strip(),
        "description": (request.form.get("description") or "").strip(),
        "scope": (request.form.get("scope") or "").strip(),
        "assumptions": (request.form.get("assumptions") or "").strip(),
    }


def validate_study_form(data: dict[str, str]) -> list[str]:
    errors = []
    if not data["name"]:
        errors.append("Le nom du projet est requis.")
    if not data["organization"]:
        errors.append("L'organisation est requise.")
    return errors
