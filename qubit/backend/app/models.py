"""Pydantic models for request/response schemas"""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class BusinessVertical(str, Enum):
    """Business verticals for supervising agents"""
    PAYMENT_INTEGRITY = "payment_integrity"
    PROVIDER_NETWORK = "provider_network"
    CLINICAL = "clinical"
    CLAIMS_APPEALS = "claims_appeals"
    EXPERIENCE_SERVICE = "experience_service"
    PRODUCT_SALES = "product_sales"


class RiskSignal(BaseModel):
    """Risk signal detected by insight agents"""
    signal_id: str
    signal_type: str
    severity: Literal["low", "medium", "high", "critical"]
    description: str
    confidence: float = Field(ge=0.0, le=1.0)
    metadata: Dict[str, Any] = {}


class FusedSignal(BaseModel):
    """Fused and prioritized signal from signal agents"""
    signal_id: str
    priority: int
    risk_score: float = Field(ge=0.0, le=1.0)
    source_signals: List[str]
    cohort_id: Optional[str] = None
    policy_checks: List[str] = []
    sla_status: Optional[str] = None
    metadata: Dict[str, Any] = {}


class RecommendedAction(BaseModel):
    """Action recommended by action agents"""
    action_id: str
    action_type: str
    channel: str
    tool: str
    content_template: str
    parameters: Dict[str, Any] = {}
    priority: int
    estimated_impact: Optional[str] = None
    metadata: Dict[str, Any] = {}


class Intervention(BaseModel):
    """Recorded intervention and outcome"""
    intervention_id: str
    scenario_id: str
    vertical: str
    timestamp: datetime
    actions_taken: List[Dict[str, Any]]
    outcome: str
    success: bool
    learning_notes: Optional[str] = None
    metadata: Dict[str, Any] = {}


class ScenarioRequest(BaseModel):
    """Request to run a scenario"""
    vertical: BusinessVertical
    scenario_text: str
    dry_run: bool = False
    metadata: Dict[str, Any] = {}


class ScenarioResult(BaseModel):
    """Result from running a scenario"""
    scenario_id: str
    vertical: str
    timestamp: datetime
    risk_signals: List[RiskSignal]
    fused_signals: List[FusedSignal]
    recommended_actions: List[RecommendedAction]
    explanation: str
    dry_run: bool
    metadata: Dict[str, Any] = {}


class AgentInfo(BaseModel):
    """Information about an agent"""
    agent_id: str
    agent_type: str
    vertical: Optional[str] = None
    description: str
    capabilities: List[str] = []


class OutcomeSummary(BaseModel):
    """Summary of intervention outcomes"""
    intervention_id: str
    vertical: str
    timestamp: datetime
    outcome: str
    success: bool

