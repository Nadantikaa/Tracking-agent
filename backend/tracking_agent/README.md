# Tracking Agent - Project Management & Risk Analysis

## Overview

The Tracking Agent is a **Google Gemini LLM-powered project management assistant** with two main capabilities:

- ** Risk Calculator**: Analyzes projects → predicts delays → assigns RAG status (Red/Amber/Green) based on:
  - Blocked tasks & dependencies
  - Overdue items
  - Budget utilization
  - Team allocation
  
- ** Report Generator**: Creates comprehensive project reports with:
  - Timeline visualization
  - Resource allocation charts
  - Prioritized action items
  - Export to PDF/Email/JSON formats

## Architecture

```
┌─────────────────────────────────────────┐
│   mock_projects.py                      │
│   (Mock project data source)            │
└──────────────┬──────────────────────────┘
               │
               v
┌──────────────────────────────────────────┐
│   TrackingAgent                          │
│   ├─ calculate_risk_status()             │
│   │  └─ Returns: RAG status, risk score, │
│   │     recommendations                 │
│   └─ generate_project_report()           │
│      └─ Returns: Full report with       │
│         timeline, budget, actions       │
└──────────────┬──────────────────────────┘
               │
               v
┌──────────────────────────────────────────┐
│   Google Gemini LLM                      │
│   (Natural language interface)           │
│   via genai.GenerativeModel              │
└──────────────────────────────────────────┘
               │
               v
┌──────────────────────────────────────────┐
│   ReportExporter                         │
│   ├─ export_to_pdf()                     │
│   ├─ export_to_email_html()              │
│   └─ export_to_json()                    │
└──────────────────────────────────────────┘
```

## Install

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get a Google Gemini API Key:**
   - Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Create a new API key (format: `AIzaSy...`)
   - Copy the key

3. **Update `.env` file:**
   ```dotenv
   GEMINI_API_KEY=AIzaSy...YOUR_KEY_HERE...
   ```

## Usage

### Quick Test (No LLM Required)
```bash
python quick_test.py
```
Tests Risk Calculator and Report Generator tools directly on mock data.

### Full Agent Demo (Requires Valid API Key)
```bash
python test_agent.py
```
Demonstrates agent asking Gemini to:
- Analyze project health
- Generate full reports
- Compare projects

### Direct Tool Usage
```python
from agent import TrackingAgent

agent = TrackingAgent()

# Get risk status
risk = agent.calculate_risk_status('proj_001')
print(f"RAG Status: {risk['ragStatus']}")
print(f"Risk Score: {risk['riskScore']}")
print(f"Recommendations: {risk['recommendations']}")

# Generate full report
report = agent.generate_project_report('proj_001')
print(f"Action Items: {report['actionItems']}")
```

### Export Reports to PDF/Email
```python
from agent import TrackingAgent
from report_exporter import ReportExporter

agent = TrackingAgent()
report = agent.generate_project_report('proj_001')

exporter = ReportExporter(output_dir='reports')

# Export to multiple formats
pdf_path = exporter.export_to_pdf(report)
json_path = exporter.export_to_json(report)
html_email = exporter.export_to_email_html(report)
```

### Natural Language Queries
When LLM is enabled, ask questions like:
```python
agent.respond("What's the risk status of proj_003?")
agent.respond("Generate a report for Mobile App Redesign with timeline and resources")
agent.respond("Which project needs immediate attention?")
agent.respond("Compare the health of proj_001 and proj_002")
```

The agent automatically detects when to use the Risk Calculator or Report Generator tools.

## Project Data Structure

Each project in `mock_projects.py` contains:
```python
{
    "name": "Project Name",
    "status": "In Progress|Planning|Completed",
    "owner": "Team Lead Name",
    "startDate": "2026-01-15",
    "endDate": "2026-03-31",
    "daysRemaining": 51,
    "tasks": [
        {
            "id": "task_001",
            "name": "Task Name",
            "status": "Completed|In Progress|Blocked|Not Started",
            "progress": 0-100,
            "assignee": "Team Member",
            "dueDate": "2026-02-15",
            "dependencies": ["task_id_1", "task_id_2"]
        }
    ],
    "team": {
        "Name": {"role": "Role", "allocation": 90}  # 0-100%
    },
    "budget": {
        "allocated": 50000,
        "spent": 32000,
        "remaining": 18000
    }
}
```

## RAG Status Scoring

The agent calculates RAG status based on a risk score:

- **🟢 GREEN (0-29)**: Project on track
- **🟡 AMBER (30-59)**: Monitor closely - risks emerging
- **🔴 RED (60+)**: Urgent - escalation needed

Risk factors (cumulative):
- Blocked tasks: +30 points
- Overdue tasks: +25 points
- Critical dependency chains at risk: +20 points
- Budget utilization >85%: +15 points
- Team members >90% allocated: +10 points

## Files Overview

| File | Purpose |
|------|---------|
| `agent.py` | Main TrackingAgent class with tool definitions |
| `mock_projects.py` | Sample project data (3 projects) |
| `test_agent.py` | Demo script showcasing agent capabilities |
| `quick_test.py` | Quick functional test of tools (no LLM) |
| `report_exporter.py` | PDF/Email/JSON export utilities |
| `requirements.txt` | Python package dependencies |

## Troubleshooting

### "API keys are not supported by this API"
**Issue**: Wrong API key format or SDK mismatch  
**Solution**: Use `google-generativeai` (not `google-genai`). Get a proper key from Google AI Studio (format: `AIzaSy...`)

### Tool not being called
**Issue**: LLM doesn't recognize when to use tools  
**Solution**: Use explicit prompts like "Calculate the risk status of proj_001" or "Generate a report"

### Missing dependencies
**Issue**: Import errors  
**Solution**: 
```bash
pip install -r requirements.txt --upgrade
```

## Example: Full Workflow

```bash
# 1. Test tools (no API needed)
python quick_test.py

# 2. If you have a valid Gemini API key:
#    a. Update .env with real key
#    b. Run demo
python test_agent.py

# 3. Generate PDF reports
python report_exporter.py

# 4. Integrate with your app
from agent import get_agent
agent = get_agent()
response = agent.respond("What's the health of proj_001?")
```

## Next Steps

1. **Get a valid Gemini API key** from https://aistudio.google.com/app/apikey
2. **Update `.env`** with your real key
3. **Run quick test** to verify setup
4. **Integrate** the agent into your project management portal
5. **Extend** mock_projects.py with real data from your API

## Support

For issues with:
- **Gemini API**: Visit [Google AI Studio](https://aistudio.google.com)
- **Agent logic**: Modify `agent.py` methods
- **Reports**: Customize `report_exporter.py` templates
