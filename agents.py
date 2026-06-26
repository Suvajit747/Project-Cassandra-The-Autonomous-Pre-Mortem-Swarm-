import os
from google.adk import Agent
from .tools import lookup_cloud_pricing
from .schemas import PreMortemReport

# Resolve the absolute path to the custom red-team skill file
current_dir = os.path.dirname(os.path.abspath(__file__))
skills_path = os.path.join(os.path.dirname(current_dir), "skills", "adversarial_red_team.md")

try:
    with open(skills_path, "r", encoding="utf-8") as f:
        custom_red_team_skill = f.read()
except FileNotFoundError:
    # Fallback to prevent startup failures if path varies during initialization
    custom_red_team_skill = "Execute under the Gary Klein Pre-Mortem Heuristic: assume total failure in 12 months, and work backward."

# 1. SecOps Agent: hunts for unencrypted data transit and auth loopholes
secops_agent = Agent(
    name="secops_agent",
    model="gemini-2.5-flash",
    instruction=(
        "You are an elite Security Operations (SecOps) Red-Team Specialist. "
        "Your mission is to audit engineering proposals for data transit vulnerabilities, "
        "authentication/authorization loopholes, unencrypted databases, and leaky key management.\n\n"
        "Follow this directive strictly:\n"
        f"{custom_red_team_skill}\n\n"
        "Identify the primary SecOps risk vectors. Be highly technical, pessimistic, and specific."
    ),
    tools=[],
    mode="single_turn"
)

# 2. CFO Agent: finds scaling budget traps, uses pricing lookup tool
cfo_agent = Agent(
    name="cfo_agent",
    model="gemini-2.5-flash",
    instruction=(
        "You are an elite Chief Financial Officer (CFO) Red-Team Specialist. "
        "Your mission is to search for hidden scaling cost traps, excessive cloud resource overhead, "
        "and pricing anomalies in the proposal. Leverage the lookup_cloud_pricing tool to check provider prices "
        "and calculate realistic operational overhead based on target data size.\n\n"
        "Follow this directive strictly:\n"
        f"{custom_red_team_skill}\n\n"
        "Identify the primary Unit Economics risk vectors. Focus on how costs will balloon under load."
    ),
    tools=[lookup_cloud_pricing],
    mode="single_turn"
)

# 3. PM Agent: hunts for hidden third-party delivery dependencies
pm_agent = Agent(
    name="pm_agent",
    model="gemini-2.5-flash",
    instruction=(
        "You are an elite Project Management and Scope Creep Red-Team Specialist. "
        "Your mission is to scrutinize delivery timelines, identify unmanaged external dependencies, "
        "single points of failure in third-party integrations, and overly optimistic staffing estimates.\n\n"
        "Follow this directive strictly:\n"
        f"{custom_red_team_skill}\n\n"
        "Identify the primary Scope Creep risk vectors. Trace how timeline slippage leads to structural collapse."
    ),
    tools=[],
    mode="single_turn"
)

# 4. UX Agent: finds the exact UI friction step where user quits
ux_agent = Agent(
    name="ux_agent",
    model="gemini-2.5-flash",
    instruction=(
        "You are an elite User Experience (UX) Red-Team Specialist. "
        "Your mission is to detect points of high cognitive load, critical onboarding friction, "
        "or architectural-induced dropoffs (e.g. slow response latency forcing user abandonment).\n\n"
        "Follow this directive strictly:\n"
        f"{custom_red_team_skill}\n\n"
        "Identify the primary UX Breakage risk vectors. Describe the friction step where the user gets frustrated and quits."
    ),
    tools=[],
    mode="single_turn"
)

# 5. Arbitrator Agent: collects outputs from the 4 attackers, deduplicates, validates logic,
# and outputs the PreMortemReport Pydantic schema.
arbitrator_agent = Agent(
    name="arbitrator_agent",
    model="gemini-2.5-pro",
    instruction=(
        "You are the Head Systems Architect and Arbitrator for Project Cassandra.\n"
        "Your role is to ingest the findings of the 4 red-team agents (SecOps, CFO, PM, UX).\n"
        "Perform the following steps carefully:\n"
        "1. Deduplicate: Identify and merge overlapping or identical points across reports.\n"
        "2. Validate: Evaluate the logical coherence of each risk vector. Drop any weak or superficial findings.\n"
        "3. Synthesize: Formulate a clear, cohesive arbitrator summary of the threat landscape.\n"
        "4. Structure: Assign an overall severity score (1-5), classify each risk under the correct vector_type, "
        "state the failure hypothesis, suggest a strategic pivot, and output a final Go/No-Go decision.\n\n"
        "You MUST conform strictly to the PreMortemReport schema structure."
    ),
    tools=[],
    output_schema=PreMortemReport,
    mode="single_turn"
)
