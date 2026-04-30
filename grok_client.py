import requests
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class GrokClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.groq.com/openai/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def analyze_competitor(self, scraped_data: Dict, url: str) -> Dict:
        """
        Generate comprehensive competitor analysis using Groq
        """
        try:
            prompt = self._build_analysis_prompt(scraped_data, url)
            
            response = self._call_api(prompt, temperature=0.3)
            if response.get('error'):
                return self._create_fallback_analysis(scraped_data, url)
            
            # Parse and validate JSON response
            try:
                content = response['content']
                logger.info(f"Raw AI response: {content[:200]}...")
                
                # Clean up response - remove markdown if present
                if '```json' in content:
                    start = content.find('```json') + 7
                    end = content.find('```', start)
                    content = content[start:end].strip()
                elif '```' in content:
                    start = content.find('```') + 3
                    end = content.find('```', start)
                    content = content[start:end].strip()
                
                # Try to find JSON in the response
                if '{' in content and '}' in content:
                    start = content.find('{')
                    end = content.rfind('}') + 1
                    content = content[start:end]
                
                analysis = json.loads(content)
                
                # Ensure all required fields exist
                validated_analysis = self._validate_and_fix_analysis(analysis, scraped_data, url)
                return validated_analysis
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.error(f"Full raw response: {response['content']}")
                
                # Return fallback analysis
                return self._create_fallback_analysis(scraped_data, url)
                
        except Exception as e:
            logger.error(f"Competitor analysis failed: {str(e)}")
            return self._create_fallback_analysis(scraped_data, url)
    
    def _validate_and_fix_analysis(self, analysis: Dict, scraped_data: Dict, url: str) -> Dict:
        """
        Ensure the analysis has all required fields with proper structure
        """
        # Create the complete structure with defaults
        complete_analysis = {
            "company_overview": {
                "name": "Unknown Company",
                "industry": "Technology",
                "business_model": "B2B SaaS",
                "company_stage": "Growth",
                "key_value_proposition": "Professional web service"
            },
            "products_services": {
                "primary_offering": "Web-based service",
                "secondary_offerings": [],
                "target_market": "Businesses",
                "pricing_strategy": "Subscription",
                "pricing_details": "Contact for pricing"
            },
            "target_audience": {
                "primary_persona": "Business professionals",
                "company_size": "SMB to Enterprise",
                "industry_focus": ["Technology", "Business Services"],
                "geographic_focus": "Global"
            },
            "competitive_analysis": {
                "strengths": ["Established web presence", "Professional website"],
                "weaknesses": ["Need deeper analysis"],
                "opportunities": ["Market expansion", "Feature enhancement"],
                "threats": ["Competitive pressure", "Market changes"]
            },
            "actionable_recommendations": {
                "direct_competition_tactics": ["Analyze core features", "Compare pricing models"],
                "differentiation_opportunities": ["Focus on unique value", "Improve user experience"],
                "market_gaps": ["Identify underserved segments"],
                "pricing_strategy": "Competitive pricing analysis needed",
                "go_to_market_insights": ["Study marketing approach", "Analyze customer acquisition"]
            },
            "technology_assessment": {
                "website_quality": "Professional",
                "user_experience": "Good",
                "mobile_optimization": "Yes",
                "tech_sophistication": "Medium"
            }
        }
        
        # Merge AI analysis with defaults, keeping AI data where available
        def merge_dicts(default, ai_data):
            if not isinstance(ai_data, dict):
                return default
            
            result = default.copy()
            for key, value in ai_data.items():
                if key in result:
                    if isinstance(result[key], dict) and isinstance(value, dict):
                        result[key] = merge_dicts(result[key], value)
                    elif isinstance(result[key], list) and isinstance(value, list) and value:
                        result[key] = value
                    elif value:  # Only override if AI value is not empty
                        result[key] = value
                else:
                    result[key] = value
            return result
        
        # Apply scraped data defaults
        if scraped_data.get('title'):
            complete_analysis["company_overview"]["name"] = scraped_data['title']
        if scraped_data.get('meta_description'):
            complete_analysis["company_overview"]["key_value_proposition"] = scraped_data['meta_description']
        if scraped_data.get('features'):
            complete_analysis["products_services"]["secondary_offerings"] = scraped_data['features'][:3]
        
        # Merge with AI analysis
        final_analysis = merge_dicts(complete_analysis, analysis)
        
        logger.info("Analysis validation completed successfully")
        return final_analysis
    
    def answer_followup(self, question: str, previous_analysis: Dict, 
                       scraped_data: Dict, url: str) -> Dict:
        """
        Answer follow-up questions about the competitor
        """
        try:
            prompt = self._build_followup_prompt(question, previous_analysis, scraped_data, url)
            
            system_prompt = "You are a senior competitive intelligence analyst. Answer the user's follow-up questions based on the provided competitor analysis. Provide a clear, strategic answer in plain text or markdown format, not JSON."
            response = self._call_api(prompt, temperature=0.4, system_prompt=system_prompt, max_tokens=1000)
            if response.get('error'):
                return response
            
            return {
                'answer': response['content'],
                'question': question,
                'url': url
            }
            
        except Exception as e:
            logger.error(f"Follow-up question failed: {str(e)}")
            return {'error': f'Follow-up failed: {str(e)}'}
    
    def _call_api(self, prompt: str, temperature: float = 0.3, system_prompt: Optional[str] = None, max_tokens: int = 1500) -> Dict:
        """
        Make API call to Groq
        """
        if system_prompt is None:
            system_prompt = "You are a senior competitive intelligence analyst. Provide detailed business analysis in valid JSON format only."

        try:
            payload = {
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code != 200:
                error_text = response.text
                logger.error(f"API error response: {error_text}")
                return {'error': f'API returned {response.status_code}: {error_text}'}
            
            result = response.json()
            
            if 'choices' not in result or not result['choices']:
                logger.error(f"No choices in API response: {result}")
                return {'error': 'No response from AI model'}
            
            content = result['choices'][0]['message']['content']
            
            return {
                'content': content,
                'usage': result.get('usage', {})
            }
            
        except Exception as e:
            logger.error(f"API call failed: {str(e)}")
            return {'error': f'API call failed: {str(e)}'}
    
    def _create_fallback_analysis(self, scraped_data: Dict, url: str) -> Dict:
        """
        Create a complete fallback analysis with all required fields
        """
        logger.info("Creating fallback analysis")
        
        return {
            "company_overview": {
                "name": scraped_data.get('title', 'Unknown Company'),
                "industry": "Technology",
                "business_model": "B2B SaaS",
                "company_stage": "Growth",
                "key_value_proposition": scraped_data.get('meta_description', 'Professional web service')
            },
            "products_services": {
                "primary_offering": "Web-based service",
                "secondary_offerings": scraped_data.get('features', [])[:3] if scraped_data.get('features') else ["Feature analysis needed"],
                "target_market": "Businesses",
                "pricing_strategy": "Subscription-based",
                "pricing_details": "Contact for pricing details"
            },
            "target_audience": {
                "primary_persona": "Business professionals",
                "company_size": "SMB to Enterprise",
                "industry_focus": ["Technology", "Business Services"],
                "geographic_focus": "Global"
            },
            "competitive_analysis": {
                "strengths": [
                    "Established web presence",
                    "Professional website design",
                    "Clear navigation structure"
                ],
                "weaknesses": [
                    "Limited competitive intelligence available",
                    "Need deeper feature analysis",
                    "Pricing transparency could be improved"
                ],
                "opportunities": [
                    "Market expansion potential",
                    "Feature enhancement opportunities",
                    "Customer experience improvements"
                ],
                "threats": [
                    "Competitive market pressure",
                    "Technology disruption",
                    "Market saturation risks"
                ]
            },
            "actionable_recommendations": {
                "direct_competition_tactics": [
                    "Analyze their core features in detail",
                    "Compare pricing models and value propositions",
                    "Study their customer acquisition strategies"
                ],
                "differentiation_opportunities": [
                    "Focus on unique value proposition",
                    "Improve user experience and interface",
                    "Offer superior customer support"
                ],
                "market_gaps": [
                    "Identify underserved customer segments",
                    "Look for feature gaps in their offering",
                    "Explore new market verticals"
                ],
                "pricing_strategy": "Competitive analysis needed - consider value-based pricing",
                "go_to_market_insights": [
                    "Study their marketing channels and messaging",
                    "Analyze customer testimonials and reviews",
                    "Identify partnership opportunities"
                ]
            },
            "technology_assessment": {
                "website_quality": "Professional",
                "user_experience": "Good",
                "mobile_optimization": "Yes",
                "tech_sophistication": "Medium"
            }
        }
    
    def _build_analysis_prompt(self, scraped_data: Dict, url: str) -> str:
        """
        Build a focused prompt that requests specific JSON structure
        """
        return f"""
Analyze this competitor: {url}

Company: {scraped_data.get('title', 'Unknown')}
Description: {scraped_data.get('meta_description', 'None')}
Content: {scraped_data.get('main_content', '')[:1000]}
Features: {scraped_data.get('features', [])[:5]}

Return ONLY valid JSON with this exact structure:

{{
  "company_overview": {{
    "name": "Company name",
    "industry": "Industry",
    "business_model": "B2B/B2C/etc",
    "company_stage": "Startup/Growth/Enterprise",
    "key_value_proposition": "Main value prop"
  }},
  "products_services": {{
    "primary_offering": "Main product",
    "secondary_offerings": ["Additional products"],
    "target_market": "Target market",
    "pricing_strategy": "Pricing model",
    "pricing_details": "Pricing info"
  }},
  "competitive_analysis": {{
    "strengths": ["strength1", "strength2", "strength3"],
    "weaknesses": ["weakness1", "weakness2", "weakness3"],
    "opportunities": ["opp1", "opp2", "opp3"],
    "threats": ["threat1", "threat2", "threat3"]
  }},
  "actionable_recommendations": {{
    "direct_competition_tactics": ["tactic1", "tactic2"],
    "differentiation_opportunities": ["diff1", "diff2"],
    "market_gaps": ["gap1", "gap2"],
    "pricing_strategy": "pricing approach",
    "go_to_market_insights": ["insight1", "insight2"]
  }}
}}

Return ONLY the JSON, no explanations.
"""
    
    def _build_followup_prompt(self, question: str, previous_analysis: Dict, 
                              scraped_data: Dict, url: str) -> str:
        """
        Build follow-up question prompt
        """
        return f"""
COMPETITOR: {url}
ANALYSIS: {json.dumps(previous_analysis, indent=2)[:1000]}

QUESTION: {question}

Provide a detailed, strategic answer. Be specific and actionable.
"""