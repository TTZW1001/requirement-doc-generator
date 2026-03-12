from openai import OpenAI
import os

class AIClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = None
        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.deepseek.com"
            )

    def is_configured(self):
        return bool(self.api_key) and bool(self.client)

    def analyze_requirements(self, project_name, description, style):
        if not self.is_configured():
            raise ValueError("API Key not configured")

        prompt = f"""
        Role: Professional Software Architect and Product Manager.
        Task: Analyze the following project and recommend a technology stack and generating a requirement document outline.
        
        Project Name: {project_name}
        Description: {description}
        Style/Vibe: {style}
        
        Output Format (JSON):
        {{
            "recommended_stack": {{
                "frontend": "...",
                "backend": "...",
                "database": "...",
                "others": "..."
            }},
            "risk_assessment": "...",
            "development_time_estimate": "..."
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that analyzes software projects. Output JSON only."},
                    {"role": "user", "content": prompt}
                ],
                stream=False
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"AI Analysis Failed: {str(e)}")

    def analyze_detailed_requirements(self, project_name, description, style):
        if not self.is_configured():
            raise ValueError("API Key not configured")

        prompt = f"""
        Role: Product Manager.
        Task: Break down the following project into detailed functional requirements.
        
        Project Name: {project_name}
        Description: {description}
        Style: {style}
        
        Output: A concise bulleted list (Markdown format). Do not include introductory text or explanations. 
        Format example:
        - User Login: Support email/password and OAuth.
        - Dashboard: Display key metrics and charts.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a professional product manager."},
                    {"role": "user", "content": prompt}
                ],
                stream=False
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Analysis Failed: {str(e)}")

    def generate_document(self, project_name, description, tech_stack, style, detailed_req=""):
        if not self.is_configured():
            raise ValueError("API Key not configured")

        prompt = f"""
        Role: Senior Technical Writer.
        Task: Write a comprehensive Requirement Document for the following project.
        
        Project Name: {project_name}
        Description: {description}
        Technology Stack: {tech_stack}
        UI Style: {style}
        
        Detailed Requirements (incorporate these):
        {detailed_req}
        
        Requirements:
        1. Use Markdown format.
        2. Structure:
           - Project Overview
           - Functional Requirements (based on Detailed Requirements)
           - Non-Functional Requirements
           - Technology Architecture
           - UI/UX Design
           - Development Plan
           - Risk Assessment
        3. Be detailed and professional.
        """

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a professional technical writer."},
                    {"role": "user", "content": prompt}
                ],
                stream=False,
                max_tokens=8192
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Document Generation Failed: {str(e)}")

