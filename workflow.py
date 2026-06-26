import os
import sys
from typing import Any
from dotenv import load_dotenv

from google.adk import Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .agents import secops_agent, cfo_agent, pm_agent, ux_agent, arbitrator_agent
from .tools import fetch_notion_rfc
from .schemas import PreMortemReport

# Load environment variables (e.g. GEMINI_API_KEY)
load_dotenv()

def ingress(node_input: Any) -> str:
    """
    Ingress node that parses the input message containing the target RFC URL,
    fetches the mock Strategy RFC document, and distributes it to parallel red-team agents.
    
    Args:
        node_input: The incoming Content object containing the target RFC URL.
        
    Returns:
        The markdown string content of the strategy RFC.
    """
    rfc_url = ""
    if hasattr(node_input, "parts") and node_input.parts:
        rfc_url = node_input.parts[0].text
    elif isinstance(node_input, str):
        rfc_url = node_input
        
    # Log step to stderr to preserve standard out hygiene
    print(f"INFO [Ingress]: Fetching RFC content from URL: {rfc_url}", file=sys.stderr)
    
    # Retrieve the strategy RFC document using the fetch_notion_rfc tool
    rfc_content = fetch_notion_rfc(rfc_url)
    return rfc_content


# Define the directed graph topology utilizing google.adk.Workflow.
# - Ingress node forks simultaneously to [secops_agent, cfo_agent, pm_agent, ux_agent]
# - All four of those nodes converge into arbitrator_agent
cassandra_workflow = Workflow(
    name="project_cassandra_workflow",
    description="Fan-Out/Fan-In Multi-Agent Strategy RFC Pre-Mortem Red Team Swarm",
    edges=[
        ("START", ingress),
        (ingress, secops_agent),
        (ingress, cfo_agent),
        (ingress, pm_agent),
        (ingress, ux_agent),
        (secops_agent, arbitrator_agent),
        (cfo_agent, arbitrator_agent),
        (pm_agent, arbitrator_agent),
        (ux_agent, arbitrator_agent)
    ]
)

if __name__ == '__main__':
    # Local CLI execution entrypoint
    rfc_target = "https://notion.so/rfc-2049-legacy-db-to-vector-search"
    if len(sys.argv) > 1:
        rfc_target = sys.argv[1]
        
    # Check for Gemini API credentials and notify via stderr
    if not os.environ.get("GEMINI_API_KEY") and not os.environ.get("GOOGLE_API_KEY"):
        print("WARNING: Neither GEMINI_API_KEY nor GOOGLE_API_KEY was found in the environment.", file=sys.stderr)
        print("Please configure your API credentials in a .env file or your system environment variables.", file=sys.stderr)
        print("Scaffold setup is complete, but LLM invocations will fail without a valid API key.\n", file=sys.stderr)

    # Initialize InMemory session service and Runner
    session_service = InMemorySessionService()
    runner = Runner(
        node=cassandra_workflow,
        session_service=session_service,
        auto_create_session=True
    )
    
    # Construct structured input message compatible with Runner
    msg = types.Content(
        role="user",
        parts=[types.Part(text=rfc_target)]
    )
    
    print(f"--- PROJECT CASSANDRA RUNNER STARTED ---", file=sys.stderr)
    print(f"Targeting Strategy RFC: {rfc_target}\n", file=sys.stderr)
    
    final_report = None
    try:
        # Run the workflow and capture streaming events
        events = runner.run(
            user_id="cassandra_tester",
            session_id="pre_mortem_simulation_session",
            new_message=msg
        )
        for event in events:
            # Print execution traces to stderr to preserve standard-out cleanliness
            if event.node_info:
                print(f"[Trace] Node Active: {event.node_info.path}", file=sys.stderr)
            if event.error_code:
                print(f"[Error] Node Failed ({event.error_code}): {event.error_message}", file=sys.stderr)
                
            # Intercept the arbitrator's output validated against the Pydantic schema
            if event.output and isinstance(event.output, PreMortemReport):
                final_report = event.output
                
    except Exception as e:
        print(f"Execution encountered a fatal exception: {e}", file=sys.stderr)
        sys.exit(1)
        
    if final_report:
        print("\n--- FINAL PRE-MORTEM REPORT OUTPUT ---", file=sys.stderr)
        # Strictly print the beautifully formatted Pydantic schema json to standard out
        print(final_report.model_dump_json(indent=2))
        sys.exit(0)
    else:
        print("\nFailed to generate pre-mortem report. See stderr logs for details.", file=sys.stderr)
        sys.exit(1)
