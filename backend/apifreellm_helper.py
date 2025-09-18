"""
ApiFreeLLM Helper Module
Provides interface to ApiFreeLLM.com API for free AI services
Replaces Google Gemini API integration
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any

class ApiFreeLLMClient:
    """Client for ApiFreeLLM.com API"""
    
    def __init__(self):
        self.api_base = "https://apifreellm.com/api"
        self.default_model = "gpt-4o"
        self.available = True
        
    def chat(self, message: str, model: str = None) -> str:
        """
        Send a chat message to ApiFreeLLM API
        
        Args:
            message (str): The message to send
            model (str): Model to use (defaults to gpt-4o)
            
        Returns:
            str: The AI response
        """
        if not message or not isinstance(message, str):
            raise ValueError("Message is required and must be a string")
            
        model = model or self.default_model
        
        headers = {
            'Content-Type': 'application/json',
            'X-Request-Source': 'smart-career-guide'
        }

        data = {
            'message': message,
            'model': model
        }

        try:
            response = requests.post(f"{self.api_base}/chat", headers=headers, json=data)
            
            if not response.ok:
                raise Exception(f"API Error: {response.status_code} {response.reason}")
                
            data = response.json()
            return data.get('response') or data.get('content') or data.get('message') or 'No response received'
            
        except Exception as error:
            print(f"ApiFreeLLM Error: {error}")
            raise error

# Global client instance
apifreellm_client = ApiFreeLLMClient()

def generate_career_explanation(user_profile: Dict, career_prediction: Dict, skills: List[Dict], interests: List[Dict]) -> Dict:
    """Generate detailed career explanation using ApiFreeLLM"""
    
    if not apifreellm_client.available:
        return {
            'explanation': 'Career analysis service is currently unavailable. Please try again later.',
            'growth_outlook': 'Unable to provide growth outlook without AI service. Please try again later.',
            'salary_range': 'Unable to provide salary information without AI service. Please try again later.',
            'alternative_paths': [
                {'career': 'Service Unavailable', 'reason': 'AI service required for alternative career suggestions'}
            ],
            'skills_breakdown': {}
        }

    try:
        # Prepare comprehensive user context
        skills_text = ""
        if skills:
            skills_text = "\n        Skills Profile:"
            for skill in skills:
                skills_text += f"\n        - {skill['skill_name']} (Proficiency: {skill['proficiency_level']})"

        interests_text = ""
        if interests:
            interests_text = "\n        Interests Profile:"
            for interest in interests:
                interests_text += f"\n        - {interest['interest_name']} (Level: {interest['interest_level']})"

        prompt = f"""
        You are a professional career counselor providing detailed analysis for a graduating student.

        STUDENT PROFILE:
        - Academic Performance: {user_profile.get('percentage', 'N/A')}%
        - Major: {user_profile.get('major', 'N/A')}
        - Academic Level: {user_profile.get('academic_level', 'N/A')}
        - Leadership Experience: {user_profile.get('leadership_experience', 'N/A')}
        {skills_text}
        {interests_text}

        RECOMMENDED CAREER: {career_prediction.get('career_path', 'N/A')}
        CONFIDENCE SCORE: {career_prediction.get('confidence', 0.0):.1%}

        Please provide a comprehensive career analysis with the following sections:

        1. CAREER FIT EXPLANATION:
        Explain why this career is suitable for this student based on their academic background, skills, and interests. Be specific about how their profile aligns with career requirements.

        2. GROWTH OUTLOOK:
        Describe career progression opportunities, advancement paths, and long-term prospects in this field.

        3. SALARY EXPECTATIONS:
        Provide realistic salary ranges for entry-level, mid-career, and senior positions in this field.

        4. ALTERNATIVE CAREER PATHS:
        Suggest 3-4 related career options that leverage similar skills and interests. For each alternative, provide the career title and a brief explanation of why it's suitable.

        5. SKILLS ALIGNMENT ANALYSIS:
        For each of the student's listed skills, provide a percentage score (0-100%) indicating how relevant and valuable that skill is for the recommended career.

        Format your response clearly with headers for each section. Be specific, actionable, and personalized to this student's unique profile.
        """

        response = apifreellm_client.chat(prompt)
        
        # Enhanced parsing of API response
        explanation = extract_section(response, ['career fit explanation', 'explanation', 'why this career', 'career alignment'])
        growth_outlook = extract_section(response, ['growth outlook', 'progression', 'career advancement', 'growth opportunities'])
        salary_range = extract_section(response, ['salary expectations', 'salary', 'compensation', 'earnings', 'pay'])
        
        # Parse alternative careers from response
        alternative_paths = parse_alternative_careers(response)
        
        # Parse skills alignment from response
        skills_breakdown = parse_skills_alignment(response, skills)
        
        return {
            'explanation': explanation or f'This career aligns well with your {user_profile.get("major", "academic")} background and demonstrates good fit with your skill set and interests.',
            'growth_outlook': growth_outlook or 'This field typically offers good growth opportunities with continued professional development and experience.',
            'salary_range': salary_range or 'Salary ranges vary based on location, experience, and company size. Research specific markets for accurate information.',
            'alternative_paths': alternative_paths,
            'skills_breakdown': skills_breakdown
        }

    except Exception as e:
        print(f"ApiFreeLLM API error: {e}")
        return {
            'explanation': 'Unable to generate detailed career analysis due to AI service error. Please try again later.',
            'growth_outlook': 'Unable to provide growth outlook due to AI service error. Please try again later.',
            'salary_range': 'Unable to provide salary information due to AI service error. Please try again later.',
            'alternative_paths': [
                {'career': 'AI Service Error', 'reason': 'Unable to generate alternative career suggestions due to service error'}
            ],
            'skills_breakdown': {}
        }

def parse_alternative_careers(response_text: str) -> List[Dict]:
    """Parse alternative career suggestions from API response"""
    try:
        import re
        alternatives = []
        
        # Look for alternative careers section
        lines = response_text.split('\n')
        in_alternatives_section = False
        
        for line in lines:
            line = line.strip()
            
            # Check if we're entering the alternatives section
            if any(keyword in line.lower() for keyword in ['alternative career', 'alternative path', 'related career', 'other career']):
                in_alternatives_section = True
                continue
                
            # Check if we're leaving the alternatives section
            if in_alternatives_section and any(keyword in line.lower() for keyword in ['skills alignment', 'skill analysis', 'conclusion']):
                break
                
            # Parse career entries
            if in_alternatives_section and line and not line.startswith('#'):
                # Look for patterns like "1. Career Name - Reason" or "Career Name: Reason"
                career_match = re.search(r'(?:\d+\.?\s*)?([^-:]+)[-:](.+)', line)
                if career_match:
                    career_name = career_match.group(1).strip()
                    reason = career_match.group(2).strip()
                    
                    if career_name and reason and len(career_name) < 100:
                        alternatives.append({
                            'career': career_name,
                            'reason': reason
                        })
        
        # If we found alternatives, return them
        if alternatives:
            return alternatives[:4]  # Limit to 4 alternatives
            
    except Exception as e:
        print(f"Error parsing alternative careers: {e}")
        
    return [{'career': 'Parsing Error', 'reason': 'Unable to parse alternative career suggestions'}]

def parse_skills_alignment(response_text: str, skills: List[Dict]) -> Dict[str, int]:
    """Parse skills alignment percentages from API response"""
    try:
        import re
        skills_breakdown = {}
        
        if not skills:
            return skills_breakdown
            
        # Look for skills alignment section
        lines = response_text.split('\n')
        in_skills_section = False
        
        for line in lines:
            line = line.strip()
            
            # Check if we're entering the skills section
            if any(keyword in line.lower() for keyword in ['skills alignment', 'skill analysis', 'skills breakdown']):
                in_skills_section = True
                continue
                
            # Parse skill percentages
            if in_skills_section and line:
                for skill in skills:
                    skill_name = skill['skill_name']
                    
                    # Look for patterns like "Skill Name: 85%" or "Skill Name - 85%"
                    pattern = rf'{re.escape(skill_name)}[:\-\s]*(\d+)%'
                    match = re.search(pattern, line, re.IGNORECASE)
                    
                    if match:
                        percentage = int(match.group(1))
                        skills_breakdown[skill_name] = min(max(percentage, 0), 100)  # Clamp between 0-100
        
        # If no specific percentages found, assign default values based on skill proficiency
        if not skills_breakdown and skills:
            proficiency_map = {
                'Beginner': 40,
                'Intermediate': 65,
                'Advanced': 85,
                'Expert': 95
            }
            
            for skill in skills:
                skill_name = skill['skill_name']
                proficiency = skill.get('proficiency_level', 'Intermediate')
                skills_breakdown[skill_name] = proficiency_map.get(proficiency, 65)
        
        return skills_breakdown
        
    except Exception as e:
        print(f"Error parsing skills alignment: {e}")
        return {}

def extract_section(text: str, keywords: List[str]) -> Optional[str]:
    """Extract a section from API response based on keywords"""
    text_lower = text.lower()
    lines = text.split('\n')

    for keyword in keywords:
        for i, line in enumerate(lines):
            if keyword in line.lower():
                # Found the section, extract content until next section or end
                section_lines = []
                for j in range(i + 1, len(lines)):
                    next_line = lines[j].strip()
                    if next_line and (next_line.startswith('#') or any(k in next_line.lower() for k in ['growth outlook', 'salary', 'alternative', 'skills alignment'])):
                        break
                    if next_line:
                        section_lines.append(next_line)

                if section_lines:
                    return ' '.join(section_lines)

    return None

def generate_qa_response(question: str, user_profile: Dict, career_context: str = None) -> str:
    """Generate Q&A response using ApiFreeLLM with multi-language support"""

    if not apifreellm_client.available:
        return generate_fallback_qa_response(question, user_profile, career_context)

    try:
        # Prepare comprehensive user context
        context = f"""
        You are a professional career counselor helping a graduating student. Answer their question with personalized, actionable advice.

        STUDENT PROFILE:
        - Academic Performance: {user_profile.get('percentage', 'N/A')}%
        - Major: {user_profile.get('major', 'N/A')}
        - Academic Level: {user_profile.get('academic_level', 'N/A')}
        - Leadership Experience: {user_profile.get('leadership_experience', 'N/A')}
        """

        if career_context:
            context += f"\n        - Recent Career Suggestion: {career_context}"

        prompt = f"""
        {context}

        STUDENT QUESTION: {question}

        Please provide a helpful, personalized response that:
        1. Directly addresses their specific question
        2. Considers their academic background and profile
        3. Provides actionable advice and next steps
        4. Includes relevant examples or resources when helpful
        5. Maintains an encouraging and professional tone
        6. Include relevant industry insights and growth opportunities when applicable

        Ensure your response is culturally appropriate and considers global career perspectives.
        """

        response = apifreellm_client.chat(prompt)
        return response

    except Exception as e:
        print(f"ApiFreeLLM Q&A error: {e}")
        return generate_fallback_qa_response(question, user_profile, career_context)

def generate_dynamic_suggestions(user_profile: Dict, context: str = 'general') -> List[str]:
    """Generate dynamic suggestions using ApiFreeLLM based on user profile and context"""

    if not apifreellm_client.available:
        return generate_fallback_suggestions(user_profile, context)

    try:
        user_context = f"""
        User Profile:
        - Academic Performance: {user_profile.get('percentage', 'N/A')}%
        - Major: {user_profile.get('major', 'N/A')}
        - Academic Level: {user_profile.get('academic_level', 'N/A')}
        - Leadership Experience: {user_profile.get('leadership_experience', 'N/A')}
        """

        prompt = f"""
        {user_context}

        Context: {context}

        Generate 5 thoughtful, personalized questions this student might want to ask about their career development.
        Focus on their major, academic level, and career stage. Make questions practical and engaging.

        Return only the questions, one per line, without numbering or bullet points.
        """

        response = apifreellm_client.chat(prompt)
        suggestions = [line.strip() for line in response.split('\n') if line.strip()]

        # Validate and ensure we have quality suggestions
        if len(suggestions) < 3:
            return generate_fallback_suggestions(user_profile, context)

        return suggestions[:5]  # Return max 5 suggestions

    except Exception as e:
        print(f"ApiFreeLLM suggestions error: {e}")
        return generate_fallback_suggestions(user_profile, context)

def generate_career_predictions(user_profile: Dict, skills: List[Dict], interests: List[Dict]) -> List[Dict]:
    """Generate comprehensive career predictions using ApiFreeLLM"""

    if not apifreellm_client.available:
        return [{
            'rank': 1,
            'career_path': 'AI Service Unavailable',
            'confidence': 0.0,
            'reasons': 'Career prediction service is currently unavailable. Please try again later.'
        }]

    try:
        # Prepare comprehensive user context
        user_context = f"""
        STUDENT PROFILE ANALYSIS:

        Academic Information:
        - Academic Performance: {user_profile.get('percentage', 'N/A')}% (Grade/Percentage)
        - Major/Field of Study: {user_profile.get('major', 'N/A')}
        - Academic Level: {user_profile.get('academic_level', 'N/A')}
        - Leadership Experience: {user_profile.get('leadership_experience', 'N/A')}
        """

        if skills:
            user_context += "\n        Skills Profile:"
            for skill in skills:
                user_context += f"\n        - {skill['skill_name']} (Proficiency: {skill['proficiency_level']})"

        if interests:
            user_context += "\n        Interests Profile:"
            for interest in interests:
                user_context += f"\n        - {interest['interest_name']} (Level: {interest['interest_level']})"

        prompt = f"""
        {user_context}

        Based on this comprehensive student profile, provide 5 career recommendations in JSON format.

        For each career recommendation, provide:
        - rank: Position in recommendation list (1-5)
        - career_path: Specific career title
        - confidence: Confidence score as decimal (0.6-0.95 range)
        - reasons: Detailed explanation of why this career fits this student

        Return ONLY valid JSON in this exact format:
        [
          {{
            "rank": 1,
            "career_path": "Career Title",
            "confidence": 0.85,
            "reasons": "Detailed explanation of fit based on student's profile"
          }}
        ]

        IMPORTANT GUIDELINES:
        - Confidence scores should reflect realistic alignment (0.6-0.95 range)
        - Provide diverse career options across different industries when possible
        - Focus on specific, actionable career titles rather than broad categories
        - Ensure reasoning is detailed and personalized to THIS specific student
        - Consider both traditional and emerging career paths in their field
        """

        response = apifreellm_client.chat(prompt)
        response_text = response.strip()

        # Try to extract JSON from the response
        import json
        import re

        # Look for JSON array in the response
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if json_match:
            try:
                json_str = json_match.group(0)
                predictions_data = json.loads(json_str)

                # Validate and format the predictions
                formatted_predictions = []
                for i, pred in enumerate(predictions_data[:5]):  # Limit to 5
                    formatted_pred = {
                        'rank': pred.get('rank', i + 1),
                        'career_path': pred.get('career_path', 'Unknown Career'),
                        'confidence': float(pred.get('confidence', 0.7)),
                        'reasons': pred.get('reasons', 'No specific reasoning provided')
                    }
                    formatted_predictions.append(formatted_pred)

                if formatted_predictions:
                    return formatted_predictions

            except (json.JSONDecodeError, ValueError, KeyError) as e:
                print(f"Error parsing ApiFreeLLM predictions JSON: {e}")

        # Fallback: parse text response manually
        return parse_text_predictions(response_text, user_profile, skills, interests)

    except Exception as e:
        print(f"ApiFreeLLM career predictions error: {e}")
        return [{
            'rank': 1,
            'career_path': 'AI Service Error',
            'confidence': 0.0,
            'reasons': 'Career prediction service encountered an error. Please try again later.'
        }]

def parse_text_predictions(text: str, user_profile: Dict, skills: List[Dict], interests: List[Dict]) -> List[Dict]:
    """Parse ApiFreeLLM text response when JSON parsing fails"""
    try:
        lines = text.split('\n')
        predictions = []
        current_career = None
        current_confidence = 0.7
        current_reasons = ""

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Look for career titles (often numbered or bulleted)
            if any(pattern in line.lower() for pattern in ['1.', '2.', '3.', '4.', '5.', 'career:', 'job:', 'position:']):
                # Save previous career if exists
                if current_career:
                    predictions.append({
                        'rank': len(predictions) + 1,
                        'career_path': current_career,
                        'confidence': current_confidence,
                        'reasons': current_reasons or f"Suitable for {user_profile.get('major', 'your')} background"
                    })

                # Extract new career name
                import re
                career_match = re.search(r'(?:\d+\.?\s*)?(.+?)(?:\s*[-:]|$)', line)
                if career_match:
                    current_career = career_match.group(1).strip()
                    current_reasons = ""

            # Look for confidence scores
            elif 'confidence' in line.lower() or '%' in line:
                import re
                conf_match = re.search(r'(\d+(?:\.\d+)?)%?', line)
                if conf_match:
                    conf_val = float(conf_match.group(1))
                    current_confidence = conf_val / 100 if conf_val > 1 else conf_val

            # Collect reasoning text
            elif current_career and line and not line.startswith('#'):
                current_reasons += " " + line

        # Add the last career
        if current_career:
            predictions.append({
                'rank': len(predictions) + 1,
                'career_path': current_career,
                'confidence': current_confidence,
                'reasons': current_reasons or f"Suitable for {user_profile.get('major', 'your')} background"
            })

        # If we got good predictions, return them
        if len(predictions) >= 2:
            return predictions[:5]

    except Exception as e:
        print(f"Error parsing ApiFreeLLM text predictions: {e}")

    # Final fallback when text parsing fails
    return [{
        'rank': 1,
        'career_path': 'AI Parsing Error',
        'confidence': 0.0,
        'reasons': 'Unable to parse AI response. Please try again later.'
    }]

def generate_fallback_qa_response(question: str, user_profile: Dict, career_context: str = None) -> str:
    """Generate fallback Q&A response when AI service is unavailable"""
    return f"Thank you for your question: '{question}'. Our AI career counselor is currently unavailable. Please try again later or contact our support team for assistance."

def generate_fallback_suggestions(user_profile: Dict, context: str = 'general') -> List[str]:
    """Generate fallback suggestions when AI service is unavailable"""
    base_suggestions = [
        "What skills should I develop for my chosen career path?",
        "How can I gain relevant experience while still in school?",
        "What are the current job market trends in my field?",
        "How should I prepare for job interviews in my industry?",
        "What networking strategies work best for new graduates?"
    ]

    # Return a selection of 5 suggestions
    import random
    return random.sample(base_suggestions, min(5, len(base_suggestions)))
