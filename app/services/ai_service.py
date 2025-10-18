"""
AI Service for intelligent reasoning and analysis
"""

from typing import Dict, Any, List, Optional
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from app.core.config import settings
import json
import logging
from loguru import logger


class AIService:
    """AI service for engineering reasoning and analysis"""
    
    def __init__(self):
        """Initialize AI service with OpenAI"""
        self.llm = ChatOpenAI(
            model="gpt-4",
            openai_api_key=settings.openai_api_key,
            temperature=0.1,  # Low temperature for consistent engineering analysis
        )
    
    async def determine_equipment_type(
        self, 
        process_parameters: Dict[str, Any], 
        additional_requirements: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Use AI to determine the most suitable equipment type based on process parameters
        """
        system_prompt = """
        You are an expert nuclear engineer specializing in equipment selection for nuclear facilities.
        Analyze the provided process parameters and determine the most suitable equipment type.
        
        Available equipment types:
        - centrifugal: For high flow rates, moderate pressures
        - positive_displacement: For precise flow control, higher pressures
        - diaphragm: For handling of hazardous or corrosive media
        - reciprocating: For high pressure applications
        - screw: For handling viscous fluids
        - gear: For precise flow control with clean fluids
        
        Consider:
        1. Flow rate requirements and control precision
        2. Pressure and temperature conditions
        3. Process medium characteristics
        4. Safety classification requirements
        5. Nuclear facility specific requirements
        
        Provide your analysis in JSON format with:
        - recommended_types: List of suitable equipment types in order of preference
        - reasoning: Detailed explanation of your analysis
        - confidence_score: 0.0 to 1.0 indicating confidence level
        - alternatives: Alternative options if primary recommendations aren't suitable
        """
        
        human_prompt = f"""
        Process Parameters:
        {json.dumps(process_parameters, indent=2)}
        
        Additional Requirements:
        {json.dumps(additional_requirements or {}, indent=2)}
        
        Please provide your equipment type recommendation analysis.
        """
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            result = json.loads(response.content)
            
            logger.info(f"Equipment type determination completed: {result.get('recommended_types', [])}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            # Fallback response
            return {
                "recommended_types": ["centrifugal"],
                "reasoning": "Unable to analyze parameters, using default recommendation",
                "confidence_score": 0.3,
                "alternatives": []
            }
        except Exception as e:
            logger.error(f"Error in equipment type determination: {e}")
            raise
    
    async def validate_equipment_selection(
        self,
        process_parameters: Dict[str, Any],
        selected_equipment_type: str,
        equipment_specifications: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Use AI to validate equipment selection against process requirements
        """
        system_prompt = """
        You are a nuclear engineering expert validating equipment selections for nuclear facilities.
        Analyze if the selected equipment type is suitable for the given process parameters.
        
        Validation criteria:
        1. Flow rate compatibility
        2. Pressure and temperature ratings
        3. Medium compatibility
        4. Safety classification compliance
        5. Nuclear facility requirements
        
        Provide validation results in JSON format with:
        - is_valid: Boolean indicating if selection is valid
        - validation_score: 0.0 to 1.0 validation confidence
        - issues: List of identified issues or concerns
        - recommendations: List of improvement recommendations
        - compliance_status: Object indicating compliance with various standards
        """
        
        human_prompt = f"""
        Process Parameters:
        {json.dumps(process_parameters, indent=2)}
        
        Selected Equipment Type: {selected_equipment_type}
        
        Equipment Specifications:
        {json.dumps(equipment_specifications or {}, indent=2)}
        
        Please validate this equipment selection.
        """
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            result = json.loads(response.content)
            
            logger.info(f"Equipment validation completed: {result.get('is_valid', False)}")
            return result
            
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Error in equipment validation: {e}")
            return {
                "is_valid": False,
                "validation_score": 0.0,
                "issues": ["Validation could not be completed due to processing error"],
                "recommendations": ["Review parameters and try again"],
                "compliance_status": {}
            }
    
    async def map_standards(
        self,
        equipment_type: str,
        process_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use AI to map equipment to applicable standards and requirements
        """
        system_prompt = """
        You are a nuclear engineering expert mapping equipment to applicable nuclear standards.
        Identify relevant standards from IAEA, ASME, RCC-E, and ISO for the given equipment and process.
        
        Provide mapping results in JSON format with:
        - applicable_standards: List of relevant standards
        - clauses: Applicable clauses for each standard
        - material_recommendations: Material specification recommendations
        - qualification_tests: Required qualification tests
        - kpis: Key performance indicators and targets
        """
        
        human_prompt = f"""
        Equipment Type: {equipment_type}
        
        Process Parameters:
        {json.dumps(process_parameters, indent=2)}
        
        Please provide standards mapping and requirements analysis.
        """
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            result = json.loads(response.content)
            
            logger.info(f"Standards mapping completed for {equipment_type}")
            return result
            
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Error in standards mapping: {e}")
            return {
                "applicable_standards": [],
                "clauses": [],
                "material_recommendations": [],
                "qualification_tests": [],
                "kpis": {}
            }
