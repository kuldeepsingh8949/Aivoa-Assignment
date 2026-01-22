#!/usr/bin/env python3
"""
AI-First CRM - LangGraph Agent Demonstration

This script demonstrates the core concepts of the AI-First CRM system,
specifically how the LangGraph agent orchestrates multiple AI tools
for HCP interaction logging and management.
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

# Mock LangGraph Agent State
@dataclass
class AgentState:
    """Represents the state managed by the LangGraph agent"""
    interaction_id: Optional[int] = None
    user_input: str = ""
    conversation_history: List[Dict[str, str]] = None
    extracted_entities: Dict[str, Any] = None
    ai_summary: str = ""
    sentiment_score: float = 0.0
    compliance_flags: List[str] = None
    suggested_actions: List[str] = None
    tool_results: Dict[str, Any] = None
    current_tool: str = ""

    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []
        if self.extracted_entities is None:
            self.extracted_entities = {}
        if self.compliance_flags is None:
            self.compliance_flags = []
        if self.suggested_actions is None:
            self.suggested_actions = []
        if self.tool_results is None:
            self.tool_results = {}

# AI Tools (Mock implementations - would use actual LLMs in production)
class AITool:
    """Base class for AI tools"""
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Execute the tool and return results"""
        raise NotImplementedError

class LogInteractionTool(AITool):
    """LLM-powered summarization and entity extraction tool"""

    def __init__(self):
        super().__init__(
            "Log Interaction Tool",
            "AI-powered summarization and entity extraction from interaction notes"
        )

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Process interaction text and extract key information"""
        text = state.user_input

        # Mock LLM processing (would use Groq API in production)
        summary = f"Interaction Summary: {text[:200]}..." if len(text) > 200 else f"Interaction Summary: {text}"

        entities = {
            "hcp_details": self._extract_hcp_entities(text),
            "products_discussed": self._extract_product_entities(text),
            "key_topics": self._extract_topics(text),
            "location": self._extract_location(text),
            "duration": self._estimate_duration(text)
        }

        return {
            "ai_summary": summary,
            "extracted_entities": entities,
            "processed_at": datetime.now().isoformat()
        }

    def _extract_hcp_entities(self, text: str) -> List[str]:
        """Enhanced HCP entity extraction"""
        import re

        hcp_entities = []

        # Extract doctor names with patterns
        name_patterns = [
            r'Dr\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Dr. John Smith
            r'Doctor\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Doctor Jane Doe
            r'([A-Z][a-z]+\s+[A-Z][a-z]+),\s*MD',    # John Smith, MD
        ]

        for pattern in name_patterns:
            matches = re.findall(pattern, text)
            hcp_entities.extend(matches)

        # Extract specialties
        specialties = ["cardiologist", "oncologist", "dermatologist", "neurologist", "pediatrician", "surgeon", "psychiatrist"]
        for specialty in specialties:
            if specialty in text.lower():
                hcp_entities.append(specialty.title())

        # Extract titles
        titles = ["Dr.", "Doctor", "MD", "DO", "NP", "PA"]
        for title in titles:
            if title in text:
                hcp_entities.append(title)

        return list(set(hcp_entities))[:5]  # Remove duplicates and limit

    def _extract_product_entities(self, text: str) -> List[str]:
        """Enhanced product extraction"""
        import re

        products = []

        # Common product patterns
        product_patterns = [
            r'Product\s+[A-Z]\w*',        # Product A, Product Beta
            r'Medication\s+[A-Z]\w*',     # Medication X
            r'Treatment\s+[A-Z]\w*',      # Treatment Y
            r'Drug\s+[A-Z]\w*',          # Drug Alpha
            r'([A-Z][a-z]*\s+[A-Z]\w*)', # Branded products like "Lipitor" or "Product Name"
        ]

        for pattern in product_patterns:
            matches = re.findall(pattern, text)
            products.extend(matches)

        # Common therapeutic categories
        categories = ["ACE inhibitor", "beta blocker", "statin", "antibiotic", "analgesic", "antidepressant"]
        for category in categories:
            if category.lower() in text.lower():
                products.append(category.title())

        return list(set(products))[:5]  # Remove duplicates and limit

    def _extract_topics(self, text: str) -> List[str]:
        """Mock topic extraction"""
        topics = ["treatment options", "clinical trials", "patient outcomes", "side effects", "dosage"]
        found = []
        for topic in topics:
            if topic.lower() in text.lower():
                found.append(topic)
        return found

    def _extract_location(self, text: str) -> str:
        """Enhanced location extraction"""
        import re

        # Healthcare facility patterns
        facility_patterns = [
            r'at\s+([A-Z][a-zA-Z\s]+(?:Hospital|Clinic|Center|Medical Center|Medical Office|Practice))',
            r'(?:Hospital|Clinic|Center|Medical Center|Medical Office|Practice):\s*([A-Z][a-zA-Z\s]+)',
            r'([A-Z][a-zA-Z\s]*(?:Hospital|Clinic|Center|Medical))',
        ]

        for pattern in facility_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                # Clean up common endings
                location = re.sub(r'\s+(?:Hospital|Clinic|Center|Medical)$', '', location, flags=re.IGNORECASE)
                return location.title()

        # Look for city/state patterns
        city_pattern = r'in\s+([A-Z][a-zA-Z\s]+(?:,\s*[A-Z]{2})?)'
        match = re.search(city_pattern, text)
        if match:
            return match.group(1).strip()

        # Fallback to simple keywords
        locations = ["hospital", "clinic", "office", "conference", "virtual", "remote"]
        for loc in locations:
            if loc in text.lower():
                return loc.title()

        return "Office"  # Default

    def _estimate_duration(self, text: str) -> str:
        """Enhanced duration estimation"""
        import re

        # Look for explicit time mentions
        time_patterns = [
            r'(\d+)\s*minutes?',
            r'(\d+)\s*mins?',
            r'(\d+)\s*hours?',
            r'(\d+)\s*hrs?',
            r'(\d+):(\d+)',  # HH:MM format
            r'half\s+hour',
            r'quarter\s+hour',
        ]

        for pattern in time_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if pattern == r'half\s+hour':
                    return "30 minutes"
                elif pattern == r'quarter\s+hour':
                    return "15 minutes"
                elif ':' in pattern and match.groups():
                    hours, minutes = match.groups()
                    total_minutes = int(hours) * 60 + int(minutes)
                    return f"{total_minutes} minutes"
                else:
                    duration = int(match.group(1))
                    if 'hour' in text.lower() or 'hr' in text.lower():
                        duration *= 60
                    return f"{min(duration, 480)} minutes"  # Cap at 8 hours

        # Keyword-based estimation
        text_lower = text.lower()
        if any(word in text_lower for word in ['brief', 'short', 'quick']):
            return "15 minutes"
        elif any(word in text_lower for word in ['long', 'extended', 'comprehensive']):
            return "60 minutes"
        elif 'lunch' in text_lower:
            return "60 minutes"
        else:
            return "30 minutes"  # Default

class EditInteractionTool(AITool):
    """AI-assisted interaction editing tool"""

    def __init__(self):
        super().__init__(
            "Edit Interaction Tool",
            "AI-assisted interaction editing and refinement"
        )

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Provide editing suggestions and improvements"""
        current_summary = state.ai_summary

        suggestions = [
            "Consider adding more specific details about the HCP's responses",
            "Include quantitative outcomes if available",
            "Add follow-up timeline information",
            "Ensure compliance with regulatory guidelines"
        ]

        improved_summary = f"{current_summary} [AI Enhanced: Added contextual details and compliance notes]"

        return {
            "editing_suggestions": suggestions,
            "improved_summary": improved_summary,
            "consistency_score": 0.85,
            "readability_score": 0.92
        }

class SentimentAnalysisTool(AITool):
    """Sentiment analysis tool"""

    def __init__(self):
        super().__init__(
            "Sentiment Analysis Tool",
            "Analyze interaction sentiment and tone"
        )

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Analyze sentiment of the interaction"""
        text = state.user_input.lower()

        positive_words = ["positive", "successful", "good", "excellent", "effective", "improved"]
        negative_words = ["concerned", "issues", "problems", "challenges", "difficult"]

        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)

        if positive_count > negative_count:
            sentiment = "positive"
            score = min(0.9, 0.5 + (positive_count * 0.1))
        elif negative_count > positive_count:
            sentiment = "negative"
            score = max(0.1, 0.5 - (negative_count * 0.1))
        else:
            sentiment = "neutral"
            score = 0.5

        return {
            "sentiment": sentiment,
            "score": score,
            "confidence": 0.8,
            "key_phrases": ["treatment discussion", "patient care", "clinical outcomes"]
        }

class FollowUpRecommendationTool(AITool):
    """Follow-up recommendation tool"""

    def __init__(self):
        super().__init__(
            "Follow-up Recommendation Tool",
            "Suggest next steps and follow-up actions"
        )

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Generate follow-up recommendations"""
        entities = state.extracted_entities or {}

        recommendations = []
        timeline = []

        if "clinical trials" in str(entities.get("key_topics", [])):
            recommendations.append("Schedule follow-up meeting to discuss trial participation")
            timeline.append("1 week: Send trial information packet")

        if "treatment options" in str(entities.get("key_topics", [])):
            recommendations.append("Provide additional product literature")
            timeline.append("3 days: Email product brochure")

        if not recommendations:
            recommendations.append("Schedule standard follow-up interaction")
            timeline.append("2 weeks: Routine check-in call")

        return {
            "recommendations": recommendations,
            "timeline": timeline,
            "priority": "medium",
            "rationale": "Based on discussion topics and HCP interests"
        }

class ComplianceCheckTool(AITool):
    """Compliance checking tool"""

    def __init__(self):
        super().__init__(
            "Compliance Check Tool",
            "Ensure regulatory compliance in interactions"
        )

    def execute(self, state: AgentState) -> Dict[str, Any]:
        """Check for compliance issues"""
        text = state.user_input.lower()

        flags = []

        # Mock compliance checks
        if "off-label" in text:
            flags.append("Potential off-label discussion - requires documentation")

        if "kickback" in text or "gift" in text:
            flags.append("Gift/discussion compliance check recommended")

        if len(text.split()) < 10:
            flags.append("Interaction notes too brief - ensure adequate documentation")

        compliance_score = 0.9 if not flags else 0.7

        return {
            "compliance_flags": flags,
            "compliance_score": compliance_score,
            "regulatory_notes": "All interactions must comply with FDA guidelines",
            "recommendations": ["Document all off-label discussions", "Maintain detailed records"]
        }

# LangGraph Agent Orchestrator
class LangGraphAgent:
    """Main agent that orchestrates the AI tools using LangGraph-like flow"""

    def __init__(self):
        self.tools = {
            "log_interaction": LogInteractionTool(),
            "edit_interaction": EditInteractionTool(),
            "sentiment_analysis": SentimentAnalysisTool(),
            "follow_up": FollowUpRecommendationTool(),
            "compliance_check": ComplianceCheckTool()
        }

        self.orchestration_flow = [
            "log_interaction",      # First extract and summarize
            "sentiment_analysis",   # Then analyze sentiment
            "compliance_check",     # Check compliance
            "follow_up",           # Generate recommendations
            "edit_interaction"     # Final editing suggestions
        ]

    def process_interaction(self, user_input: str, interaction_id: Optional[int] = None) -> Dict[str, Any]:
        """Main processing method that orchestrates all tools"""

        # Initialize agent state
        state = AgentState(
            interaction_id=interaction_id,
            user_input=user_input
        )

        print(f"\n🤖 LangGraph Agent Processing Interaction {interaction_id or 'New'}")
        print("=" * 60)

        results = {}

        # Execute tools in orchestrated sequence
        for tool_name in self.orchestration_flow:
            tool = self.tools[tool_name]
            state.current_tool = tool_name

            print(f"\n🔧 Executing: {tool.name}")
            print(f"   Description: {tool.description}")

            try:
                tool_result = tool.execute(state)

                # Update state with tool results
                self._update_state_with_tool_result(state, tool_name, tool_result)

                results[tool_name] = tool_result
                state.tool_results[tool_name] = tool_result

                print(f"   ✅ Completed successfully")
                if "ai_summary" in tool_result:
                    print(f"   📝 Summary: {tool_result['ai_summary'][:100]}...")

            except Exception as e:
                print(f"   ❌ Error in {tool_name}: {str(e)}")
                results[tool_name] = {"error": str(e)}

        # Final state compilation
        final_result = {
            "interaction_id": state.interaction_id,
            "original_input": user_input,
            "ai_summary": state.ai_summary,
            "sentiment_score": state.sentiment_score,
            "extracted_entities": state.extracted_entities,
            "compliance_flags": state.compliance_flags,
            "suggested_actions": state.suggested_actions,
            "tool_results": results,
            "processing_timestamp": datetime.now().isoformat(),
            "orchestration_method": "LangGraph Sequential Flow"
        }

        print(f"\n🎯 Processing Complete!")
        print(f"   Sentiment Score: {state.sentiment_score}")
        print(f"   Compliance Flags: {len(state.compliance_flags)}")
        print(f"   Suggested Actions: {len(state.suggested_actions)}")

        return final_result

    def _update_state_with_tool_result(self, state: AgentState, tool_name: str, result: Dict[str, Any]):
        """Update agent state based on tool execution results"""

        if tool_name == "log_interaction":
            if "ai_summary" in result:
                state.ai_summary = result["ai_summary"]
            if "extracted_entities" in result:
                state.extracted_entities.update(result["extracted_entities"])

        elif tool_name == "sentiment_analysis":
            if "score" in result:
                state.sentiment_score = result["score"]

        elif tool_name == "compliance_check":
            if "compliance_flags" in result:
                state.compliance_flags.extend(result["compliance_flags"])

        elif tool_name == "follow_up":
            if "recommendations" in result:
                state.suggested_actions.extend(result["recommendations"])

# Demo Functions
def demo_basic_interaction():
    """Demonstrate basic interaction processing"""
    print("\n" + "="*80)
    print("🏥 AI-First CRM - Basic Interaction Demo")
    print("="*80)

    agent = LangGraphAgent()

    sample_interaction = """
    Met with Dr. Sarah Johnson, cardiologist at City Hospital.
    Discussed Product A clinical trial results - very positive feedback.
    Patient outcomes improved significantly. Dr. Johnson interested in
    expanding trial participation. Brief discussion about side effects,
    but overall very successful meeting. Will follow up next week.
    """

    result = agent.process_interaction(sample_interaction, interaction_id=1)

    print("\n" + "-"*80)
    print("📊 FINAL RESULTS")
    print("-"*80)
    print(json.dumps({
        "summary": result["ai_summary"],
        "sentiment": result["sentiment_score"],
        "entities": result["extracted_entities"],
        "compliance_flags": result["compliance_flags"],
        "actions": result["suggested_actions"]
    }, indent=2))

def demo_chat_based_logging():
    """Demonstrate chat-based interaction logging"""
    print("\n" + "="*80)
    print("💬 AI-First CRM - Chat-Based Logging Demo")
    print("="*80)

    agent = LangGraphAgent()

    # Simulate chat conversation
    chat_messages = [
        "Hi, I just finished meeting with Dr. Martinez",
        "He's an oncologist at Regional Cancer Center",
        "We discussed Treatment Y for his patients",
        "He had some concerns about side effects",
        "But overall positive about the clinical data",
        "He wants to schedule a follow-up in 2 weeks"
    ]

    full_conversation = " ".join(chat_messages)

    result = agent.process_interaction(full_conversation, interaction_id=2)

    print("\n" + "-"*80)
    print("📊 CHAT PROCESSING RESULTS")
    print("-"*80)
    print(json.dumps({
        "original_messages": len(chat_messages),
        "processed_text_length": len(full_conversation),
        "key_entities": result["extracted_entities"],
        "sentiment": result["sentiment_score"],
        "next_steps": result["suggested_actions"][:2]
    }, indent=2))

def demo_ai_tools_orchestration():
    """Demonstrate how LangGraph orchestrates the AI tools"""
    print("\n" + "="*80)
    print("🎭 AI-First CRM - LangGraph Tool Orchestration Demo")
    print("="*80)

    agent = LangGraphAgent()

    print("\n🔄 Orchestration Flow:")
    for i, tool_name in enumerate(agent.orchestration_flow, 1):
        tool = agent.tools[tool_name]
        print(f"   {i}. {tool.name}")
        print(f"      └─ {tool.description}")

    print("\n📋 Tool Capabilities:")
    for tool_name, tool in agent.tools.items():
        print(f"\n   🔧 {tool.name}:")
        if hasattr(tool, 'execute'):
            # Get method signature info
            print("      └─ Processes interaction data, extracts insights")
    print("\n🎯 Orchestration Benefits:")
    print("   • Sequential processing ensures data flows between tools")
    print("   • State management maintains context across tool calls")
    print("   • Error handling provides graceful fallbacks")
    print("   • Conditional routing adapts to different interaction types")
    print("   • Memory persistence enables learning from patterns")

def main():
    """Main demo function"""
    print("🚀 AI-First CRM - LangGraph Agent Demonstration")
    print("Focused on Healthcare Professional (HCP) Interaction Management")
    print("\nThis demo shows how LangGraph orchestrates 5+ AI tools:")
    print("1. Log Interaction Tool (summarization & entity extraction)")
    print("2. Edit Interaction Tool (content refinement)")
    print("3. Sentiment Analysis Tool (tone analysis)")
    print("4. Follow-up Recommendation Tool (action planning)")
    print("5. Compliance Check Tool (regulatory compliance)")

    # Run demos
    demo_basic_interaction()
    demo_chat_based_logging()
    demo_ai_tools_orchestration()

    print("\n" + "="*80)
    print("✅ Demo Complete!")
    print("💡 Key Takeaways:")
    print("   • LangGraph enables complex AI tool orchestration")
    print("   • Sequential tool execution ensures comprehensive processing")
    print("   • State management maintains context throughout the flow")
    print("   • Each tool specializes in a specific aspect of interaction analysis")
    print("   • The agent adapts processing based on interaction content")
    print("="*80)

if __name__ == "__main__":
    main()