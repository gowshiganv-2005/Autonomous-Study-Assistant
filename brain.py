import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

load_dotenv()

class StudyBrain:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None

    def generate_plan(self, goal):
        prompt = f"""
        You are an expert Study Planner AI. 
        Goal: {goal}
        
        Task: 
        1. Split the syllabus/goal into logical topics.
        2. Create a daily study roadmap for the next 7 days (or an appropriate duration).
        3. Assign specific targets for each day.
        
        Return the result ONLY as a valid JSON object with this structure:
        {{
            "goal": "{goal}",
            "syllabus": ["topic1", "topic2", ...],
            "roadmap": [
                {{
                    "day": 1,
                    "topics": ["..."],
                    "targets": ["..."],
                    "status": "pending"
                }},
                ...
            ]
        }}
        """
        if not self.model:
            return {"error": "API Key not found. Please set GOOGLE_API_KEY."}
        
        try:
            response = self.model.generate_content(prompt)
            # Clean possible markdown formatting
            text = response.text.replace('```json', '').replace('```', '').strip()
            return json.loads(text)
        except Exception as e:
            return {"error": str(e)}

    def get_chat_response(self, message, context):
        prompt = f"""
        You are a Study Assistant Agent. 
        Current Context: {context}
        User says: {message}
        
        Respond helpfully, encouragingly, and suggest updates to the study plan if needed.
        """
        if not self.model:
            return "I need an API Key to function. Please provide one in the sidebar."
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error: {str(e)}"
