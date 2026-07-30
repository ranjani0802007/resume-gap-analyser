import PyPDF2
import docx
import re
import spacy
from datetime import datetime
import dateparser
import nltk
from nltk.corpus import stopwords
import json

# Download required NLTK data
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('averaged_perceptron_tagger')

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

class ResumeParser:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF file"""
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return text
    
    def extract_text_from_docx(self, docx_path):
        """Extract text from DOCX file"""
        text = ""
        try:
            doc = docx.Document(docx_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
        return text
    
    def extract_text(self, file_path):
        """Extract text based on file extension"""
        if file_path.endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif file_path.endswith('.docx') or file_path.endswith('.doc'):
            return self.extract_text_from_docx(file_path)
        else:
            # Try to read as plain text
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            except:
                return ""
    
    def extract_education(self, text):
        """Extract education information"""
        education_patterns = [
            r'(?:Bachelor|Master|PhD|B\.?[A-Z]\.?|M\.?[A-Z]\.?|Doctorate).*?(?:in|of)?\s*([^.]+)',
            r'(?:University|College|Institute|School).*?(?:\n|$)',
            r'(?:Graduated|Graduation).*?(\d{4})',
        ]
        
        education = []
        for pattern in education_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            education.extend(matches)
        
        # Extract graduation year
        grad_year = None
        year_pattern = r'(?:Graduated?|Graduation).*?(\d{4})|(\d{4})\s*(?:graduate|grad)'
        year_match = re.search(year_pattern, text, re.IGNORECASE)
        if year_match:
            grad_year = year_match.group(1) or year_match.group(2)
            
        return {
            'institutions': list(set(education)),
            'graduation_year': grad_year
        }
    
    def extract_work_experience(self, text):
        """Extract work experience information"""
        experiences = []
        
        # Look for date ranges (employment periods)
        date_pattern = r'(\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4})\s*(?:-|–|to)\s*(\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}|Present|Current)'
        
        # Company names pattern
        company_pattern = r'(?:at|@)\s*([A-Z][A-Za-z\s&]+)(?:\n|,|\.)'
        
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        companies = re.findall(company_pattern, text)
        
        # Combine the information
        for i, date_range in enumerate(dates):
            exp = {
                'start_date': date_range[0] if isinstance(date_range, tuple) else '',
                'end_date': date_range[1] if isinstance(date_range, tuple) and len(date_range) > 1 else '',
                'company': companies[i] if i < len(companies) else 'Unknown'
            }
            experiences.append(exp)
        
        # Get first job date
        first_job = None
        if experiences:
            first_job = min(experiences, key=lambda x: self.parse_date(x['start_date']) if x['start_date'] else datetime.max)
            
        return {
            'experiences': experiences,
            'first_job_date': first_job['start_date'] if first_job else None
        }
    
    def parse_date(self, date_str):
        """Parse date string to datetime object"""
        try:
            return dateparser.parse(date_str) or datetime.min
        except:
            return datetime.min
    
    def extract_skills(self, text):
        """Extract skills from resume"""
        # Load skills data
        with open('models/skills_data.json', 'r') as f:
            skills_data = json.load(f)
        
        found_skills = {
            'technical': [],
            'soft': []
        }
        
        # Check for technical skills
        for category, skills in skills_data['technical_skills'].items():
            if isinstance(skills, list):
                for skill in skills:
                    if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                        found_skills['technical'].append(skill)
            elif isinstance(skills, dict):
                for sub_category, sub_skills in skills.items():
                    for skill in sub_skills:
                        if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                            found_skills['technical'].append(skill)
        
        # Check for soft skills
        for skill in skills_data['soft_skills']:
            if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                found_skills['soft'].append(skill)
        
        # Use NLP for context-based skill extraction
        doc = nlp(text)
        for token in doc:
            if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 2:
                if token.text.lower() not in self.stop_words:
                    if token.text not in found_skills['technical'] + found_skills['soft']:
                        # Check if it might be a skill (context-based)
                        if token.dep_ in ['dobj', 'pobj', 'nsubj']:
                            found_skills['technical'].append(token.text)
        
        return found_skills
    
    def extract_contact_info(self, text):
        """Extract contact information"""
        contact = {}
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        contact['email'] = emails[0] if emails else None
        
        # Phone pattern
        phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
        phones = re.findall(phone_pattern, text)
        contact['phone'] = phones[0] if phones else None
        
        # Name extraction (simple approach)
        lines = text.split('\n')
        if lines:
            contact['name'] = lines[0].strip() if lines[0].strip() else None
        
        return contact
    
    def parse_resume(self, file_path):
        """Main method to parse resume"""
        text = self.extract_text(file_path)
        
        if not text:
            return None
        
        resume_data = {
            'contact': self.extract_contact_info(text),
            'education': self.extract_education(text),
            'work_experience': self.extract_work_experience(text),
            'skills': self.extract_skills(text),
            'full_text': text[:5000]  # Limit text for processing
        }
        
        return resume_data