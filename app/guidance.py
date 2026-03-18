from __future__ import annotations

LEVELS = {
    "faible": 1,
    "moderee": 2,
    "significative": 3,
    "elevee": 4,
    "critique": 5,
}


WORKSHOPS = {
    1: {
        "title": "Atelier 1",
        "subtitle": "Cadrage et socle de l'etude",
        "intent": (
            "Fixer le perimetre utile de l'analyse, clarifier ce qui cree de la valeur "
            "et formuler les evenements redoutes sans partir trop vite dans la technique."
        ),
        "questions": [
            "Quelle mission ou quel service rend ce projet indispensable ?",
            "Quelles valeurs metier doivent etre protegees en priorite ?",
            "Quels biens supports rendent ces valeurs possibles ?",
            "Quel impact concret serait inacceptable pour l'organisation ?",
        ],
        "watchpoints": [
            "Ne pas confondre valeur metier et composant technique.",
            "Exprimer les evenements redoutes du point de vue metier.",
            "Documenter les hypotheses et limites de perimetre des le debut.",
        ],
        "outputs": [
            "perimetre et contexte",
            "valeurs metier",
            "biens supports",
            "evenements redoutes",
        ],
    },
    2: {
        "title": "Atelier 2",
        "subtitle": "Sources de risque et ecosysteme",
        "intent": (
            "Identifier les acteurs qui comptent, les dependances de l'ecosysteme "
            "et les couples source de risque / objectif vise qui meritent vraiment analyse."
        ),
        "questions": [
            "Quelles parties prenantes ont une influence ou une dependance critique ?",
            "Quelles sources de risque ont un interet credible vis-a-vis du projet ?",
            "Que cherchent concretement ces sources de risque ?",
            "Quels couples SR/OV sont suffisamment plausibles pour etre poursuivis ?",
        ],
        "watchpoints": [
            "Eviter les listes generiques de menaces sans lien avec le contexte.",
            "Distinguer une source de risque d'un simple incident ou d'une vulnerabilite.",
            "Prioriser les couples qui ont du sens au regard des motivations et capacites.",
        ],
        "outputs": [
            "ecosysteme",
            "sources de risque",
            "objectifs vises",
            "couples SR/OV",
        ],
    },
    3: {
        "title": "Atelier 3",
        "subtitle": "Scenarios strategiques",
        "intent": (
            "Construire les scenarios strategiques qui relient des sources de risque "
            "credibles a des evenements redoutes, puis apprecier leur vraisemblance."
        ),
        "questions": [
            "Quelle source de risque est a l'origine du scenario ?",
            "Quel evenement redoute cherche-t-elle a provoquer ?",
            "Par quelle logique d'action ce scenario devient-il credible ?",
            "Pourquoi la vraisemblance retenue est-elle defendable ?",
        ],
        "watchpoints": [
            "Un scenario strategique reste au niveau des intentions et modes d'action.",
            "La vraisemblance doit etre justifiee, pas simplement notee.",
            "Limiter le nombre de scenarios a ceux qui eclairent vraiment la decision.",
        ],
        "outputs": [
            "scenarios strategiques",
            "justifications de vraisemblance",
            "vision synthetique des risques",
        ],
    },
    4: {
        "title": "Atelier 4",
        "subtitle": "Scenarios operationnels",
        "intent": (
            "Decliner les scenarios strategiques en chemins d'attaque plus concrets "
            "afin d'identifier les points d'entree, relais, mesures existantes et fragilites."
        ),
        "questions": [
            "Par ou l'attaque peut-elle commencer ?",
            "Quels biens supports ou intermediaires sont mobilises ?",
            "Quelles mesures existantes freinent deja le scenario ?",
            "Quelle vraisemblance operative reste-t-il apres prise en compte du contexte ?",
        ],
        "watchpoints": [
            "Ne pas chercher l'exhaustivite technique.",
            "Conserver un niveau de detail utile a la decision.",
            "Relier chaque scenario operationnel a un scenario strategique clair.",
        ],
        "outputs": [
            "scenarios operationnels",
            "mesures existantes",
            "vraisemblance operationnelle",
        ],
    },
    5: {
        "title": "Atelier 5",
        "subtitle": "Traitement du risque",
        "intent": (
            "Apprecier les risques, arbitrer les traitements et formaliser un plan "
            "d'action qui reste lisible et exploitable."
        ),
        "questions": [
            "Quels risques doivent etre traites en priorite ?",
            "Quelle decision prend-on pour chaque scenario significatif ?",
            "Quelles mesures complementaires sont attendues ?",
            "Quel risque residuel est accepte ou surveille ?",
        ],
        "watchpoints": [
            "Distinguer decision de traitement et tache de projet.",
            "Documenter le responsable et l'echeance des mesures.",
            "Conserver la trace du risque residuel, meme s'il est accepte.",
        ],
        "outputs": [
            "matrice des risques",
            "decisions de traitement",
            "plan d'action",
            "risque residuel",
        ],
    },
}


def level_to_value(level: str | None) -> int:
    if not level:
        return 0
    return LEVELS.get(level, 0)


def value_to_label(value: int) -> str:
    for label, weight in LEVELS.items():
        if weight == value:
            return label
    return ""
