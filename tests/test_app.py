from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import create_app


class AppTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        database_path = Path(self.temp_dir.name) / "test.sqlite"
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test",
                "DATABASE": str(database_path),
            }
        )
        with self.app.app_context():
            from app.db import init_db

            init_db()

        self.client = self.app.test_client()
        self.cli_runner = self.app.test_cli_runner()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_index(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"EBIOS RM Companion", response.data)

    def test_create_study_and_workshop_flow(self) -> None:
        response = self.client.post(
            "/studies/new",
            data={
                "name": "Etude SI Sante",
                "organization": "Hopital Exemple",
                "sector": "Sante",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Etude SI Sante", response.get_data(as_text=True))

        response = self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "business_value",
                "name": "Continuité de prise en charge",
                "owner": "Direction de soins",
                "priority": "critique",
                "description": "Le service doit rester disponible.",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Continuité", response.get_data(as_text=True))

    def test_validation_error_preserves_workshop_input(self) -> None:
        self.client.post(
            "/studies/new",
            data={
                "name": "Etude SI Banque",
                "organization": "Banque Exemple",
            },
            follow_redirects=True,
        )

        response = self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "feared_event",
                "name": "Arret du service de paiement",
                "business_value_id": "",
                "impact_level": "critique",
                "description": "Interruption du service client.",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Le champ Valeur metier impactee est requis.", page)
        self.assertIn("Arret du service de paiement", page)

    def test_edit_record_updates_existing_data(self) -> None:
        self.client.post(
            "/studies/new",
            data={
                "name": "Etude SI Retail",
                "organization": "Retail Exemple",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "business_value",
                "name": "Continuité encaissement",
                "owner": "Direction magasins",
                "priority": "elevee",
            },
            follow_redirects=True,
        )

        edit_page = self.client.get(
            "/studies/1/workshops/1/business_value/1/edit",
            follow_redirects=True,
        )
        self.assertEqual(edit_page.status_code, 200)
        self.assertIn("Modifier la valeur metier", edit_page.get_data(as_text=True))

        response = self.client.post(
            "/studies/1/workshops/1/business_value/1/edit",
            data={
                "name": "Continuité des encaissements",
                "owner": "Direction points de vente",
                "priority": "critique",
                "description": "Le parcours client ne doit pas s'arreter.",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Element mis a jour.", page)
        self.assertIn("Continuité des encaissements", page)
        self.assertIn("Direction points de vente", page)

    def test_seed_demo_command_creates_sample_study(self) -> None:
        result = self.cli_runner.invoke(args=["seed-demo"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Demo study created.", result.output)

        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Demo - Hopital Numerique", response.get_data(as_text=True))

    def test_full_study_report_smoke(self) -> None:
        self.client.post(
            "/studies/new",
            data={
                "name": "Etude SI Industriel",
                "organization": "Usine Exemple",
                "sector": "Industrie",
                "scope": "Plateforme de supervision et flux partenaires.",
            },
            follow_redirects=True,
        )

        self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "business_value",
                "name": "Continuité de production",
                "owner": "Direction industrielle",
                "priority": "critique",
                "description": "La chaine doit rester disponible.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "supporting_asset",
                "name": "Supervision OT",
                "asset_type": "Application",
                "business_value_id": "1",
                "security_baseline": "Supervision et journalisation.",
                "description": "Point central pour les operations.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/1",
            data={
                "action": "feared_event",
                "name": "Interruption de la supervision",
                "business_value_id": "1",
                "impact_level": "critique",
                "description": "Arret de visibilite et prise de decision degradee.",
                "rationale": "Impact sur la continuite de production.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/2",
            data={
                "action": "threat_source",
                "name": "Cybercriminels opportunistes",
                "category": "Externe",
                "motivation": "Extorsion",
                "resources": "Elevees",
                "description": "Exposition internet et dependance SI.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/2",
            data={
                "action": "risk_source_objective",
                "threat_source_id": "1",
                "target_type": "Bien support",
                "target_name": "Supervision OT",
                "objective": "Interrompre la supervision",
                "rationale": "Le service est central et visible.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/3",
            data={
                "action": "strategic_scenario",
                "title": "Extorsion visant l'arret de supervision",
                "threat_source_id": "1",
                "feared_event_id": "1",
                "likelihood_level": "elevee",
                "narrative": "Le groupe recherche un effet rapide sur la production.",
                "justification": "Motivation financiere et cible attractive.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/4",
            data={
                "action": "operational_scenario",
                "strategic_scenario_id": "1",
                "title": "Compromission via acces distant du prestataire",
                "entry_point": "VPN prestataire",
                "attack_path": "Compromission du compte puis mouvement lateral.",
                "impacted_asset_id": "1",
                "existing_controls": "MFA et supervision partielle.",
                "likelihood_level": "significative",
                "technical_difficulty": "Moyenne",
                "comments": "Verifier l'etancheite des environnements.",
            },
            follow_redirects=True,
        )
        self.client.post(
            "/studies/1/workshops/5",
            data={
                "action": "treatment_plan",
                "operational_scenario_id": "1",
                "decision": "reduire",
                "measures": "Durcir les acces tiers et isoler les flux.",
                "owner": "RSSI",
                "due_date": "2026-06-30",
                "residual_likelihood": "moderee",
                "residual_impact": "elevee",
            },
            follow_redirects=True,
        )

        dashboard = self.client.get("/studies/1")
        self.assertEqual(dashboard.status_code, 200)
        dashboard_text = dashboard.get_data(as_text=True)
        self.assertIn("Matrice vraisemblance / impact", dashboard_text)
        self.assertIn("Lecture des scenarios", dashboard_text)
        self.assertIn("Coherence et signaux faibles", dashboard_text)
        self.assertIn("Pilotage du traitement", dashboard_text)

        report = self.client.get("/studies/1/report")
        self.assertEqual(report.status_code, 200)
        report_text = report.get_data(as_text=True)
        self.assertIn("Compromission via acces distant du prestataire", report_text)
        self.assertIn("Durcir les acces tiers", report_text)
        self.assertIn("Cartographie de l'ecosysteme", report_text)
        self.assertIn("Synthese des traitements", report_text)


if __name__ == "__main__":
    unittest.main()
