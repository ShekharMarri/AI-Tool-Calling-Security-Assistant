"""
AI Tool-Calling Security Assistant
FastAPI service with LLM-powered DevSecOps assistant
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    init_database, 
    execute_tool, 
    TOOL_DEFINITIONS,
    AVAILABLE_TOOLS
)

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Security Assistant",
    description="DevSecOps assistant with AI-powered tool calling",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client
openai_api_key = os.getenv("OPENAI_API_KEY")
if openai_api_key and openai_api_key != "your_openai_api_key_here":
    client = OpenAI(api_key=openai_api_key)
    USE_MOCK = False
    logger.info("Using OpenAI API for LLM")
else:
    client = None
    USE_MOCK = True
    logger.info("Using mock LLM (OpenAI API key not configured)")

# Initialize database
init_database()


class AssistantRequest(BaseModel):
    """Request model for the AI assistant"""
    prompt: str


class ToolCall(BaseModel):
    """Model for a tool call"""
    name: str
    arguments: Dict[str, Any]
    result: Dict[str, Any]


class AssistantResponse(BaseModel):
    """Response model for the AI assistant"""
    model_config = {"protected_namespaces": ()}
    
    prompt: str
    response: str
    tool_calls: List[ToolCall]
    model_decision: str


def mock_llm_response(prompt: str) -> AssistantResponse:
    """
    Mock LLM that simulates tool calling based on keywords in prompt
    Used when OpenAI API key is not configured
    """
    logger.info(f"Mock LLM processing prompt: {prompt}")
    
    prompt_lower = prompt.lower()
    tool_calls = []
    response_parts = []
    
    # Check for scan results request
    if "scan" in prompt_lower or "project" in prompt_lower:
        # Extract project_id if mentioned
        project_id = "project_123"
        if "456" in prompt:
            project_id = "project_456"
        
        logger.info(f"Mock LLM decided to call: get_scan_results with project_id={project_id}")
        result = execute_tool("get_scan_results", {"project_id": project_id})
        tool_calls.append(ToolCall(
            name="get_scan_results",
            arguments={"project_id": project_id},
            result=result
        ))
        
        if "error" not in result:
            response_parts.append(
                f"I retrieved the scan results for {project_id}. "
                f"Found {len(result.get('sast_results', []))} SAST issues and "
                f"{len(result.get('dast_results', []))} DAST issues."
            )
        else:
            response_parts.append(f"Error: {result.get('error')}")
    
    # Check for CVE lookup
    if "cve" in prompt_lower:
        # Extract CVE ID
        cve_id = "CVE-2024-12345"
        if "67890" in prompt:
            cve_id = "CVE-2024-67890"
        elif "11111" in prompt:
            cve_id = "CVE-2023-11111"
        
        logger.info(f"Mock LLM decided to call: get_cve_info with cve_id={cve_id}")
        result = execute_tool("get_cve_info", {"cve_id": cve_id})
        tool_calls.append(ToolCall(
            name="get_cve_info",
            arguments={"cve_id": cve_id},
            result=result
        ))
        
        if "error" not in result:
            response_parts.append(
                f"I found information about {cve_id}. "
                f"Severity: {result.get('severity')}, "
                f"CVSS Score: {result.get('cvss_score')}. "
                f"{result.get('description')}"
            )
        else:
            response_parts.append(f"Error: {result.get('error')}")
    
    # Check for ticket creation
    if "ticket" in prompt_lower or "create" in prompt_lower and ("issue" in prompt_lower or "vulnerability" in prompt_lower):
        # Extract issue details from prompt
        severity = "high"
        if "critical" in prompt_lower:
            severity = "critical"
        elif "medium" in prompt_lower:
            severity = "medium"
        elif "low" in prompt_lower:
            severity = "low"
        
        desc = "Security issue from user query"
        if "sqli" in prompt_lower or "sql injection" in prompt_lower:
            desc = "SQL Injection vulnerability detected in login.py"
        elif "xss" in prompt_lower:
            desc = "Cross-site scripting vulnerability"
        
        logger.info(f"Mock LLM decided to call: create_ticket with severity={severity}")
        result = execute_tool("create_ticket", {"issue": {"severity": severity, "desc": desc}})
        tool_calls.append(ToolCall(
            name="create_ticket",
            arguments={"issue": {"severity": severity, "desc": desc}},
            result=result
        ))
        
        if result.get("success"):
            response_parts.append(
                f"I created ticket #{result.get('ticket_id')} for this {severity} severity issue."
            )
        else:
            response_parts.append(f"Error creating ticket: {result.get('error')}")
    
    # If no tools were called, provide a general response
    if not tool_calls:
        response_parts.append(
            "I'm a DevSecOps assistant. I can help you with: "
            "checking scan results (mention a project_id), "
            "looking up CVE information (mention a CVE ID), "
            "or creating security tickets. How can I assist you?"
        )
    
    decision_log = f"Mock LLM analyzed prompt and decided to call {len(tool_calls)} tool(s)"
    
    return AssistantResponse(
        prompt=prompt,
        response=" ".join(response_parts),
        tool_calls=tool_calls,
        model_decision=decision_log
    )


async def openai_llm_response(prompt: str) -> AssistantResponse:
    """
    Use OpenAI API with function calling to process the prompt
    """
    logger.info(f"OpenAI LLM processing prompt: {prompt}")
    
    try:
        # First API call - let the model decide which tools to call
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a DevSecOps security assistant. You help users with security "
                    "scanning results, CVE information, and creating security tickets. "
                    "Use the available tools to answer user questions accurately."
                )
            },
            {"role": "user", "content": prompt}
        ]
        
        logger.info("Calling OpenAI API with function calling...")
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto"
        )
        
        response_message = response.choices[0].message
        tool_calls = []
        
        # Check if the model wants to call tools
        if response_message.tool_calls:
            logger.info(f"Model decided to call {len(response_message.tool_calls)} tool(s)")
            
            # Execute each tool call
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                logger.info(f"Executing tool: {function_name} with args: {function_args}")
                
                # Execute the tool
                tool_result = execute_tool(function_name, function_args)
                
                tool_calls.append(ToolCall(
                    name=function_name,
                    arguments=function_args,
                    result=tool_result
                ))
                
                # Add tool result to messages for second API call
                messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call.model_dump()]
                })
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": json.dumps(tool_result)
                })
            
            # Second API call - get final response with tool results
            logger.info("Getting final response with tool results...")
            second_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            
            final_response = second_response.choices[0].message.content
            decision_log = f"Model called {len(tool_calls)} tool(s): {', '.join([tc.name for tc in tool_calls])}"
        else:
            # No tools called, use the direct response
            final_response = response_message.content
            decision_log = "Model responded directly without calling any tools"
            logger.info("Model responded without calling tools")
        
        return AssistantResponse(
            prompt=prompt,
            response=final_response,
            tool_calls=tool_calls,
            model_decision=decision_log
        )
        
    except Exception as e:
        logger.error(f"Error with OpenAI API: {str(e)}")
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Security Assistant",
        "llm_mode": "mock" if USE_MOCK else "openai"
    }


@app.post("/api/ai-assistant", response_model=AssistantResponse)
async def ai_assistant(request: AssistantRequest):
    """
    Main endpoint for the AI assistant
    Processes user prompts and returns responses with tool calls
    """
    logger.info(f"Received request with prompt: {request.prompt}")
    
    if not request.prompt or not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    
    try:
        if USE_MOCK:
            response = mock_llm_response(request.prompt)
        else:
            response = await openai_llm_response(request.prompt)
        
        logger.info(f"Response generated successfully with {len(response.tool_calls)} tool calls")
        return response
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tools")
async def list_tools():
    """List available tools"""
    return {
        "tools": [
            {
                "name": tool["function"]["name"],
                "description": tool["function"]["description"]
            }
            for tool in TOOL_DEFINITIONS
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
