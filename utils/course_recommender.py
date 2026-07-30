import json
import re

class CourseRecommender:
    def __init__(self):
        with open('models/skills_data.json', 'r') as f:
            self.data = json.load(f)
        self.courses = self.data['courses']
    
    def recommend_courses(self, skill_gaps, current_skills):
        """Recommend courses based on skill gaps"""
        
        recommendations = []
        
        # Map skills to course categories
        skill_to_category = {
            'Python': 'programming',
            'Java': 'programming',
            'JavaScript': 'web_development',
            'Machine Learning': 'data_science',
            'Data Science': 'data_science',
            'React': 'web_development',
            'Django': 'web_development',
            'TensorFlow': 'data_science'
        }
        
        # Get all skills to improve
        all_gaps = skill_gaps.get('required', []) + skill_gaps.get('preferred', [])
        
        for skill in all_gaps:
            category = skill_to_category.get(skill, 'programming')
            
            if category in self.courses:
                for course in self.courses[category]:
                    if skill.lower() in course['name'].lower():
                        recommendations.append({
                            'skill': skill,
                            'course': course['name'],
                            'platform': course['platform'],
                            'url': course['url']
                        })
        
        # Add general recommendations if specific not found
        if not recommendations:
            for category, courses in self.courses.items():
                for course in courses[:2]:  # Take first 2 from each category
                    recommendations.append({
                        'skill': 'General',
                        'course': course['name'],
                        'platform': course['platform'],
                        'url': course['url']
                    })
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def get_learning_path(self, target_role):
        """Generate a learning path for a target role"""
        
        learning_paths = {
            "Software Engineer": [
                {"step": 1, "course": "Complete Python Bootcamp", "duration": "2 months"},
                {"step": 2, "course": "Java Programming Masterclass", "duration": "3 months"},
                {"step": 3, "course": "Git Complete Course", "duration": "1 month"},
                {"step": 4, "course": "Data Structures & Algorithms", "duration": "3 months"}
            ],
            "Data Scientist": [
                {"step": 1, "course": "Python for Data Science", "duration": "2 months"},
                {"step": 2, "course": "Statistics for Data Science", "duration": "2 months"},
                {"step": 3, "course": "Machine Learning A-Z", "duration": "3 months"},
                {"step": 4, "course": "Deep Learning Specialization", "duration": "3 months"}
            ],
            "Web Developer": [
                {"step": 1, "course": "HTML & CSS Complete Course", "duration": "1 month"},
                {"step": 2, "course": "JavaScript - The Complete Guide", "duration": "2 months"},
                {"step": 3, "course": "React - The Complete Guide", "duration": "2 months"},
                {"step": 4, "course": "Node.js Developer Course", "duration": "2 months"}
            ]
        }
        
        return learning_paths.get(target_role, learning_paths["Software Engineer"])