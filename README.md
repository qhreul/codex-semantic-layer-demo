<div align="center">
  <h1>
    <br/>
    <img src="media/repo_logo.jpeg" alt="Trips, Traps & Turtle Logo" width="150"/>
    <br/>
    Trips, Traps & Turtle
  </h1>
</div>

<p align="center">
    <a href="https://www.python.org/downloads/release/python-31216/">
    <img alt="python" src="https://img.shields.io/badge/python-3.12-blue.svg"/>
  </a>
  <a href="https://python-poetry.org/">
    <img alt="poetry" src="https://img.shields.io/pypi/v/poetry?label=poetry">
  </a>
</p>

<h2>Table of Content</h2>

- [Description](#description)
- [Development](#development)
  - [Prerequisites](#prerequisites)
  - [Getting Started](#getting-started)

## Description

## Development

### Prerequisites

- Git
- Docker
- Python >=3.12, <3.14
- Poetry >= 2

### Getting Started

- Create `.env` from `.env.template` in the repository root and replace the placeholder values with your local PostgreSQL and pgAdmin credentials.

- Run Docker Compose

  ```text
  docker compose --env-file .env up -d --wait postgres pgadmin
  ```

  **NOTE**: When running Python commands on your computer, set `POSTGRES_HOST=localhost` in `.env`.

- In pgAdmin at `http://localhost:5050`, register a server using:
  - **Host name/address:** `postgres` (the Compose service name, not `localhost`)
  - **Port:** `5432`
  - **Maintenance database:** the value of `POSTGRES_MAINTENANCE_DB`
  - **Username:** the value of `POSTGRES_USER`
  - **Password:** the value of `POSTGRES_PASSWORD`

- Initiate the local virtual environment

  ```text
  poetry config virtualenvs.in-project true
  ```

- Install Python dependencies
  
  ```text
  poetry install --with test
  ```

  **NOTE**: To update dependencies, it may be needed to run the following command prior to installing the packages:
  
  ```text
  poetry lock 
  ```

- Create the demo databases

  ```text
  poetry run python -m src.db.create_databases
  ```
