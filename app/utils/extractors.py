"""
Utilities for extracting text from job URLs and PDF resumes
"""
import requests
from bs4 import BeautifulSoup
import PyPDF2
import pdfplumber
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io
import re


class JobURLExtractor:
    """
    Extract job posting text from URL
    """
    
    @staticmethod
    def extract_from_url(url: str) -> dict:
        """
        Extract job posting content from a URL
        
        Args:
            url: Job posting URL
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Set headers to mimic a browser
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            # Fetch the page
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Try to find job-specific containers (common patterns)
            job_content = None
            
            # Try common job posting container classes/ids
            selectors = [
                {'class': 'job-description'},
                {'class': 'job-details'},
                {'class': 'jobDescription'},
                {'class': 'job-posting'},
                {'id': 'job-description'},
                {'id': 'jobDescription'},
                {'role': 'main'},
                {'class': 'content'},
            ]
            
            for selector in selectors:
                job_content = soup.find('div', selector) or soup.find('section', selector)
                if job_content:
                    break
            
            # If no specific container found, use the main content
            if not job_content:
                job_content = soup.find('main') or soup.find('article') or soup.body
            
            # Extract text
            if job_content:
                text = job_content.get_text(separator='\n', strip=True)
            else:
                text = soup.get_text(separator='\n', strip=True)
            
            # Clean up text
            text = JobURLExtractor._clean_text(text)
            
            # Extract title
            title = None
            title_tag = soup.find('h1') or soup.find('title')
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            # Extract company name (try meta tags)
            company = None
            company_meta = soup.find('meta', {'property': 'og:site_name'}) or \
                          soup.find('meta', {'name': 'company'})
            if company_meta and company_meta.get('content'):
                company = company_meta['content']
            
            return {
                'success': True,
                'text': text,
                'title': title,
                'company': company,
                'url': url,
                'word_count': len(text.split())
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f"Failed to fetch URL: {str(e)}",
                'text': '',
                'url': url
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to parse content: {str(e)}",
                'text': '',
                'url': url
            }
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove multiple newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove multiple spaces
        text = re.sub(r' {2,}', ' ', text)
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(line for line in lines if line)
        return text


class ResumeExtractor:
    """
    Extract text from PDF resumes (with OCR support for scanned PDFs)
    """
    
    @staticmethod
    def extract_from_pdf(pdf_file) -> dict:
        """
        Extract text from PDF file (supports both text-based and scanned PDFs)
        
        Args:
            pdf_file: File object or bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Read PDF bytes
            if hasattr(pdf_file, 'read'):
                pdf_bytes = pdf_file.read()
            else:
                pdf_bytes = pdf_file
            
            # Try text-based extraction first (faster)
            text = ResumeExtractor._extract_text_based(pdf_bytes)
            
            # If text extraction yields too little text, try OCR
            if len(text.strip()) < 100:
                print("Text extraction yielded minimal content, trying OCR...")
                text = ResumeExtractor._extract_with_ocr(pdf_bytes)
            
            # Clean text
            text = ResumeExtractor._clean_text(text)
            
            return {
                'success': True,
                'text': text,
                'word_count': len(text.split()),
                'char_count': len(text)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to extract text from PDF: {str(e)}",
                'text': ''
            }
    
    @staticmethod
    def _extract_text_based(pdf_bytes: bytes) -> str:
        """Extract text from text-based PDF"""
        text_parts = []
        
        # Try with pdfplumber first (better formatting)
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            with pdfplumber.open(pdf_file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            
            if text_parts:
                return '\n\n'.join(text_parts)
        except Exception as e:
            print(f"pdfplumber failed: {e}")
        
        # Fallback to PyPDF2
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            
            return '\n\n'.join(text_parts)
        except Exception as e:
            print(f"PyPDF2 failed: {e}")
            return ''
    
    @staticmethod
    def _extract_with_ocr(pdf_bytes: bytes) -> str:
        """Extract text from scanned PDF using OCR"""
        try:
            # Convert PDF pages to images
            images = convert_from_bytes(pdf_bytes)
            
            text_parts = []
            for i, image in enumerate(images):
                print(f"OCR processing page {i+1}/{len(images)}...")
                
                # Perform OCR on the image
                page_text = pytesseract.image_to_string(image)
                if page_text.strip():
                    text_parts.append(page_text)
            
            return '\n\n'.join(text_parts)
            
        except Exception as e:
            print(f"OCR failed: {e}")
            return ''
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove multiple newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove multiple spaces
        text = re.sub(r' {2,}', ' ', text)
        # Remove non-printable characters
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t')
        # Remove leading/trailing whitespace
        text = text.strip()
        return text


# Helper function for file validation
def is_valid_pdf(file) -> bool:
    """Check if uploaded file is a valid PDF"""
    if not file:
        return False
    
    # Check file extension
    if not file.filename.lower().endswith('.pdf'):
        return False
    
    # Check MIME type
    if file.content_type and file.content_type != 'application/pdf':
        return False
    
    return True


def is_valid_url(url: str) -> bool:
    """Check if string is a valid URL"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None
