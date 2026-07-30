class ResumeScorer:
    def __init__(self):
        self.criteria_weights = {
            'contact_info': 0.5,
            'education': 1.5,
            'work_experience': 2.5,
            'skills': 2.0,
            'achievements': 1.5,
            'formatting': 1.0,
            'keywords': 1.0
        }
    
    def calculate_score(self, resume_data):
        """Calculate overall resume score"""
        
        scores = {}
        
        # Contact Information Score
        contact_score = self.score_contact_info(resume_data.get('contact', {}))
        scores['contact_info'] = contact_score
        
        # Education Score
        education_score = self.score_education(resume_data.get('education', {}))
        scores['education'] = education_score
        
        # Work Experience Score
        experience_score = self.score_experience(resume_data.get('work_experience', {}))
        scores['work_experience'] = experience_score
        
        # Skills Score
        skills_score = self.score_skills(resume_data.get('skills', {}))
        scores['skills'] = skills_score
        
        # Calculate weighted total
        total_score = 0
        max_possible = 0
        
        for criterion, score in scores.items():
            weight = self.criteria_weights.get(criterion, 1.0)
            total_score += score * weight
            max_possible += 10 * weight  # Max score per criterion is 10
        
        # Normalize to 100
        final_score = (total_score / max_possible) * 100 if max_possible > 0 else 0
        
        return {
            'overall': round(final_score, 1),
            'breakdown': scores,
            'feedback': self.generate_feedback(scores)
        }
    
    def score_contact_info(self, contact):
        """Score contact information section"""
        score = 0
        
        if contact.get('name'):
            score += 3
        if contact.get('email'):
            score += 4
        if contact.get('phone'):
            score += 3
        
        return min(score, 10)
    
    def score_education(self, education):
        """Score education section"""
        score = 0
        
        if education.get('institutions'):
            score += min(len(education['institutions']) * 2, 4)
        
        if education.get('graduation_year'):
            score += 3
        
        # Check for GPA or achievements
        # This would require more detailed parsing
        score += 3  # Base score for having education section
        
        return min(score, 10)
    
    def score_experience(self, experience):
        """Score work experience section"""
        score = 0
        
        experiences = experience.get('experiences', [])
        
        if experiences:
            # Points for number of experiences
            score += min(len(experiences) * 2, 6)
            
            # Points for detailed experience (check if dates are present)
            for exp in experiences:
                if exp.get('start_date') and exp.get('end_date'):
                    score += 1
                    break
        else:
            # No experience - maybe fresher
            score += 2  # Base score
        
        return min(score, 10)
    
    def score_skills(self, skills):
        """Score skills section"""
        score = 0
        
        tech_skills = skills.get('technical', [])
        soft_skills = skills.get('soft', [])
        
        # Technical skills (more weight)
        score += min(len(tech_skills) * 1.5, 7)
        
        # Soft skills
        score += min(len(soft_skills) * 1, 3)
        
        return min(score, 10)
    
    def generate_feedback(self, scores):
        """Generate feedback based on scores"""
        feedback = []
        
        if scores.get('contact_info', 0) < 7:
            feedback.append("Add complete contact information (name, email, phone)")
        
        if scores.get('education', 0) < 6:
            feedback.append("Provide more details about your education (GPA, achievements, relevant coursework)")
        
        if scores.get('work_experience', 0) < 6:
            feedback.append("Add more details about your work experience with specific achievements")
        
        if scores.get('skills', 0) < 6:
            feedback.append("List more relevant skills, both technical and soft skills")
        
        if not feedback:
            feedback.append("Your resume looks good! Consider adding more quantifiable achievements.")
        
        return feedback