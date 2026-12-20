
# DocFlow Engine

An automated documentation ingestion and synchronization
pipeline for an AI-powered customer support assistant.

## Tech Stack

Python, Requests, BeautifulSoup, Markdownify, OpenAI API,
Docker, Linux, DigitalOcean and Cron.

## Architecture

Zendesk API → HTML Cleaning → Markdown → Delta Sync
→ OpenAI Vector Store → AI Assistant

## Local Setup

1. Clone the repository.
2. Install dependencies:

       pip install -r requirements.txt

3. Copy `.env.sample` to `.env`.
4. Configure `OPENAI_API_KEY` and `VECTOR_STORE_ID`
   using your OpenAI API key and an existing vector store.
5. Run the pipeline:

       python main.py

## Docker

Build and run the container:

    docker build -t docflow-engine:1.0 .
    docker run --rm --env-file .env docflow-engine:1.0

The container executes the synchronization job once
and exits when completed.

## Chunking and Delta Synchronization

OpenAI's default chunking strategy is used:
800 tokens per chunk with a 400-token overlap.

SHA-256 hashes are stored as file metadata to detect
new or updated articles. Unchanged articles are skipped.
Updated documents are indexed before old versions
are removed from the vector store.

## Cloud Deployment

Deployed on a DigitalOcean Droplet running Ubuntu
and Docker.

The daily job is scheduled using Linux Crontab:

    0 1 * * * /opt/docflow-engine/run-job.sh

Schedule: 01:00 UTC daily (08:00 GMT+7).

The job script prevents overlapping executions
and records execution logs.

## Results

| Metric | Result |
|---|---:|
| Articles collected and indexed | 51 |
| Estimated corpus chunks | 328 |
| Unchanged articles skipped | 51 |
| Failed articles | 0 |
| Cloud execution exit code | 0 |
| Unit tests passed | 3/3 |

Run unit tests:

    python -m unittest discover -s tests -v

## Evidence

- [Assistant Screenshot](docs/screenshots/youtube-test.png)
- [Last Run Logs](docs/logs/last-run.log)
- [Cron Execution Logs](docs/logs/cron-evidence.log)

## Current Limitations

- Chunk counts are estimated locally.
- Deleted source articles are not automatically removed.
- The assistant may occasionally exceed the requested
  response length or vary the citation format.
