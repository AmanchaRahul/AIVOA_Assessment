"""
LangGraph AI Agent - AIVOA Copilot
====================================
This module implements the AI-powered complaint processing agent using LangGraph.

Architecture:
- Uses Groq's llama-3.3-70b-versatile model for LLM inference
- LangGraph orchestrates the agent's decision-making flow
- 3 Tools: log_complaint, edit_complaint, extract_document

How LangGraph works here:
1. User sends a message (or uploads a file)
2. The agent node decides which tool to call based on context
3. The tool executes and returns structured complaint data
4. The agent generates a human-friendly response
5. The response + complaint data is returned to the frontend

State Management:
- LangGraph uses a "state" dict that flows through the graph nodes
- Each node can read and modify the state
- The graph defines the flow: agent → should_use_tool? → tool → agent
"""

import json
import os
from typing import TypedDict, Annotated, Sequence, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool

# ============================================================
# SYSTEM PROMPT - Defines the AI's personality and capabilities
# ============================================================

SYSTEM_PROMPT = """You are AIVOA Copilot, an AI assistant for a pharmaceutical Quality Management System (QMS).
You help quality assurance professionals log and manage customer complaints for API (Active Pharmaceutical Ingredient) and FDF (Finished Dosage Form) products.

You have 3 tools available:

1. **log_complaint**: Use this when a user provides complaint details and wants to log a NEW complaint.
   Extract ALL available information from the user's message and populate the form fields.

2. **edit_complaint**: Use this when a user wants to MODIFY/CORRECT existing complaint data.
   Only update the specific fields mentioned - preserve everything else.

3. **extract_document**: Use this when a user uploads a document (PDF/email) containing complaint data.
   Extract all relevant fields from the document content.

IMPORTANT RULES:
- Always extract as much information as possible from the input
- For fields not explicitly mentioned, use your pharmaceutical industry knowledge to infer appropriate values
- Always generate an AI risk assessment (severity, suggested_next_action, initial_risk_assessment)
- Severity should be one of: Minor, Major, Critical
- Be concise in your chat responses
- Use proper pharmaceutical terminology

FIELD MAPPING GUIDE:
- complaint_source: Where the complaint came from (Pharmacy, Email, Phone, Distributor, Hospital, etc.)
- customer_name: Name of the complaining entity
- product_name: Drug/API name
- product_strength: Dosage strength or grade (e.g., "500 mg", "IP/BP")
- batch_lot_number: Manufacturing batch/lot identifier
- affected_quantity: How much product is affected
- manufacturing_date: When the batch was manufactured
- expiry_date: Product expiration date
- originating_site_block: Manufacturing area (Manufacturing, Packaging, QC Lab, Warehouse, etc.)
- impacted_npm: Non-Product Materials affected (Primary Packaging, Labels, etc.)
- complaint_category: Type of defect (Product Defect - Discoloration, Foreign Matter, Potency, etc.)
- complaint_description: Narrative description of the complaint
- structured_defect_summary: Formal QMS-style summary of the defect
"""


# ============================================================
# TOOL DEFINITIONS
# ============================================================

@tool
def log_complaint(
    complaint_source: str = "",
    customer_name: str = "",
    product_name: str = "",
    product_strength: str = "",
    batch_lot_number: str = "",
    affected_quantity: str = "",
    manufacturing_date: str = "",
    expiry_date: str = "",
    originating_site_block: str = "",
    impacted_npm: str = "",
    complaint_category: str = "",
    complaint_description: str = "",
    structured_defect_summary: str = "",
    severity: str = "",
    suggested_next_action: str = "",
    initial_risk_assessment: str = ""
) -> str:
    """
    Log a NEW customer complaint by extracting details from the user's message.
    Use this tool when the user provides complaint information and wants to create a new complaint record.
    Extract all available fields from the user's description and use pharmaceutical knowledge to fill in gaps.
    Always provide severity, suggested_next_action, and initial_risk_assessment based on the complaint details.
    """
    # Build the complaint data dict, filtering out empty strings
    complaint_data = {
        "complaint_source": complaint_source,
        "customer_name": customer_name,
        "product_name": product_name,
        "product_strength": product_strength,
        "batch_lot_number": batch_lot_number,
        "affected_quantity": affected_quantity,
        "manufacturing_date": manufacturing_date,
        "expiry_date": expiry_date,
        "originating_site_block": originating_site_block,
        "impacted_npm": impacted_npm,
        "complaint_category": complaint_category,
        "complaint_description": complaint_description,
        "structured_defect_summary": structured_defect_summary,
        "severity": severity,
        "suggested_next_action": suggested_next_action,
        "initial_risk_assessment": initial_risk_assessment,
        "status": "Ready to Commit"
    }
    # Remove empty values
    complaint_data = {k: v for k, v in complaint_data.items() if v}
    return json.dumps(complaint_data)


@tool
def edit_complaint(
    complaint_source: str = "",
    customer_name: str = "",
    product_name: str = "",
    product_strength: str = "",
    batch_lot_number: str = "",
    affected_quantity: str = "",
    manufacturing_date: str = "",
    expiry_date: str = "",
    originating_site_block: str = "",
    impacted_npm: str = "",
    complaint_category: str = "",
    complaint_description: str = "",
    structured_defect_summary: str = "",
    severity: str = "",
    suggested_next_action: str = "",
    initial_risk_assessment: str = ""
) -> str:
    """
    Edit/update an EXISTING complaint. Use this tool when the user wants to correct or modify
    specific fields of an already-logged complaint. Only include the fields that need to change.
    Do NOT include fields that should remain unchanged.
    """
    # Only include fields that have values (these are the ones to update)
    update_data = {}
    if complaint_source:
        update_data["complaint_source"] = complaint_source
    if customer_name:
        update_data["customer_name"] = customer_name
    if product_name:
        update_data["product_name"] = product_name
    if product_strength:
        update_data["product_strength"] = product_strength
    if batch_lot_number:
        update_data["batch_lot_number"] = batch_lot_number
    if affected_quantity:
        update_data["affected_quantity"] = affected_quantity
    if manufacturing_date:
        update_data["manufacturing_date"] = manufacturing_date
    if expiry_date:
        update_data["expiry_date"] = expiry_date
    if originating_site_block:
        update_data["originating_site_block"] = originating_site_block
    if impacted_npm:
        update_data["impacted_npm"] = impacted_npm
    if complaint_category:
        update_data["complaint_category"] = complaint_category
    if complaint_description:
        update_data["complaint_description"] = complaint_description
    if structured_defect_summary:
        update_data["structured_defect_summary"] = structured_defect_summary
    if severity:
        update_data["severity"] = severity
    if suggested_next_action:
        update_data["suggested_next_action"] = suggested_next_action
    if initial_risk_assessment:
        update_data["initial_risk_assessment"] = initial_risk_assessment

    return json.dumps(update_data)


@tool
def extract_document(
    complaint_source: str = "",
    customer_name: str = "",
    product_name: str = "",
    product_strength: str = "",
    batch_lot_number: str = "",
    affected_quantity: str = "",
    manufacturing_date: str = "",
    expiry_date: str = "",
    originating_site_block: str = "",
    impacted_npm: str = "",
    complaint_category: str = "",
    complaint_description: str = "",
    structured_defect_summary: str = "",
    severity: str = "",
    suggested_next_action: str = "",
    initial_risk_assessment: str = ""
) -> str:
    """
    Extract complaint data from an uploaded document (PDF or email).
    Use this tool when document content is provided. Parse all relevant complaint
    fields from the document text and generate a risk assessment.
    """
    complaint_data = {
        "complaint_source": complaint_source,
        "customer_name": customer_name,
        "product_name": product_name,
        "product_strength": product_strength,
        "batch_lot_number": batch_lot_number,
        "affected_quantity": affected_quantity,
        "manufacturing_date": manufacturing_date,
        "expiry_date": expiry_date,
        "originating_site_block": originating_site_block,
        "impacted_npm": impacted_npm,
        "complaint_category": complaint_category,
        "complaint_description": complaint_description,
        "structured_defect_summary": structured_defect_summary,
        "severity": severity,
        "suggested_next_action": suggested_next_action,
        "initial_risk_assessment": initial_risk_assessment,
        "status": "Ready to Commit"
    }
    complaint_data = {k: v for k, v in complaint_data.items() if v}
    return json.dumps(complaint_data)


# ============================================================
# LANGGRAPH STATE & GRAPH DEFINITION
# ============================================================

class AgentState(TypedDict):
    """
    The state that flows through the LangGraph.
    
    - messages: The conversation history (list of LangChain message objects)
    - complaint_data: The extracted/updated complaint fields
    - tool_used: Which tool was invoked
    """
    messages: Annotated[Sequence[BaseMessage], lambda x, y: x + y]
    complaint_data: dict
    tool_used: str


# List of tools available to the agent
tools = [log_complaint, edit_complaint, extract_document]


def create_agent():
    """
    Create and return the LangGraph agent.
    
    Graph structure:
    
        START → agent_node → should_continue? 
                                ├── "tool" → tool_node → agent_node (loop back)
                                └── "end" → END
    
    The agent decides whether to use a tool or respond directly.
    If it uses a tool, the result feeds back to the agent for final response generation.
    """

    # Initialize the Groq LLM with tool-calling capability
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,  # Low temperature for consistent, factual extraction
    )

    # Bind tools to the LLM - this tells the model what tools are available
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState) -> dict:
        """
        The main agent node - calls the LLM with conversation history.
        The LLM either generates a response or decides to call a tool.
        """
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response], "complaint_data": state.get("complaint_data", {}), "tool_used": state.get("tool_used", "")}

    def tool_node(state: AgentState) -> dict:
        """
        Executes the tool that the agent decided to call.
        Parses the tool call from the last AI message, runs it, and returns the result.
        """
        messages = state["messages"]
        last_message = messages[-1]

        tool_results = []
        tool_used = ""
        complaint_data = state.get("complaint_data", {})

        # Process each tool call in the AI's response
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_used = tool_name

            # Find and execute the matching tool
            for t in tools:
                if t.name == tool_name:
                    result = t.invoke(tool_args)
                    # Parse the JSON result to get complaint data
                    try:
                        parsed_result = json.loads(result)
                        if tool_name == "edit_complaint":
                            # For edits, merge with existing data
                            complaint_data.update(parsed_result)
                        else:
                            # For new complaints/extractions, replace data
                            complaint_data = parsed_result
                    except json.JSONDecodeError:
                        pass

                    # Create a ToolMessage to feed back to the agent
                    tool_results.append(
                        ToolMessage(
                            content=result,
                            tool_call_id=tool_call["id"]
                        )
                    )
                    break

        return {"messages": tool_results, "complaint_data": complaint_data, "tool_used": tool_used}

    def should_continue(state: AgentState) -> Literal["tool", "end"]:
        """
        Routing function - determines whether to execute a tool or finish.
        Checks if the last AI message contains tool_calls.
        """
        messages = state["messages"]
        last_message = messages[-1]

        # If the AI wants to call a tool, route to tool_node
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tool"
        # Otherwise, we're done
        return "end"

    # Build the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("agent", agent_node)
    workflow.add_node("tool", tool_node)

    # Set entry point
    workflow.set_entry_point("agent")

    # Add conditional edge from agent: either go to tool or end
    workflow.add_conditional_edges("agent", should_continue, {"tool": "tool", "end": END})

    # After tool execution, always go back to agent for final response
    workflow.add_edge("tool", "agent")

    # Compile the graph into a runnable
    return workflow.compile()


def run_agent(user_message: str, existing_complaint_data: dict = None, is_document: bool = False) -> dict:
    """
    Main entry point to run the AI agent.
    
    Args:
        user_message: The user's text input or document content
        existing_complaint_data: Current complaint data (for edit context)
        is_document: Whether the input is extracted document text
    
    Returns:
        dict with keys: response, complaint_data, tool_used
    
    How it works:
    1. Constructs the message history with system prompt + context
    2. Runs the LangGraph agent
    3. Extracts the final response and complaint data from the state
    """
    agent = create_agent()

    # Build the messages list
    messages = [SystemMessage(content=SYSTEM_PROMPT)]

    # If there's existing complaint data, add it as context
    if existing_complaint_data:
        context = f"Current complaint data already in the form:\n{json.dumps(existing_complaint_data, indent=2)}\n\nThe user wants to modify this existing complaint."
        messages.append(SystemMessage(content=context))

    # If it's a document, prefix the message to guide the AI
    if is_document:
        user_message = f"Please extract complaint details from this uploaded document:\n\n{user_message}"

    messages.append(HumanMessage(content=user_message))

    # Run the agent graph
    initial_state = {
        "messages": messages,
        "complaint_data": existing_complaint_data or {},
        "tool_used": ""
    }

    # Invoke the graph - it will run until it reaches END
    result = agent.invoke(initial_state)

    # Extract the final AI response (last AI message that isn't a tool call)
    final_response = ""
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and not msg.tool_calls:
            final_response = msg.content
            break

    return {
        "response": final_response,
        "complaint_data": result.get("complaint_data", {}),
        "tool_used": result.get("tool_used", "")
    }
