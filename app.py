# Add this at the VERY TOP of app.py
print("="*50)
print("DEBUG: Starting app.py")
print("="*50)

import sys
print(f"DEBUG: Python version: {sys.version}")
print(f"DEBUG: Current directory: {__file__}")

# Then your existing imports...
from flask import Flask, render_template, request, jsonify
print("DEBUG: Flask imported")

import os
print("DEBUG: OS imported")

# ... rest of your code
from flask import Flask, render_template, request, jsonify
import os
from werkzeug.utils import secure_filename
import json
from datetime import datetime

from utils.resume_parser import ResumeParser
from utils.gap_analyzer import GapAnalyzer
from utils.skill_analyzer import SkillAnalyzer
from utils.course_recommender import CourseRecommender
from utils.video_recommender import VideoRecommender
from utils.scorer import ResumeScorer

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Allowed extensions
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
resume_parser = ResumeParser()
gap_analyzer = GapAnalyzer()
skill_analyzer = SkillAnalyzer()
course_recommender = CourseRecommender()
video_recommender = VideoRecommender()
resume_scorer = ResumeScorer()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['resume']
    target_role = request.form.get('target_role', 'Software Engineer')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Parse resume
            resume_data = resume_parser.parse_resume(filepath)
            
            if not resume_data:
                return jsonify({'error': 'Could not parse resume'}), 400
            
            # Analyze gaps
            graduation_year = resume_data['education'].get('graduation_year')
            first_job_date = resume_data['work_experience'].get('first_job_date')
            
            gap_months, gap_description = gap_analyzer.calculate_gap(graduation_year, first_job_date)
            gap_reasons = gap_analyzer.analyze_gap_reason(resume_data['full_text'], gap_months)
            gap_suggestions = gap_analyzer.suggest_gap_avoidance(gap_months, resume_data['skills'])
            
            # Analyze skills
            skill_gaps = skill_analyzer.analyze_skill_gaps(resume_data['skills'], target_role)
            skill_suggestions = skill_analyzer.suggest_skills(resume_data['skills'], target_role)
            skill_score = skill_analyzer.calculate_skill_score(resume_data['skills'], target_role)
            
            # Get course recommendations
            course_recommendations = course_recommender.recommend_courses(skill_gaps, resume_data['skills'])
            learning_path = course_recommender.get_learning_path(target_role)
            
            # Get video recommendations
            resume_videos = video_recommender.recommend_resume_videos()
            skill_videos = video_recommender.recommend_skill_videos(skill_gaps)
            
            # Calculate resume score
            resume_score = resume_scorer.calculate_score(resume_data)
            
            # Prepare results
            results = {
                'contact': resume_data['contact'],
                'education': resume_data['education'],
                'work_experience': resume_data['work_experience'],
                'skills': resume_data['skills'],
                'gap_analysis': {
                    'gap_months': gap_months,
                    'gap_description': gap_description,
                    'gap_reasons': gap_reasons,
                    'gap_suggestions': gap_suggestions
                },
                'skill_analysis': {
                    'skill_gaps': skill_gaps,
                    'skill_suggestions': skill_suggestions,
                    'skill_score': skill_score
                },
                'course_recommendations': course_recommendations,
                'learning_path': learning_path,
                'video_recommendations': {
                    'resume_videos': resume_videos,
                    'skill_videos': skill_videos
                },
                'resume_score': resume_score,
                'target_role': target_role
            }
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return render_template('result.html', results=results)
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic access"""
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['resume']
    target_role = request.form.get('target_role', 'Software Engineer')
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            resume_data = resume_parser.parse_resume(filepath)
            os.remove(filepath)
            
            if not resume_data:
                return jsonify({'error': 'Could not parse resume'}), 400
            
            # Similar analysis as above but return JSON
            # ... (analysis code)
            
            return jsonify({'message': 'Analysis complete'})
            
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Starting Resume Gap Analyzer...")
    print("👉 http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)