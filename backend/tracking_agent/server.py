#!/usr/bin/env python3
"""
FastAPI server for Tracking Agent UI
Provides REST endpoints for project data and chat functionality
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from agent import get_llm_agent
from mock_projects import get_project, get_all_projects, calculate_project_health
import traceback

app = FastAPI(title="Tracking Agent API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://localhost:56537",
        "http://127.0.0.1:4200",
        "http://127.0.0.1:56537"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
try:
    agent = get_llm_agent(debug=False)
    print("✅ Agent initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize agent: {e}")
    agent = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

class ReportRequest(BaseModel):
    project_id: str
    format: Optional[str] = "PDF"
    sections: Optional[List[str]] = None

class ReportResponse(BaseModel):
    success: bool
    project_id: str
    format: str
    sections: List[str]
    download_url: str
    file_path: str
    generated_at: str
    summary: str

@app.get("/")
async def root():
    return {"message": "Tracking Agent API", "status": "running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent": "ready" if agent else "not_initialized"
    }

@app.get("/projects")
async def get_projects():
    """Get all projects with health metrics"""
    try:
        projects = get_all_projects()
        result = {}
        for pid, proj in projects.items():
            health = calculate_project_health(proj)
            result[pid] = {
                **proj,
                "health": health
            }
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching projects: {str(e)}")

@app.get("/projects/{project_id}")
async def get_project_detail(project_id: str):
    """Get detailed project information"""
    try:
        project = get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        health = calculate_project_health(project)
        return {
            **project,
            "health": health
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching project: {str(e)}")

@app.post("/chat")
async def chat(request: ChatRequest):
    """Chat with the tracking agent"""
    try:
        if not agent:
            raise HTTPException(status_code=503, detail="Agent not initialized")
            
        if not request.message or not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        print(f"\n📨 Chat request: {request.message}")
        reply = agent.respond(request.message)
        print(f"📤 Chat response: {reply[:100]}...")
        
        return ChatResponse(reply=reply)
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Agent error: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )

@app.post("/reports/generate")
async def generate_report(request: ReportRequest):
    """Generate a formatted report for a project"""
    try:
        if not agent:
            raise HTTPException(status_code=503, detail="Agent not initialized")
        
        if not request.project_id:
            raise HTTPException(status_code=400, detail="Project ID is required")
        
        # Validate project exists
        project = get_project(request.project_id)
        if not project:
            raise HTTPException(status_code=404, detail=f"Project {request.project_id} not found")
        
        print(f"\n📄 Report generation request: {request.project_id}, format={request.format}, sections={request.sections}")
        
        # Generate the report
        result = agent.generate_report(
            request.project_id,
            request.format or "PDF",
            request.sections
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        print(f"✅ Report generated: {result.get('file_path')}")
        
        return ReportResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Report generation error: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Report generation error: {str(e)}"
        )

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting Tracking Agent API Server")
    print("=" * 60)
    print("📍 Listening on http://0.0.0.0:8000")
    print("📚 API Documentation available at http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)