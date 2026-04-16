# Google Cloud Platform Setup Guide

## Overview

This guide helps you connect the Tracking Agent to your Google Cloud project (`zestact-tracking-agent`) with:
- ✅ Gemini API for LLM-based analysis
- 📦 Cloud Storage for report archival
- 🗂️ Firestore for future data persistence (optional)

## Prerequisites

- ✅ Google Cloud account (create at [cloud.google.com](https://cloud.google.com))
- ✅ Project ID: `zestact-tracking-agent`
- ✅ gcloud CLI installed (for authentication)

---

## Step 1: Get Gemini API Key (Required)

### Option A: API-only (Simplest - Recommended)

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click **"Create API key in new project"** or existing project
3. Copy the key (format: `AIzaSy...`)
4. Update your `.env`:
   ```
   GEMINI_API_KEY=AIzaSy...YOUR_REAL_KEY...
   ```

### Option B: Service Account (Advanced - for Cloud Storage)

Required if you want Google Cloud Storage integration.

1. Go to [GCP Console](https://console.cloud.google.com/)
2. Select project: `zestact-tracking-agent`
3. Navigate to **IAM & Admin → Service Accounts**
4. Click **Create Service Account**
   - Name: `tracking-agent`
   - Description: "Service account for tracking agent"
5. Click **Create and Continue**
6. Grant roles:
   - `Storage Admin` (for Cloud Storage)
   - `Editor` (for Firestore - optional)
7. Click **Continue → Done**
8. Click the service account → **Keys tab**
9. Click **Add Key → Create new key**
10. Choose **JSON** → **Create**
11. Move the JSON file to your project:
    ```bash
    mv ~/Downloads/zestact-tracking-agent-*.json \
       c:\Tracking_agent\backend\tracking_agent\credentials.json
    ```
12. Update `.env`:
    ```
    GOOGLE_APPLICATION_CREDENTIALS=credentials.json
    ```

---

## Step 2: Create Cloud Storage Bucket

### Using Google Cloud Console:

1. Go to [Cloud Storage](https://console.cloud.google.com/storage/browser)
2. Click **Create Bucket**
3. Name: `zestact-tracking-agent-reports`
4. Region: `us-central1`
5. Click **Create**

### Using gcloud CLI:

```bash
gsutil mb -p zestact-tracking-agent \
    -l us-central1 \
    gs://zestact-tracking-agent-reports/
```

---

## Step 3: Enable Required APIs

In GCP Console:

1. **Search**: "Generative Language API"
   - Click **Enable**

2. **Search**: "Cloud Storage API"
   - Click **Enable**

3. **Search**: "Cloud Firestore API" (optional)
   - Click **Enable**

---

## Step 4: Authenticate Your Local Machine

### Option A: User Account (Interactive)

```bash
gcloud auth application-default login
```

### Option B: Service Account (CI/CD)

```bash
export GOOGLE_APPLICATION_CREDENTIALS=credentials.json
```

---

## Step 5: Update Environment Variables

Edit `.env` in `c:\Tracking_agent\backend\tracking_agent\`:

```dotenv
# ✅ REQUIRED: Gemini API Key
GEMINI_API_KEY=AIzaSy...YOUR_REAL_KEY...

# ✅ REQUIRED: Google Cloud Configuration
GCP_PROJECT_ID=zestact-tracking-agent
GCS_BUCKET_NAME=zestact-tracking-agent-reports
GCP_REGION=us-central1

# 📄 OPTIONAL: Service Account Credentials (for Cloud Storage)
GOOGLE_APPLICATION_CREDENTIALS=credentials.json
```

---

## Step 6: Install GCP Dependencies

```bash
cd c:\Tracking_agent\backend\tracking_agent
venv\Scripts\pip install google-cloud-storage google-cloud-firestore
```

---

## Testing the Connection

### Test 1: Verify Configuration

```bash
python -c "
from gcp_client import get_gcp_client
gcp = get_gcp_client()
print('✅ GCP configured successfully')
"
```

### Test 2: Export Reports to Cloud Storage

```bash
python -c "
from agent import TrackingAgent
from report_exporter import ReportExporter

agent = TrackingAgent()
report = agent.generate_project_report('proj_001')

# Export with GCS upload enabled
exporter = ReportExporter(upload_to_gcs=True)
pdf = exporter.export_to_pdf(report)
json_file = exporter.export_to_json(report)

print('✅ Reports exported and uploaded to GCS')
"
```

### Test 3: Verify in Cloud Storage

```bash
gsutil ls -r gs://zestact-tracking-agent-reports/
```

---

## Using the Agent with GCP

### Local Export Only (No Cloud Storage)

```python
from agent import TrackingAgent
from report_exporter import ReportExporter

agent = TrackingAgent()
report = agent.generate_project_report('proj_001')

exporter = ReportExporter(upload_to_gcs=False)
exporter.export_to_pdf(report)
exporter.export_to_json(report)
```

### With Cloud Storage Upload

```python
from report_exporter import ReportExporter

exporter = ReportExporter(upload_to_gcs=True)
exporter.export_to_pdf(report)  # Auto-uploads to GCS
exporter.export_to_json(report)  # Auto-uploads to GCS
```

### Get Reports from Cloud Storage

```python
from gcp_client import get_gcp_client

gcp = get_gcp_client()

# List all reports
files = gcp.list_gcs_files("reports/")
for file in files:
    print(file)

# Download a specific report
gcp.download_from_gcs(
    "reports/pdf/Mobile_App_Redesign_report_20260209_220406.pdf",
    "local_report.pdf"
)
```

---

## Firestore Integration (Optional)

### Save Project Reports to Firestore

```python
from gcp_client import get_gcp_client

gcp = get_gcp_client()

# Save report to Firestore
gcp.save_to_firestore(
    collection="project_reports",
    document_id="proj_001_20260209",
    data={
        "projectId": "proj_001",
        "ragStatus": "RED",
        "riskScore": 85,
        "timestamp": "2026-02-09T22:04:06"
    }
)
```

### Query Reports

```python
# Get all RED status projects
red_projects = gcp.query_firestore(
    collection="project_reports",
    field="ragStatus",
    operator="==",
    value="RED"
)
```

---

## Troubleshooting

### "API keys are not supported by this API"
- **Issue**: Wrong API key format
- **Solution**: Use key from [Google AI Studio](https://aistudio.google.com/app/apikey) (format: `AIzaSy...`)

### "Default credentials were not found"
- **Issue**: GOOGLE_APPLICATION_CREDENTIALS not set
- **Solution**: 
  ```bash
  export GOOGLE_APPLICATION_CREDENTIALS=credentials.json
  ```

### "Permission denied" for Cloud Storage
- **Issue**: Service account lacks Storage permissions
- **Solution**: 
  1. Go to IAM & Admin → Service Accounts
  2. Click on your service account
  3. Click **Edit**
  4. Add **Storage Admin** role

### "Bucket not found"
- **Issue**: Bucket name doesn't exist
- **Solution**: 
  ```bash
  gsutil ls  # List all buckets
  gsutil mb gs://zestact-tracking-agent-reports/  # Create bucket
  ```

---

## Architecture Flow

```
┌─────────────────────────────────────────┐
│   Tracking Agent                        │
│   (agent.py)                            │
└──────────────┬──────────────────────────┘
               │
        ┌──────┴──────┐
        │             │
        ▼             ▼
   ┌─────────┐  ┌──────────────────┐
   │  Local  │  │  Google Cloud    │
   │ Reports │  │                  │
   │ (PDF)   │  │  ┌────────────┐  │
   │ (JSON)  │  │  │ Gemini API │  │
   │         │  │  └────────────┘  │
   └─────────┘  │                  │
                │  ┌────────────┐  │
                │  │  Cloud     │  │
                │  │  Storage   │  │
                │  └────────────┘  │
                │                  │
                │  ┌────────────┐  │
                │  │ Firestore  │  │
                │  └────────────┘  │
                └──────────────────┘
```

---

## Next Steps

1. ✅ Get Gemini API key (Step 1)
2. ✅ Create GCP project & bucket (Step 2)
3. ✅ Enable APIs (Step 3)
4. ✅ Set up credentials (Step 4)
5. ✅ Update `.env` (Step 5)
6. ✅ Install dependencies (Step 6)
7. ✅ Run tests (Testing section)
8. 🚀 Use agent with GCP integration

---

## Resources

- **Google AI Studio**: https://aistudio.google.com
- **GCP Console**: https://console.cloud.google.com
- **Cloud Storage Docs**: https://cloud.google.com/storage/docs
- **Firestore Docs**: https://cloud.google.com/firestore/docs
- **gcloud CLI**: https://cloud.google.com/sdk/docs
