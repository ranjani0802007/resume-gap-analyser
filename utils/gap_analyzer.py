from datetime import datetime
import dateparser

class GapAnalyzer:
    def __init__(self):
        self.gap_reasons = {
            'education': ['further studies', 'higher education', 'masters', 'phd', 'certification'],
            'family': ['family', 'parental leave', 'child care', 'family responsibility'],
            'health': ['health', 'medical', 'illness', 'recovery', 'treatment'],
            'travel': ['travel', 'backpacking', 'volunteer abroad'],
            'freelance': ['freelance', 'contract work', 'self-employed', 'consulting'],
            'job_search': ['job search', 'looking for opportunities', 'career transition']
        }
    
    def calculate_gap(self, graduation_year, first_job_date):
        """Calculate the gap between graduation and first job"""
        try:
            if not graduation_year or not first_job_date:
                return None, "Could not determine gap - missing information"
            
            # Parse graduation year
            if isinstance(graduation_year, str) and graduation_year.isdigit():
                grad_date = datetime(int(graduation_year), 6, 1)  # Assume June graduation
            else:
                grad_date = dateparser.parse(str(graduation_year))
            
            # Parse first job date
            job_date = dateparser.parse(first_job_date)
            
            if grad_date and job_date:
                gap_months = (job_date.year - grad_date.year) * 12 + (job_date.month - grad_date.month)
                gap_years = gap_months / 12
                
                if gap_months < 0:
                    return None, "First job date is before graduation"
                
                return gap_months, f"Gap of {gap_months:.0f} months ({gap_years:.1f} years)"
            else:
                return None, "Could not parse dates"
                
        except Exception as e:
            return None, f"Error calculating gap: {str(e)}"
    
    def analyze_gap_reason(self, resume_text, gap_months):
        """Analyze possible reasons for the gap"""
        if not gap_months or gap_months < 3:
            return ["No significant gap detected"]
        
        reasons = []
        
        # Check for gap reasons in resume text
        for reason, keywords in self.gap_reasons.items():
            for keyword in keywords:
                if keyword.lower() in resume_text.lower():
                    if reason == 'education':
                        reasons.append("Pursued further education/certifications")
                    elif reason == 'family':
                        reasons.append("Took time for family responsibilities")
                    elif reason == 'health':
                        reasons.append("Health-related break")
                    elif reason == 'travel':
                        reasons.append("Travel or volunteer work")
                    elif reason == 'freelance':
                        reasons.append("Freelance or contract work")
                    elif reason == 'job_search':
                        reasons.append("Extended job search period")
                    break
        
        # If no specific reason found, suggest common reasons
        if not reasons:
            if gap_months <= 6:
                reasons.append("Standard job search period")
                reasons.append("Career transition")
            elif gap_months <= 12:
                reasons.append("Extended job search")
                reasons.append("Skill development")
                reasons.append("Personal projects")
            else:
                reasons.append("Long-term skill development")
                reasons.append("Personal circumstances")
                reasons.append("Career break for planning")
        
        return reasons
    
    def suggest_gap_avoidance(self, gap_months, skills):
        """Suggest ways to avoid or explain gaps"""
        suggestions = []
        
        if gap_months and gap_months > 0:
            if gap_months > 12:
                suggestions.append("Consider freelance or contract work during transitions")
                suggestions.append("Document personal projects to show continuous learning")
                suggestions.append("Take online courses to maintain skills")
            elif gap_months > 6:
                suggestions.append("Start job search 3-4 months before graduation")
                suggestions.append("Network with industry professionals during studies")
                suggestions.append("Consider internships during final year")
            else:
                suggestions.append("Begin career planning in final year of studies")
                suggestions.append("Attend career fairs and networking events")
        
        # Suggest based on skill gaps
        if len(skills.get('technical', [])) < 3:
            suggestions.append("Develop in-demand technical skills before graduation")
        
        if len(skills.get('soft', [])) < 2:
            suggestions.append("Participate in group projects to develop soft skills")
        
        return suggestions