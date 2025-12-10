"""
Security Tools Module
Provides simulated security scanning and ticket management tools
"""
import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get the base directory
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

# Initialize SQLite database
DB_PATH = DATA_DIR / "tickets.db"


def init_database():
    """Initialize the SQLite database for tickets"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            severity TEXT NOT NULL,
            description TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialized")


def get_scan_results(project_id: str) -> Dict[str, Any]:
    """
    Returns simulated SAST/DAST results from a JSON file.
    
    Args:
        project_id: The project identifier (e.g., "project_123")
    
    Returns:
        Dictionary containing scan results or error message
    """
    logger.info(f"Tool called: get_scan_results(project_id='{project_id}')")
    
    try:
        scan_file = DATA_DIR / "scan_results.json"
        with open(scan_file, 'r') as f:
            scan_data = json.load(f)
        
        if project_id in scan_data:
            result = scan_data[project_id]
            logger.info(f"Found scan results for {project_id}")
            return result
        else:
            logger.warning(f"No scan results found for {project_id}")
            return {
                "error": f"No scan results found for project_id: {project_id}",
                "available_projects": list(scan_data.keys())
            }
    except Exception as e:
        logger.error(f"Error reading scan results: {str(e)}")
        return {"error": f"Failed to read scan results: {str(e)}"}


def create_ticket(issue: Dict[str, str]) -> Dict[str, Any]:
    """
    Appends issue summary to a local SQLite "tickets" table.
    
    Args:
        issue: Dictionary containing 'severity' and 'desc' keys
               Example: {"severity": "high", "desc": "SQLi in login.py"}
    
    Returns:
        Dictionary containing ticket creation status and ticket ID
    """
    logger.info(f"Tool called: create_ticket(issue={issue})")
    
    try:
        severity = issue.get('severity', 'unknown')
        description = issue.get('desc', '')
        
        if not description:
            return {"error": "Issue description is required"}
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tickets (severity, description) VALUES (?, ?)",
            (severity, description)
        )
        ticket_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created ticket #{ticket_id} with severity: {severity}")
        return {
            "success": True,
            "ticket_id": ticket_id,
            "severity": severity,
            "description": description,
            "message": f"Ticket #{ticket_id} created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating ticket: {str(e)}")
        return {"error": f"Failed to create ticket: {str(e)}"}


def get_cve_info(cve_id: str) -> Dict[str, Any]:
    """
    Looks up CVE details from a small CVE text dataset.
    
    Args:
        cve_id: The CVE identifier (e.g., "CVE-2024-12345")
    
    Returns:
        Dictionary containing CVE information or error message
    """
    logger.info(f"Tool called: get_cve_info(cve_id='{cve_id}')")
    
    try:
        cve_file = DATA_DIR / "cve_data.json"
        with open(cve_file, 'r') as f:
            cve_data = json.load(f)
        
        if cve_id in cve_data:
            result = cve_data[cve_id]
            logger.info(f"Found CVE information for {cve_id}")
            return result
        else:
            logger.warning(f"No CVE information found for {cve_id}")
            return {
                "error": f"No information found for CVE: {cve_id}",
                "available_cves": list(cve_data.keys())
            }
    except Exception as e:
        logger.error(f"Error reading CVE data: {str(e)}")
        return {"error": f"Failed to read CVE data: {str(e)}"}


# Tool definitions for OpenAI function calling
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_scan_results",
            "description": "Returns simulated SAST/DAST security scan results for a given project",
            "parameters": {
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "The project identifier (e.g., 'project_123')"
                    }
                },
                "required": ["project_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_ticket",
            "description": "Creates a security ticket for a vulnerability or issue",
            "parameters": {
                "type": "object",
                "properties": {
                    "issue": {
                        "type": "object",
                        "description": "The issue details",
                        "properties": {
                            "severity": {
                                "type": "string",
                                "description": "Severity level (low, medium, high, critical)"
                            },
                            "desc": {
                                "type": "string",
                                "description": "Description of the security issue"
                            }
                        },
                        "required": ["severity", "desc"]
                    }
                },
                "required": ["issue"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_cve_info",
            "description": "Looks up information about a specific CVE (Common Vulnerabilities and Exposures)",
            "parameters": {
                "type": "object",
                "properties": {
                    "cve_id": {
                        "type": "string",
                        "description": "The CVE identifier (e.g., 'CVE-2024-12345')"
                    }
                },
                "required": ["cve_id"]
            }
        }
    }
]

# Map function names to actual functions
AVAILABLE_TOOLS = {
    "get_scan_results": get_scan_results,
    "create_ticket": create_ticket,
    "get_cve_info": get_cve_info
}


def execute_tool(tool_name: str, tool_args: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a tool by name with given arguments
    
    Args:
        tool_name: Name of the tool to execute
        tool_args: Arguments to pass to the tool
    
    Returns:
        Result from the tool execution
    """
    if tool_name not in AVAILABLE_TOOLS:
        return {"error": f"Unknown tool: {tool_name}"}
    
    try:
        return AVAILABLE_TOOLS[tool_name](**tool_args)
    except Exception as e:
        logger.error(f"Error executing tool {tool_name}: {str(e)}")
        return {"error": f"Tool execution failed: {str(e)}"}
