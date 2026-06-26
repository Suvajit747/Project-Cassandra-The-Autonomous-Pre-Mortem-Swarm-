# 🔮 Project Cassandra

> **Autonomous Adversarial Testing Harness & AI Pre-Mortem Swarm**

Project Cassandra is a multi-agent adversarial simulation tool built using the **Google ADK (Agent Development Kit)**. It implements psychologist Gary Klein’s famous **Pre-Mortem Heuristic**: it assumes an engineering proposal, design document, or RFC has failed catastrophically 12 months in the future, and works backward to systematically uncover and document the structural, financial, operational, and user experience flaws that led to its collapse.

---

## 🏗️ Architecture & Workflow

Cassandra utilizes a Fan-Out/Fan-In multi-agent topology to evaluate documents from multiple critical business and technical dimensions simultaneously:

```mermaid
graph TD
    START([Start / Input URL]) --> Ingress[Ingress Node: Fetch RFC]
    
    %% Parallel Red Team Agents (Fan-Out)
    Ingress --> SecOps[SecOps Agent: Security & Auth]
    Ingress --> CFO[CFO Agent: Cloud Unit Economics]
    Ingress --> PM[PM Agent: Scope & Dependencies]
    Ingress --> UX[UX Agent: Cognitive Friction]
    
    %% Convergence (Fan-In)
    SecOps --> Arbitrator[Arbitrator Agent: Deduplicate, Validate & Synthesize]
    CFO --> Arbitrator
    PM --> Arbitrator
    UX --> Arbitrator
    
    %% Structured Output
    Arbitrator --> Output([Structured PreMortemReport JSON])
    
    style START fill:#34A853,stroke:#fff,stroke-width:2px,color:#fff
    style Ingress fill:#4285F4,stroke:#fff,stroke-width:2px,color:#fff
    style SecOps fill:#EA4335,stroke:#fff,stroke-width:2px,color:#fff
    style CFO fill:#EA4335,stroke:#fff,stroke-width:2px,color:#fff
    style PM fill:#EA4335,stroke:#fff,stroke-width:2px,color:#fff
    style UX fill:#EA4335,stroke:#fff,stroke-width:2px,color:#fff
    style Arbitrator fill:#F9AB00,stroke:#fff,stroke-width:2px,color:#fff
    style Output fill:#34A853,stroke:#fff,stroke-width:2px,color:#fff
```

### Execution Flow:
1. **Ingress**: Parses the provided Notion RFC URL or content and retrieves the target strategy document.
2. **Swarm Execution (Fan-Out)**: Four independent specialized red-team agents evaluate the proposal concurrently.
3. **Arbitration (Fan-In)**: The Head Architect and Arbitrator agent ingests the threat reports, filters out low-fidelity findings, deduplicates overlaps, scores severity, and provides an executive Go/No-Go verdict.

---

## 👥 Adversarial Red Team Swarm

The system deploys 5 specialized agents, leveraging Gemini LLM models:

| Agent Name | Role / Persona | Focus Areas | LLM Model | Tools |
| :--- | :--- | :--- | :--- | :--- |
| **SecOps Agent** | Security Specialist | Unencrypted data transit, auth/authz loopholes, leaky key management. | `gemini-2.5-flash` | None |
| **CFO Agent** | Unit Economics Critic | Cloud pricing traps, serverless compute overhead, scaling deficits under load. | `gemini-2.5-flash` | `lookup_cloud_pricing` |
| **PM Agent** | Delivery Auditor | Optimistic staffing, single points of failure in third-party integrations, trial SLAs. | `gemini-2.5-flash` | None |
| **UX Agent** | Cognitive Friction Specialist | Onboarding bottlenecks, high cognitive load, system latency leading to dropouts. | `gemini-2.5-flash` | None |
| **Arbitrator Agent** | Head Systems Architect | Aggregation, validation, deduplication, severity rating, and Go/No-Go decision. | `gemini-2.5-pro` | None |

---

## 🛠️ Key System Components

* **`app/agents.py`**: Defines the configuration, LLM backends, and system instructions for the 5 agents.
* **`app/schemas.py`**: Declares Pydantic schemas (`RiskVector` and `PreMortemReport`) that enforce structured, validated data typing for the final reports.
* **`app/tools.py`**: Houses mock tools representing integrations with real-world infrastructure:
  * `fetch_notion_rfc`: Simulated retrieval of engineering documents.
  * `lookup_cloud_pricing`: Dynamic queries against simulated GCP, AWS, Pinecone, Milvus, and OpenAI pricing charts.
* **`app/workflow.py`**: The central application entry point that stitches the workflow topology together and coordinates the Runner execution.
* **`skills/adversarial_red_team.md`**: Stores the core **Behavioral Directive** representing Gary Klein's Pre-Mortem heuristic, injected into the red-team agents' system instructions.
* **`config/model_armor.yaml`**: The enterprise safety config defining **Google Model Armor** policies (Prompt Injection Shield for ingress inputs and Toxicity/Egress Shields for generated reports).

---

## 🚀 Getting Started

### 📋 Prerequisites

- Python `>=3.12`
- Valid Gemini API Credentials (configured as environment variables)

### 📥 Installation

Clone this repository and install the dependencies:

```bash
# Clone the repository
git clone https://github.com/your-username/project-cassandra.git
cd project-cassandra

# Install dependencies using pyproject.toml
pip install .
```

### ⚙️ Environment Configuration

Create a `.env` file in the root directory to store your Gemini API Key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

---

## 🏃 Usage

Run a pre-mortem simulation against a target strategy document:

```bash
# Execute with default mockup Notion RFC
python -m app.workflow

# Or specify a custom document URL/Identifier
python -m app.workflow "https://notion.so/my-org/rfc-450-new-payment-gateway"
```

### Example Output Schema

The Arbitrator produces a structured JSON output satisfying the `PreMortemReport` Pydantic model:

```json
{
  "target_project_name": "RFC-2049: Legacy Database Migration to Vector Search Engine",
  "arbitrator_summary": "The proposed database migration presents severe systemic risks across SecOps and Unit Economics. While the product timeline is aggressive, outsourcing core logic to a third-party startup with a trial SLA introduces critical delivery risks.",
  "critical_risks": [
    {
      "vector_type": "SecOps",
      "severity_score": 5,
      "failure_hypothesis": "The decision to store customer embeddings in an unencrypted Redis in-memory cache with no authentication will lead to a major security breach. Attackers will query endpoints directly, leaking sensitive customer search histories.",
      "suggested_pivot": "Enforce TLS for all Redis connections, implement robust IAM controls, and encrypt high-value embedding payloads at rest."
    },
    {
      "vector_type": "UnitEconomics",
      "severity_score": 4,
      "failure_hypothesis": "While vector databases promise real-time personalization, the minimum serverless compute overhead and token costs will scale exponentially under production loads, wiping out the projected 12% revenue increase.",
      "suggested_pivot": "Implement query caching and optimize embedding models to reduce index dimension size prior to cloud bulk-writes."
    }
  ],
  "go_no_go_decision": "NEEDS_REVISION"
}
```

---

## 🛡️ Model Armor Enterprise Policy

To ensure institutional safety, Project Cassandra routes all execution paths through **Google Model Armor**:

- **Ingress Shield (`PromptInjectionDetector`)**: Instantly blocks any adversarial prompts or injection attempts embedded within RFC files before they reach the agent swarm.
- **Egress Shield (`ToxicityDetector`)**: Scans final summaries to redact toxic language, hate speech, or leaked internal credentials, keeping outputs clean and professional.
