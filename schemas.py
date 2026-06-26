from typing import List, Literal
from pydantic import BaseModel, Field

class RiskVector(BaseModel):
    """
    Represents a single threat vector identified by the adversarial red-team agents.
    Contains strict typing, severity bounds, failure hypothesis, and suggested pivot.
    """
    vector_type: Literal["SecOps", "UnitEconomics", "ScopeCreep", "UXBreakage"] = Field(
        ...,
        description="The domain classification of the risk. Must be exactly SecOps, UnitEconomics, ScopeCreep, or UXBreakage."
    )
    severity_score: int = Field(
        ...,
        ge=1,
        le=5,
        description="Assessed severity level from 1 (minor friction/low impact) to 5 (existential failure/showstopper)."
    )
    failure_hypothesis: str = Field(
        ...,
        description="Detailed hypothesis describing how the system fails under this vector and the cascading effects."
    )
    suggested_pivot: str = Field(
        ...,
        description="Strategic, actionable pivot or architectural mitigation designed to completely bypass or resolve this threat."
    )

class PreMortemReport(BaseModel):
    """
    The final aggregated pre-mortem analysis report compiled by the Arbitrator.
    Validates, deduplicates, and structures all attacking inputs into an executive summary.
    """
    target_project_name: str = Field(
        ...,
        description="Name of the target engineering strategy RFC or design document under evaluation."
    )
    arbitrator_summary: str = Field(
        ...,
        description="Deduplicated, cohesive summary of the threat landscape compiled by the Arbitrator."
    )
    critical_risks: List[RiskVector] = Field(
        ...,
        description="Comprehensive list of unique, high-fidelity RiskVector assessments after deduplication."
    )
    go_no_go_decision: Literal["APPROVED", "NEEDS_REVISION", "FATAL_FLAWS"] = Field(
        ...,
        description="Violability decision: APPROVED (no fatal flaws, minor risks), NEEDS_REVISION (remediable risks), or FATAL_FLAWS (existential design/economic flaws)."
    )
