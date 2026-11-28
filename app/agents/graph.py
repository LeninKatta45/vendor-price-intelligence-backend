from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes.parser import parse_invoice_node
from app.agents.nodes.researcher import market_research_node
from app.agents.nodes.analyst import analyst_node

# Define Graph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("parser", parse_invoice_node)
workflow.add_node("researcher", market_research_node)
workflow.add_node("analyst", analyst_node)

# Flow: Parser -> Researcher -> Analyst -> END
workflow.set_entry_point("parser")
workflow.add_edge("parser", "researcher")
workflow.add_edge("researcher", "analyst")
workflow.add_edge("analyst", END)

# Compile
agent_app = workflow.compile()
