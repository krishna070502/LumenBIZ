"""
Orchestrator - The Brain of LumenBiz.

The Orchestrator is the central intelligence layer that:
1. Parses user intent
2. Decomposes goals into tasks
3. Routes tasks to specialist agents
4. Executes tasks (parallel when possible)
5. Merges and prioritizes responses
6. Produces unified action plans
7. Detects conflicts and asks clarification
"""

import asyncio
import uuid
from typing import List, Dict, Optional, Type
from datetime import datetime

from pydantic import BaseModel

from app.llm import LLMRouter, get_llm_router, LLMUsageStats
from app.services.search_service import SearchService, get_search_service
from app.schemas.orchestration import (
    AgentId,
    BusinessGoal,
    Intent,
    AgentTask,
    AgentResponse,
    TaskPriority,
    TaskStatus,
    RoadmapStep,
    OrchestratedResponse,
    BusinessProfileContext,
)
from app.agents.base import BaseAgent
from app.agents.specialists import (
    TaxAgent,
    LegalAdvisorAgent,
    BusinessPlanningAgent,
    FinanceFundingAgent,
    MarketingAgent,
    HRHiringAgent,
    TechOpsAgent,
    ComplianceRiskAgent,
)


# =====================================================
# Intent Extraction Schema
# =====================================================

class IntentExtraction(BaseModel):
    """Schema for intent extraction from user input."""
    
    goal: str  # Will be mapped to BusinessGoal
    objectives: List[str]
    budget: Optional[float] = None
    timeline: Optional[str] = None
    industry: str
    location_country: str = "India"
    location_state: Optional[str] = None
    location_city: Optional[str] = None
    specific_questions: Optional[List[str]] = None
    clarification_needed: Optional[List[str]] = None


INTENT_EXTRACTION_PROMPT = """You are an expert at understanding business consultation requests.

Your task is to extract structured intent from user queries about starting or growing a business.

## Guidelines
1. Identify the primary goal (start, grow, optimize, exit)
2. Extract specific objectives
3. Identify budget if mentioned (in INR)
4. Note any timeline constraints
5. Determine the industry/sector
6. Extract location details (default to India)
7. List any specific questions the user has
8. Note areas that need clarification

## Examples
- "I want to start a cloud kitchen in Bangalore with 10 lakh budget" 
  → goal: start, industry: Food/Restaurant, budget: 1000000, city: Bangalore

- "How do I register a tech startup?"
  → goal: start, industry: Technology, objective: company registration

Be precise and extract ALL relevant information."""


# =====================================================
# Goal to Agent Mapping
# =====================================================

GOAL_TO_AGENTS: Dict[BusinessGoal, Dict[str, List[AgentId]]] = {
    BusinessGoal.START: {
        "critical": [AgentId.LEGAL_ADVISOR, AgentId.TAX_AGENT],
        "high": [AgentId.BUSINESS_PLANNING, AgentId.FINANCE_FUNDING],
        "medium": [AgentId.COMPLIANCE_RISK],
        "low": [AgentId.MARKETING, AgentId.HR_HIRING, AgentId.TECH_OPS],
    },
    BusinessGoal.GROW: {
        "critical": [AgentId.FINANCE_FUNDING, AgentId.MARKETING],
        "high": [AgentId.BUSINESS_PLANNING, AgentId.HR_HIRING],
        "medium": [AgentId.TECH_OPS, AgentId.COMPLIANCE_RISK],
        "low": [AgentId.TAX_AGENT],
    },
    BusinessGoal.OPTIMIZE: {
        "critical": [AgentId.TECH_OPS, AgentId.FINANCE_FUNDING],
        "high": [AgentId.BUSINESS_PLANNING],
        "medium": [AgentId.COMPLIANCE_RISK, AgentId.HR_HIRING],
        "low": [AgentId.MARKETING],
    },
    BusinessGoal.EXIT: {
        "critical": [AgentId.LEGAL_ADVISOR, AgentId.TAX_AGENT, AgentId.FINANCE_FUNDING],
        "high": [AgentId.COMPLIANCE_RISK],
        "medium": [],
        "low": [],
    },
}


class Orchestrator:
    """
    The Orchestrator coordinates all specialist agents.
    
    It's the conductor of the AI consulting firm:
    - Never gives domain advice itself
    - Delegates to specialists
    - Merges outputs into unified plans
    """

    def __init__(
        self,
        llm_router: Optional[LLMRouter] = None,
        search_service: Optional[SearchService] = None,
    ):
        self.llm = llm_router or get_llm_router()
        self.search = search_service or get_search_service()
        
        # Initialize all 8 agents
        self.agents: Dict[AgentId, BaseAgent] = {
            AgentId.TAX_AGENT: TaxAgent(self.llm, self.search),
            AgentId.LEGAL_ADVISOR: LegalAdvisorAgent(self.llm, self.search),
            AgentId.BUSINESS_PLANNING: BusinessPlanningAgent(self.llm, self.search),
            AgentId.FINANCE_FUNDING: FinanceFundingAgent(self.llm, self.search),
            AgentId.MARKETING: MarketingAgent(self.llm, self.search),
            AgentId.HR_HIRING: HRHiringAgent(self.llm, self.search),
            AgentId.TECH_OPS: TechOpsAgent(self.llm, self.search),
            AgentId.COMPLIANCE_RISK: ComplianceRiskAgent(self.llm, self.search),
        }

    async def extract_intent(
        self, 
        user_input: str,
        existing_profile: Optional[BusinessProfileContext] = None,
    ) -> Intent:
        """
        Extract structured intent from user input.
        
        Step 1 of orchestration: Understand what the user wants.
        """
        context_addition = ""
        if existing_profile:
            context_addition = f"""

## Existing Business Profile
- Country: {existing_profile.country}
- Industry: {existing_profile.industry}
- Business Type: {existing_profile.business_type}
- Goal: {existing_profile.primary_goal.value}
"""

        user_prompt = f"""User Input: "{user_input}"
{context_addition}

Extract the structured intent from this business consultation request."""

        extraction, _ = await self.llm.generate_structured(
            system_prompt=INTENT_EXTRACTION_PROMPT,
            user_prompt=user_prompt,
            response_schema=IntentExtraction,
            temperature=0.3,
        )

        # Map to Intent
        goal = BusinessGoal.START  # Default
        goal_map = {
            "start": BusinessGoal.START,
            "grow": BusinessGoal.GROW,
            "optimize": BusinessGoal.OPTIMIZE,
            "exit": BusinessGoal.EXIT,
        }
        if extraction.goal.lower() in goal_map:
            goal = goal_map[extraction.goal.lower()]

        return Intent(
            goal=goal,
            objectives=extraction.objectives,
            budget=extraction.budget,
            timeline=extraction.timeline,
            location={
                "country": extraction.location_country,
                "state": extraction.location_state,
                "city": extraction.location_city,
            },
            industry=extraction.industry,
            specific_questions=extraction.specific_questions,
            clarification_needed=extraction.clarification_needed,
        )

    def decompose_tasks(
        self,
        intent: Intent,
        profile: BusinessProfileContext,
    ) -> List[AgentTask]:
        """
        Decompose intent into specific agent tasks.
        
        Step 2 of orchestration: Break down the goal into sub-tasks.
        """
        tasks: List[AgentTask] = []
        agent_mapping = GOAL_TO_AGENTS.get(intent.goal, GOAL_TO_AGENTS[BusinessGoal.START])

        # Build context for all tasks
        base_context = {
            "goal": intent.goal.value,
            "objectives": intent.objectives,
            "budget": intent.budget,
            "timeline": intent.timeline,
            "user_questions": intent.specific_questions or [],
        }

        task_order = 0
        dependencies: Dict[str, List[str]] = {}

        # Create tasks by priority
        for priority_level, priority_enum in [
            ("critical", TaskPriority.CRITICAL),
            ("high", TaskPriority.HIGH),
            ("medium", TaskPriority.MEDIUM),
            ("low", TaskPriority.LOW),
        ]:
            agent_ids = agent_mapping.get(priority_level, [])
            
            for agent_id in agent_ids:
                # Skip agents we haven't implemented yet
                if agent_id not in self.agents:
                    continue

                task_id = f"task_{task_order}_{agent_id.value}"
                
                # Build agent-specific instruction
                instruction = self._build_task_instruction(
                    agent_id, intent, profile
                )

                task = AgentTask(
                    id=task_id,
                    agent_id=agent_id,
                    instruction=instruction,
                    context=base_context,
                    priority=priority_enum,
                    dependencies=None,  # Can add cross-agent dependencies here
                )

                tasks.append(task)
                task_order += 1

        return tasks

    def _build_task_instruction(
        self,
        agent_id: AgentId,
        intent: Intent,
        profile: BusinessProfileContext,
    ) -> str:
        """Build specific instruction for each agent type."""
        base = f"The user wants to {intent.goal.value} a {profile.business_type} business in the {profile.industry} industry"
        
        if profile.city:
            base += f" located in {profile.city}"
        if profile.state:
            base += f", {profile.state}"
        
        base += f", {profile.country}."

        if intent.budget:
            base += f" They have a budget of ₹{intent.budget:,.0f}."

        if intent.timeline:
            base += f" Timeline: {intent.timeline}."

        # Add agent-specific instructions
        agent_instructions = {
            AgentId.TAX_AGENT: """
Provide comprehensive tax guidance:
1. Recommend the optimal business structure from a tax perspective
2. List required tax registrations (GST, TAN, etc.)
3. Outline ongoing tax compliance requirements
4. Identify tax risks and optimization opportunities""",

            AgentId.LEGAL_ADVISOR: """
Provide comprehensive legal guidance:
1. Recommend the appropriate legal structure
2. Outline the step-by-step registration process
3. List all required licenses and permits
4. Identify necessary legal documents
5. Flag legal risks to address""",

            AgentId.BUSINESS_PLANNING: """
Provide strategic business planning guidance:
1. Analyze and summarize the business model
2. Define target customer segments
3. Identify revenue streams
4. Break down cost structure
5. Conduct SWOT analysis
6. Recommend pricing strategy""",

            AgentId.FINANCE_FUNDING: """
Provide financial planning guidance:
1. Recommend budget allocation
2. Estimate burn rate and runway
3. Evaluate funding options suitable for this business
4. Create basic financial projections
5. Provide cash flow management tips""",

            AgentId.MARKETING: """
Provide marketing strategy guidance:
1. Define target customer personas
2. Recommend go-to-market strategy
3. Prioritize marketing channels
4. Suggest budget allocation for marketing
5. Provide early traction strategies for first 100 customers""",

            AgentId.HR_HIRING: """
Provide HR and hiring guidance:
1. Create a hiring plan with priority roles
2. Advise on employment types (full-time vs contractor)
3. Provide compensation benchmarks for key roles
4. List essential HR policies to create
5. Outline labor law compliance requirements""",

            AgentId.TECH_OPS: """
Provide technology and operations guidance:
1. Recommend essential tools and software by category
2. Suggest technology stack if applicable
3. Identify processes to automate
4. Design key operational workflows
5. Estimate tool costs""",

            AgentId.COMPLIANCE_RISK: """
Provide compliance and risk guidance:
1. Identify applicable regulatory requirements
2. Create a compliance checklist
3. Outline data protection requirements
4. Assess key risks with severity
5. Recommend mitigation strategies
6. Suggest insurance coverage""",
        }

        specific = agent_instructions.get(agent_id, "Provide your expert advice.")

        # Add user's specific questions if any
        questions_section = ""
        if intent.specific_questions:
            questions_section = "\n\nThe user specifically asked:\n" + "\n".join(
                f"- {q}" for q in intent.specific_questions
            )

        return f"{base}\n{specific}{questions_section}"

    async def execute_tasks(
        self,
        tasks: List[AgentTask],
        profile: BusinessProfileContext,
    ) -> List[AgentResponse]:
        """
        Execute agent tasks, respecting dependencies.
        
        Step 3 of orchestration: Run agents in parallel where possible.
        """
        responses: List[AgentResponse] = []
        
        # Group tasks by priority for execution order
        priority_groups = {
            TaskPriority.CRITICAL: [],
            TaskPriority.HIGH: [],
            TaskPriority.MEDIUM: [],
            TaskPriority.LOW: [],
        }

        for task in tasks:
            priority_groups[task.priority].append(task)

        # Execute by priority level
        for priority in [TaskPriority.CRITICAL, TaskPriority.HIGH, TaskPriority.MEDIUM, TaskPriority.LOW]:
            group_tasks = priority_groups[priority]
            
            if not group_tasks:
                continue

            # Search for citations if legal/compliance agents
            citations_context = None
            if any(t.agent_id in [AgentId.LEGAL_ADVISOR, AgentId.TAX_AGENT, AgentId.COMPLIANCE_RISK] 
                   for t in group_tasks):
                # Get relevant search results
                search_query = f"{profile.business_type} {profile.industry} business registration India"
                search_results = await self.search.search_compliance(search_query)
                citations_context = self.search.build_citations_prompt(search_results)

            # Execute tasks in parallel within priority group
            coroutines = [
                self._execute_single_task(task, profile, citations_context)
                for task in group_tasks
            ]
            
            group_responses = await asyncio.gather(*coroutines, return_exceptions=True)
            
            for task, result in zip(group_tasks, group_responses):
                if isinstance(result, Exception):
                    responses.append(AgentResponse(
                        agent_id=task.agent_id,
                        agent_name=self.agents[task.agent_id].agent_name if task.agent_id in self.agents else task.agent_id.value,
                        task_id=task.id,
                        status=TaskStatus.ERROR,
                        data={"error": str(result)},
                        confidence=0.0,
                        warnings=[f"Task failed: {str(result)}"],
                    ))
                else:
                    responses.append(result)

            # Check if critical tasks failed
            critical_failures = [
                r for r in responses 
                if r.status == TaskStatus.ERROR and r.agent_id in [AgentId.LEGAL_ADVISOR, AgentId.TAX_AGENT]
            ]
            
            if critical_failures and priority == TaskPriority.CRITICAL:
                # Log warning but continue with remaining agents
                pass

        return responses

    async def _execute_single_task(
        self,
        task: AgentTask,
        profile: BusinessProfileContext,
        citations_context: Optional[str] = None,
    ) -> AgentResponse:
        """Execute a single agent task."""
        agent = self.agents.get(task.agent_id)
        
        if not agent:
            return AgentResponse(
                agent_id=task.agent_id,
                agent_name=task.agent_id.value,
                task_id=task.id,
                status=TaskStatus.SKIPPED,
                data={"reason": "Agent not implemented"},
                confidence=0.0,
            )

        return await agent.execute(task, profile, citations_context)

    def merge_responses(
        self,
        responses: List[AgentResponse],
        intent: Intent,
    ) -> OrchestratedResponse:
        """
        Merge all agent responses into a unified output.
        
        Step 4 of orchestration: Combine, resolve conflicts, build roadmap.
        """
        session_id = str(uuid.uuid4())
        
        # Build roadmap from successful responses
        roadmap: List[RoadmapStep] = []
        step_order = 1
        
        # Process in logical order: Legal → Tax → Finance → Business → Others
        processing_order = [
            AgentId.LEGAL_ADVISOR,
            AgentId.TAX_AGENT,
            AgentId.COMPLIANCE_RISK,
            AgentId.FINANCE_FUNDING,
            AgentId.BUSINESS_PLANNING,
            AgentId.MARKETING,
            AgentId.HR_HIRING,
            AgentId.TECH_OPS,
        ]

        for agent_id in processing_order:
            response = next((r for r in responses if r.agent_id == agent_id and r.status == TaskStatus.SUCCESS), None)
            
            if not response:
                continue

            # Extract steps from response
            steps = response.next_steps or []
            
            for step_title in steps[:3]:  # Limit to 3 steps per agent
                roadmap.append(RoadmapStep(
                    order=step_order,
                    category=response.agent_name,
                    title=step_title if isinstance(step_title, str) else str(step_title),
                    description="",  # Can be enhanced
                    responsible_agent=agent_id,
                    priority=TaskPriority.HIGH if agent_id in [AgentId.LEGAL_ADVISOR, AgentId.TAX_AGENT] else TaskPriority.MEDIUM,
                ))
                step_order += 1

        # Collect all disclaimers
        all_disclaimers: List[str] = []
        for r in responses:
            if r.disclaimers:
                all_disclaimers.extend(r.disclaimers)
        
        # Remove duplicates
        all_disclaimers = list(set(all_disclaimers))

        # Build next actions (immediate priorities)
        next_actions: List[str] = []
        for r in responses:
            if r.status == TaskStatus.SUCCESS and r.next_steps:
                next_actions.extend(r.next_steps[:2])
        
        next_actions = next_actions[:5]  # Top 5 actions

        # Calculate overall confidence
        successful_responses = [r for r in responses if r.status == TaskStatus.SUCCESS]
        if successful_responses:
            # Weight critical agents higher
            weights = {
                AgentId.LEGAL_ADVISOR: 1.5,
                AgentId.TAX_AGENT: 1.5,
                AgentId.COMPLIANCE_RISK: 1.2,
                AgentId.FINANCE_FUNDING: 1.0,
                AgentId.BUSINESS_PLANNING: 1.0,
                AgentId.MARKETING: 0.8,
                AgentId.HR_HIRING: 0.8,
                AgentId.TECH_OPS: 0.8,
            }

            weighted_sum = sum(
                r.confidence * weights.get(r.agent_id, 1.0) 
                for r in successful_responses
            )
            total_weight = sum(
                weights.get(r.agent_id, 1.0) 
                for r in successful_responses
            )
            overall_confidence = weighted_sum / total_weight if total_weight > 0 else 0.5
        else:
            overall_confidence = 0.3

        # Identify low-confidence areas
        low_confidence_areas = [
            f"{r.agent_name}: {r.confidence:.0%} confidence"
            for r in responses
            if r.confidence < 0.7 and r.status == TaskStatus.SUCCESS
        ]

        # Calculate totals
        total_tokens = sum(r.tokens_used for r in responses)
        total_cost = sum(r.cost_estimate for r in responses)

        # Build summary
        summary = self._build_summary(responses, intent)

        return OrchestratedResponse(
            session_id=session_id,
            summary=summary,
            roadmap=roadmap,
            agent_responses=responses,
            next_actions=next_actions,
            disclaimers=all_disclaimers if all_disclaimers else [
                "This is AI-generated guidance. Please consult licensed professionals before making legal or financial decisions."
            ],
            follow_up_questions=intent.clarification_needed,
            overall_confidence=overall_confidence,
            low_confidence_areas=low_confidence_areas if low_confidence_areas else None,
            total_tokens_used=total_tokens,
            total_cost_estimate=total_cost,
        )

    def _build_summary(self, responses: List[AgentResponse], intent: Intent) -> str:
        """Build an executive summary of the orchestrated response."""
        successful = [r for r in responses if r.status == TaskStatus.SUCCESS]
        
        if not successful:
            return "Unable to generate recommendations. Please try with more specific information."

        parts = [f"Based on your goal to **{intent.goal.value}** a business"]
        
        if intent.industry:
            parts[0] += f" in the **{intent.industry}** industry"

        parts.append(", here's your personalized roadmap:\n")

        # Add key highlights from each agent
        for r in successful[:4]:  # Top 4 agents
            data = r.data
            if r.agent_id == AgentId.LEGAL_ADVISOR and "recommended_entity_type" in data:
                parts.append(f"- **Legal**: Recommended structure is **{data['recommended_entity_type']}**")
            elif r.agent_id == AgentId.TAX_AGENT and "business_structure_recommendation" in data:
                rec = data["business_structure_recommendation"]
                if len(rec) > 100:
                    rec = rec[:100] + "..."
                parts.append(f"- **Tax**: {rec}")
            elif r.agent_id == AgentId.FINANCE_FUNDING and "initial_investment_required" in data:
                parts.append(f"- **Finance**: Initial investment needed: {data['initial_investment_required']}")

        return "\n".join(parts)

    async def orchestrate(
        self,
        user_input: str,
        profile: BusinessProfileContext,
    ) -> OrchestratedResponse:
        """
        Main orchestration method.
        
        Full flow:
        1. Extract intent
        2. Decompose into tasks
        3. Execute agents
        4. Merge responses
        
        Returns a unified, actionable business plan.
        """
        # Step 1: Extract intent
        intent = await self.extract_intent(user_input, profile)

        # Step 2: Decompose into tasks
        tasks = self.decompose_tasks(intent, profile)

        # Step 3: Execute agents
        responses = await self.execute_tasks(tasks, profile)

        # Step 4: Merge and return
        return self.merge_responses(responses, intent)

    async def consult_stream(
        self,
        query: str,
        context: dict,
    ):
        """
        Streaming version of orchestrate().
        
        Yields events as orchestration progresses for SSE streaming.
        
        Event types:
        - intent: Intent extraction complete
        - agents_selected: Agents chosen for this query
        - tasks: Task breakdown created
        - agent_start: Specific agent started working
        - agent_progress: Partial update from agent
        - agent_complete: Agent finished with full response
        - agent_error: Agent encountered an error
        - roadmap: Priority-sorted action plan
        - summary: Human-readable summary
        - complete: Full orchestrated response
        """
        # Build profile from context
        profile = BusinessProfileContext(
            country=context.get("country", "India"),
            state=context.get("state"),
            city=context.get("city"),
            business_idea=context.get("business_idea") or query,
            business_type=context.get("business_type", "General"),
            industry=context.get("industry", "General"),
            founders=context.get("founders", 1),
            employees=context.get("employees", 0),
            budget=context.get("budget"),
            primary_goal=BusinessGoal.START,
            existing_registrations=context.get("existing_registrations", []),
            challenges=context.get("challenges", []),
        )
        
        # Map goal string to enum
        goal_str = context.get("primary_goal", "start")
        goal_map = {
            "start": BusinessGoal.START,
            "grow": BusinessGoal.GROW,
            "optimize": BusinessGoal.OPTIMIZE,
            "exit": BusinessGoal.EXIT,
        }
        profile.primary_goal = goal_map.get(goal_str, BusinessGoal.START)
        
        # Step 1: Extract intent
        yield {"type": "status", "data": {"step": "intent", "message": "Understanding your request..."}}
        
        try:
            intent = await self.extract_intent(query, profile)
            yield {
                "type": "intent",
                "data": {
                    "goal": intent.goal.value,
                    "objectives": intent.objectives,
                    "budget": intent.budget,
                    "timeline": intent.timeline,
                    "industry": intent.industry,
                    "location": f"{intent.location_city or ''}, {intent.location_state or ''}, {intent.location_country}".strip(", "),
                },
            }
        except Exception as e:
            yield {"type": "error", "data": {"step": "intent", "error": str(e)}}
            return

        # Step 2: Select agents
        agents = self.map_goal_to_agents(intent.goal)
        yield {
            "type": "agents_selected",
            "data": {
                "agents": [a.value for a in agents],
                "count": len(agents),
            },
        }

        # Step 3: Decompose into tasks
        tasks = self.decompose_tasks(intent, profile)
        yield {
            "type": "tasks",
            "data": {
                "tasks": [
                    {
                        "agent": t.agent.value,
                        "priority": t.priority.value,
                        "instruction": t.instruction[:100] + "..." if len(t.instruction) > 100 else t.instruction,
                    }
                    for t in tasks
                ],
            },
        }

        # Step 4: Execute agents with streaming updates
        responses: List[AgentResponse] = []
        
        for task in tasks:
            agent_id = task.agent
            agent = self.agents.get(agent_id)
            
            if not agent:
                continue
            
            # Emit agent start
            yield {
                "type": "agent_start",
                "data": {
                    "agent": agent_id.value,
                    "agent_name": agent.agent_name,
                    "task": task.instruction[:100] + "..." if len(task.instruction) > 100 else task.instruction,
                },
            }
            
            try:
                # Execute agent
                response = await agent.execute(
                    context=profile.model_dump(),
                    task=task.instruction,
                )
                responses.append(response)
                
                # Emit agent complete
                yield {
                    "type": "agent_complete",
                    "data": {
                        "agent": agent_id.value,
                        "agent_name": response.agent_name,
                        "status": response.status.value,
                        "confidence": response.confidence,
                        "next_steps": response.next_steps[:3] if response.next_steps else [],
                        "warnings": response.warnings[:2] if response.warnings else [],
                        "tokens_used": response.tokens_used,
                    },
                }
            except Exception as e:
                yield {
                    "type": "agent_error",
                    "data": {
                        "agent": agent_id.value,
                        "error": str(e),
                    },
                }

        # Step 5: Build roadmap
        roadmap = self.build_roadmap(responses, intent)
        yield {
            "type": "roadmap",
            "data": {
                "steps": [
                    {
                        "order": step.order,
                        "category": step.category,
                        "title": step.title,
                        "description": step.description,
                        "priority": step.priority.value,
                        "estimated_time": step.estimated_time,
                    }
                    for step in roadmap[:10]  # Top 10 steps
                ],
            },
        }

        # Step 6: Generate summary
        summary = self.generate_summary(responses, intent)
        yield {
            "type": "summary",
            "data": {"text": summary},
        }

        # Step 7: Complete response
        merged = self.merge_responses(responses, intent)
        yield {
            "type": "complete",
            "data": {
                "session_id": merged.session_id,
                "overall_confidence": merged.overall_confidence,
                "total_tokens_used": merged.total_tokens_used,
                "total_cost_estimate": merged.total_cost_estimate,
                "disclaimers": merged.disclaimers[:2],
                "agents_count": len([r for r in responses if r.status == TaskStatus.SUCCESS]),
            },
        }


# Singleton instance
_orchestrator_instance: Optional[Orchestrator] = None


def get_orchestrator() -> Orchestrator:
    """Get the singleton orchestrator instance."""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = Orchestrator()
    return _orchestrator_instance

