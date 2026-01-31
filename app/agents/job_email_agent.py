"""
LangGraph Agent for Job Application Email Generation
"""
from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()


class JobApplicationState(TypedDict):
    """State for the job application agent"""
    job_post: str
    resume: str
    extracted_keywords: List[str]
    matched_skills: List[str]
    company_name: str
    job_title: str
    personalized_email: str
    error: str


class JobEmailAgent:
    """
    LangGraph Agent for generating personalized job application emails
    """
    
    def __init__(self, model_provider="openai"):
        """
        Initialize the agent with specified LLM provider
        
        Args:
            model_provider: "openai" or "anthropic" (Claude)
        """
        self.model_provider = model_provider
        
        if model_provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.7,
                api_key=api_key
            )
        elif model_provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
            self.llm = ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.7,
                api_key=api_key
            )
        else:
            raise ValueError("model_provider must be 'openai' or 'anthropic'")
        
        # Build the LangGraph workflow
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph state machine"""
        workflow = StateGraph(JobApplicationState)
        
        # Add nodes (steps in the workflow)
        workflow.add_node("extract_job_info", self.extract_job_info)
        workflow.add_node("extract_keywords", self.extract_keywords)
        workflow.add_node("match_resume", self.match_resume)
        workflow.add_node("generate_email", self.generate_email)
        
        # Define the workflow edges
        workflow.set_entry_point("extract_job_info")
        workflow.add_edge("extract_job_info", "extract_keywords")
        workflow.add_edge("extract_keywords", "match_resume")
        workflow.add_edge("match_resume", "generate_email")
        workflow.add_edge("generate_email", END)
        
        return workflow.compile()
    
    def extract_job_info(self, state: JobApplicationState) -> JobApplicationState:
        """
        Step 1: Extract company name and job title from job post
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert at analyzing job postings.
Extract the company name and job title from the given job post.
Return ONLY a JSON object with 'company_name' and 'job_title' keys.
If not found, use 'Unknown' as the value."""),
            HumanMessage(content=f"Job Post:\n{state['job_post']}")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            content = response.content
            
            # Parse JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                state["company_name"] = data.get("company_name", "Unknown")
                state["job_title"] = data.get("job_title", "Unknown")
            else:
                state["company_name"] = "Unknown"
                state["job_title"] = "Unknown"
                
        except Exception as e:
            state["error"] = f"Error extracting job info: {str(e)}"
            state["company_name"] = "Unknown"
            state["job_title"] = "Unknown"
        
        return state
    
    def extract_keywords(self, state: JobApplicationState) -> JobApplicationState:
        """
        Step 2: Extract key requirements and skills from job post
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert at analyzing job requirements.
Extract the most important keywords, skills, and qualifications from the job post.
Return ONLY a JSON array of strings (keywords).
Focus on: technical skills, soft skills, qualifications, tools, and technologies."""),
            HumanMessage(content=f"Job Post:\n{state['job_post']}")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            content = response.content
            
            # Parse JSON array from response
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                keywords = json.loads(json_match.group())
                state["extracted_keywords"] = keywords
            else:
                state["extracted_keywords"] = []
                
        except Exception as e:
            state["error"] = f"Error extracting keywords: {str(e)}"
            state["extracted_keywords"] = []
        
        return state
    
    def match_resume(self, state: JobApplicationState) -> JobApplicationState:
        """
        Step 3: Match resume with job requirements and find relevant skills
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert at matching candidate skills with job requirements.
Given a resume and job keywords, identify which skills from the resume match the job requirements.
Return ONLY a JSON array of strings (matched skills with brief context).
Be specific and highlight relevant experience."""),
            HumanMessage(content=f"""Resume:
{state['resume']}

Job Keywords:
{', '.join(state['extracted_keywords'])}

Find matching skills and experiences from the resume that align with these job keywords.""")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            content = response.content
            
            # Parse JSON array from response
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                matched_skills = json.loads(json_match.group())
                state["matched_skills"] = matched_skills
            else:
                state["matched_skills"] = []
                
        except Exception as e:
            state["error"] = f"Error matching resume: {str(e)}"
            state["matched_skills"] = []
        
        return state
    
    def generate_email(self, state: JobApplicationState) -> JobApplicationState:
        """
        Step 4: Generate personalized email to HR
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert at writing professional, personalized job application emails.
Create a compelling email that:
1. Addresses the HR/Hiring Manager professionally
2. Mentions the specific job title and company
3. Highlights 2-3 most relevant skills/experiences from the matched skills
4. Shows genuine interest and enthusiasm
5. Includes a clear call-to-action
6. Is concise (150-200 words)
7. Has a professional yet warm tone

Format: Subject line + Email body"""),
            HumanMessage(content=f"""Generate a job application email with these details:

Company: {state['company_name']}
Job Title: {state['job_title']}
Matched Skills/Experience:
{chr(10).join('- ' + skill for skill in state['matched_skills'][:5])}

Job Requirements:
{', '.join(state['extracted_keywords'][:10])}""")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            state["personalized_email"] = response.content
        except Exception as e:
            state["error"] = f"Error generating email: {str(e)}"
            state["personalized_email"] = ""
        
        return state
    
    def run(self, job_post: str, resume: str) -> dict:
        """
        Run the complete workflow
        
        Args:
            job_post: The job posting text
            resume: The candidate's resume text
            
        Returns:
            Dictionary with email and analysis results
        """
        initial_state = {
            "job_post": job_post,
            "resume": resume,
            "extracted_keywords": [],
            "matched_skills": [],
            "company_name": "",
            "job_title": "",
            "personalized_email": "",
            "error": ""
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        return {
            "company_name": final_state["company_name"],
            "job_title": final_state["job_title"],
            "extracted_keywords": final_state["extracted_keywords"],
            "matched_skills": final_state["matched_skills"],
            "email": final_state["personalized_email"],
            "error": final_state.get("error", "")
        }


# Example usage
if __name__ == "__main__":
    # Initialize agent (use "openai" or "anthropic")
    agent = JobEmailAgent(model_provider="openai")
    
    # Example job post
    example_job_post = """
    Senior Python Developer - TechCorp Inc.
    
    We are looking for an experienced Python developer to join our team.
    
    Requirements:
    - 5+ years of Python development experience
    - Strong knowledge of Flask/Django frameworks
    - Experience with MongoDB or PostgreSQL
    - RESTful API development
    - Docker and Kubernetes
    - AWS or GCP experience
    - Strong problem-solving skills
    - Excellent communication abilities
    
    Nice to have:
    - Machine Learning experience
    - React.js knowledge
    - CI/CD pipeline setup
    """
    
    # Example resume
    example_resume = """
    John Doe
    Senior Software Engineer
    
    Experience:
    - 6 years of Python development
    - Built RESTful APIs using Flask and FastAPI
    - Designed and implemented MongoDB databases
    - Deployed applications on AWS using Docker
    - Led a team of 3 developers
    - Strong background in problem-solving and algorithm design
    
    Skills:
    Python, Flask, MongoDB, Docker, AWS, Git, RESTful APIs, PostgreSQL
    """
    
    # Run the agent
    print("🚀 Running Job Email Agent...\n")
    result = agent.run(example_job_post, example_resume)
    
    print(f"📊 Analysis Results:")
    print(f"Company: {result['company_name']}")
    print(f"Job Title: {result['job_title']}")
    print(f"\n🔑 Extracted Keywords: {', '.join(result['extracted_keywords'][:10])}")
    print(f"\n✅ Matched Skills:")
    for skill in result['matched_skills'][:5]:
        print(f"  - {skill}")
    print(f"\n📧 Generated Email:")
    print("=" * 60)
    print(result['email'])
    print("=" * 60)
    
    if result['error']:
        print(f"\n⚠️  Error: {result['error']}")
