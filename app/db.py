from __future__ import annotations

import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext


def dict_factory(cursor: sqlite3.Cursor, row: tuple) -> dict:
    return {column[0]: row[index] for index, column in enumerate(cursor.description)}


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = dict_factory
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(_error: Exception | None = None) -> None:
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    database = get_db()
    schema_path = Path(current_app.root_path) / "schema.sql"
    database.executescript(schema_path.read_text(encoding="utf-8"))
    database.commit()


def ensure_database() -> None:
    database_path = Path(current_app.config["DATABASE"])
    if database_path.exists():
        return

    database_path.parent.mkdir(parents=True, exist_ok=True)
    init_db()


@click.command("init-db")
@with_appcontext
def init_db_command() -> None:
    init_db()
    click.echo("Database initialized.")


@click.command("seed-demo")
@with_appcontext
def seed_demo_command() -> None:
    database = get_db()
    existing = database.execute(
        "SELECT id FROM studies WHERE name = ?",
        ("Demo - Hopital Numerique",),
    ).fetchone()
    if existing:
        click.echo("Demo study already exists.")
        return

    cursor = database.execute(
        """
        INSERT INTO studies (name, organization, sector, description, scope, assumptions)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            "Demo - Hopital Numerique",
            "Hopital Saint-Isidore",
            "Sante",
            "Plateforme de teleconsultation et portail patient relies au SI hospitalier.",
            (
                "Teleconsultation, portail patient, authentification, hebergement applicatif, "
                "prestataire support et equipes internes."
            ),
            (
                "Etude fictive de demonstration. Certaines hypotheses simplifient la topologie "
                "et la maturite des controles."
            ),
        ),
    )
    study_id = int(cursor.lastrowid)

    workshop_notes = [
        (
            study_id,
            1,
            "Le service critique est la continuite du parcours de soins a distance, avec une forte sensibilite sur l'image et la confiance patient.",
            "Confirmer les dependances du portail patient et les hypotheses de disponibilite du support tiers.",
        ),
        (
            study_id,
            2,
            "Les dependances majeures sont l'hebergeur HDS, le support prestataire et l'identite numerique du portail.",
            "Prioriser les couples SR/OV lies a l'extorsion et a l'abus d'acces partenaires.",
        ),
        (
            study_id,
            3,
            "Deux scenarios strategiques dominent : extorsion par indisponibilite et exploitation d'un acces tiers.",
            "Decliner les points d'entree plausibles et consolider la vraisemblance avec les mesures existantes.",
        ),
        (
            study_id,
            4,
            "Les scenarios operationnels montrent une exposition sur les acces distants et la chaine de support.",
            "Arbitrer le renforcement des acces tiers et la supervision des usages privilegies.",
        ),
        (
            study_id,
            5,
            "Le traitement vise surtout la reduction du risque via durcissement des acces et meilleure reaction.",
            "Valider budget, echeances et responsables pour passage en plan d'action.",
        ),
    ]
    database.executemany(
        """
        INSERT INTO workshop_notes (study_id, workshop_number, summary, next_steps)
        VALUES (?, ?, ?, ?)
        """,
        workshop_notes,
    )

    database.executemany(
        """
        INSERT INTO business_values (study_id, name, owner, priority, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Continuite de prise en charge a distance",
                "Direction medicale",
                "critique",
                "Capacite a assurer des teleconsultations sans rupture pour les patients fragiles.",
            ),
            (
                study_id,
                "Confiance numerique des patients",
                "Direction relation patient",
                "elevee",
                "Image de fiabilite et de confidentialite du portail patient et de la teleconsultation.",
            ),
        ],
    )
    business_value_ids = {
        row["name"]: row["id"]
        for row in database.execute(
            "SELECT id, name FROM business_values WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO supporting_assets (study_id, name, asset_type, business_value_id, security_baseline, description)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Portail patient",
                "Application",
                business_value_ids["Confiance numerique des patients"],
                "MFA admin, supervision web, sauvegardes quotidiennes.",
                "Point d'entree patient pour la prise de rendez-vous et l'acces aux comptes rendus.",
            ),
            (
                study_id,
                "Moteur de teleconsultation",
                "Service applicatif",
                business_value_ids["Continuite de prise en charge a distance"],
                "Segmentation reseau, supervision applicative, PRA partiel.",
                "Service video et orchestration des sessions medecin/patient.",
            ),
            (
                study_id,
                "Acces support prestataire",
                "Prestataire",
                business_value_ids["Continuite de prise en charge a distance"],
                "VPN, comptes nominatifs, journalisation partielle.",
                "Acces distant utilise pour maintenance de niveau 2 sur la plateforme.",
            ),
        ],
    )
    asset_ids = {
        row["name"]: row["id"]
        for row in database.execute(
            "SELECT id, name FROM supporting_assets WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO feared_events (study_id, name, business_value_id, impact_level, description, rationale)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Indisponibilite des teleconsultations en periode de tension",
                business_value_ids["Continuite de prise en charge a distance"],
                "critique",
                "Perte de capacite de prise en charge a distance et report massif sur les equipes terrain.",
                "Impact fort sur la continuite des soins, la saturation des equipes et l'image de l'hopital.",
            ),
            (
                study_id,
                "Perte de confiance patient apres exposition de donnees",
                business_value_ids["Confiance numerique des patients"],
                "elevee",
                "Atteinte a la confiance et degradation durable de l'usage du portail.",
                "Impact important sur la reputation et l'adoption du service.",
            ),
        ],
    )
    feared_event_ids = {
        row["name"]: row["id"]
        for row in database.execute(
            "SELECT id, name FROM feared_events WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO stakeholders (study_id, name, category, dependency_level, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Hebergeur HDS",
                "Prestataire critique",
                "critique",
                "Heberge l'infrastructure applicative et les bases de donnees de la plateforme.",
            ),
            (
                study_id,
                "Equipe support interne",
                "Interne",
                "elevee",
                "Assure la coordination des incidents et la relation avec les prestataires.",
            ),
            (
                study_id,
                "Prestataire de maintenance applicative",
                "Prestataire",
                "elevee",
                "Dispose d'acces distants pour correction et maintenance evolutive.",
            ),
        ],
    )

    database.executemany(
        """
        INSERT INTO threat_sources (study_id, name, category, motivation, resources, description)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Cybercriminels opportunistes",
                "Externe",
                "Extorsion",
                "elevees",
                "Cherchent un effet rapide sur la disponibilite du service pour monnayer le retablissement.",
            ),
            (
                study_id,
                "Abus d'acces tiers",
                "Partenaire compromis",
                "Acces privilegie",
                "moyennes",
                "Exploitent la chaine de support ou des identifiants partenaires pour atteindre le coeur applicatif.",
            ),
        ],
    )
    threat_source_ids = {
        row["name"]: row["id"]
        for row in database.execute(
            "SELECT id, name FROM threat_sources WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO risk_source_objectives (study_id, threat_source_id, target_type, target_name, objective, rationale)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                threat_source_ids["Cybercriminels opportunistes"],
                "Service critique",
                "Moteur de teleconsultation",
                "Interrompre le service pour extorsion",
                "Le service est visible, essentiel et sa rupture genere une forte pression de reprise.",
            ),
            (
                study_id,
                threat_source_ids["Abus d'acces tiers"],
                "Bien support",
                "Acces support prestataire",
                "Obtenir un acces etendu au coeur applicatif",
                "La chaine de support concentre des privileges et des dependances operationnelles.",
            ),
        ],
    )

    database.executemany(
        """
        INSERT INTO strategic_scenarios (study_id, title, threat_source_id, feared_event_id, likelihood_level, narrative, justification)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                "Extorsion par arret de la teleconsultation",
                threat_source_ids["Cybercriminels opportunistes"],
                feared_event_ids[
                    "Indisponibilite des teleconsultations en periode de tension"
                ],
                "elevee",
                "Un groupe criminel vise l'indisponibilite du moteur de teleconsultation pour provoquer une reprise sous contrainte.",
                "Exposition internet, forte dependance metier et forte sensibilite a l'indisponibilite.",
            ),
            (
                study_id,
                "Compromission via acces tiers privilegie",
                threat_source_ids["Abus d'acces tiers"],
                feared_event_ids[
                    "Perte de confiance patient apres exposition de donnees"
                ],
                "significative",
                "Un acces partenaire compromis permet une progression vers le portail patient et les donnees associees.",
                "Des acces de maintenance existent et la supervision des usages privilegies reste partielle.",
            ),
        ],
    )
    strategic_ids = {
        row["title"]: row["id"]
        for row in database.execute(
            "SELECT id, title FROM strategic_scenarios WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO operational_scenarios (study_id, strategic_scenario_id, title, entry_point, attack_path, impacted_asset_id, existing_controls, likelihood_level, technical_difficulty, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                strategic_ids["Extorsion par arret de la teleconsultation"],
                "Propagation depuis un poste admin vers le moteur de teleconsultation",
                "Messagerie admin",
                "Phishing cible, vol d'identifiants, acces d'administration, chiffrement du moteur de teleconsultation.",
                asset_ids["Moteur de teleconsultation"],
                "MFA admin, supervision partielle, sauvegardes quotidiennes.",
                "significative",
                "Moyenne",
                "Le rebond lateral reste plausible si le poste admin est compromis.",
            ),
            (
                study_id,
                strategic_ids["Compromission via acces tiers privilegie"],
                "Detournement d'un acces support prestataire",
                "VPN tiers",
                "Compromission d'un compte partenaire puis exploration du portail patient et de ses secrets applicatifs.",
                asset_ids["Acces support prestataire"],
                "VPN nominatif et journalisation, mais revues d'acces encore espacees.",
                "significative",
                "Moyenne",
                "Le point faible est la chaine de support et sa supervision.",
            ),
        ],
    )
    operational_ids = {
        row["title"]: row["id"]
        for row in database.execute(
            "SELECT id, title FROM operational_scenarios WHERE study_id = ?",
            (study_id,),
        ).fetchall()
    }

    database.executemany(
        """
        INSERT INTO treatment_plans (study_id, operational_scenario_id, decision, measures, owner, due_date, residual_likelihood, residual_impact)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                study_id,
                operational_ids[
                    "Propagation depuis un poste admin vers le moteur de teleconsultation"
                ],
                "reduire",
                "Durcir les postes admin, generaliser une MFA resistante au phishing et accelerer la detection sur les actions d'administration.",
                "RSSI",
                "2026-07-15",
                "moderee",
                "elevee",
            ),
            (
                study_id,
                operational_ids["Detournement d'un acces support prestataire"],
                "reduire",
                "Mettre en place une bastionisation des acces tiers, une revue mensuelle des habilitations et une supervision des usages privilegies.",
                "DSI",
                "2026-08-30",
                "moderee",
                "moderee",
            ),
        ],
    )

    database.execute(
        "UPDATE studies SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (study_id,),
    )
    database.commit()
    click.echo("Demo study created.")


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_demo_command)
