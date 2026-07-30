import json
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SkillAnalyzer:
    def __init__(self):
        try:
            with open('models/skills_data.json', 'r') as f:
                self.skills_data = json.load(f)
        except FileNotFoundError:
            # Fallback data if file not found
            self.skills_data = {
                "technical_skills": {
                    "programming_languages": ["Python", "Java", "JavaScript", "C++", "C#", "Ruby", "PHP", "Swift", "Kotlin", "Go", "Rust", "TypeScript"],
                    "frameworks": ["Django", "Flask", "React", "Angular", "Vue.js", "Spring", "Node.js", "Express", "TensorFlow", "PyTorch"],
                    "databases": ["MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQLite", "Redis", "Cassandra"],
                    "tools": ["Git", "Docker", "Kubernetes", "Jenkins", "AWS", "Azure", "GCP", "JIRA"]
                },
                "soft_skills": [
                    "Communication", "Leadership", "Teamwork", "Problem Solving", 
                    "Time Management", "Critical Thinking", "Adaptability", "Creativity"
                ]
            }
        
        self.all_skills = []
        for category, skills in self.skills_data['technical_skills'].items():
            if isinstance(skills, list):
                self.all_skills.extend(skills)
            elif isinstance(skills, dict):
                for sub_skills in skills.values():
                    self.all_skills.extend(sub_skills)
        self.all_skills.extend(self.skills_data['soft_skills'])
    
    def analyze_skill_gaps(self, current_skills, target_role="Software Engineer"):
        """Analyze gaps between current skills and required skills"""
        
        # Define skill requirements for different roles
        role_requirements = {
            "Software Engineer": {
                "required": ["Python", "Java", "JavaScript", "Git", "Problem Solving"],
                "preferred": ["Docker", "AWS", "React", "Teamwork", "Communication"]
            },
            "Data Scientist": {
                "required": ["Python", "SQL", "Machine Learning", "Statistics", "Problem Solving"],
                "preferred": ["TensorFlow", "PyTorch", "R", "Communication", "Data Visualization"]
            },
            "Web Developer": {
                "required": ["HTML", "CSS", "JavaScript", "React", "Git"],
                "preferred": ["Node.js", "MongoDB", "Express", "Teamwork", "Time Management"]
            }
        }
        
        # Default to Software Engineer if role not specified
        requirements = role_requirements.get(target_role, role_requirements["Software Engineer"])
        
        current_tech = [s.lower() for s in current_skills.get('technical', [])]
        current_soft = [s.lower() for s in current_skills.get('soft', [])]
        
        missing_skills = {
            'required': [],
            'preferred': []
        }
        
        # Check required skills
        for skill in requirements['required']:
            skill_lower = skill.lower()
            if skill_lower not in current_tech + current_soft:
                missing_skills['required'].append(skill)
        
        # Check preferred skills
        for skill in requirements['preferred']:
            skill_lower = skill.lower()
            if skill_lower not in current_tech + current_soft:
                missing_skills['preferred'].append(skill)
        
        return missing_skills
    
    def suggest_skills(self, current_skills, target_role="Software Engineer"):
        """Suggest skills to learn based on gaps (with consistent priority)"""
        
        missing_skills = self.analyze_skill_gaps(current_skills, target_role)
        
        suggestions = []
        seen_skills = set()  # Track skills to avoid duplicates
        
        # Define priority order for sorting
        priority_order = {'High': 1, 'Medium': 2, 'Low': 3}
        
        # First, add required skills (always High priority)
        for skill in missing_skills.get('required', []):
            if skill not in seen_skills:
                suggestions.append({
                    'skill': skill,
                    'priority': 'High',
                    'reason': f'Essential for {target_role} role'
                })
                seen_skills.add(skill)
        
        # Then add preferred skills (Medium priority)
        for skill in missing_skills.get('preferred', []):
            if skill not in seen_skills:
                suggestions.append({
                    'skill': skill,
                    'priority': 'Medium',
                    'reason': f'Valuable for {target_role} roles'
                })
                seen_skills.add(skill)
        
        # Finally, add trending skills (only if not already suggested)
        trending_skills = [
            {"skill": "Docker", "reason": "Containerization is industry standard"},
            {"skill": "Kubernetes", "reason": "Orchestration skills in high demand"},
            {"skill": "AWS", "reason": "Cloud computing expertise is essential"},
            {"skill": "Machine Learning", "reason": "AI/ML skills are highly valued"},
            {"skill": "TypeScript", "reason": "Type safety improves code quality"},
            {"skill": "Git", "reason": "Version control is fundamental"},
            {"skill": "Problem Solving", "reason": "Critical thinking is key for all roles"},
            {"skill": "Communication", "reason": "Soft skills are crucial for team success"},
            {"skill": "React", "reason": "Popular frontend framework"},
            {"skill": "Node.js", "reason": "Server-side JavaScript development"},
            {"skill": "SQL", "reason": "Database querying is essential"},
            {"skill": "Python", "reason": "Versatile programming language"}
        ]
        
        for skill_info in trending_skills:
            skill = skill_info['skill']
            if skill not in seen_skills:
                # Check if user already has this skill
                has_skill = False
                # Check in technical skills
                for s in current_skills.get('technical', []):
                    if skill.lower() == s.lower():
                        has_skill = True
                        break
                # Check in soft skills
                for s in current_skills.get('soft', []):
                    if skill.lower() == s.lower():
                        has_skill = True
                        break
                
                if not has_skill:
                    suggestions.append({
                        'skill': skill,
                        'priority': 'Low',
                        'reason': skill_info['reason']
                    })
                    seen_skills.add(skill)
        
        # Sort by priority (High -> Medium -> Low)
        suggestions.sort(key=lambda x: priority_order.get(x['priority'], 999))
        
        return suggestions[:8]  # Return top 8 suggestions
    
    def calculate_skill_score(self, current_skills, target_role="Software Engineer"):
        """Calculate skill score based on requirements"""
        
        # Define maximum scores for different roles
        role_max_scores = {
            "Software Engineer": 10,
            "Data Scientist": 10,
            "Web Developer": 8
        }
        
        max_score = role_max_scores.get(target_role, 10)
        
        missing_skills = self.analyze_skill_gaps(current_skills, target_role)
        
        required_missing = len(missing_skills['required'])
        preferred_missing = len(missing_skills['preferred'])
        
        # Calculate total possible skills for this role
        role_requirements = {
            "Software Engineer": {"required": 5, "preferred": 5},
            "Data Scientist": {"required": 5, "preferred": 5},
            "Web Developer": {"required": 5, "preferred": 5}
        }
        
        req_counts = role_requirements.get(target_role, {"required": 5, "preferred": 5})
        total_required = req_counts["required"]
        total_preferred = req_counts["preferred"]
        
        # Calculate score based on missing skills
        if required_missing == 0 and preferred_missing == 0:
            score = max_score
        else:
            # Calculate weighted score
            required_weight = 0.7  # Required skills are 70% of score
            preferred_weight = 0.3  # Preferred skills are 30% of score
            
            required_score = ((total_required - required_missing) / total_required) * required_weight * max_score
            preferred_score = ((total_preferred - preferred_missing) / total_preferred) * preferred_weight * max_score
            
            score = required_score + preferred_score
        
        return round(min(score, max_score), 1)
    
    def get_role_requirements(self, target_role):
        """Get skill requirements for a specific role"""
        
        role_requirements = {
            "Software Engineer": {
                "required": ["Python", "Java", "JavaScript", "Git", "Problem Solving"],
                "preferred": ["Docker", "AWS", "React", "Teamwork", "Communication"],
                "description": "Design, develop, and maintain software applications"
            },
            "Data Scientist": {
                "required": ["Python", "SQL", "Machine Learning", "Statistics", "Problem Solving"],
                "preferred": ["TensorFlow", "PyTorch", "R", "Communication", "Data Visualization"],
                "description": "Analyze and interpret complex data to help decision-making"
            },
            "Web Developer": {
                "required": ["HTML", "CSS", "JavaScript", "React", "Git"],
                "preferred": ["Node.js", "MongoDB", "Express", "Teamwork", "Time Management"],
                "description": "Build and maintain websites and web applications"
            }
        }
        
        return role_requirements.get(target_role, role_requirements["Software Engineer"])
    
    def get_skill_category(self, skill):
        """Determine the category of a skill"""
        
        # Check technical skill categories
        for category, skills in self.skills_data['technical_skills'].items():
            if isinstance(skills, list):
                if skill in skills:
                    return f"Technical - {category.replace('_', ' ').title()}"
            elif isinstance(skills, dict):
                for sub_category, sub_skills in skills.items():
                    if skill in sub_skills:
                        return f"Technical - {sub_category.replace('_', ' ').title()}"
        
        # Check soft skills
        if skill in self.skills_data['soft_skills']:
            return "Soft Skill"
        
        return "General Skill"
    
    def get_skill_demand(self, skill):
        """Get demand level for a skill (High/Medium/Low)"""
        
        high_demand = ["Python", "JavaScript", "React", "Node.js", "AWS", "Machine Learning", 
                       "Docker", "Kubernetes", "SQL", "Git", "Problem Solving"]
        medium_demand = ["Java", "C++", "Angular", "MongoDB", "TypeScript", "Communication", 
                        "Teamwork", "Leadership"]
        
        skill_lower = skill.lower()
        
        for s in high_demand:
            if s.lower() == skill_lower:
                return "High"
        
        for s in medium_demand:
            if s.lower() == skill_lower:
                return "Medium"
        
        return "Low"
    
    def compare_skills(self, skills1, skills2):
        """Compare two skill sets and return similarity score"""
        
        # Convert skill sets to strings for TF-IDF comparison
        text1 = ' '.join(skills1.get('technical', []) + skills1.get('soft', []))
        text2 = ' '.join(skills2.get('technical', []) + skills2.get('soft', []))
        
        if not text1 or not text2:
            return 0.0
        
        # Create TF-IDF vectors
        vectorizer = TfidfVectorizer()
        try:
            tfidf_matrix = vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return round(float(similarity), 2)
        except:
            return 0.0
    
    def get_skill_recommendations_by_role(self, current_skills):
        """Get skill recommendations for all available roles"""
        
        roles = ["Software Engineer", "Data Scientist", "Web Developer"]
        recommendations = {}
        
        for role in roles:
            missing = self.analyze_skill_gaps(current_skills, role)
            score = self.calculate_skill_score(current_skills, role)
            suggestions = self.suggest_skills(current_skills, role)
            
            recommendations[role] = {
                'score': score,
                'missing_required': missing['required'],
                'missing_preferred': missing['preferred'],
                'suggestions': suggestions[:5]  # Top 5 suggestions per role
            }
        
        return recommendations
    
    def get_best_role_match(self, current_skills):
        """Determine which role best matches the current skills"""
        
        roles = ["Software Engineer", "Data Scientist", "Web Developer"]
        best_role = None
        best_score = -1
        
        for role in roles:
            score = self.calculate_skill_score(current_skills, role)
            if score > best_score:
                best_score = score
                best_role = role
        
        return {
            'role': best_role,
            'score': best_score,
            'confidence': (best_score / 10) * 100  # Convert to percentage
        }