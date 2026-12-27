# Enterprise IT/IAM RAG Ticket Triage (Jira + FastAPI + Render)

An event-driven AI-powered IT/IAM ticket triage service that
automatically processes new Jira tickets, validates and sanitizes
inputs, retrieves relevant troubleshooting runbooks using **ChromaDB**,
generates structured recommendations using **Gemini + Pydantic**, and
posts cited AI-generated triage comments back to Jira for human review.

## Architecture

``` text
New Jira Issue
     |
     v
Jira Automation ("Issue Created" -> Send Web Request)
     |
     | POST /webhook/jira
     | X-Webhook-Secret Header
     v
FastAPI on Render (webhook.py)
     |
     v
Input Guardrails
     |
     |-- Length Validation
     |-- Heuristic Prompt-Injection Detection
     |-- PII Redaction
     |-- Character Limits
     |
     v
FastAPI BackgroundTasks
(Immediate HTTP 200 Response)
     |
     v
ChromaDB Retrieval
(KB_articles Collection)
     |
     v
Gemini API + Pydantic
(Structured JSON Recommendations)
     |
     v
Jira Cloud REST API v3
     |
     v
[AI RAG Triage] Comment
(Human-in-the-Loop Review)
```

## Key Features

### 1. Event-Driven Jira Integration

-   Automatically processes new Jira tickets through Jira Automation.
-   Uses Jira's **Issue Created** trigger and **Send web request**
    action.
-   No local polling or temporary tunnels such as ngrok.
-   Sends an immediate HTTP response while ticket processing continues
    asynchronously.

### 2. Input Guardrails and Security

-   Shared-secret authentication using the `X-Webhook-Secret` HTTP
    header.
-   Basic PII redaction for email addresses and SSN patterns before LLM
    processing.
-   Heuristic prompt-injection detection.
-   Minimum description length validation.
-   Character limits to control input size and token consumption.

### 3. Retrieval-Augmented Generation (RAG)

-   Uses ChromaDB as the vector database.
-   Retrieves relevant IT/IAM troubleshooting documentation from the
    `KB_articles` collection.
-   Retrieves the single closest matching document chunk (`n_results=1`)
    when configured.
-   Grounds AI recommendations in internal troubleshooting runbooks.

### 4. Structured AI Recommendations

-   Integrates Google's Gemini API for troubleshooting recommendations.
-   Uses Pydantic schemas to structure and validate AI-generated
    responses.
-   Supports output token limits to control response length and API
    consumption.
-   Posts cited recommendations directly to Jira for technician review.

### 5. Token Optimization

-   Limits Jira ticket summaries to 120 characters.
-   Limits Jira ticket descriptions to 600 characters.
-   Retrieves a single relevant runbook chunk when configured.
-   Supports Gemini output token limits.
-   Reduces unnecessary LLM input and output consumption.

### 6. Human-in-the-Loop Safety

-   Posts recommendations as Jira comments rather than automatically
    resolving tickets.
-   Keeps IT support engineers responsible for reviewing and acting on
    recommendations.
-   Uses retrieved troubleshooting documentation to provide contextual
    guidance.

### 7. Cloud Deployment

-   Hosted on Render using FastAPI.
-   Installs dependencies during deployment.
-   Rebuilds the ChromaDB knowledge base during the Render build
    process.
-   Uses environment variables for API credentials and webhook
    authentication.

## Engineering Challenges and Lessons Learned

### Python Version and Native Dependency Compatibility

-   Standardized the Render environment on Python 3.12 after
    encountering dependency compatibility and native compilation issues
    involving `tokenizers` and `maturin`.
-   Avoided relying on problematic native compilation during deployment.

### ChromaDB and Ephemeral Cloud Storage

-   Render's default filesystem is ephemeral.
-   Configured `ingest.py` to execute during the Render build process.
-   Rebuilds the `KB_articles` ChromaDB collection during each
    deployment using the Markdown runbooks stored in the repository.
-   This approach avoids depending on runtime database persistence,
    provided the source runbooks remain available in the repository.

### Asynchronous Webhook Processing

-   Implemented FastAPI `BackgroundTasks` to acknowledge Jira webhooks
    immediately.
-   Prevents Jira requests from remaining open during ChromaDB retrieval
    and Gemini inference.
-   FastAPI `BackgroundTasks` does not provide durable job execution,
    automatic retries, or guaranteed task completion after process
    restarts.

## Project Structure

``` text
enterprise-it-rag-triage-jira/
├── docs/              # IT/IAM troubleshooting runbooks (Markdown)
├── ingest.py          # Chunks, embeds, and indexes docs/ into ChromaDB
├── retrieve.py        # Standalone retrieval script for testing ChromaDB queries
├── jira_triage.py     # RAG retrieval, Gemini structured output,
│                      # and Jira comment posting
├── webhook.py         # FastAPI webhook server, guardrails,
│                      # authentication, and BackgroundTasks
├── requirements.txt   # Python dependencies
└── README.md
```

## Local Setup

### 1. Clone the Repository

``` bash
git clone https://github.com/sravanth3108/enterprise-it-rag-triage-jira.git
cd enterprise-it-rag-triage-jira
```

### 2. Create a Virtual Environment

``` bash
python -m venv venv
```

Activate the environment:

**Windows (Command Prompt):**

``` bash
venv\Scripts\activate.bat
```

**Windows (PowerShell):**

``` powershell
venv\Scripts\Activate.ps1
```

**macOS / Linux:**

``` bash
source venv/bin/activate
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

``` env
GEMINI_API_KEY=your_gemini_api_key

JIRA_DOMAIN=your-domain.atlassian.net
JIRA_EMAIL=your_email
JIRA_API_TOKEN=your_jira_api_token
JIRA_PROJECT_KEY=your_jira_project_key

WEBHOOK_SECRET=your_random_webhook_secret
```

Replace the placeholder values with your actual credentials.

**Security:** Never commit `.env` files, API keys, Jira tokens, or
webhook secrets to GitHub. Add `.env` to `.gitignore` and configure
production credentials through Render environment variables.

### 5. Ingest the Knowledge Base

Run the ingestion script to process the troubleshooting runbooks and
populate ChromaDB:

``` bash
python ingest.py
```

### 6. Start the FastAPI Application

``` bash
uvicorn webhook:app --reload --port 8000
```

The local API will be available at:

``` text
http://localhost:8000
```

## API Endpoints

  Method   Endpoint          Description
  -------- ----------------- ----------------------------------------
  GET      `/`               Service status and available endpoints
  GET      `/health`         Application health check
  POST     `/webhook/jira`   Secured Jira Automation webhook

The webhook endpoint requires the following HTTP header:

``` http
X-Webhook-Secret: your_random_webhook_secret
```

The supplied secret must match the `WEBHOOK_SECRET` environment
variable.

## Jira Automation Configuration

Configure Jira Automation to trigger the AI triage service whenever a
new issue is created.

### Configuration Steps

1.  Open your Jira project.

2.  Navigate to **Project Settings → Automation** or the Automation rules section available in your Jira interface.

3.  Create a new automation rule.

4.  Select **Issue Created** as the trigger.

5.  Add a **Send web request** action.

6.  Configure the request:

    -   **Method:** `POST`
    -   **URL:** `https://your-render-service.onrender.com/webhook/jira`
    -   **Header:** `X-Webhook-Secret: your_random_webhook_secret`
    -   **Content-Type:** `application/json`

7.  Configure the JSON request body to match the payload structure
    expected by `webhook.py`.

8.  Save and enable the automation rule.

The webhook secret configured in Jira must match the `WEBHOOK_SECRET`
environment variable configured in Render.

## Deployment on Render

### 1. Create a Render Web Service

1.  Push the project to GitHub.
2.  Sign in to [Render](https://render.com/).
3.  Create a new **Web Service**.
4.  Connect the GitHub repository.
5.  Select the appropriate branch.

### 2. Configure Build and Start Commands

**Build Command:**

``` bash
pip install -r requirements.txt && python ingest.py
```

**Start Command:**

``` bash
uvicorn webhook:app --host 0.0.0.0 --port $PORT
```

### 3. Configure Environment Variables

Add the following variables in the Render dashboard:

  Variable           Description
  ------------------ ------------------------------------------
  `PYTHON_VERSION`   `3.12.14`
  `GEMINI_API_KEY`   Google Gemini API key
  `JIRA_DOMAIN`      Jira Cloud site Domain
  `JIRA_EMAIL`       Jira account email
  `JIRA_API_TOKEN`   Jira API token
  `WEBHOOK_SECRET`   Shared secret for webhook authentication

Deploy the service and use the generated Render URL in the Jira
Automation **Send web request** action.

### 4. Render Free-Tier Considerations

Render's free web services may spin down after periods of inactivity.
The first request after an idle period can experience a significant
cold-start delay, potentially including a wait of 50 seconds or more.
Confirm the current limits and behavior in Render's documentation.

## Current Limitations

-   FastAPI `BackgroundTasks` does not provide durable job execution,
    automatic retries, or recovery after process restarts.
-   Regex-based PII redaction does not guarantee removal of every type
    of sensitive information.
-   Prompt-injection detection uses heuristic filtering and should not
    be treated as a complete security boundary.
-   ChromaDB is regenerated during deployment rather than maintained as
    a persistent managed database.
-   AI-generated troubleshooting recommendations require human review.
-   Render free-tier cold starts can increase request latency after
    periods of inactivity.

## Future Improvements

-   Introduce a durable job queue such as Celery with Redis for retries
    and reliable background processing.
-   Add structured logging, request tracing, and audit records for
    triage outcomes.
-   Expand PII detection and strengthen prompt-injection defenses.
-   Add automated tests for webhook authentication, input validation,
    retrieval, and Jira comment creation.
-   Evaluate a persistent vector database or managed storage solution as
    knowledge-base requirements grow.
-   Add monitoring and alerting for failed triage jobs and external API
    errors.

## Security Notes

-   Store all credentials in environment variables or a dedicated
    secrets manager.
-   Never commit `.env` files or API tokens to source control.
-   Use HTTPS for deployed webhook communication.
-   Restrict access to the webhook endpoint using the shared secret.
-   Treat retrieved documents and ticket descriptions as untrusted
    input.
-   Require human review before acting on AI-generated troubleshooting
    recommendations.

## License

Add a license file if you intend to distribute or reuse this project
publicly.
