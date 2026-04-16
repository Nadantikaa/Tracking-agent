"""
Tracking Agent for Project Management
Uses Google Gemini LLM with tool calling for Risk Analysis and Report Generation
"""

import google.generativeai as genai
import json
import os
from datetime import datetime
from typing import Optional
from mock_projects import get_project, get_all_projects, calculate_project_health
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini API
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY environment variable not set")

genai.configure(api_key=API_KEY)


class TrackingAgent:
    def __init__(self, debug: bool = True):
        self.model = genai.GenerativeModel("gemini-2.5-flash")  # Latest available model
        self.tools = self._define_tools()
        self.debug = debug
    
    def _define_tools(self):
        """Define available tools with role, instruction, and rules"""
        return {
            "calculate_risk_status": {
                "role": "Risk Assessment Specialist",
                "instruction": "Analyze a project's current state and predict delays, identifying blockers, overdue tasks, and resource constraints. Assign a RAG status (Red/Amber/Green) based on risk factors.",
                "rules": [
                    "Always requires a valid project ID",
                    "Calculate risk score from 0-100 based on blocked tasks, overdue items, dependencies, budget utilization, and team allocation",
                    "RED = score >= 60, AMBER = score >= 30, GREEN = score < 30",
                    "Include estimated delay days and actionable recommendations"
                ]
            },
            "generate_project_report": {
                "role": "Project Report Generator",
                "instruction": "Generate a comprehensive project report including timeline, resources, budget status, risks, and prioritized action items for stakeholders.",
                "rules": [
                    "Always requires a valid project ID",
                    "Include timeline with task progress percentages",
                    "Include budget allocation and utilization",
                    "Generate 2-4 action items prioritized by urgency",
                    "Format should be suitable for executive briefing"
                ]
            },
            "generate_report": {
                "role": "Report Generator Tool",
                "instruction": "Generate formatted reports (PDF/HTML) with charts, metrics, and customizable sections. Load project data, compute RAG metrics and budget variance, render templated HTML with charts, convert to PDF, and provide download URLs.",
                "rules": [
                    "Requires project_id parameter",
                    "Supports format parameter: 'PDF' or 'HTML'",
                    "Supports sections parameter: list from ['summary', 'tasks', 'budget', 'risks', 'charts']",
                    "Computes budget variance and RAG metrics automatically",
                    "Generates interactive charts using Plotly",
                    "Saves files to /reports/ folder with timestamped filenames",
                    "Returns download URL and summary for user access"
                ]
            },
            "list_projects": {
                "role": "Project Catalog Manager",
                "instruction": "List all available projects with their current status and owners for overview and selection.",
                "rules": [
                    "No project ID needed",
                    "Include project ID, name, status, and owner information",
                    "Return all projects in the system"
                ]
            }
        }
    
    def _extract_project_id(self, user_message: str, tool_name: str = None) -> Optional[str]:
        """Extract project ID from user message using explicit IDs and project names."""
        import re

        if not user_message:
            return None

        msg = user_message.lower()

        # Try explicit project ID
        match = re.search(r'proj[_-]\d{3}', msg)
        if match:
            project_id = match.group(0).replace('-', '_')
            if get_project(project_id):
                return project_id

        # Try exact known project name
        all_projects = get_all_projects()
        for pid, pdata in all_projects.items():
            project_name = pdata.get("name", "").lower()
            if project_name and project_name in msg:
                return pid
        
        # Try fuzzy matching on keyword overlap with known project names
        for pid, pdata in all_projects.items():
            project_name = pdata.get("name", "").lower()
            words = re.findall(r"\w+", project_name)
            if words and all(word in msg for word in words):
                return pid

        return None

    def _select_tool(self, user_message: str) -> str:
        """Use LLM to determine which tool to call based on intent analysis"""
        tools_desc = self._define_tools()
        
        # Format tool descriptions for LLM
        tool_options = "\n\n".join([
            f"Tool: {tool_name}\nRole: {desc['role']}\nInstruction: {desc['instruction']}"
            for tool_name, desc in tools_desc.items()
        ])
        
        selection_prompt = f"""You are an intelligent router for project tracking tools.

User request: "{user_message}"

Available tools:
{tool_options}

Based on the user's request, which tool should be called?
- If asking about project risks, delays, health status, or RAG status → "calculate_risk_status"
- If requesting a comprehensive project report with timeline and action items → "generate_project_report"
- If asking to generate, create, or export a PDF/HTML report with charts → "generate_report"
- If asking to list or view all projects → "list_projects"

Return ONLY the tool name (one of: calculate_risk_status, generate_project_report, generate_report, list_projects)"""
        
        try:
            response = self.model.generate_content(selection_prompt, generation_config={"temperature": 0})
            tool_name = response.text.strip().lower()
            # Extract tool name even if wrapped with quotes or extra text
            for valid_tool in tools_desc.keys():
                if valid_tool in tool_name:
                    return valid_tool
            return "list_projects"  # Safe default
        except Exception as e:
            if self.debug:
                print(f"Tool selection error: {e}")
            # Fallback: Use simple keyword heuristic as backup
            msg_lower = user_message.lower()
            if any(kw in msg_lower for kw in ["risk", "rag", "health", "status", "analyze", "assess", "delay"]):
                return "calculate_risk_status"
            elif any(kw in msg_lower for kw in ["report", "summary", "overview", "timeline", "action"]):
                return "generate_project_report"
            else:
                return "list_projects"
    
    def calculate_risk_status(self, project_id: str) -> dict:
        """
        Risk Calculator Tool: Analyze project and return RAG status
        """
        project = get_project(project_id)
        if not project:
            return {"error": f"Project {project_id} not found"}
        
        tasks = project.get("tasks", [])
        health = calculate_project_health(project)
        
        # Calculate risk indicators
        blocked_tasks = [t for t in tasks if t["status"] == "Blocked"]
        overdue_tasks = [t for t in tasks if t["daysOverdue"] > 0]
        dependencies_at_risk = [
            t for t in tasks 
            if t.get("dependencies") and t["status"] in ["Not Started", "Blocked"]
        ]
        
        # Budget risk
        budget_allocated = project.get("budget", 0)
        budget_spent = project.get("spent", 0)
        budget_utilization = (budget_spent / budget_allocated * 100) if budget_allocated > 0 else 0
        
        # Resource allocation risk
        team = project.get("team", {})
        over_allocated = [name for name, data in team.items() if data.get("allocation", 0) > 90]
        
        # Determine RAG status
        risk_score = 0
        risk_factors = []
        
        if len(blocked_tasks) > 0:
            risk_score += 30
            risk_factors.append(f"{len(blocked_tasks)} blocked task(s)")
        
        if len(overdue_tasks) > 0:
            risk_score += 25
            risk_factors.append(f"{len(overdue_tasks)} overdue task(s)")
        
        if len(dependencies_at_risk) > 1:
            risk_score += 20
            risk_factors.append(f"{len(dependencies_at_risk)} critical dependency chain(s) at risk")
        
        if budget_utilization > 85:
            risk_score += 15
            risk_factors.append(f"Budget utilization at {budget_utilization:.1f}%")
        
        if len(over_allocated) > 0:
            risk_score += 10
            risk_factors.append(f"{len(over_allocated)} team member(s) over 90% allocated")
        
        # Assign RAG status
        if risk_score >= 60:
            rag_status = "RED"
        elif risk_score >= 30:
            rag_status = "AMBER"
        else:
            rag_status = "GREEN"
        
        # Predict delay
        estimated_delay_days = 0
        if blocked_tasks:
            estimated_delay_days = sum([t.get("daysOverdue", 0) for t in blocked_tasks])
        if len(dependencies_at_risk) > 1:
            estimated_delay_days += 7 * len(dependencies_at_risk)
        
        return {
            "projectId": project_id,
            "projectName": project.get("name"),
            "ragStatus": rag_status,
            "riskScore": risk_score,
            "riskFactors": risk_factors,
            "healthMetrics": health,
            "blockedTasks": len(blocked_tasks),
            "overdueTasks": len(overdue_tasks),
            "estimatedDelayDays": estimated_delay_days,
            "budgetUtilization": round(budget_utilization, 1),
            "overAllocatedTeamMembers": over_allocated,
            "recommendations": self._generate_recommendations(rag_status, risk_factors)
        }
    
    def generate_project_report(
        self, 
        project_id: str, 
        include_timeline: bool = True, 
        include_resources: bool = True
    ) -> dict:
        """
        Report Generator Tool: Create comprehensive project report
        """
        project = get_project(project_id)
        if not project:
            return {"error": f"Project {project_id} not found"}
        
        # Get risk data
        risk_data = self.calculate_risk_status(project_id)
        
        # Compile report sections
        report = {
            "timestamp": datetime.now().isoformat(),
            "project": {
                "id": project_id,
                "name": project.get("name"),
                "owner": project.get("owner"),
                "status": project.get("status"),
                "startDate": project.get("startDate"),
                "endDate": project.get("endDate"),
                "daysRemaining": project.get("daysRemaining")
            },
            "riskAssessment": {
                "ragStatus": risk_data.get("ragStatus"),
                "riskScore": risk_data.get("riskScore"),
                "estimatedDelayDays": risk_data.get("estimatedDelayDays"),
                "keyRisks": risk_data.get("riskFactors")
            },
            "healthMetrics": risk_data.get("healthMetrics"),
            "actionItems": self._generate_action_items(project, risk_data)
        }
        
        # Add timeline if requested
        if include_timeline:
            report["timeline"] = self._generate_timeline(project)
        
        # Add resources if requested
        if include_resources:
            report["resourceAllocation"] = self._generate_resource_chart(project)
        
        # Add budget summary
        budget_allocated = project.get("budget", 0)
        budget_spent = project.get("spent", 0)
        budget_remaining = budget_allocated - budget_spent
        budget_util = (budget_spent / budget_allocated * 100) if budget_allocated > 0 else 0
        report["budget"] = {
            "allocated": budget_allocated,
            "spent": budget_spent,
            "remaining": budget_remaining,
            "utilizationPercentage": budget_util
        }
        
        return report
    
    def generate_report(
        self,
        project_id: str,
        format_type: str = "PDF",
        sections: list = None
    ) -> dict:
        """
        Generate formatted report with charts and metrics
        
        Args:
            project_id: Project identifier
            format_type: "PDF" or "HTML"
            sections: List of sections to include
            
        Returns:
            Dict with report generation results
        """
        from report_exporter import ReportGenerator
        
        if sections is None:
            sections = ["summary", "tasks", "budget", "risks", "charts"]
        
        generator = ReportGenerator()
        result = generator.generate_report(project_id, format_type, sections)
        
        return result
    
    def _generate_recommendations(self, rag_status: str, risk_factors: list) -> list:
        """Generate recommendations based on RAG status"""
        recommendations = []
        
        if rag_status == "RED":
            recommendations.append("🔴 URGENT: Schedule escalation meeting with stakeholders")
            recommendations.append("Re-evaluate task priorities and dependencies")
            recommendations.append("Consider resource reallocation or timeline adjustment")
        elif rag_status == "AMBER":
            recommendations.append("🟡 Monitor closely over next 5 days")
            recommendations.append("Identify blockers and create mitigation plan")
            recommendations.append("Bring team leads together for sync")
        else:
            recommendations.append("✅ Project on track - maintain current pace")
            recommendations.append("Continue regular status updates")
        
        for factor in risk_factors[:3]:
            if "blocked" in factor.lower():
                recommendations.append(f"Unblock: {factor}")
            elif "overdue" in factor.lower():
                recommendations.append(f"Address delays: {factor}")
            elif "dependency" in factor.lower():
                recommendations.append(f"Plan for: {factor}")
        
        return recommendations
    
    def _generate_action_items(self, project: dict, risk_data: dict) -> list:
        """Generate prioritized action items"""
        action_items = []
        tasks = project.get("tasks", [])
        
        # Priority 1: Unblock blocked tasks
        blocked = [t for t in tasks if t["status"] == "Blocked"]
        for task in blocked:
            action_items.append({
                "priority": "P1",
                "action": f"Unblock '{task['name']}' - assigned to {task.get('assignee')}",
                "dueDate": task.get("dueDate"),
                "owner": task.get("assignee")
            })
        
        # Priority 2: Address overdue tasks
        overdue = [t for t in tasks if t["daysOverdue"] > 0]
        for task in overdue[:3]:
            action_items.append({
                "priority": "P2",
                "action": f"Review and expedite '{task['name']}' ({task['daysOverdue']} days overdue)",
                "dueDate": "ASAP",
                "owner": task.get("assignee")
            })
        
        # Priority 3: Plan for critical path
        not_started = [t for t in tasks if t["status"] == "Not Started" and t.get("dependencies")]
        for task in not_started[:2]:
            action_items.append({
                "priority": "P3",
                "action": f"Prepare '{task['name']}' dependencies - starting {task.get('dueDate')}",
                "dueDate": task.get("dueDate"),
                "owner": task.get("assignee")
            })
        
        return action_items
    
    def _generate_timeline(self, project: dict) -> dict:
        """Generate timeline data"""
        tasks = project.get("tasks", [])
        timeline = {
            "projectStart": project.get("startDate"),
            "projectEnd": project.get("endDate"),
            "tasks": []
        }
        
        for task in tasks:
            timeline["tasks"].append({
                "name": task.get("name"),
                "status": task.get("status"),
                "progress": task.get("progress"),
                "dueDate": task.get("dueDate"),
                "assignee": task.get("assignee")
            })
        
        return timeline
    
    def _generate_resource_chart(self, project: dict) -> dict:
        """Generate resource allocation chart"""
        team = project.get("team", {})
        return {
            "team_members": [
                {
                    "name": name,
                    "role": data.get("role"),
                    "allocation": data.get("allocation")
                }
                for name, data in team.items()
            ],
            "averageAllocation": round(sum([d.get("allocation", 0) for d in team.values()]) / len(team), 1) if team else 0
        }
    
    def respond(self, user_message: str) -> str:
        """
        Main agent entry point - uses LLM to determine which tool to call.
        Analyzes intent directly without keyword matching.
        """
        if self.debug:
            print(f"\nAgent received: {user_message}")
        
        # Use LLM to select the appropriate tool
        tool_name = self._select_tool(user_message)
        if self.debug:
            print(f"   Selected tool: {tool_name}")
        
        # Extract project ID if needed
        project_id = None
        if tool_name in ["calculate_risk_status", "generate_project_report", "generate_report"]:
            project_id = self._extract_project_id(user_message, tool_name)
            if not project_id:
                return f"I couldn't identify which project you're referring to. Please specify a project ID (e.g., 'proj_001', 'Mobile App Redesign') or ask to 'list all projects'."
        
        # Execute the selected tool
        tool_result = None
        if tool_name == "calculate_risk_status":
            tool_result = self.calculate_risk_status(project_id)
            if self.debug:
                print(f"   Executed: calculate_risk_status({project_id})")
        elif tool_name == "generate_project_report":
            tool_result = self.generate_project_report(project_id)
            if self.debug:
                print(f"   Executed: generate_project_report({project_id})")
        elif tool_name == "generate_report":
            # Extract parameters from user message
            format_type = self._extract_format_type(user_message)
            sections = self._extract_sections(user_message)
            tool_result = self.generate_report(project_id, format_type, sections)
            if self.debug:
                print(f"   Executed: generate_report({project_id}, {format_type}, {sections})")
        elif tool_name == "list_projects":
            all_projects = get_all_projects()
            tool_result = {
                "projects": [{"id": pid, "name": pdata.get("name"), "status": pdata.get("status")} 
                           for pid, pdata in all_projects.items()]
            }
            if self.debug:
                print(f"   Executed: list_projects()")

        # Use LLM to format the tool result into a natural language response
        context_prompt = f"""You are a project tracking assistant. A user asked: "{user_message}"\n\n
I analyzed their intent and called the '{tool_name}' tool. Here's the result:\n\n{json.dumps(tool_result, indent=2, default=str)}\n\nBased on this data, provide a concise, friendly response to the user. Keep it to 2-3 sentences with key insights and actionable information."""
        
        try:
            response = self.model.generate_content(context_prompt, generation_config={"temperature": 0.7})
            return response.text if response.text else "Sorry, I couldn't generate a response."
        except Exception as e:
            if self.debug:
                print(f"⚠️ LLM formatting error: {e}")
            # Fallback: format the tool result into readable text
            return self._format_tool_result_fallback(tool_name, tool_result, user_message)


    def _format_tool_result_fallback(self, tool_name: str, tool_result: dict, user_message: str) -> str:
        """Format tool results into readable text when LLM formatting fails"""
        try:
            if tool_name == "calculate_risk_status":
                response = f"Project Risk Analysis\n\n"
                response += f"**Project:** {tool_result.get('projectName', 'Unknown')}\n"
                response += f"**Status:** {tool_result.get('ragStatus', 'Unknown')} (Risk Score: {tool_result.get('riskScore', 0)}/100)\n\n"
                
                # Add task summary
                health = tool_result.get('healthMetrics', {})
                total_tasks = health.get('totalTasks', 0)
                completed = health.get('completed', 0)
                blocked = tool_result.get('blockedTasks', 0)
                overdue = tool_result.get('overdueTasks', 0)
                
                response += f"**Task Summary:** {completed}/{total_tasks} completed, {overdue} overdue, {blocked} blocked\n\n"
                
                # Add recommendations
                recommendations = tool_result.get('recommendations', [])
                if recommendations:
                    response += "**Recommendations:**\n"
                    for rec in recommendations[:5]:  # Limit to 5
                        response += f"• {rec}\n"
                    response += "\n"
                
                return response
                
            elif tool_name == "list_projects":
                projects = tool_result.get("projects", [])
                response = f"Available Projects ({len(projects)} total)\n\n"
                for proj in projects:
                    response += f"• **{proj.get('name', 'Unknown')}** (ID: {proj.get('id', 'N/A')})\n"
                    response += f"  Status: {proj.get('status', 'Unknown')}\n\n"
                return response
                
            elif tool_name == "generate_project_report":
                project_info = tool_result.get("project", {})
                project_name = project_info.get("name", "Unknown")
                project_status = project_info.get("status", "Unknown")
                days_remaining = project_info.get("daysRemaining", "N/A")
                report_summary = tool_result.get("riskAssessment", {}).get("keyRisks", [])
                response = f"Project Report Generated\n\n"
                response += f"**Project:** {project_name}\n"
                response += f"**Status:** {project_status}, Days remaining: {days_remaining}\n"
                if report_summary:
                    response += f"**Key Risks:** {', '.join(report_summary[:3])}\n"
                response += f"**Action Items:** {len(tool_result.get('actionItems', []))} items\n"
                return response
                
            else:
                # Generic fallback
                return f"✅ **{tool_name.replace('_', ' ').title()}**\n\n{json.dumps(tool_result, indent=2, default=str)}"
                
        except Exception as e:
            print(f"⚠️ Fallback formatting error: {e}")
            return f"✅ **{tool_name.replace('_', ' ').title()}**\n\n{json.dumps(tool_result, indent=2, default=str)}"
    
    def _extract_format_type(self, user_message: str) -> str:
        """Extract format type (PDF/HTML) from user message"""
        message_lower = user_message.lower()
        if "pdf" in message_lower:
            return "PDF"
        elif "html" in message_lower:
            return "HTML"
        else:
            return "PDF"  # Default to PDF
    
    def _extract_sections(self, user_message: str) -> list:
        """Extract sections to include from user message"""
        message_lower = user_message.lower()
        available_sections = ["summary", "tasks", "budget", "risks", "charts"]
        requested_sections = []
        
        for section in available_sections:
            if section in message_lower:
                requested_sections.append(section)
        
        # If no specific sections mentioned, include all
        if not requested_sections:
            return available_sections
        
        return requested_sections


def get_agent() -> TrackingAgent:
    """Factory function to create and return agent"""
    return TrackingAgent()


class LLMAgent:
    """
    Advanced LLM-based agent with function calling and explicit tool routing.
    Uses TrackingAgent's tools with enhanced response formatting.
    """
    
    def __init__(self, debug: bool = True):
        """Initialize LLM Agent"""
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY environment variable not set")
        
        # Reuse TrackingAgent's tool implementations and LLM
        self.tracking_agent = TrackingAgent(debug=debug)
        if debug:
            print("✅ LLMAgent initialized successfully")
    
    def _get_tool_functions(self) -> dict:
        """Get callable tool functions for the agent"""
        return {
            "calculate_risk_status": self.tracking_agent.calculate_risk_status,
            "generate_project_report": self.tracking_agent.generate_project_report
        }
    
    def respond(self, user_message: str) -> str:
        """
        Process user query using natural language routing with tool calling.
        
        Args:
            user_message: Natural language query from user
            
        Returns:
            Natural language response with tool results formatted by LLM
        """
        return self.tracking_agent.respond(user_message)
    
    def respond_with_tools(self, user_message: str, tools_to_use: list = None) -> dict:
        """
        Explicit function calling with transparent tool tracking.
        Uses LLM to determine which tool to call based on intent analysis.
        
        Args:
            user_message: Natural language query
            tools_to_use: Optional list of tool names to restrict
            
        Returns:
            Dict with format: {"query": str, "tools_called": list, "results": dict, "response": str}
        """
        print(f"\nLLMAgent (with_tools) received: {user_message}")
        
        tools_called = []
        results = {}
        
        # Use LLM to select appropriate tool
        tool_name = self.tracking_agent._select_tool(user_message)
        
        # Filter by tools_to_use if provided
        if tools_to_use and tool_name not in tools_to_use:
            return {
                "query": user_message,
                "tools_called": [],
                "results": {},
                "response": f"The identified tool '{tool_name}' is not in the allowed list: {tools_to_use}"
            }
        
        # Extract project ID if needed
        project_id = None
        if tool_name in ["calculate_risk_status", "generate_project_report"]:
            project_id = self.tracking_agent._extract_project_id(user_message, tool_name)
            if not project_id:
                return {
                    "query": user_message,
                    "tools_called": [],
                    "results": {},
                    "response": "I couldn't identify which project you're referring to. Please provide a project ID."
                }
        
        # Execute the selected tool
        tool_functions = self._get_tool_functions()
        
        if tool_name == "calculate_risk_status":
            result = tool_functions["calculate_risk_status"](project_id)
            tools_called.append("calculate_risk_status")
            results["risk_analysis"] = result
            print(f"   📊 Called: calculate_risk_status({project_id})")
        
        elif tool_name == "generate_project_report":
            result = tool_functions["generate_project_report"](project_id)
            tools_called.append("generate_project_report")
            results["project_report"] = result
            print(f"   📋 Called: generate_project_report({project_id})")
        
        elif tool_name == "list_projects":
            all_projects = get_all_projects()
            results["projects"] = {
                "projects": [{"id": pid, "name": pdata.get("name"), "status": pdata.get("status")} 
                           for pid, pdata in all_projects.items()]
            }
            tools_called.append("list_projects")
            print(f"   📂 Called: list_projects()")
        
        # Use LLM to format response
        response_text = ""
        if results:
            try:
                response_text = self.tracking_agent.model.generate_content(
                    f"""Based on these tool results for the query '{user_message}':
                
{json.dumps(results, indent=2, default=str)}

Provide a 2-3 sentence natural language response with key insights and recommendations.""",
                    generation_config={"temperature": 0.7}
                ).text
            except Exception as e:
                print(f"   ⚠️ LLM formatting error: {e}")
                response_text = json.dumps(results, indent=2, default=str)
        
        return {
            "query": user_message,
            "tools_called": tools_called,
            "results": results,
            "response": response_text
        }
    
    def batch_analyze(self, project_ids: list = None) -> dict:
        """
        Analyze multiple projects at once.
        
        Args:
            project_ids: List of project IDs. If None, analyzes all projects.
            
        Returns:
            Dict with risk assessments for each project
        """
        if not project_ids:
            all_projects = get_all_projects()
            project_ids = list(all_projects.keys())
        
        print(f"\nBatch analyzing {len(project_ids)} projects...")
        
        results = {}
        for pid in project_ids:
            try:
                risk = self.tracking_agent.calculate_risk_status(pid)
                results[pid] = {
                    "name": risk.get("projectName"),
                    "rag_status": risk.get("ragStatus"),
                    "risk_score": risk.get("riskScore")
                }
            except Exception as e:
                results[pid] = {"error": str(e)}
        
        return results


    def generate_report(
        self,
        project_id: str,
        format_type: str = "PDF",
        sections: list = None
    ) -> dict:
        """
        Generate formatted report with charts and metrics using ReportGenerator
        
        Args:
            project_id: Project identifier
            format_type: "PDF" or "HTML"
            sections: List of sections to include
            
        Returns:
            Dict with report generation results
        """
        from report_exporter import ReportGenerator
        
        generator = ReportGenerator()
        return generator.generate_report(project_id, format_type, sections)


def get_llm_agent(debug: bool = True) -> LLMAgent:
    """Factory function to create and return LLM agent"""
    return LLMAgent(debug=debug)
