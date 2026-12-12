# Digiteam Inventory Management

A Python inventory management application originally developed during the AIMlearning programme at Centria University of Applied Sciences in 2024 and refreshed in December 2026 as a portfolio project.

The application helps teams document purchased equipment and other assets, track storage locations and project ownership, calculate tax-inclusive valuations, and generate inventory reports. It offers both a web dashboard and a command-line interface backed by the same SQLite database.

## Features

- Create, view, update and delete product records with validated input and unique type numbers.
- Track manufacturer, project, order processor, purchase date, storage period and location.
- Search by product, manufacturer, type number, project or location; filter by location and sort results.
- View record counts and inventory values before and after tax.
- Download filtered Excel reports and access filtered records through a read-only JSON API.
- Store records persistently in SQLite using parameterized queries.
- Protect web form submissions with CSRF tokens and confirmation prompts for deletion.
- Use a responsive dashboard or the interactive CLI.

## Technology stack

Python · Flask · SQLite · HTML · CSS · JavaScript · Pandas · OpenPyXL

## Quick start

Use Python 3.11 or newer. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python flask_app/app.py
```

On Windows, activate with `.venv\Scripts\activate` instead.

Open http://127.0.0.1:5000 in your browser. Add a fictional record to explore the dashboard. For the CLI, run:

```bash
python cli.py
```

Both interfaces use `data/inventory.sqlite3` by default. Set `INVENTORY_DB` to use another database path. The CLI writes Excel reports to `inventory_export.xlsx` beside the database. The web interface downloads reports directly.

The original workbook and pickle file are retained as legacy project artifacts. They are **not** loaded or imported automatically; the new database starts empty. Do not unpickle untrusted files.

## Web routes

| Method | Route | Purpose |
| --- | --- | --- |
| GET | / | Dashboard |
| GET, POST | /add | Add a product |
| GET, POST | /modify/<type_number> | Update a product |
| POST | /delete/<type_number> | Delete a product |
| GET | /export | Download an Excel report |
| GET | /api/products | Read inventory as JSON |

The dashboard, export and JSON routes accept optional `q`, `location` and `sort` query parameters. Supported sort values: `name`, `location`, `project`, `value`, `purchase`.

## Project structure

```text
product.py       Record validation, valuation and reporting
inventory.py     Shared SQLite storage
cli.py           Interactive command-line interface
flask_app/       Web application, templates and static assets
tests/           Automated inventory and web tests
```

## Testing

After installing the requirements:

```bash
python -m unittest discover -s tests -v
```

Tests cover validation, tax calculations, persistence, search, reporting and web routes using temporary test data.

## Scope

This is a local portfolio prototype, not a production inventory service. It does not implement user authentication or roles. Before deploying publicly, add authentication, permission controls, HTTPS, backups and a production WSGI server. Use fictional data when demonstrating the application.

## License

See the original license files in this repository.
