# ohtuvarasto

[![CI](https://github.com/MaxikLLM/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/MaxikLLM/ohtuvarasto/actions)

[![codecov](https://codecov.io/github/MaxikLLM/ohtuvarasto/graph/badge.svg?token=MM43J4FQS4)](https://codecov.io/github/MaxikLLM/ohtuvarasto)

## Run the web app

Install the project dependencies and start the Flask development server:

```bash
uv sync
cd src && uv run flask --app app run
```

Open http://127.0.0.1:5000 to create storage locations and manage their stock.
Locations and stock are kept in memory and reset when the server stops.
