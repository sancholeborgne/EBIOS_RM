# EBIOS RM Companion

Application web Flask auto-hebergee pour guider une analyse EBIOS RM de facon claire et progressive.

## Objectifs du premier jalon

- gerer plusieurs projets EBIOS RM en parallele
- guider l'utilisateur atelier par atelier
- structurer les donnees utiles sans transformer la methode en questionnaire rigide
- produire une synthese HTML imprimable

## Stack

- Flask
- SQLite
- HTML / CSS / JavaScript classiques

## Fonctionnement hors ligne

Une fois l'environnement Python prepare et les dependances installees, l'application est utilisable completement hors ligne :

- aucune API externe
- aucun CDN
- aucun chargement de police ou de script distant
- donnees stockees localement dans SQLite

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app init-db
flask --app app run --debug
```

L'application cree aussi automatiquement la base SQLite dans `instance/ebios_rm.sqlite` si elle n'existe pas encore.

## Structure

```text
app/
  __init__.py
  db.py
  guidance.py
  repository.py
  routes.py
  schema.sql
  static/
  templates/
tests/
```

## Perimetre actuel

- gestion des projets
- tableau de bord de l'etude
- atelier 1 structure
- ateliers 2 a 5 avec collecte guidee des donnees clefs
- rapport HTML imprimable

## Prochaines etapes

- enrichir les graphiques EBIOS RM
- renforcer les controles de coherence entre ateliers
- ajouter une generation PDF plus automatisee
