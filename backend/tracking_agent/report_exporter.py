"""
Report Export Utility
Generates PDF and HTML formats from project reports with charts and templates
"""

import json
import os
import base64
from datetime import datetime
from typing import List, Dict, Any
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from io import BytesIO
import plotly.graph_objects as go
import plotly.express as px
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER


class ReportGenerator:
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def generate_report(
        self,
        project_id: str,
        format_type: str = "PDF",
        sections: List[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive report with charts and metrics

        Args:
            project_id: Project identifier
            format_type: "PDF" or "HTML"
            sections: List of sections to include ["summary", "tasks", "budget", "risks", "charts"]

        Returns:
            Dict with report data and download URL
        """
        if sections is None:
            sections = ["summary", "tasks", "budget", "risks", "charts"]

        # Load project data (mock for now - replace with actual data loading)
        report_data = self._load_project_data(project_id)
        if not report_data:
            return {"error": f"Project {project_id} not found"}

        # Compute additional metrics
        report_data = self._compute_metrics(report_data)

        # Generate HTML content
        html_content = self._generate_html_template(report_data, sections)

        # Generate filename
        project_name = report_data.get("project", {}).get("name", "Project").replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{project_name}_report_{timestamp}"

        if format_type.upper() == "PDF":
            # Convert HTML to PDF using reportlab
            pdf_path = os.path.join(self.output_dir, f"{base_filename}.pdf")
            self._generate_pdf_report(pdf_path, report_data, sections)
            download_url = f"/reports/{base_filename}.pdf"
            file_path = pdf_path
        else:
            # Save HTML
            html_path = os.path.join(self.output_dir, f"{base_filename}.html")
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            download_url = f"/reports/{base_filename}.html"
            file_path = html_path

        return {
            "success": True,
            "project_id": project_id,
            "format": format_type,
            "sections": sections,
            "download_url": download_url,
            "file_path": file_path,
            "generated_at": datetime.now().isoformat(),
            "summary": self._generate_summary(report_data, sections)
        }

    def _load_project_data(self, project_id: str) -> Dict[str, Any]:
        """Load project data from JSON files or database"""
        # For now, use mock data - replace with actual data loading
        from mock_projects import get_project
        from agent import TrackingAgent

        project = get_project(project_id)
        if not project:
            return None

        agent = TrackingAgent()
        report_data = agent.generate_project_report(project_id)

        return report_data

    def _compute_metrics(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compute additional metrics like budget variance, RAG trends, etc."""
        # Budget variance
        budget = report_data.get("budget", {})
        allocated = budget.get("allocated", 0)
        spent = budget.get("spent", 0)
        budget["variance"] = allocated - spent
        budget["variance_percentage"] = (budget["variance"] / allocated * 100) if allocated > 0 else 0

        # RAG metrics over time (mock historical data)
        risk_assessment = report_data.get("riskAssessment", {})
        current_rag = risk_assessment.get("ragStatus", "GREEN")
        risk_assessment["rag_trend"] = self._generate_rag_trend(current_rag)

        # Task completion velocity
        health = report_data.get("healthMetrics", {})
        total_tasks = health.get("totalTasks", 0)
        completed = health.get("completed", 0)
        health["velocity"] = completed / max(total_tasks, 1)  # completion rate

        return report_data

    def _generate_rag_trend(self, current_rag: str) -> List[str]:
        """Generate mock RAG status trend for the last 4 weeks"""
        rag_values = ["GREEN", "GREEN", "AMBER", "RED", "AMBER", current_rag]
        return rag_values[-4:]  # Last 4 data points

    def _generate_html_template(self, report_data: Dict[str, Any], sections: List[str]) -> str:
        """Generate HTML template with embedded charts"""
        project = report_data.get("project", {})
        risk = report_data.get("riskAssessment", {})
        health = report_data.get("healthMetrics", {})
        budget = report_data.get("budget", {})
        actions = report_data.get("actionItems", [])

        # Generate charts
        charts_html = ""
        if "charts" in sections:
            charts_html = self._generate_charts_html(report_data)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{project.get('name')} - Project Report</title>
            <style>
                {self._get_css_styles()}
            </style>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        </head>
        <body>
            <div class="report-container">
                <div class="header">
                    <h1>{project.get('name')}</h1>
                    <div class="meta">
                        <span>Project ID: {project.get('id')}</span>
                        <span>Owner: {project.get('owner')}</span>
                        <span>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</span>
                    </div>
                </div>

                {self._generate_section_html("summary", sections, report_data)}
                {self._generate_section_html("tasks", sections, report_data)}
                {self._generate_section_html("budget", sections, report_data)}
                {self._generate_section_html("risks", sections, report_data)}
                {charts_html}

            </div>
        </body>
        </html>
        """

        return html

    def _generate_section_html(self, section: str, included_sections: List[str], data: Dict[str, Any]) -> str:
        """Generate HTML for a specific section"""
        if section not in included_sections:
            return ""

        if section == "summary":
            return self._generate_summary_section(data)
        elif section == "tasks":
            return self._generate_tasks_section(data)
        elif section == "budget":
            return self._generate_budget_section(data)
        elif section == "risks":
            return self._generate_risks_section(data)

        return ""

    def _generate_summary_section(self, data: Dict[str, Any]) -> str:
        """Generate summary section HTML"""
        project = data.get("project", {})
        risk = data.get("riskAssessment", {})
        health = data.get("healthMetrics", {})

        rag_class = f"rag-{risk.get('ragStatus', 'UNKNOWN').lower()}"
        rag_emoji = {"RED": "🔴", "AMBER": "🟡", "GREEN": "✅"}.get(risk.get('ragStatus'), "❓")

        return f"""
        <div class="section">
            <h2>📊 Executive Summary</h2>
            <div class="summary-grid">
                <div class="summary-item">
                    <h3>Project Status</h3>
                    <div class="status-large {rag_class}">{rag_emoji} {risk.get('ragStatus')}</div>
                    <p>Risk Score: {risk.get('riskScore', 'N/A')}/100</p>
                </div>
                <div class="summary-item">
                    <h3>Progress</h3>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {health.get('completionRate', 0)}%"></div>
                    </div>
                    <p>{health.get('completionRate', 0):.1f}% Complete</p>
                </div>
                <div class="summary-item">
                    <h3>Timeline</h3>
                    <p>Days Remaining: {project.get('daysRemaining', 'N/A')}</p>
                    <p>Due: {project.get('endDate', 'N/A')}</p>
                </div>
            </div>
        </div>
        """

    def _generate_tasks_section(self, data: Dict[str, Any]) -> str:
        """Generate tasks section HTML"""
        health = data.get("healthMetrics", {})

        return f"""
        <div class="section">
            <h2>✅ Task Overview</h2>
            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-value">{health.get('totalTasks', 0)}</div>
                    <div class="metric-label">Total Tasks</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{health.get('completed', 0)}</div>
                    <div class="metric-label">Completed</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{health.get('blocked', 0)}</div>
                    <div class="metric-label">Blocked</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{health.get('overdue', 0)}</div>
                    <div class="metric-label">Overdue</div>
                </div>
            </div>
        </div>
        """

    def _generate_budget_section(self, data: Dict[str, Any]) -> str:
        """Generate budget section HTML"""
        budget = data.get("budget", {})

        return f"""
        <div class="section">
            <h2>💰 Budget Analysis</h2>
            <div class="budget-overview">
                <div class="budget-item">
                    <span class="budget-label">Allocated:</span>
                    <span class="budget-value">${budget.get('allocated', 0):,.0f}</span>
                </div>
                <div class="budget-item">
                    <span class="budget-label">Spent:</span>
                    <span class="budget-value">${budget.get('spent', 0):,.0f}</span>
                </div>
                <div class="budget-item">
                    <span class="budget-label">Remaining:</span>
                    <span class="budget-value">${budget.get('remaining', 0):,.0f}</span>
                </div>
                <div class="budget-item">
                    <span class="budget-label">Utilization:</span>
                    <span class="budget-value">{budget.get('utilizationPercentage', 0):.1f}%</span>
                </div>
            </div>
            <div class="budget-variance">
                <h3>Budget Variance</h3>
                <div class="variance-amount {'positive' if budget.get('variance', 0) >= 0 else 'negative'}">
                    ${budget.get('variance', 0):,.0f} ({budget.get('variance_percentage', 0):.1f}%)
                </div>
            </div>
        </div>
        """

    def _generate_risks_section(self, data: Dict[str, Any]) -> str:
        """Generate risks section HTML"""
        risk = data.get("riskAssessment", {})
        actions = data.get("actionItems", [])

        risk_items = ""
        for risk_item in risk.get('keyRisks', []):
            risk_items += f"<li>{risk_item}</li>"

        action_items = ""
        for action in actions[:5]:  # Limit to 5 actions
            priority_class = f"priority-{action.get('priority', 'P3').lower()}"
            action_items += f"""
            <div class="action-item">
                <span class="priority {priority_class}">{action.get('priority', 'P3')}</span>
                {action.get('action', '')}
                <small>Owner: {action.get('owner', 'N/A')}</small>
            </div>
            """

        return f"""
        <div class="section">
            <h2>🚨 Risk Assessment</h2>
            <div class="risk-details">
                <p><strong>Risk Score:</strong> {risk.get('riskScore', 'N/A')}/100</p>
                <p><strong>Estimated Delay:</strong> {risk.get('estimatedDelayDays', 0)} days</p>
                <h3>Key Risks:</h3>
                <ul>{risk_items}</ul>
            </div>

            <h3>Recommended Actions</h3>
            <div class="actions-list">
                {action_items}
            </div>
        </div>
        """

    def _generate_charts_html(self, data: Dict[str, Any]) -> str:
        """Generate charts section with Plotly"""
        # Budget chart
        budget = data.get("budget", {})
        budget_fig = go.Figure(data=[
            go.Bar(name='Spent', x=['Budget'], y=[budget.get('spent', 0)], marker_color='red'),
            go.Bar(name='Remaining', x=['Budget'], y=[budget.get('remaining', 0)], marker_color='green')
        ])
        budget_fig.update_layout(title="Budget Utilization", barmode='stack')

        # RAG trend chart
        risk = data.get("riskAssessment", {})
        rag_trend = risk.get("rag_trend", [])
        rag_values = [{"RED": 3, "AMBER": 2, "GREEN": 1}.get(r, 1) for r in rag_trend]
        rag_fig = go.Figure(data=go.Scatter(
            x=list(range(len(rag_trend))),
            y=rag_values,
            mode='lines+markers',
            name='RAG Status'
        ))
        rag_fig.update_layout(
            title="RAG Status Trend",
            yaxis=dict(tickvals=[1, 2, 3], ticktext=['Green', 'Amber', 'Red'])
        )

        # Convert to HTML
        budget_html = budget_fig.to_html(full_html=False, include_plotlyjs=False)
        rag_html = rag_fig.to_html(full_html=False, include_plotlyjs=False)

        return f"""
        <div class="section">
            <h2>📈 Charts & Analytics</h2>
            <div class="charts-grid">
                <div class="chart-container">
                    <h3>Budget Breakdown</h3>
                    {budget_html}
                </div>
                <div class="chart-container">
                    <h3>RAG Status Trend</h3>
                    {rag_html}
                </div>
            </div>
        </div>
        """

    def _get_css_styles(self) -> str:
        """Return CSS styles for the report"""
        return """
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            color: #333;
        }
        .report-container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        .header {
            background: linear-gradient(135deg, #1f4788, #3e7cb1);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
        }
        .meta {
            margin-top: 10px;
            opacity: 0.9;
        }
        .meta span {
            margin: 0 15px;
        }
        .section {
            padding: 30px;
            border-bottom: 1px solid #eee;
        }
        .section h2 {
            color: #1f4788;
            border-bottom: 2px solid #1f4788;
            padding-bottom: 10px;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .summary-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .status-large {
            font-size: 2em;
            font-weight: bold;
            margin: 10px 0;
        }
        .rag-red { color: #d32f2f; }
        .rag-amber { color: #f57c00; }
        .rag-green { color: #388e3c; }
        .progress-bar {
            background: #e0e0e0;
            height: 20px;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }
        .progress-fill {
            background: linear-gradient(90deg, #4caf50, #8bc34a);
            height: 100%;
            transition: width 0.3s ease;
        }
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        .metric-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #1f4788;
        }
        .metric-value {
            font-size: 2em;
            font-weight: bold;
            color: #1f4788;
        }
        .metric-label {
            color: #666;
            margin-top: 5px;
        }
        .budget-overview {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        .budget-item {
            display: flex;
            justify-content: space-between;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 5px;
        }
        .budget-variance {
            margin-top: 20px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        .variance-amount.positive { color: #388e3c; }
        .variance-amount.negative { color: #d32f2f; }
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .chart-container {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
        }
        .actions-list {
            margin-top: 15px;
        }
        .action-item {
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid #1f4788;
        }
        .priority {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 3px;
            font-weight: bold;
            margin-right: 10px;
        }
        .priority-p1 { background-color: #ffcdd2; color: #b71c1c; }
        .priority-p2 { background-color: #ffe0b2; color: #e65100; }
        .priority-p3 { background-color: #e8f5e9; color: #2e7d32; }
        """

    def _generate_summary(self, report_data: Dict[str, Any], sections: List[str]) -> str:
        """Generate a brief summary for chat responses"""
        project = report_data.get("project", {})
        risk = report_data.get("riskAssessment", {})
        health = report_data.get("healthMetrics", {})

        summary = f"Report generated for {project.get('name')} ({project.get('id')}). "
        summary += f"Status: {risk.get('ragStatus')} with {health.get('completionRate', 0):.1f}% completion. "

        if "budget" in sections:
            budget = report_data.get("budget", {})
            summary += f"Budget: ${budget.get('spent', 0):,.0f} spent of ${budget.get('allocated', 0):,.0f} allocated. "

        return summary


    def _generate_pdf_report(self, pdf_path: str, report_data: Dict[str, Any], sections: List[str]):
        """Generate PDF report using ReportLab"""
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        project = report_data.get("project", {})
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"{project.get('name')} - Project Report", title_style))
        story.append(Spacer(1, 12))

        # Metadata
        meta_text = f"Project ID: {project.get('id')} | Owner: {project.get('owner')} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        story.append(Paragraph(meta_text, styles['Italic']))
        story.append(Spacer(1, 20))

        # Generate sections
        if "summary" in sections:
            story.extend(self._generate_pdf_summary_section(report_data))
        if "tasks" in sections:
            story.extend(self._generate_pdf_tasks_section(report_data))
        if "budget" in sections:
            story.extend(self._generate_pdf_budget_section(report_data))
        if "risks" in sections:
            story.extend(self._generate_pdf_risks_section(report_data))

        doc.build(story)

    def _generate_pdf_summary_section(self, data: Dict[str, Any]) -> List:
        """Generate PDF summary section"""
        styles = getSampleStyleSheet()
        elements = []
        elements.append(Paragraph("📊 Executive Summary", styles['Heading2']))

        project = data.get("project", {})
        risk = data.get("riskAssessment", {})
        health = data.get("healthMetrics", {})

        summary_data = [
            ["Project Status", f"{risk.get('ragStatus', 'UNKNOWN')} (Risk Score: {risk.get('riskScore', 'N/A')}/100)"],
            ["Progress", f"{health.get('completionRate', 0):.1f}% Complete"],
            ["Timeline", f"Days Remaining: {project.get('daysRemaining', 'N/A')}"],
        ]

        table = Table(summary_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 20))

        return elements

    def _generate_pdf_tasks_section(self, data: Dict[str, Any]) -> List:
        """Generate PDF tasks section"""
        styles = getSampleStyleSheet()
        elements = []
        elements.append(Paragraph("✅ Task Overview", styles['Heading2']))

        health = data.get("healthMetrics", {})
        tasks_data = [
            ["Total Tasks", str(health.get('totalTasks', 0))],
            ["Completed", str(health.get('completed', 0))],
            ["Blocked", str(health.get('blocked', 0))],
            ["Overdue", str(health.get('overdue', 0))],
        ]

        table = Table(tasks_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 20))

        return elements

    def _generate_pdf_budget_section(self, data: Dict[str, Any]) -> List:
        """Generate PDF budget section"""
        styles = getSampleStyleSheet()
        elements = []
        elements.append(Paragraph("💰 Budget Analysis", styles['Heading2']))

        budget = data.get("budget", {})
        budget_data = [
            ["Allocated", f"${budget.get('allocated', 0):,.0f}"],
            ["Spent", f"${budget.get('spent', 0):,.0f}"],
            ["Remaining", f"${budget.get('remaining', 0):,.0f}"],
            ["Utilization", f"{budget.get('utilizationPercentage', 0):.1f}%"],
            ["Variance", f"${budget.get('variance', 0):,.0f} ({budget.get('variance_percentage', 0):.1f}%)"],
        ]

        table = Table(budget_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 20))

        return elements

    def _generate_pdf_risks_section(self, data: Dict[str, Any]) -> List:
        """Generate PDF risks section"""
        styles = getSampleStyleSheet()
        elements = []
        elements.append(Paragraph("🚨 Risk Assessment", styles['Heading2']))

        risk = data.get("riskAssessment", {})
        actions = data.get("actionItems", [])

        risk_text = f"Risk Score: {risk.get('riskScore', 'N/A')}/100<br/>Estimated Delay: {risk.get('estimatedDelayDays', 0)} days"
        elements.append(Paragraph(risk_text, styles['Normal']))
        elements.append(Spacer(1, 12))

        if risk.get('keyRisks'):
            elements.append(Paragraph("Key Risks:", styles['Heading3']))
            for risk_item in risk.get('keyRisks', []):
                elements.append(Paragraph(f"• {risk_item}", styles['Normal']))

        if actions:
            elements.append(Spacer(1, 12))
            elements.append(Paragraph("Recommended Actions:", styles['Heading3']))
            for action in actions[:5]:
                action_text = f"{action.get('priority', 'P3')}: {action.get('action', '')} (Owner: {action.get('owner', 'N/A')})"
                elements.append(Paragraph(f"• {action_text}", styles['Normal']))

        elements.append(Spacer(1, 20))
        return elements


class ReportExporter:
    """Legacy class for backward compatibility"""
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def export_to_pdf(self, report_data: dict, filename: str = None) -> str:
        """Legacy PDF export method"""
        generator = ReportGenerator(self.output_dir)
        result = generator.generate_report(
            report_data.get("project", {}).get("id", "unknown"),
            "PDF",
            ["summary", "tasks", "budget", "risks", "charts"]
        )
        return result.get("file_path", "")
    
    def export_to_email_html(self, report_data: dict) -> str:
        """Legacy HTML export method"""
        generator = ReportGenerator(self.output_dir)
        result = generator.generate_report(
            report_data.get("project", {}).get("id", "unknown"),
            "HTML",
            ["summary", "tasks", "budget", "risks"]
        )
        # Return HTML content instead of saving
        return generator._generate_html_template(result, ["summary", "tasks", "budget", "risks"])

    def export_to_json(self, report_data: dict, filename: str = None) -> str:
        """Export report as JSON"""
        if not filename:
            project_name = report_data.get("project", {}).get("name", "Project").replace(" ", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{project_name}_report_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"✅ JSON Report exported to: {filepath}")
        return filepath


if __name__ == "__main__":
    # Example usage
    generator = ReportGenerator()
    result = generator.generate_report("proj_001", "PDF", ["summary", "budget", "charts"])
    print("Report generated:", result)
