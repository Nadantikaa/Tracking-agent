"""
Mock project data for tracking agent
"""

PROJECTS = {
    "proj_001": {
        "name": "Mobile App Redesign",
        "status": "In Progress",
        "startDate": "2026-01-15",
        "endDate": "2026-03-31",
        "daysRemaining": 51,
        "owner": "Alice Johnson",
        "budget": 50000,
        "spent": 32000,
        "tasks": [
            {
                "id": "task_001",
                "name": "UI Mockups",
                "status": "Completed",
                "daysOverdue": 0,
                "progress": 100,
                "assignee": "Bob Smith",
                "dueDate": "2026-02-01",
                "points": 5,
                "dependencies": []
            },
            {
                "id": "task_002",
                "name": "Database Schema",
                "status": "In Progress",
                "daysOverdue": 3,
                "progress": 65,
                "assignee": "Carol Davis",
                "dueDate": "2026-02-10",
                "points": 8,
                "dependencies": []
            },
            {
                "id": "task_003",
                "name": "API Development",
                "status": "Blocked",
                "daysOverdue": 5,
                "progress": 40,
                "assignee": "David Lee",
                "dueDate": "2026-02-15",
                "points": 10,
                "dependencies": ["task_002"]
            },
            {
                "id": "task_004",
                "name": "Frontend Implementation",
                "status": "Not Started",
                "daysOverdue": 0,
                "progress": 0,
                "assignee": "Eve Martinez",
                "dueDate": "2026-03-01",
                "points": 12,
                "dependencies": ["task_001", "task_003"]
            }
        ],
        "risks": [
            {"level": "High", "description": "Designer on leave"},
            {"level": "Med", "description": "API integration delay"}
        ],
        "milestones": [
            {"name": "Design Complete", "date": "2026-02-10", "completed": True},
            {"name": "Backend Live", "date": "2026-03-01", "completed": False},
            {"name": "Client Review", "date": "2026-02-28", "completed": False}
        ]
    },
    "proj_002": {
        "name": "Data Pipeline Migration",
        "status": "Planning",
        "startDate": "2026-02-01",
        "endDate": "2026-06-30",
        "daysRemaining": 171,
        "owner": "Frank Wilson",
        "budget": 75000,
        "spent": 5000,
        "tasks": [
            {
                "id": "task_101",
                "name": "Requirements Gathering",
                "status": "In Progress",
                "daysOverdue": 0,
                "progress": 80,
                "assignee": "Grace Kim",
                "dueDate": "2026-02-20",
                "points": 5,
                "dependencies": []
            },
            {
                "id": "task_102",
                "name": "Infrastructure Setup",
                "status": "Not Started",
                "daysOverdue": 0,
                "progress": 0,
                "assignee": "Henry Brown",
                "dueDate": "2026-03-15",
                "points": 8,
                "dependencies": ["task_101"]
            },
            {
                "id": "task_103",
                "name": "Data Migration",
                "status": "Not Started",
                "daysOverdue": 0,
                "progress": 0,
                "assignee": "Iris Chen",
                "dueDate": "2026-05-01",
                "points": 10,
                "dependencies": ["task_102"]
            }
        ],
        "risks": [
            {"level": "Med", "description": "Vendor dependency"},
            {"level": "Low", "description": "Resource allocation"}
        ],
        "milestones": [
            {"name": "Planning Complete", "date": "2026-02-15", "completed": False},
            {"name": "Infrastructure Ready", "date": "2026-03-20", "completed": False},
            {"name": "Migration Complete", "date": "2026-05-15", "completed": False}
        ]
    },
    "proj_003": {
        "name": "Security Audit & Compliance",
        "status": "At Risk",
        "startDate": "2026-01-01",
        "endDate": "2026-02-28",
        "daysRemaining": 19,
        "owner": "Jack Taylor",
        "budget": 30000,
        "spent": 18000,
        "tasks": [
            {
                "id": "task_201",
                "name": "Security Assessment",
                "status": "In Progress",
                "daysOverdue": 2,
                "progress": 50,
                "assignee": "Karen White",
                "dueDate": "2026-02-10",
                "points": 5,
                "dependencies": []
            },
            {
                "id": "task_202",
                "name": "Vulnerability Remediation",
                "status": "Blocked",
                "daysOverdue": 3,
                "progress": 25,
                "assignee": "Leo Garcia",
                "dueDate": "2026-02-20",
                "points": 8,
                "dependencies": ["task_201"]
            },
            {
                "id": "task_203",
                "name": "Compliance Report",
                "status": "Not Started",
                "daysOverdue": 1,
                "progress": 0,
                "assignee": "Mia Johnson",
                "dueDate": "2026-02-28",
                "points": 3,
                "dependencies": ["task_202"]
            }
        ],
        "risks": [
            {"level": "High", "description": "Compliance deadline approaching"},
            {"level": "High", "description": "Critical vulnerabilities found"}
        ],
        "milestones": [
            {"name": "Assessment Complete", "date": "2026-02-15", "completed": False},
            {"name": "Remediation Done", "date": "2026-02-25", "completed": False},
            {"name": "Audit Passed", "date": "2026-02-28", "completed": False}
        ]
    }
}


def get_project(project_id: str):
    """Retrieve a specific project"""
    return PROJECTS.get(project_id)


def get_all_projects():
    """Get all projects"""
    return PROJECTS


def calculate_project_health(project: dict) -> dict:
    """Calculate health metrics for a project"""
    tasks = project.get("tasks", [])
    
    total_tasks = len(tasks)
    completed = len([t for t in tasks if t["status"] == "Completed"])
    blocked = len([t for t in tasks if t["status"] == "Blocked"])
    overdue = len([t for t in tasks if t["daysOverdue"] > 0])
    
    completion_rate = (completed / total_tasks * 100) if total_tasks > 0 else 0
    
    return {
        "totalTasks": total_tasks,
        "completed": completed,
        "blocked": blocked,
        "overdue": overdue,
        "completionRate": round(completion_rate, 2)
    }
