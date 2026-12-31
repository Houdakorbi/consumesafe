# ConsumeSafe 🇹🇳

ConsumeSafe tells you whether a product is on a boycott list, highlights it,
and suggests Tunisian alternatives.

## Team
| Member | Feature |
|---|---|
| Houda | Product search |
| Majda | Tunisian alternatives |
| Ayoub | API & health checks |

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
flask --app app.wsgi run --port 8080
```
Open http://localhost:8080

## Workflow
Every change goes through a pull request reviewed by another member.
