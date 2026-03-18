from __future__ import annotations

from copy import deepcopy
from datetime import date
from typing import Any

from .guidance import LEVELS

LEVEL_OPTIONS = [{"value": level, "label": level.capitalize()} for level in LEVELS]
DECISION_OPTIONS = [
    {"value": "reduire", "label": "Reduire"},
    {"value": "eviter", "label": "Eviter"},
    {"value": "transferer", "label": "Transferer"},
    {"value": "accepter", "label": "Accepter"},
]

ENTITY_FORMS = {
    "business_value": {
        "label": "valeur metier",
        "title": "Modifier la valeur metier",
        "fields": [
            {
                "name": "name",
                "label": "Valeur metier",
                "type": "text",
                "required": True,
                "placeholder": "Ex. continuite du service de teleconsultation",
            },
            {
                "name": "owner",
                "label": "Responsable",
                "type": "text",
                "placeholder": "Direction metier, RSSI, exploitation...",
            },
            {
                "name": "priority",
                "label": "Priorite",
                "type": "select",
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "description",
                "label": "Description",
                "type": "textarea",
                "placeholder": (
                    "Pourquoi cette valeur compte, quel resultat metier elle conditionne, "
                    "quelles attentes lui sont associees ?"
                ),
            },
        ],
    },
    "supporting_asset": {
        "label": "bien support",
        "title": "Modifier le bien support",
        "fields": [
            {
                "name": "name",
                "label": "Bien support",
                "type": "text",
                "required": True,
                "placeholder": "Ex. portail patient, annuaire, hebergement...",
            },
            {
                "name": "asset_type",
                "label": "Type",
                "type": "text",
                "placeholder": "Processus, application, equipe, prestataire...",
            },
            {
                "name": "business_value_id",
                "label": "Valeur metier associee",
                "type": "select",
                "options_source": ("business_values", "name"),
            },
            {
                "name": "security_baseline",
                "label": "Socle de securite existant",
                "type": "textarea",
                "placeholder": (
                    "Mesures deja presentes, exigences minimales, contraintes "
                    "d'architecture ou de conformite."
                ),
            },
            {
                "name": "description",
                "label": "Description",
                "type": "textarea",
                "placeholder": (
                    "Role du bien support, dependances notables, fragilites ou points "
                    "de concentration."
                ),
            },
        ],
    },
    "feared_event": {
        "label": "evenement redoute",
        "title": "Modifier l'evenement redoute",
        "fields": [
            {
                "name": "name",
                "label": "Evenement redoute",
                "type": "text",
                "required": True,
                "placeholder": "Ex. indisponibilite des teleconsultations en periode de tension",
            },
            {
                "name": "business_value_id",
                "label": "Valeur metier impactee",
                "type": "select",
                "required": True,
                "options_source": ("business_values", "name"),
            },
            {
                "name": "impact_level",
                "label": "Impact",
                "type": "select",
                "required": True,
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "description",
                "label": "Description",
                "type": "textarea",
                "placeholder": (
                    "Consequence metier observable, sur quelle activite, pour quel horizon, "
                    "avec quel effet ?"
                ),
            },
            {
                "name": "rationale",
                "label": "Justification",
                "type": "textarea",
                "placeholder": (
                    "Pourquoi ce niveau d'impact semble defendable ? Quels criteres ou "
                    "retours d'experience l'eclairent ?"
                ),
            },
        ],
    },
    "stakeholder": {
        "label": "partie prenante",
        "title": "Modifier la partie prenante",
        "fields": [
            {
                "name": "name",
                "label": "Partie prenante",
                "type": "text",
                "required": True,
                "placeholder": "Ex. hebergeur, partenaire metier, equipe d'exploitation...",
            },
            {
                "name": "category",
                "label": "Categorie",
                "type": "text",
                "placeholder": "Interne, prestataire, autorite, partenaire...",
            },
            {
                "name": "dependency_level",
                "label": "Niveau de dependance",
                "type": "select",
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "description",
                "label": "Commentaire",
                "type": "textarea",
                "placeholder": (
                    "Role dans l'ecosysteme, dependances, acces, contraintes ou "
                    "points de vigilance."
                ),
            },
        ],
    },
    "threat_source": {
        "label": "source de risque",
        "title": "Modifier la source de risque",
        "fields": [
            {
                "name": "name",
                "label": "Source de risque",
                "type": "text",
                "required": True,
                "placeholder": "Ex. cybercriminels opportunistes, concurrent, employe malveillant...",
            },
            {
                "name": "category",
                "label": "Categorie",
                "type": "text",
                "placeholder": "Interne, externe, etatique, opportuniste...",
            },
            {
                "name": "motivation",
                "label": "Motivation",
                "type": "text",
                "placeholder": "Gain financier, sabotage, influence, vengeance...",
            },
            {
                "name": "resources",
                "label": "Ressources / capacites",
                "type": "text",
                "placeholder": "Faibles, moyennes, elevees, expert...",
            },
            {
                "name": "description",
                "label": "Commentaire",
                "type": "textarea",
                "placeholder": "Pourquoi cette source de risque est credible dans le contexte de l'etude ?",
            },
        ],
    },
    "risk_source_objective": {
        "label": "couple SR/OV",
        "title": "Modifier le couple source de risque / objectif vise",
        "fields": [
            {
                "name": "threat_source_id",
                "label": "Source de risque",
                "type": "select",
                "required": True,
                "options_source": ("threat_sources", "name"),
            },
            {
                "name": "target_type",
                "label": "Type de cible",
                "type": "text",
                "placeholder": "Valeur metier, bien support, image, partenaire...",
            },
            {
                "name": "objective",
                "label": "Objectif vise",
                "type": "text",
                "required": True,
                "placeholder": "Ex. interruption du service, extorsion, fraude...",
            },
            {
                "name": "target_name",
                "label": "Cible precise",
                "type": "text",
                "placeholder": "Objet concret que la source cherche a atteindre",
            },
            {
                "name": "rationale",
                "label": "Rationale",
                "type": "textarea",
                "placeholder": "Pourquoi ce couple SR/OV merite-t-il de poursuivre l'analyse ?",
            },
        ],
    },
    "strategic_scenario": {
        "label": "scenario strategique",
        "title": "Modifier le scenario strategique",
        "fields": [
            {
                "name": "title",
                "label": "Titre du scenario",
                "type": "text",
                "required": True,
                "placeholder": "Ex. campagne d'extorsion visant l'arret du service",
            },
            {
                "name": "threat_source_id",
                "label": "Source de risque",
                "type": "select",
                "required": True,
                "options_source": ("threat_sources", "name"),
            },
            {
                "name": "feared_event_id",
                "label": "Evenement redoute",
                "type": "select",
                "required": True,
                "options_source": ("feared_events", "name"),
            },
            {
                "name": "likelihood_level",
                "label": "Vraisemblance",
                "type": "select",
                "required": True,
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "narrative",
                "label": "Narratif du scenario",
                "type": "textarea",
                "placeholder": (
                    "Quelle intention, quel mode d'action general, quelles conditions "
                    "rendent ce scenario credible ?"
                ),
            },
            {
                "name": "justification",
                "label": "Justification de la vraisemblance",
                "type": "textarea",
                "placeholder": (
                    "Motivation, exposition, accessibilite, dependances, retours "
                    "d'experience, capacites observees..."
                ),
            },
        ],
    },
    "operational_scenario": {
        "label": "scenario operationnel",
        "title": "Modifier le scenario operationnel",
        "fields": [
            {
                "name": "strategic_scenario_id",
                "label": "Scenario strategique parent",
                "type": "select",
                "required": True,
                "options_source": ("strategic_scenarios", "title"),
            },
            {
                "name": "title",
                "label": "Titre du scenario operationnel",
                "type": "text",
                "required": True,
                "placeholder": "Ex. compromission via prestataire puis propagation vers le SI metier",
            },
            {
                "name": "entry_point",
                "label": "Point d'entree",
                "type": "text",
                "placeholder": "Ex. poste de travail, VPN, messagerie, API exposee...",
            },
            {
                "name": "impacted_asset_id",
                "label": "Bien support impacte",
                "type": "select",
                "options_source": ("supporting_assets", "name"),
            },
            {
                "name": "likelihood_level",
                "label": "Vraisemblance operationnelle",
                "type": "select",
                "required": True,
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "technical_difficulty",
                "label": "Difficulte technique",
                "type": "text",
                "placeholder": "Faible, moyenne, elevee...",
            },
            {
                "name": "attack_path",
                "label": "Chemin d'attaque",
                "type": "textarea",
                "placeholder": (
                    "Etapes clefs de l'attaque, relais, dependances et conditions facilitatrices."
                ),
            },
            {
                "name": "existing_controls",
                "label": "Mesures existantes",
                "type": "textarea",
                "placeholder": (
                    "Mesures de prevention, detection, reaction ou segmentation deja presentes."
                ),
            },
            {
                "name": "comments",
                "label": "Commentaire",
                "type": "textarea",
                "placeholder": (
                    "Ce qu'il faut verifier, angle d'incertitude, point qui changera peut-etre "
                    "avec l'atelier 5."
                ),
            },
        ],
    },
    "treatment_plan": {
        "label": "decision de traitement",
        "title": "Modifier la decision de traitement",
        "fields": [
            {
                "name": "operational_scenario_id",
                "label": "Scenario operationnel",
                "type": "select",
                "required": True,
                "options_source": ("operational_scenarios", "title"),
            },
            {
                "name": "decision",
                "label": "Decision",
                "type": "select",
                "required": True,
                "options": DECISION_OPTIONS,
            },
            {
                "name": "owner",
                "label": "Responsable",
                "type": "text",
                "placeholder": "Metier, RSSI, DSI, prestataire...",
            },
            {
                "name": "due_date",
                "label": "Echeance",
                "type": "date",
            },
            {
                "name": "residual_likelihood",
                "label": "Risque residuel - vraisemblance",
                "type": "select",
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "residual_impact",
                "label": "Risque residuel - impact",
                "type": "select",
                "options": LEVEL_OPTIONS,
            },
            {
                "name": "measures",
                "label": "Mesures complementaires",
                "type": "textarea",
                "placeholder": (
                    "Mesures attendues, effet recherche, dependances de mise en oeuvre, "
                    "controles ou arbitrages."
                ),
            },
        ],
    },
}

ENTITY_UI = {
    "business_value": {
        "anchor": "valeurs-metier",
        "card_title": "Valeurs metier",
        "card_summary": (
            "On capture ici ce qui compte reellement pour le service ou la mission, "
            "pas encore la technique."
        ),
        "cta_label": "Ajouter une valeur",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Qu'est-ce qui doit absolument continuer a fonctionner ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Une formulation metier, concrete et defendable.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Confondre une valeur metier avec une application ou un composant.",
            },
        ],
    },
    "supporting_asset": {
        "anchor": "biens-supports",
        "card_title": "Biens supports",
        "card_summary": (
            "On relie les ressources, applications, equipes ou partenaires qui "
            "soutiennent la valeur metier."
        ),
        "cta_label": "Ajouter un bien support",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Quel element rend concretement cette valeur possible ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Un lien explicite avec une valeur metier deja formulee.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Lister tout le SI sans priorisation utile pour l'analyse.",
            },
        ],
    },
    "feared_event": {
        "anchor": "evenements-redoutes",
        "card_title": "Evenements redoutes",
        "card_summary": (
            "On formalise l'impact inacceptable du point de vue metier, avec un "
            "niveau d'impact et sa justification."
        ),
        "cta_label": "Ajouter un evenement",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Quel dommage concret serait intenable pour l'organisation ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Un impact metier lisible, rattache a une valeur et justifie.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Decrire une attaque au lieu d'un resultat redoute.",
            },
        ],
    },
    "stakeholder": {
        "anchor": "parties-prenantes",
        "card_title": "Parties prenantes",
        "card_summary": (
            "On rend visible l'ecosysteme reel : dependances, influence, confiance "
            "et exposition."
        ),
        "cta_label": "Ajouter une partie prenante",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "De qui depend-on vraiment pour operer ou decider ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Les acteurs qui changent reellement la lecture du risque.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Une liste annuaire sans effet sur l'analyse.",
            },
        ],
    },
    "threat_source": {
        "anchor": "sources-de-risque",
        "card_title": "Sources de risque",
        "card_summary": (
            "On caracterise les acteurs menaçants plausibles par leur motivation, "
            "leur nature et leurs capacites."
        ),
        "cta_label": "Ajouter une source",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Qui aurait un interet credible a s'en prendre au projet ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Une source motivee et contexte, pas une menace generique.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Confondre source de risque, vulnerabilite et incident.",
            },
        ],
    },
    "risk_source_objective": {
        "anchor": "couples-srov",
        "card_title": "Couples SR/OV",
        "card_summary": (
            "On priorise les intentions credibles en reliant une source de risque "
            "a un objectif vise suffisamment pertinent."
        ),
        "cta_label": "Ajouter un couple SR/OV",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Que cherche vraiment a obtenir cette source de risque ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Un couple utile pour nourrir un scenario, pas un inventaire brut.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Des objectifs vagues sans cible ni rationale.",
            },
        ],
    },
    "strategic_scenario": {
        "anchor": "scenarios-strategiques",
        "card_title": "Scenarios strategiques",
        "card_summary": (
            "On relie une source de risque credible a un evenement redoute, avec "
            "une vraisemblance argumentee."
        ),
        "cta_label": "Ajouter un scenario",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Pourquoi ce scenario est-il plausible dans ce contexte precis ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Une logique d'action claire et une vraisemblance defendable.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Un scenario sans justification ou detache du metier.",
            },
        ],
    },
    "operational_scenario": {
        "anchor": "scenarios-operationnels",
        "card_title": "Scenarios operationnels",
        "card_summary": (
            "On decline le scenario sur le terrain : point d'entree, chemin, "
            "relais et mesures deja presentes."
        ),
        "cta_label": "Ajouter un scenario operationnel",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Par ou l'attaque peut-elle commencer puis progresser ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Un chemin lisible qui aide a decider, pas un roman technique.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Chercher l'exhaustivite au detriment de l'arbitrage.",
            },
        ],
    },
    "treatment_plan": {
        "anchor": "traitements",
        "card_title": "Traitement du risque",
        "card_summary": (
            "On formalise la decision, les mesures, le responsable et le risque "
            "residuel pour rendre l'arbitrage actionnable."
        ),
        "cta_label": "Ajouter une decision",
        "guide_cards": [
            {
                "eyebrow": "Question cle",
                "text": "Quelle decision prend-on vraiment pour ce scenario ?",
            },
            {
                "eyebrow": "A viser",
                "text": "Une mesure avec responsable, echeance et residuel qualifie.",
            },
            {
                "eyebrow": "A eviter",
                "text": "Une liste d'idees sans responsabilite ni arbitrage.",
            },
        ],
    },
}


def get_entity_definition(entity: str) -> dict[str, Any]:
    definition = deepcopy(ENTITY_FORMS[entity])
    definition.update(deepcopy(ENTITY_UI.get(entity, {})))
    return definition


def normalize_entity_form(entity: str, raw_data: dict[str, Any]) -> dict[str, str]:
    definition = get_entity_definition(entity)
    data = {}
    for field in definition["fields"]:
        value = raw_data.get(field["name"], "")
        if value is None:
            value = ""
        if isinstance(value, str):
            value = value.strip()
        else:
            value = str(value)
        data[field["name"]] = value
    return data


def build_entity_form(
    entity: str,
    bundle: dict[str, Any],
    data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    definition = get_entity_definition(entity)
    values = normalize_entity_form(entity, data or {})
    fields = []
    for field in definition["fields"]:
        resolved = dict(field)
        resolved["options"] = resolve_options(field, bundle)
        resolved["value"] = values.get(field["name"], "")
        fields.append(resolved)

    definition["fields"] = fields
    definition["data"] = values
    return definition


def validate_entity_form(
    entity: str,
    data: dict[str, str],
    bundle: dict[str, Any],
) -> list[str]:
    definition = get_entity_definition(entity)
    errors = []

    for field in definition["fields"]:
        value = data.get(field["name"], "")
        if field.get("required") and not value:
            errors.append(f"Le champ {field['label']} est requis.")
            continue

        if not value:
            continue

        allowed_values = {
            str(option["value"]) for option in resolve_options(field, bundle)
        }
        if field["type"] == "select" and value not in allowed_values:
            errors.append(f"Le champ {field['label']} est invalide.")

    if entity == "treatment_plan":
        has_residual_likelihood = bool(data.get("residual_likelihood"))
        has_residual_impact = bool(data.get("residual_impact"))
        if has_residual_likelihood != has_residual_impact:
            errors.append(
                "Renseigner a la fois la vraisemblance et l'impact du risque residuel."
            )
        if data.get("due_date"):
            try:
                date.fromisoformat(data["due_date"])
            except ValueError:
                errors.append("Le format de l'echeance est invalide.")

    return errors


def resolve_options(
    field: dict[str, Any], bundle: dict[str, Any]
) -> list[dict[str, str]]:
    if "options" in field:
        return [dict(option) for option in field["options"]]
    if "options_source" in field:
        source_name, label_key = field["options_source"]
        return [
            {"value": str(item["id"]), "label": item[label_key]}
            for item in bundle.get(source_name, [])
        ]
    return []
