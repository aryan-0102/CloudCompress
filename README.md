# CloudCompress

**A cloud-native, serverless file compression service built on AWS — designed for scale, decoupled by default, and locally testable without an AWS account.**

> Built to demonstrate real-world AWS architecture: event-driven serverless compute, API Gateway integration, infrastructure as code, and a clean frontend/backend separation. Developed and tested locally using [Floci](https://floci.io), a free open-source AWS emulator — deployed to production with `sam deploy`.

---

## System Design Overview

CloudCompress is not just a compression tool — it's a practical demonstration of how to architect a cloud-native service from the ground up. The core design goals are:

- **Serverless-first**: no servers to manage, automatic scaling, pay-per-invocation
- **Decoupled**: frontend and backend are completely independent services
- **Cloud-portable**: swap between local emulation (Floci) and real AWS with a single env var
- **Observable**: structured for CloudWatch metrics, alarms, and DynamoDB tracking in later phases

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│                                                                 │
│   Streamlit Frontend  (any machine, any host)                   │
│   • BACKEND_URL env var routes to local or cloud API            │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS  POST /compress
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AWS API GATEWAY                            │
│                                                                 │
│   HTTP API  •  CORS  •  Request routing  •  Throttling          │
└────────────────────────────┬────────────────────────────────────┘
                             │ Lambda invoke (event)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AWS LAMBDA                                 │
│                                                                 │
│   Runtime: Python 3.12  •  512 MB  •  60 s timeout             │
│                                                                 │
│   ┌─────────────────────────────────────────────────────────┐  │
│   │  lambda_handler.py  →  Mangum  →  FastAPI (api.py)      │  │
│   │                              ↓                          │  │
│   │                     compression.py                      │  │
│   │            PDF  |  PNG/JPG  |  TXT                      │  │
│   └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        [Phase 4]       [Phase 5]      [Phase 6]
       DynamoDB          S3 + Pre-     Cognito Auth
       Job Tracking      signed URLs   + Multi-user
```

**Local development** replaces the entire AWS stack with **Floci** — a drop-in emulator running in Docker on `localhost:4566`. Zero cloud cost, zero credentials, 24 ms startup.

---

## Future Target Architecture: Multi-Region, Multi-AZ High Availability & Redundancy

To scale CloudCompress to enterprise SLA requirements (99.99% availability, zero-downtime multi-region failover, asynchronous event-driven fanout, and global low-latency ingestion), the target production deployment expands into the multi-AZ, multi-region architecture detailed below.

```
                                  ┌───────────────────────────────┐
                                  │      GLOBAL TRAFFIC LAYER     │
                                  │   Route 53 Latency / Health   │
                                  │      CloudFront Edge CDN      │
                                  └───────────────┬───────────────┘
                                                  │
                      ┌───────────────────────────┴───────────────────────────┐
                      │                                                       │
                      ▼                                                       ▼
      ┌───────────────────────────────┐                       ┌───────────────────────────────┐
      │   PRIMARY REGION (us-east-1)   │                       │  SECONDARY REGION (us-west-2) │
      │   Multi-AZ VPC Infrastructure │                       │  Active-Active / Warm Standby │
      └───────────────┬───────────────┘                       └───────────────┬───────────────┘
                      │                                                       │
        ┌─────────────┴─────────────┐                           ┌─────────────┴─────────────┐
        │                           │                           │                           │
        ▼                           ▼                           ▼                           ▼
  ┌───────────┐               ┌───────────┐               ┌───────────┐               ┌───────────┐
  │ AZ-1a API │               │ AZ-1b API │               │ AZ-2a API │               │ AZ-2b API │
  │ Gateway   │               │ Gateway   │               │ Gateway   │               │ Gateway   │
  └─────┬─────┘               └─────┬─────┘               └─────┬─────┘               └─────┬─────┘
        │                           │                           │                           │
        ▼                           ▼                           ▼                           ▼
  ┌───────────┐               ┌───────────┐               ┌───────────┐               ┌───────────┐
  │ Lambda    │               │ Lambda    │               │ Lambda    │               │ Lambda    │
  │ Presigned │               │ Presigned │               │ Presigned │               │ Presigned │
  │ URL Gen   │               │ URL Gen   │               │ URL Gen   │               │ URL Gen   │
  └─────┬─────┘               └─────┬─────┘               └─────┬─────┘               └─────┬─────┘
        │                           │                           │                           │
        └─────────────┬─────────────┘                           └─────────────┬─────────────┘
                      │ Direct S3 Upload                                      │ Direct S3 Upload
                      ▼                                                       ▼
        ┌───────────────────────────┐                           ┌───────────────────────────┐
        │ S3 Raw Uploads (AZ-1a/b)  │ ════ CROSS-REGION ══════► │ S3 Raw Uploads (AZ-2a/b)  │
        │ 1-Day Lifecycle Expiry    │ ◄══ REPLICATION (CRR) ═══ │ 1-Day Lifecycle Expiry    │
        └─────────────┬─────────────┘                           └─────────────┬─────────────┘
                      │ S3 ObjectCreated Event                                │ S3 ObjectCreated Event
                      ▼                                                       ▼
        ┌───────────────────────────┐                           ┌───────────────────────────┐
        │ SQS Ingestion & Buffer    │                           │ SQS Ingestion & Buffer    │
        │ + Dead-Letter Queue (DLQ) │                           │ + Dead-Letter Queue (DLQ) │
        └─────────────┬─────────────┘                           └─────────────┬─────────────┘
                      │ Trigger (Batched)                                     │ Trigger (Batched)
                      ▼                                                       ▼
        ┌───────────────────────────┐                           ┌───────────────────────────┐
        │ Lambda Worker Pool (PyPDF │                           │ Lambda Worker Pool (PyPDF │
        │ + Pillow Compression)     │                           │ + Pillow Compression)     │
        └─────────────┬─────────────┘                           └─────────────┬─────────────┘
                      │                                                       │
         ┌────────────┴────────────┐                             ┌────────────┴────────────┐
         │ Output                  │ Event Fan-Out               │ Output                  │ Event Fan-Out
         ▼                         ▼                             ▼                         ▼
  ┌──────────────┐         ┌──────────────┐               ┌──────────────┐         ┌──────────────┐
  │ S3 Processed │         │ SNS Job-Done │               │ S3 Processed │         │ SNS Job-Done │
  │ Bucket       │         │ Event Bus    │               │ Bucket       │         │ Event Bus    │
  └──────┬───────┘         └──────┬───────┘               └──────┬───────┘         └──────┬───────┘
         │                        │                              │                        │
         │                        ├──────────────┐               │                        ├──────────────┐
         │                        ▼              ▼               │                        ▼              ▼
         │                 ┌────────────┐  ┌───────────┐         │                 ┌────────────┐  ┌───────────┐
         │                 │ Lambda     │  │ Lambda    │         │                 │ Lambda     │  │ Lambda    │
         │                 │ Audit Log  │  │ SES Email │         │                 │ Audit Log  │  │ SES Email │
         │                 └─────┬──────┘  └─────┬─────┘         │                 └─────┬──────┘  └─────┬─────┘
         │                       │               │               │                       │               │
         └───────────┬───────────┘               ▼               └───────────┬───────────┘               ▼
                     │                     ┌───────────┐                     │                     ┌───────────┐
                     │                     │ SES Email │                     │                     │ SES Email │
                     │                     │ Dispatch  │                     │                     │ Dispatch  │
                     │                     └───────────┘                     │                     └───────────┘
                     ▼                                                       ▼
   ┌───────────────────────────────────┐                   ┌───────────────────────────────────┐
   │ DynamoDB Jobs Table (us-east-1)   │ ════ GLOBAL ═════►│ DynamoDB Jobs Table (us-west-2)   │
   │ Hash-Based Dedup + TTL             │ ◄══ TABLES ══════ │ Hash-Based Dedup + TTL             │
   └───────────────────────────────────┘                   └───────────────────────────────────┘
```
<img src = '/Assets/0d601baa-4ba2-4626-b69d-58658d43a469.png'>

### High Availability & Redundancy Mechanics

1. **Global Traffic Routing (Route 53 + CloudFront)**:
   - **DNS Latency Routing**: Directs client HTTP traffic to the nearest geographic AWS Region (`us-east-1` vs `us-west-2`).
   - **Health Checks & Automatic Failover**: If the primary region API Gateway or Lambda compute degrades, Route 53 shifts 100% of ingress traffic to the secondary region seamlessly.

2. **Decoupled Asynchronous Ingestion (Presigned S3 + SQS)**:
   - **Bypassing Gateway Limits**: Large raw uploads bypass API Gateway payload limits (6 MB) via presigned S3 URLs generated by lightweight control-plane Lambdas.
   - **SQS Buffering & Throttling Protection**: S3 `ObjectCreated` notifications push jobs into an SQS queue before reaching compute. This buffers bursty traffic and prevents Lambda concurrency exhaustion.
   - **Dead-Letter Queue (DLQ)**: Malformed or unprocessable files are routed to a DLQ after 3 retries, firing CloudWatch alarms for operational visibility.

3. **Multi-AZ Compute Worker Isolation**:
   - Worker Lambdas run across multiple Availability Zones in each region.
   - Heavy image (Pillow) and document (PyPDF) processing runs in stateless worker containers isolated from control-plane APIs.

4. **Multi-Region Data Sync & Redundancy**:
   - **DynamoDB Global Tables**: Bi-directional active-active replication ensures job metadata, SHA-256 file hashes, and status lookups are synchronized across regions in near real-time.
   - **S3 Cross-Region Replication (CRR)**: Raw and processed buckets sync asynchronously across regions for disaster recovery and regional compliance.

5. **Event-Driven Fan-Out (SNS -> SES + Audit)**:
   - Upon completion, the worker Lambda publishes a `job-completed` payload to an SNS Topic.
   - Subscribed consumer Lambdas asynchronously dispatch SES email download notifications and write analytics/audit records without blocking the main workflow.

---

## Key Design Decisions

### 1. Lambda over EC2 / ECS
Compression jobs are short-lived (< 5 seconds for most files), stateless, and bursty — a perfect fit for serverless. Lambda eliminates idle cost and scales automatically under load without any orchestration layer.

### 2. Mangum as the ASGI Bridge
Rather than writing raw Lambda handler code, the service uses [Mangum](https://mangum.fastapiexpert.com/) to wrap a standard **FastAPI** application. This means:
- The entire API can be unit-tested locally with FastAPI's `TestClient` — **no Lambda invocation needed**
- The same codebase runs under `uvicorn` for plain HTTP (decoupled mode) or under Lambda (serverless mode)
- Adding new endpoints is just standard Python — no Lambda-specific boilerplate

### 3. API Gateway HTTP API (not REST API)
HTTP API was chosen over REST API for lower latency (~60% cheaper, lower overhead), built-in CORS support, and simpler routing — sufficient for a service with 3 endpoints and no API keys or usage plans needed in this phase.

### 4. base64 JSON response (not binary multipart)
The `/compress` endpoint returns compressed bytes as a base64 string inside a JSON body. This trades a ~33% payload size increase for a dramatically simpler client — no multipart parsing, no `Content-Disposition` headers, and the same response schema works identically from both Lambda and uvicorn.

### 5. Floci for local emulation
[Floci](https://floci.io) is a free, MIT-licensed AWS emulator (built on Quarkus Native + GraalVM) that starts in **24 ms** and uses **~13 MB RAM**. It emulates API Gateway, Lambda, S3, DynamoDB, SQS, and 60+ other services — making the full Phase 4/5/6 roadmap testable offline from day one.

### 6. Frontend / Backend decoupling
The Streamlit frontend has **zero shared code** with the backend. It communicates purely over HTTP. This means:
- Each can be deployed and scaled independently
- The backend can be swapped (Lambda → container → bare metal) without touching the UI
- `BACKEND_URL` is the only configuration the frontend needs

---

## AWS Services Used

| Service | Role |
|---------|------|
| **Lambda** | Serverless compute — runs compression logic on demand |
| **API Gateway** | HTTP API — routes requests, handles CORS, throttles traffic |
| **SAM (CloudFormation)** | Infrastructure as Code — defines and deploys the full stack |
| **CloudWatch** *(Phase 4)* | Logs, metrics, alarms for the Lambda function |
| **DynamoDB** *(Phase 4)* | Persistent job tracking — file name, size, reduction %, timestamp |
| **S3** *(Phase 5)* | Large file storage — presigned URLs for upload and download |
| **Cognito** *(Phase 6)* | User auth — JWT tokens, multi-user isolation |

---

## Compression Engine

Four file types, four strategies — each tuned to how that format stores data:

| Format | Strategy | Library |
|--------|----------|---------|
| **PDF** | Clone + rewrite with `compress_content_streams()` + `compress_identical_objects()` | PyPDF |
| **PNG** | Lossless re-encode with tunable `compress_level` (1–9) | Pillow |
| **JPG** | Quality-based lossy recompression with `progressive` + `optimize` | Pillow |
| **TXT** | Strip trailing whitespace, collapse consecutive blank lines, re-encode UTF-8 | stdlib |

Quality for images is mapped from the 1–9 compression level to JPEG quality: `low=85`, `med=70`, `high=55`, `extreme=40`.

---

## Codebase Structure

```
CloudCompress/
│
├── backend/                        # Self-contained Lambda service
│   ├── lambda_handler.py           # Entry point: Mangum wraps FastAPI for Lambda
│   ├── api.py                      # FastAPI app – /health, /supported-types, /compress
│   ├── compression.py              # Pure Python compression logic
│   └── requirements.txt            # Backend-only deps
│
├── frontend/                       # Self-contained Streamlit app
│   ├── config.py                   # BACKEND_URL env var
│   ├── requirements.txt            # Frontend-only deps
│   └── pages/
│       ├── Home.py                 # Upload → API call → download
│       ├── Dashboard.py            # Session history and metrics
│       ├── About.py                # Architecture explainer
│       └── ForgotPass.py           # Auth placeholder (Phase 6)
│
├── shared/                         # Streamlit UI utilities (theme, state)
├── tests/
│   ├── test_compression.py         # 4 unit tests — pure compression logic
│   └── test_api.py                 # 8 integration tests — FastAPI TestClient
│
├── template.yaml                   # AWS SAM – Lambda + API Gateway IaC
├── Makefile                        # floci-up, deploy-local, deploy-aws, test
└── .floci.env                      # Local Floci credentials + endpoint config
```

---

## Running Locally with Floci

No AWS account needed. Requires Docker and the [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html).

```bash
# 1. Start Floci (emulates API Gateway + Lambda locally)
make floci-up

# 2. Build the Lambda package and deploy to Floci
make deploy-local

# 3. Start the frontend (pointed at the local Lambda endpoint)
export BACKEND_URL=$(make get-endpoint)
streamlit run app.py
```

## Deploying to AWS

```bash
aws configure                   # set real credentials once
sam build --use-container       # build inside Lambda-compatible Docker image
sam deploy --guided             # first deploy: sets stack name, region, etc.
                                # subsequent: sam deploy

export BACKEND_URL=$(aws cloudformation describe-stacks \
  --stack-name cloudcompress \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" \
  --output text)

streamlit run app.py
```

---

## Tests

```bash
# 12 tests — all run without a live server or AWS account
python -m pytest tests/ -v
```

```
tests/test_api.py::HealthTests::test_health_ok                             PASSED
tests/test_api.py::CompressEndpointTests::test_compress_pdf                PASSED
tests/test_api.py::CompressEndpointTests::test_compress_png                PASSED
tests/test_api.py::CompressEndpointTests::test_compress_txt                PASSED
tests/test_api.py::CompressEndpointTests::test_unsupported_type_returns_415 PASSED
tests/test_api.py::CompressEndpointTests::test_invalid_level_returns_422   PASSED
tests/test_api.py::CompressEndpointTests::test_response_has_all_fields     PASSED
tests/test_compression.py::CompressionTests::test_compress_pdf             PASSED
tests/test_compression.py::CompressionTests::test_compress_png             PASSED
tests/test_compression.py::CompressionTests::test_compress_text            PASSED
tests/test_compression.py::CompressionTests::test_unsupported_extension_raises PASSED
                                                           12 passed in 0.24s
```

---

## Roadmap

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ | Streamlit MVP — upload, compress, download |
| 2 | ✅ | Dashboard, session history, decoupled FastAPI service |
| 3 | ✅ | AWS Lambda + API Gateway via SAM, Floci local emulation |
| 4 | 🔜 | DynamoDB job tracking, CloudWatch metrics + alarms |
| 5 | 🔜 | S3 storage, presigned URL upload/download for large files |
| 6 | 🔜 | Cognito auth, multi-user isolation, password management |

---

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Serverless compute | AWS Lambda | Stateless, scales to zero, pay-per-use |
| API layer | API Gateway HTTP API | Low latency, built-in CORS, cheap |
| ASGI bridge | Mangum | Run FastAPI on Lambda with no Lambda boilerplate |
| API framework | FastAPI | Type-safe, fast, auto-docs at `/docs` |
| Local emulation | Floci | Free, MIT, 24 ms startup — full AWS offline |
| IaC | AWS SAM (CloudFormation) | Deploy the full stack reproducibly |
| Frontend | Streamlit | Rapid UI, zero JS |
| PDF | PyPDF | Pure Python, no native deps |
| Images | Pillow | Battle-tested, wide format support |
| Tests | pytest + FastAPI TestClient | Full API coverage, no live server needed |

---

## License

MIT
