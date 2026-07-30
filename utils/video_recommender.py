import json
import requests
from urllib.parse import quote

class VideoRecommender:
    def __init__(self):
        with open('models/skills_data.json', 'r') as f:
            self.data = json.load(f)
        self.youtube_resources = self.data['youtube_resources']
        
        # Note: In production, you'd use YouTube API with an API key
        # self.youtube_api_key = "YOUR_API_KEY"
    
    def recommend_resume_videos(self):
        """Recommend YouTube videos for resume building"""
        return self.youtube_resources['resume_tips']
    
    def recommend_skill_videos(self, skill_gaps):
        """Recommend videos for specific skills"""
        
        recommendations = []
        
        # General skill development videos
        recommendations.extend(self.youtube_resources['skill_development'])
        
        # Add specific skill videos based on gaps
        all_gaps = skill_gaps.get('required', []) + skill_gaps.get('preferred', [])
        
        # Sample specific videos for common skills
        skill_videos = {
            "Python": {"title": "Python Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=rfscVS0vtbw"},
            "JavaScript": {"title": "JavaScript Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=W6NZfCO5SIk"},
            "React": {"title": "React Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=Ke90Tje7VS0"},
            "Machine Learning": {"title": "Machine Learning for Beginners", "url": "https://www.youtube.com/watch?v=NWONeJKn6kc"},
            "Data Science": {"title": "Data Science Full Course", "url": "https://www.youtube.com/watch?v=ua-CiDNNj30"},
            "Git": {"title": "Git Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=8JJ101D3kE0"}
        }
        
        for skill in all_gaps:
            if skill in skill_videos:
                recommendations.append(skill_videos[skill])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for video in recommendations:
            if video['url'] not in seen:
                seen.add(video['url'])
                unique_recommendations.append(video)
        
        return unique_recommendations[:8]  # Return top 8 videos
    
    def search_youtube(self, query, max_results=5):
        """
        Search YouTube for videos (requires API key)
        This is a placeholder - implement with actual YouTube API
        """
        # Implementation with YouTube API would go here
        # For now, return mock data
        mock_results = [
            {"title": f"How to Learn {query}", "url": "https://youtube.com/watch?v=12345"},
            {"title": f"{query} Tutorial for Beginners", "url": "https://youtube.com/watch?v=67890"},
            {"title": f"Advanced {query} Techniques", "url": "https://youtube.com/watch?v=abcde"},
        ]
        return mock_results[:max_results]