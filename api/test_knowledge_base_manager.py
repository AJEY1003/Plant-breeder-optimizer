"""
Tests for knowledge base manager system.
"""

import pytest
import json
import os
import tempfile
import shutil
from unittest.mock import patch, mock_open

from knowledge_base_manager import KnowledgeBaseManager, TechniqueGuide


class TestKnowledgeBaseManager:
    """Test suite for KnowledgeBaseManager class."""
    
    def setup_method(self):
        """Set up test environment with temporary directory."""
        self.test_dir = tempfile.mkdtemp()
        self.test_kb_path = os.path.join(self.test_dir, "test_knowledge_base.json")
        self.kb_manager = KnowledgeBaseManager(self.test_kb_path)
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)
    
    def create_test_knowledge_base(self):
        """Create a minimal test knowledge base."""
        test_kb = {
            "breeding_techniques": {
                "cross_pollination": {
                    "name": "Cross-Pollination",
                    "description": "Combining genetic material from two different parent plants",
                    "difficulty_level": "intermediate",
                    "success_rate": 0.75,
                    "time_to_results": "3.5-4.5 months",
                    "best_for": ["genetic diversity", "trait improvement"],
                    "step_by_step_guide": [
                        "Select two parent plants",
                        "Wait for flowers to develop",
                        "Collect pollen and transfer"
                    ],
                    "resources_needed": [
                        "Two parent plants",
                        "Small paintbrush",
                        "Plant labels"
                    ],
                    "space_requirements": {
                        "minimum_plants": 2,
                        "recommended_space": "2-4 square meters"
                    },
                    "timing_considerations": [
                        "Best during flowering season",
                        "Morning hours ideal"
                    ],
                    "success_factors": [
                        "Choose compatible parents",
                        "Proper timing"
                    ],
                    "common_mistakes": [
                        "Using old pollen",
                        "Poor record keeping"
                    ],
                    "expected_outcomes": {
                        "genetic_diversity": "High",
                        "yield_improvement": "15-30%"
                    }
                },
                "cloning": {
                    "name": "Cloning",
                    "description": "Creating genetically identical plants",
                    "difficulty_level": "beginner",
                    "success_rate": 0.80,
                    "time_to_results": "1.5-3 months",
                    "best_for": ["rapid multiplication"],
                    "step_by_step_guide": [
                        "Select healthy parent plant",
                        "Take cuttings",
                        "Root in growing medium"
                    ],
                    "resources_needed": [
                        "Healthy parent plant",
                        "Sharp scissors",
                        "Rooting hormone"
                    ],
                    "space_requirements": {
                        "minimum_plants": 1,
                        "recommended_space": "0.5-2 square meters"
                    },
                    "timing_considerations": [
                        "Best during growing season"
                    ],
                    "success_factors": [
                        "Use healthy material",
                        "Maintain humidity"
                    ],
                    "common_mistakes": [
                        "Letting cuttings dry out"
                    ],
                    "expected_outcomes": {
                        "genetic_diversity": "None",
                        "trait_stability": "Perfect"
                    }
                }
            },
            "resource_specifications": {
                "basic_tools": {
                    "essential": ["Sharp knife", "Plant labels"],
                    "recommended": ["Hand lens", "pH kit"]
                }
            },
            "success_rate_data": {
                "by_technique": {
                    "cross_pollination": {
                        "beginner": 0.60,
                        "intermediate": 0.75,
                        "advanced": 0.85
                    },
                    "cloning": {
                        "beginner": 0.70,
                        "intermediate": 0.80,
                        "advanced": 0.90
                    }
                },
                "by_environment": {
                    "indoor_controlled": {
                        "success_rate_bonus": 0.10
                    },
                    "outdoor": {
                        "success_rate_bonus": 0.00
                    }
                },
                "by_plant_category": {
                    "herbs": {
                        "cloning": 0.90,
                        "cross_pollination": 0.70
                    }
                }
            },
            "timing_information": {
                "seasonal_considerations": {
                    "spring": {
                        "best_techniques": ["cloning"],
                        "success_rate_modifier": 1.1,
                        "notes": "Optimal growing conditions"
                    }
                },
                "project_timelines": {
                    "quick_results": {
                        "timeframe": "1-3 months",
                        "recommended_techniques": ["cloning"]
                    }
                }
            }
        }
        
        with open(self.test_kb_path, 'w') as f:
            json.dump(test_kb, f)
    
    def test_load_knowledge_base_success(self):
        """Test successful loading of knowledge base."""
        self.create_test_knowledge_base()
        
        kb = self.kb_manager.load_knowledge_base()
        
        assert "breeding_techniques" in kb
        assert "cross_pollination" in kb["breeding_techniques"]
        assert kb["breeding_techniques"]["cross_pollination"]["success_rate"] == 0.75
    
    def test_load_knowledge_base_file_not_found(self):
        """Test behavior when knowledge base file doesn't exist."""
        with pytest.raises(FileNotFoundError, match="Knowledge base file not found"):
            self.kb_manager.load_knowledge_base()
    
    def test_load_knowledge_base_invalid_json(self):
        """Test behavior with invalid JSON file."""
        with open(self.test_kb_path, 'w') as f:
            f.write("{ invalid json content")
        
        with pytest.raises(ValueError, match="Invalid JSON"):
            self.kb_manager.load_knowledge_base()
    
    def test_get_technique_guide_success(self):
        """Test retrieving a valid technique guide."""
        self.create_test_knowledge_base()
        
        guide = self.kb_manager.get_technique_guide("cross_pollination")
        
        assert isinstance(guide, TechniqueGuide)
        assert guide.name == "Cross-Pollination"
        assert guide.difficulty_level == "intermediate"
        assert guide.success_rate == 0.75
        assert len(guide.step_by_step_guide) == 3
        assert len(guide.resources_needed) == 3
    
    def test_get_technique_guide_not_found(self):
        """Test retrieving a non-existent technique guide."""
        self.create_test_knowledge_base()
        
        guide = self.kb_manager.get_technique_guide("nonexistent_technique")
        
        assert guide is None
    
    def test_get_available_techniques(self):
        """Test getting list of available techniques."""
        self.create_test_knowledge_base()
        
        techniques = self.kb_manager.get_available_techniques()
        
        assert isinstance(techniques, list)
        assert "cross_pollination" in techniques
        assert "cloning" in techniques
        assert len(techniques) == 2
    
    def test_get_resource_requirements_general(self):
        """Test getting general resource requirements."""
        self.create_test_knowledge_base()
        
        resources = self.kb_manager.get_resource_requirements()
        
        assert "basic_tools" in resources
        assert "essential" in resources["basic_tools"]
        assert "Sharp knife" in resources["basic_tools"]["essential"]
    
    def test_get_resource_requirements_technique_specific(self):
        """Test getting technique-specific resource requirements."""
        self.create_test_knowledge_base()
        
        resources = self.kb_manager.get_resource_requirements("cross_pollination")
        
        assert "technique_specific" in resources
        assert "general_resources" in resources
        assert "Two parent plants" in resources["technique_specific"]
    
    def test_get_success_rate_basic(self):
        """Test getting success rate with basic parameters."""
        self.create_test_knowledge_base()
        
        success_rate = self.kb_manager.get_success_rate("cross_pollination", "intermediate")
        
        assert success_rate == 0.75
    
    def test_get_success_rate_with_environment_bonus(self):
        """Test getting success rate with environmental bonus."""
        self.create_test_knowledge_base()
        
        success_rate = self.kb_manager.get_success_rate(
            "cross_pollination", 
            "intermediate", 
            "indoor_controlled"
        )
        
        assert success_rate == 0.85  # 0.75 + 0.10 bonus
    
    def test_get_success_rate_with_plant_category(self):
        """Test getting success rate with plant category modifier."""
        self.create_test_knowledge_base()
        
        success_rate = self.kb_manager.get_success_rate(
            "cloning", 
            "intermediate", 
            "outdoor", 
            "herbs"
        )
        
        assert success_rate == 0.90  # Category-specific rate
    
    def test_get_timing_recommendations_with_season(self):
        """Test getting timing recommendations for a specific season."""
        self.create_test_knowledge_base()
        
        timing = self.kb_manager.get_timing_recommendations("cloning", "spring")
        
        assert timing["seasonal_fit"] == "excellent"
        assert timing["success_modifier"] == 1.1
        assert "Optimal growing conditions" in timing["seasonal_notes"]
    
    def test_get_timing_recommendations_without_season(self):
        """Test getting timing recommendations without season."""
        self.create_test_knowledge_base()
        
        timing = self.kb_manager.get_timing_recommendations("cloning")
        
        assert "timeline_category" in timing
        assert timing["timeline_category"] == "quick_results"
    
    def test_get_technique_comparison(self):
        """Test comparing multiple techniques."""
        self.create_test_knowledge_base()
        
        comparison = self.kb_manager.get_technique_comparison(["cross_pollination", "cloning"])
        
        assert "cross_pollination" in comparison
        assert "cloning" in comparison
        assert comparison["cross_pollination"]["difficulty"] == "intermediate"
        assert comparison["cloning"]["difficulty"] == "beginner"
        assert comparison["cross_pollination"]["success_rate"] == 0.75
        assert comparison["cloning"]["success_rate"] == 0.80
    
    def test_get_beginner_recommendations(self):
        """Test getting beginner-friendly technique recommendations."""
        self.create_test_knowledge_base()
        
        beginner_techniques = self.kb_manager.get_beginner_recommendations()
        
        assert len(beginner_techniques) == 1
        assert beginner_techniques[0]["technique"] == "cloning"
        assert beginner_techniques[0]["success_rate"] == 0.80
    
    def test_format_step_by_step_guide(self):
        """Test formatting step-by-step guide as readable text."""
        self.create_test_knowledge_base()
        
        formatted_guide = self.kb_manager.format_step_by_step_guide("cross_pollination")
        
        assert "Cross-Pollination - Step-by-Step Guide" in formatted_guide
        assert "Description:" in formatted_guide
        assert "**Difficulty:** Intermediate" in formatted_guide
        assert "**Success Rate:** 75%" in formatted_guide
        assert "1. Select two parent plants" in formatted_guide
        assert "Resources Needed:" in formatted_guide
        assert "Success Factors:" in formatted_guide
        assert "Common Mistakes to Avoid:" in formatted_guide
    
    def test_format_step_by_step_guide_not_found(self):
        """Test formatting guide for non-existent technique."""
        self.create_test_knowledge_base()
        
        formatted_guide = self.kb_manager.format_step_by_step_guide("nonexistent")
        
        assert "No guide available for technique: nonexistent" in formatted_guide
    
    def test_calculate_resource_intensity_low(self):
        """Test resource intensity calculation for low intensity."""
        resources = ["Plant", "Scissors", "Labels"]
        
        intensity = self.kb_manager._calculate_resource_intensity(resources)
        
        assert intensity == "low"
    
    def test_calculate_resource_intensity_high(self):
        """Test resource intensity calculation for high intensity."""
        resources = [
            "Grafting knife", "Grafting wax", "Rooting hormone", 
            "Humidity dome", "Heat mat", "Sterilizing alcohol", "Precision tools"
        ]
        
        intensity = self.kb_manager._calculate_resource_intensity(resources)
        
        assert intensity == "high"
    
    def test_reload_knowledge_base(self):
        """Test reloading knowledge base."""
        self.create_test_knowledge_base()
        
        # Load initial data
        kb1 = self.kb_manager.load_knowledge_base()
        
        # Modify file
        modified_kb = kb1.copy()
        modified_kb["breeding_techniques"]["cross_pollination"]["success_rate"] = 0.85
        
        with open(self.test_kb_path, 'w') as f:
            json.dump(modified_kb, f)
        
        # Reload and verify changes
        self.kb_manager.reload_knowledge_base()
        kb2 = self.kb_manager.load_knowledge_base()
        
        assert kb2["breeding_techniques"]["cross_pollination"]["success_rate"] == 0.85
    
    def test_caching_behavior(self):
        """Test that knowledge base is cached properly."""
        self.create_test_knowledge_base()
        
        # Load twice - should return same object due to caching
        kb1 = self.kb_manager.load_knowledge_base()
        kb2 = self.kb_manager.load_knowledge_base()
        
        assert kb1 is kb2


if __name__ == "__main__":
    pytest.main([__file__])