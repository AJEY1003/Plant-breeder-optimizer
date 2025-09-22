"""
Knowledge base manager for breeding technique guidance and information.
Provides access to step-by-step guides, resource requirements, and success rate data.
"""

import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class TechniqueGuide:
    """Structured representation of a breeding technique guide."""
    name: str
    description: str
    difficulty_level: str
    success_rate: float
    time_to_results: str
    best_for: List[str]
    step_by_step_guide: List[str]
    resources_needed: List[str]
    space_requirements: Dict[str, Any]
    timing_considerations: List[str]
    success_factors: List[str]
    common_mistakes: List[str]
    expected_outcomes: Dict[str, str]

@dataclass
class ResourceRequirements:
    """Resource requirements for breeding techniques."""
    basic_tools: Dict[str, List[str]]
    growing_supplies: Dict[str, List[str]]
    specialized_materials: Dict[str, List[str]]

class KnowledgeBaseManager:
    """Manages access to breeding technique knowledge base."""
    
    def __init__(self, knowledge_base_path: str = "config/breeding_knowledge_base.json"):
        self.knowledge_base_path = knowledge_base_path
        self._knowledge_base = None
    
    def load_knowledge_base(self) -> Dict[str, Any]:
        """Load the breeding knowledge base from JSON file."""
        if self._knowledge_base is None:
            if not os.path.exists(self.knowledge_base_path):
                raise FileNotFoundError(f"Knowledge base file not found: {self.knowledge_base_path}")
            
            try:
                with open(self.knowledge_base_path, 'r') as f:
                    self._knowledge_base = json.load(f)
                logger.info(f"Successfully loaded knowledge base from {self.knowledge_base_path}")
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON in knowledge base file: {e}")
            except Exception as e:
                raise RuntimeError(f"Error loading knowledge base: {e}")
        
        return self._knowledge_base
    
    def get_technique_guide(self, technique: str) -> Optional[TechniqueGuide]:
        """Get detailed guide for a specific breeding technique."""
        knowledge_base = self.load_knowledge_base()
        
        techniques = knowledge_base.get("breeding_techniques", {})
        if technique not in techniques:
            logger.warning(f"Technique '{technique}' not found in knowledge base")
            return None
        
        technique_data = techniques[technique]
        
        return TechniqueGuide(
            name=technique_data.get("name", technique),
            description=technique_data.get("description", ""),
            difficulty_level=technique_data.get("difficulty_level", "unknown"),
            success_rate=technique_data.get("success_rate", 0.0),
            time_to_results=technique_data.get("time_to_results", "unknown"),
            best_for=technique_data.get("best_for", []),
            step_by_step_guide=technique_data.get("step_by_step_guide", []),
            resources_needed=technique_data.get("resources_needed", []),
            space_requirements=technique_data.get("space_requirements", {}),
            timing_considerations=technique_data.get("timing_considerations", []),
            success_factors=technique_data.get("success_factors", []),
            common_mistakes=technique_data.get("common_mistakes", []),
            expected_outcomes=technique_data.get("expected_outcomes", {})
        )
    
    def get_available_techniques(self) -> List[str]:
        """Get list of all available breeding techniques."""
        knowledge_base = self.load_knowledge_base()
        return list(knowledge_base.get("breeding_techniques", {}).keys())
    
    def get_resource_requirements(self, technique: str = None) -> Dict[str, Any]:
        """Get resource requirements, optionally filtered by technique."""
        knowledge_base = self.load_knowledge_base()
        resources = knowledge_base.get("resource_specifications", {})
        
        if technique:
            # Get technique-specific resources
            technique_guide = self.get_technique_guide(technique)
            if technique_guide:
                return {
                    "technique_specific": technique_guide.resources_needed,
                    "general_resources": resources
                }
        
        return resources
    
    def get_success_rate(self, technique: str, experience_level: str = "intermediate", 
                        environment: str = "outdoor", plant_category: str = None) -> float:
        """Get success rate for a technique based on various factors."""
        knowledge_base = self.load_knowledge_base()
        success_data = knowledge_base.get("success_rate_data", {})
        
        # Base success rate by technique and experience
        base_rate = success_data.get("by_technique", {}).get(technique, {}).get(experience_level, 0.5)
        
        # Environmental bonus
        env_bonus = success_data.get("by_environment", {}).get(environment, {}).get("success_rate_bonus", 0.0)
        
        # Plant category modifier
        category_rate = base_rate
        if plant_category:
            category_data = success_data.get("by_plant_category", {}).get(plant_category, {})
            if technique in category_data:
                category_rate = category_data[technique]
        
        # Combine factors
        final_rate = min(1.0, category_rate + env_bonus)
        
        logger.debug(f"Success rate for {technique}: base={base_rate}, env_bonus={env_bonus}, "
                    f"category_rate={category_rate}, final={final_rate}")
        
        return final_rate
    
    def get_timing_recommendations(self, technique: str, season: str = None) -> Dict[str, Any]:
        """Get timing recommendations for a breeding technique."""
        knowledge_base = self.load_knowledge_base()
        timing_info = knowledge_base.get("timing_information", {})
        
        recommendations = {}
        
        # Seasonal considerations
        if season:
            seasonal_data = timing_info.get("seasonal_considerations", {}).get(season, {})
            if technique in seasonal_data.get("best_techniques", []):
                recommendations["seasonal_fit"] = "excellent"
                recommendations["success_modifier"] = seasonal_data.get("success_rate_modifier", 1.0)
            else:
                recommendations["seasonal_fit"] = "acceptable"
                recommendations["success_modifier"] = seasonal_data.get("success_rate_modifier", 1.0) * 0.9
            
            recommendations["seasonal_notes"] = seasonal_data.get("notes", "")
        
        # Project timeline recommendations
        technique_guide = self.get_technique_guide(technique)
        if technique_guide:
            time_to_results = technique_guide.time_to_results
            
            # Categorize by timeframe
            if "1.5" in time_to_results or "2" in time_to_results:
                recommendations["timeline_category"] = "quick_results"
            elif "3" in time_to_results or "4" in time_to_results:
                recommendations["timeline_category"] = "medium_term"
            else:
                recommendations["timeline_category"] = "long_term"
            
            timeline_data = timing_info.get("project_timelines", {}).get(recommendations["timeline_category"], {})
            recommendations["timeline_info"] = timeline_data
        
        return recommendations
    
    def get_technique_comparison(self, techniques: List[str]) -> Dict[str, Dict[str, Any]]:
        """Compare multiple breeding techniques across key metrics."""
        comparison = {}
        
        for technique in techniques:
            guide = self.get_technique_guide(technique)
            if guide:
                comparison[technique] = {
                    "difficulty": guide.difficulty_level,
                    "success_rate": guide.success_rate,
                    "time_to_results": guide.time_to_results,
                    "best_for": guide.best_for,
                    "space_needed": guide.space_requirements.get("recommended_space", "unknown"),
                    "resource_intensity": self._calculate_resource_intensity(guide.resources_needed)
                }
        
        return comparison
    
    def get_beginner_recommendations(self) -> List[Dict[str, Any]]:
        """Get breeding techniques recommended for beginners."""
        knowledge_base = self.load_knowledge_base()
        techniques = knowledge_base.get("breeding_techniques", {})
        
        beginner_techniques = []
        for technique_name, technique_data in techniques.items():
            if technique_data.get("difficulty_level") == "beginner":
                beginner_techniques.append({
                    "technique": technique_name,
                    "name": technique_data.get("name", technique_name),
                    "success_rate": technique_data.get("success_rate", 0.0),
                    "time_to_results": technique_data.get("time_to_results", "unknown"),
                    "description": technique_data.get("description", "")
                })
        
        # Sort by success rate (highest first)
        beginner_techniques.sort(key=lambda x: x["success_rate"], reverse=True)
        
        return beginner_techniques
    
    def format_step_by_step_guide(self, technique: str) -> str:
        """Format step-by-step guide as readable text."""
        guide = self.get_technique_guide(technique)
        if not guide:
            return f"No guide available for technique: {technique}"
        
        formatted_guide = f"# {guide.name} - Step-by-Step Guide\n\n"
        formatted_guide += f"**Description:** {guide.description}\n\n"
        formatted_guide += f"**Difficulty:** {guide.difficulty_level.title()}\n"
        formatted_guide += f"**Success Rate:** {guide.success_rate:.0%}\n"
        formatted_guide += f"**Time to Results:** {guide.time_to_results}\n\n"
        
        formatted_guide += "## Steps:\n\n"
        for i, step in enumerate(guide.step_by_step_guide, 1):
            formatted_guide += f"{i}. {step}\n"
        
        formatted_guide += "\n## Resources Needed:\n\n"
        for resource in guide.resources_needed:
            formatted_guide += f"- {resource}\n"
        
        formatted_guide += "\n## Success Factors:\n\n"
        for factor in guide.success_factors:
            formatted_guide += f"- {factor}\n"
        
        formatted_guide += "\n## Common Mistakes to Avoid:\n\n"
        for mistake in guide.common_mistakes:
            formatted_guide += f"- {mistake}\n"
        
        return formatted_guide
    
    def _calculate_resource_intensity(self, resources_needed: List[str]) -> str:
        """Calculate resource intensity based on number and type of resources."""
        resource_count = len(resources_needed)
        
        # Check for high-intensity resources
        high_intensity_keywords = ["knife", "grafting", "hormone", "dome", "wax"]
        high_intensity_count = sum(1 for resource in resources_needed 
                                 if any(keyword in resource.lower() for keyword in high_intensity_keywords))
        
        if resource_count <= 3:
            return "low"
        elif resource_count <= 6 or high_intensity_count == 0:
            return "medium"
        else:
            return "high"
    
    def reload_knowledge_base(self) -> None:
        """Reload the knowledge base from file."""
        self._knowledge_base = None
        self.load_knowledge_base()

# Global knowledge base manager instance
knowledge_base_manager = KnowledgeBaseManager()