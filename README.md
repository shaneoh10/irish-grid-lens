# Irish Grid Lens

A dashboard for the Irish electricity grid: current generation mix, system demand against forecast, and (soon) wind, solar and CO₂ trends. Data is collected from EirGrid's Smart Grid Dashboard every 15 minutes, stored in Postgres, and served to a React frontend through a read-only FastAPI service.

> **Status:** frontend, API and ingestion logic work locally. The AWS infrastructure (Terraform), scheduled Lambdas and CI/CD deploy pipeline are in progress. See [Roadmap](#roadmap).

## Tech stack

| Area | Tools |
| --- | --- |
| Frontend | React, TypeScript, Vite, TanStack Query, Recharts, Vitest, Oxlint, Prettier |
| Backend | Python 3.15, FastAPI, SQLAlchemy (async), Alembic, Pydantic, pytest, ruff, mypy, uv |
| Data | PostgreSQL |
| Infrastructure (planned) | AWS (Lambda, S3, SQS, RDS, ECS Fargate, CloudFront), Terraform |
| CI/CD | GitHub Actions |

## Architecture

The API never calls external services. All upstream fetching happens in a separate pipeline, so the API only reads from its own database and stays fast.

```mermaid
flowchart LR
    EB[EventBridge Scheduler<br/>every 15 min] --> L1[Lambda: Collector<br/>outside VPC]
    L1 -->|fetch| EG[(EirGrid API)]
    L1 -->|raw JSON| S3[(S3 raw bucket)]
    S3 -->|object created| SQS[SQS queue<br/>+ dead-letter queue]
    SQS --> L2[Lambda: Processor<br/>inside VPC]
    L2 -->|validate, transform,<br/>upsert| RDS[(RDS PostgreSQL)]
    API[FastAPI<br/>ECS Fargate] -->|read only| RDS
    FE[React SPA<br/>S3 + CloudFront] -->|/api/*| API
```

**Why it's split this way**

- **Collector outside the VPC, processor inside it.** Only the collector needs internet access, and only the processor needs the database. This avoids paying for a NAT gateway.
- **Raw responses are kept in S3.** If a parsing bug is found, fix it and reprocess the stored files. EirGrid's fuel mix endpoint only returns the latest snapshot, so the collector is the only source of history.
- **SQS between the two Lambdas** gives retries and a dead-letter queue for payloads that fail to process.
- **Idempotent writes.** Every table uses its timestamp as the primary key. Re-processing a file is harmless: existing rows are skipped (or overwritten, for forecasts, which get revised).

## Repository layout

```
.
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, health checks, CORS
│   │   ├── api.py             # /api endpoints (read-only)
│   │   ├── schemas.py         # Pydantic response models
│   │   ├── mix.py             # Fuel mix percentage logic
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── db.py              # Engine and session dependency
│   │   ├── config.py          # Settings from environment
│   │   └── ingest/
│   │       ├── sources.py     # EirGrid URLs and HTTP fetch
│   │       ├── eirgrid.py     # Parsing and validation of raw payloads
│   │       ├── datasets.py    # Registry: dataset -> parser, table, overwrite rule
│   │       ├── store.py       # Idempotent upsert into Postgres
│   │       ├── pipeline.py    # Shared parse-and-save step
│   │       ├── run.py         # Local ingest (fetch -> parse -> save)
│   │       ├── collector.py   # Lambda 1: fetch -> S3
│   │       └── processor.py   # Lambda 2: S3 -> parse -> save
│   ├── alembic/               # Database migrations
│   ├── tests/                 # pytest suite and real API fixtures
│   ├── Dockerfile             # Multi-stage, non-root, health check
│   └── pyproject.toml
├── frontend/
│   └── src/
│       ├── api/               # Typed API client
│       ├── hooks/             # TanStack Query hooks
│       ├── components/        # MixPie, DemandChart
│       ├── pages/             # Dashboard
│       ├── lib/               # Formatting (Irish time)
│       └── types/             # API response types
├── .github/workflows/         # Frontend and backend CI
├── docker-compose.yml         # Postgres + API for local development
└── Makefile                   # Common dev commands
```

Terraform will live in `infra/` once added.

## Data

Six EirGrid datasets are collected for the whole island (region `ALL`):

| Dataset | Table | Notes |
| --- | --- | --- |
| System demand (actual) | `system_demand` | MW, 15-minute intervals |
| Demand forecast | `demand_forecast` | MW, overwritten when EirGrid revises it |
| Fuel mix | `fuel_mix` | Wide table: one row per snapshot with a column per fuel |
| Wind (actual) | `wind_actual` | MW |
| Solar (actual) | `solar_actual` | MW |
| CO₂ emissions | `co2_emissions` | tCO₂/hr |

Things worth knowing:

- EirGrid timestamps are Irish local time with no offset. They are converted to UTC on ingest and shown in Irish time in the UI.
- Fuel mix values are stored as reported and converted to percentages by the API. A negative net import (Ireland exporting) is shown as 0% so it doesn't break the pie chart.
- EirGrid's API is unofficial and occasionally returns server errors, so fetching retries with backoff.

## API

All endpoints are read-only and query Postgres only. Interactive docs are at `/docs` when running locally.

| Endpoint | Description |
| --- | --- |
| `GET /health` | Liveness check (no database access) |
| `GET /health/db` | Readiness check (database reachable) |
| `GET /api/mix/current` | Latest fuel mix as percentages, plus renewable share |
| `GET /api/mix/history?from=&to=` | Fuel mix snapshots over a time range |
| `GET /api/series/{name}?from=&to=` | Time series for `demand`, `forecast`, `wind`, `solar` or `co2` |

Time ranges default to 24 hours back and 24 hours ahead, and are capped at 31 days.

## Running locally

Prerequisites: Docker, [uv](https://docs.astral.sh/uv/), Node 22+.

```bash
# 1. Start Postgres and the API
make up

# 2. In another terminal: create the tables and load some data
make migrate
make ingest

# 3. Start the frontend (proxies /api to localhost:8000)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 for the dashboard and http://localhost:8000/docs for the API.

### Make commands

| Command | What it does |
| --- | --- |
| `make fmt` | Format and auto-fix backend code |
| `make lint` | ruff and mypy |
| `make test` | Backend tests |
| `make up` / `make down` | Start or stop the Docker stack |
| `make migrate` | Apply database migrations |
| `make ingest` | Fetch live data from EirGrid into the local database |
| `make reset-db` | Delete the local database and recreate empty tables |

Frontend checks: `npm run lint`, `npm run typecheck`, `npm run test`, `npm run format:check`, `npm run build`.

## Testing

- **Backend:** parsers are tested against real captured API responses (`backend/tests/fixtures/`), including error payloads, timezone conversion and fuel mix pivoting. Mix percentage logic and API request validation are tested without a database.
- **Frontend:** API client, time formatting and components with conditional rendering, using Vitest and Testing Library.
- **CI:** GitHub Actions runs lint, typecheck, tests and build on every pull request, for the frontend and backend separately.

## Infrastructure (Terraform)

> **Planned, not yet implemented.** This section describes the intended design and will be updated as each module is built.

All AWS resources are defined in Terraform under `infra/`, split into small modules.

```
infra/
├── bootstrap/        # One-off: S3 bucket for Terraform state
├── modules/
│   ├── network/      # VPC, public/private subnets, S3 gateway endpoint
│   ├── database/     # RDS PostgreSQL in private subnets, credentials in Secrets Manager
│   ├── pipeline/     # Raw S3 bucket, SQS queue + DLQ, collector/processor Lambdas, EventBridge schedule
│   ├── api/          # ECR repo, ECS Fargate service, ALB
│   ├── frontend/     # S3 bucket + CloudFront (routes /api/* to the ALB)
│   └── github_oidc/  # IAM role GitHub Actions assumes to deploy
└── envs/
    └── dev/          # Wires the modules together (main.tf, variables, tfvars)
```

| Resource | Purpose |
| --- | --- |
| VPC with public and private subnets | Database and processor Lambda are private; only the ALB is public |
| S3 gateway endpoint | Lets the processor Lambda read raw files without a NAT gateway |
| RDS PostgreSQL | Processed data, in private subnets |
| Secrets Manager | Database credentials (never in code or tfvars) |
| S3 raw bucket (with lifecycle rule) | Raw API responses, expired after a set number of days |
| SQS queue and dead-letter queue | Triggers the processor and parks payloads that repeatedly fail |
| Lambda x2 (container images from ECR) | Collector (outside VPC) and processor (inside VPC) |
| EventBridge Scheduler | Runs the collector every 15 minutes |
| ECS Fargate + ALB | Runs the FastAPI container |
| S3 + CloudFront | Hosts the React build |
| IAM roles | One per component, scoped to what it needs |

Terraform state is stored remotely in S3 with locking, so local runs and CI share one source of truth. Environments are separated by directory (`envs/dev`, and `envs/prod` if added later).

**Open decisions**

- How the processor Lambda reads database credentials from inside the VPC without a NAT gateway (a Secrets Manager VPC endpoint costs extra each month; alternatives are RDS IAM auth or SSM Parameter Store).
- Where database migrations run in AWS. The API image does not currently include `alembic/`, so the pipeline needs either a one-off ECS task or an image that includes it.

## Deployment

> **Planned, not yet implemented.** The flow below is the target; the CI workflows currently cover tests and builds only.

### CI/CD flow (GitHub Actions)

**On pull request**

1. Frontend: lint, typecheck, tests, build
2. Backend: ruff, mypy, pytest, Docker build
3. Terraform: `fmt -check`, `validate` and `plan`

**On merge to `main`** (after the checks above pass)

1. Authenticate to AWS using GitHub OIDC (no long-lived access keys stored in GitHub)
2. Build the backend image and push it to ECR
3. `terraform apply`
4. Run database migrations
5. Roll out the new ECS task definition (rolling update, ALB health checks gate it)
6. Build the React app, sync it to S3, and invalidate the CloudFront cache

### First-time setup

1. Create an AWS account and configure local credentials for the first run only.
2. Apply `infra/bootstrap` to create the Terraform state bucket.
3. Apply `infra/envs/dev` to create everything else.
4. Add the deploy role ARN and region as GitHub repository variables. After this, deploys go through CI.
5. Invoke the collector once manually and check its CloudWatch logs and the raw S3 bucket before relying on the schedule.

### Cost and teardown

The always-on pieces (ALB, Fargate, RDS) dominate the bill; Lambda, S3 and SQS cost pennies at this volume. As a rough guide, expect tens of dollars per month if left running, so check current AWS pricing before deploying. Use the smallest instance sizes, and run `terraform destroy` on `envs/dev` when you aren't using it. Screenshots of the running dashboard are kept in this README so the project still shows well when the environment is torn down.

## Roadmap

- [x] FastAPI service with read-only endpoints
- [x] Ingestion logic: parsers, idempotent upserts, local runner
- [x] React dashboard (generation mix, demand vs forecast)
- [x] CI for frontend and backend
- [x] Collector and processor Lambda handlers
- [ ] Container image for the Lambdas
- [ ] Terraform: VPC, S3, SQS, RDS, Lambdas, EventBridge, ECS, CloudFront, IAM
- [ ] CD pipeline: deploy to AWS after tests pass (GitHub OIDC, no long-lived keys)
- [ ] Wind, solar and CO₂ charts
- [ ] Wholesale price data (SEM day-ahead) to compare against renewable share
- [ ] CloudWatch alarms for failed collector runs
