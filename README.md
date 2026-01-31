# AI Job Application Email Generator 🚀

Generate personalized, professional job application emails automatically using AI! Upload a job URL and your resume PDF, and get a beautifully formatted email ready to send.

## ✨ Features

- 🔗 **Job URL Scraping** - Extract job details from any job posting URL
- 📄 **PDF Resume Parser** - Supports both text-based and scanned PDFs with OCR
- 🤖 **AI-Powered Email Generation** - Uses GPT-4 or Claude via LangGraph
- 🎨 **Beautiful HTML Templates** - Professional email templates with responsive design
- 📊 **Smart Matching** - Automatically matches your skills with job requirements
- 💾 **MongoDB Storage** - Store users and application data

## 🏗️ Architecture

```
Job URL + Resume PDF
    ↓
Flask API (routes.py)
    ↓
├─ Web Scraper (extracts job post)
├─ PDF Parser (extracts resume text)
    ↓
LangGraph AI Agent
    ↓
├─ Extract job info
├─ Extract keywords
├─ Match skills
├─ Generate email
    ↓
Email Template Engine
    ↓
HTML + Plain Text Email ✅
```

## 📁 Project Structure

```
AI_task/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── agents/
│   │   └── job_email_agent.py   # LangGraph AI agent
│   ├── main/
│   │   ├── model.py             # MongoDB Database class
│   │   └── config.py            # Configuration
│   ├── models.py                # MongoDB helpers
│   ├── routes.py                # API endpoints
│   └── utils/
│       ├── extractors.py        # Job URL & PDF extractors
│       └── email_templates.py   # HTML email templates
├── run.py                       # App entry point
├── requirements.txt             # Dependencies
├── .env                         # Configuration (create this)
└── README.md                    # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**For OCR support (scanned PDFs):**

```bash
# macOS
brew install tesseract poppler

# Ubuntu/Debian
sudo apt-get install tesseract-ocr poppler-utils

# Windows - Download from:
# https://github.com/UB-Mannheim/tesseract/wiki
```

### 2. Configure Environment

Create `.env` file:

```env
# Flask
FLASK_ENV=dev
PORT=5000

# MongoDB
MONGO_DATABASE_HOST=localhost
MONGO_DATABASE_PORT=27017
MONGO_DATABASE_NAME=flask_app_db
MONGO_DATABASE_USERNAME=
MONGO_DATABASE_PASSWORD=

# AI Model (choose one)
OPENAI_API_KEY=sk-your-openai-key-here
# OR
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key-here
```

**Get API Keys:**
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/settings/keys

### 3. Start MongoDB

```bash
# macOS
brew services start mongodb-community

# Linux
sudo systemctl start mongod

# Or use MongoDB Atlas (cloud)
```

### 4. Run the App

```bash
python run.py
```

App runs on `http://localhost:5000`

## 📡 API Endpoints

### **Generate Email from Job URL & PDF Resume**

**`POST /api/agent/generate-job-email-from-files`**

```bash
curl -X POST http://localhost:5000/api/agent/generate-job-email-from-files \
  -F "job_url=https://www.linkedin.com/jobs/view/123456789" \
  -F "resume=@/path/to/resume.pdf" \
  -F "model_provider=openai"
```

**Response:**

```json
{
  "success": true,
  "company_name": "TechCorp",
  "job_title": "Senior Python Developer",
  "extracted_keywords": ["Python", "Flask", "MongoDB", "AWS"],
  "matched_skills": ["6 years Python", "Flask APIs", "MongoDB expertise"],
  "email": {
    "subject": "Application for Senior Python Developer at TechCorp",
    "plain_text": "Dear Hiring Manager...",
    "html": "<html>Beautiful formatted email...</html>",
    "preview": "I am writing to express..."
  }
}
```

### **Generate Email from Text (Alternative)**

**`POST /api/agent/generate-job-email`**

```bash
curl -X POST http://localhost:5000/api/agent/generate-job-email \
  -H "Content-Type: application/json" \
  -d '{
    "job_post": "Senior Python Developer...",
    "resume": "My resume text...",
    "model_provider": "openai"
  }'
```

## 🎨 Email Template Preview

The generated emails include:
- ✅ Professional gradient header
- ✅ Clean, readable body
- ✅ Highlighted skills section
- ✅ Professional signature
- ✅ Responsive design (mobile-friendly)
- ✅ Both HTML and plain text versions

## 🐍 Python Usage Example

```python
import requests

# Prepare request
url = "http://localhost:5000/api/agent/generate-job-email-from-files"
files = {'resume': open('my_resume.pdf', 'rb')}
data = {
    'job_url': 'https://jobs.company.com/position/123',
    'model_provider': 'openai'
}

# Generate email
response = requests.post(url, files=files, data=data)
result = response.json()

if result['success']:
    # Get formatted email
    html_email = result['email']['html']
    subject = result['email']['subject']
    
    # Save to file
    with open('application_email.html', 'w') as f:
        f.write(html_email)
    
    print(f"✅ Email generated!")
    print(f"Subject: {subject}")
    print(f"Company: {result['company_name']}")
    print(f"Matched Skills: {len(result['matched_skills'])}")
```

## 🎯 Supported Job Sites

Works with most job posting sites:
- ✅ LinkedIn Jobs
- ✅ Indeed
- ✅ Glassdoor
- ✅ Company career pages
- ✅ AngelList
- ✅ Stack Overflow Jobs
- ✅ Remote.co
- ✅ Any website with job postings

## 🧠 How It Works

### **1. Job URL Extraction**
- Fetches webpage with proper user-agent
- Parses HTML with BeautifulSoup
- Intelligently finds job description
- Removes navigation/ads/scripts
- Cleans and normalizes text

### **2. Resume PDF Extraction**
- First tries text-based extraction (fast)
- Falls back to OCR if needed (for scanned PDFs)
- Converts PDF pages to images
- Runs Tesseract OCR
- Cleans and normalizes output

### **3. LangGraph AI Workflow**
```
Step 1: Extract company name & job title
    ↓
Step 2: Extract keywords from job post
    ↓
Step 3: Match resume with requirements
    ↓
Step 4: Generate personalized email
```

### **4. Email Template Generation**
- Parses AI-generated text
- Applies beautiful HTML template
- Creates both HTML and plain text versions
- Returns ready-to-send email

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| Flask | Web framework |
| pymongo | MongoDB driver |
| LangGraph | AI workflow orchestration |
| LangChain | LLM integration |
| BeautifulSoup4 | Web scraping |
| PyPDF2/pdfplumber | PDF text extraction |
| pytesseract | OCR for scanned PDFs |
| requests | HTTP requests |

## 🔧 Configuration

Edit `.env` for:
- **Flask settings** (port, debug mode)
- **MongoDB connection** (host, port, database)
- **AI provider** (OpenAI or Anthropic)

## 💡 Tips for Best Results

1. **Job URLs**: Use direct job posting URLs, not search results
2. **Resume PDFs**: Clear, readable PDFs work best (scanned also supported)
3. **API Keys**: Valid OpenAI or Anthropic key required
4. **MongoDB**: Must be running before starting the app

## 🚨 Troubleshooting

### "Failed to extract job posting"
- Check if URL is accessible
- Some sites block scrapers (use company career pages)
- Try copying job text manually as fallback

### "Failed to extract resume"
- Ensure PDF is not corrupted
- For scanned PDFs, install Tesseract OCR
- Try converting PDF to text first

### "API Key not found"
- Check `.env` file exists
- Verify `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set
- Restart Flask app after adding keys

### "MongoDB connection failed"
- Start MongoDB: `brew services start mongodb-community`
- Check `MONGO_DATABASE_HOST` in `.env`
- Or use MongoDB Atlas (cloud)

## 📈 Future Enhancements

- [ ] Add email sending functionality
- [ ] Store generated emails in database
- [ ] Track application status
- [ ] Batch processing for multiple jobs
- [ ] Browser extension
- [ ] Mobile app
- [ ] Resume builder integration

## 🤝 Contributing

This is a standalone tool for automating job applications. Feel free to:
- Add more email templates
- Improve job site compatibility
- Enhance AI prompts
- Add new features

## 📄 License

MIT License - Use freely for your job search!

---

**Built with ❤️ to help job seekers save time and land interviews!**

Made with: Flask, MongoDB, LangGraph, OpenAI/Claude, BeautifulSoup, and Tesseract OCR
