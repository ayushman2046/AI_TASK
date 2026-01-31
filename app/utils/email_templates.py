"""
Email Templates for Job Application
"""
from datetime import datetime


class EmailTemplate:
    """
    Professional email templates for job applications
    """
    
    @staticmethod
    def create_html_email(subject: str, content: dict) -> str:
        """
        Create a beautiful HTML email template
        
        Args:
            subject: Email subject line
            content: Dictionary with email components
                - greeting: Opening greeting
                - intro: Introduction paragraph
                - body_paragraphs: List of main body paragraphs
                - skills_highlights: List of key skills/achievements
                - closing: Closing paragraph
                - signature: Email signature
                
        Returns:
            HTML email string
        """
        skills_html = ""
        if content.get('skills_highlights'):
            skills_items = "".join([
                f'<li style="margin-bottom: 8px; color: #2c3e50;">{skill}</li>'
                for skill in content['skills_highlights']
            ])
            skills_html = f"""
            <div style="margin: 20px 0;">
                <p style="font-weight: 600; color: #2c3e50; margin-bottom: 10px;">Key Qualifications:</p>
                <ul style="list-style-type: none; padding-left: 0;">
                    {skills_items}
                </ul>
            </div>
            """
        
        body_paragraphs_html = ""
        if content.get('body_paragraphs'):
            body_paragraphs_html = "".join([
                f'<p style="margin: 15px 0; line-height: 1.6; color: #34495e;">{para}</p>'
                for para in content['body_paragraphs']
            ])
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f6f9;">
    <div style="max-width: 600px; margin: 40px auto; background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        
        <!-- Header -->
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px 40px; text-align: center;">
            <h1 style="color: #ffffff; margin: 0; font-size: 24px; font-weight: 600;">
                {subject}
            </h1>
        </div>
        
        <!-- Content -->
        <div style="padding: 40px;">
            
            <!-- Greeting -->
            <p style="margin: 0 0 20px 0; font-size: 16px; color: #2c3e50; font-weight: 500;">
                {content.get('greeting', 'Dear Hiring Manager,')}
            </p>
            
            <!-- Introduction -->
            <p style="margin: 15px 0; line-height: 1.6; color: #34495e; font-size: 15px;">
                {content.get('intro', '')}
            </p>
            
            <!-- Body Paragraphs -->
            {body_paragraphs_html}
            
            <!-- Skills Highlights -->
            {skills_html}
            
            <!-- Closing -->
            <p style="margin: 20px 0 15px 0; line-height: 1.6; color: #34495e; font-size: 15px;">
                {content.get('closing', '')}
            </p>
            
            <!-- Signature -->
            <div style="margin-top: 30px; padding-top: 20px; border-top: 2px solid #e8e8e8;">
                <p style="margin: 5px 0; color: #2c3e50; font-weight: 600;">
                    {content.get('signature_name', 'Best regards,')}
                </p>
                {f'<p style="margin: 5px 0; color: #7f8c8d; font-size: 14px;">{content.get("signature_email", "")}</p>' if content.get('signature_email') else ''}
                {f'<p style="margin: 5px 0; color: #7f8c8d; font-size: 14px;">{content.get("signature_phone", "")}</p>' if content.get('signature_phone') else ''}
                {f'<p style="margin: 5px 0; color: #7f8c8d; font-size: 14px;"><a href="{content.get("signature_linkedin", "")}" style="color: #667eea; text-decoration: none;">LinkedIn Profile</a></p>' if content.get('signature_linkedin') else ''}
            </div>
            
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 40px; text-align: center; border-top: 1px solid #e8e8e8;">
            <p style="margin: 0; color: #95a5a6; font-size: 12px;">
                Generated on {datetime.now().strftime('%B %d, %Y')}
            </p>
        </div>
        
    </div>
</body>
</html>
        """
        return html.strip()
    
    @staticmethod
    def parse_plain_text_email(email_text: str) -> dict:
        """
        Parse plain text email into components for HTML template
        
        Args:
            email_text: Plain text email
            
        Returns:
            Dictionary with parsed components
        """
        lines = email_text.strip().split('\n')
        
        # Extract subject
        subject = "Job Application"
        if lines and lines[0].lower().startswith('subject:'):
            subject = lines[0].replace('Subject:', '').replace('subject:', '').strip()
            lines = lines[1:]
        
        # Clean up lines
        lines = [line.strip() for line in lines if line.strip()]
        
        # Initialize components
        greeting = "Dear Hiring Manager,"
        intro = ""
        body_paragraphs = []
        skills_highlights = []
        closing = ""
        signature_name = "Best regards"
        
        # Parse content
        current_section = "intro"
        paragraph_buffer = []
        
        for i, line in enumerate(lines):
            # Detect greeting
            if i == 0 and (line.lower().startswith('dear') or line.lower().startswith('hello')):
                greeting = line
                continue
            
            # Detect bullet points or skills
            if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                skill = line.lstrip('•-* ').strip()
                if skill:
                    skills_highlights.append(skill)
                continue
            
            # Detect signature
            if any(keyword in line.lower() for keyword in ['best regards', 'sincerely', 'thank you', 'yours']):
                if paragraph_buffer:
                    if not intro:
                        intro = ' '.join(paragraph_buffer)
                    else:
                        body_paragraphs.append(' '.join(paragraph_buffer))
                    paragraph_buffer = []
                signature_name = line
                current_section = "signature"
                continue
            
            # Build paragraphs
            if line:
                paragraph_buffer.append(line)
            elif paragraph_buffer:
                # Empty line indicates paragraph break
                paragraph_text = ' '.join(paragraph_buffer)
                if not intro:
                    intro = paragraph_text
                elif current_section != "closing":
                    body_paragraphs.append(paragraph_text)
                    current_section = "closing"
                else:
                    closing = paragraph_text
                paragraph_buffer = []
        
        # Handle remaining buffer
        if paragraph_buffer:
            paragraph_text = ' '.join(paragraph_buffer)
            if not closing and body_paragraphs:
                closing = paragraph_text
            elif not intro:
                intro = paragraph_text
            else:
                body_paragraphs.append(paragraph_text)
        
        return {
            'subject': subject,
            'greeting': greeting,
            'intro': intro,
            'body_paragraphs': body_paragraphs,
            'skills_highlights': skills_highlights,
            'closing': closing,
            'signature_name': signature_name
        }
    
    @staticmethod
    def format_email(plain_text_email: str, candidate_info: dict = None) -> dict:
        """
        Convert plain text email to formatted HTML
        
        Args:
            plain_text_email: Plain text email from AI
            candidate_info: Optional candidate information
                - name: Candidate name
                - email: Email address
                - phone: Phone number
                - linkedin: LinkedIn URL
                
        Returns:
            Dictionary with plain_text and html versions
        """
        # Parse plain text
        parsed = EmailTemplate.parse_plain_text_email(plain_text_email)
        
        # Add candidate info to signature
        if candidate_info:
            parsed['signature_name'] = candidate_info.get('name', parsed['signature_name'])
            parsed['signature_email'] = candidate_info.get('email', '')
            parsed['signature_phone'] = candidate_info.get('phone', '')
            parsed['signature_linkedin'] = candidate_info.get('linkedin', '')
        
        # Generate HTML
        html_email = EmailTemplate.create_html_email(
            subject=parsed['subject'],
            content=parsed
        )
        
        return {
            'subject': parsed['subject'],
            'plain_text': plain_text_email,
            'html': html_email,
            'preview': parsed.get('intro', '')[:100] + '...' if parsed.get('intro') else ''
        }


def create_simple_template(company_name: str, job_title: str, content: str) -> str:
    """
    Create a simple, clean HTML email template
    
    Args:
        company_name: Company name
        job_title: Job title
        content: Email body content
        
    Returns:
        HTML string
    """
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 20px auto; padding: 20px; }}
        .header {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        .content {{ margin: 20px 0; }}
        .highlight {{ background-color: #f0f8ff; padding: 15px; border-left: 4px solid #3498db; margin: 15px 0; }}
        .signature {{ margin-top: 30px; color: #555; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Application for {job_title} at {company_name}</h2>
        </div>
        <div class="content">
            {content}
        </div>
    </div>
</body>
</html>
    """
