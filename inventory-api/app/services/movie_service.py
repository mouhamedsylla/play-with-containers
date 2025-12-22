from typing import List, Optional, Dict, Any
from app import db
from app.models.movie import Movie

class MovieService:
    
    @staticmethod
    def get_all() -> List[Movie]:
        return Movie.query.all()
    
    @staticmethod
    def get_by_id(movie_id: int) -> Optional[Movie]:
        return Movie.query.get(movie_id)
    
    @staticmethod
    def search_by_title(title: str) -> List[Movie]:
        return Movie.query.filter(Movie.title.ilike(f'%{title}%')).all()
    
    @staticmethod
    def create(movie_data: Dict[str, Any]) -> Movie:
        movie = Movie(**movie_data)
        db.session.add(movie)
        db.session.commit()
        return movie
    
    @staticmethod
    def update(movie_id: int, movie_data: Dict[str, Any]) -> Optional[Movie]:
        movie = Movie.query.get(movie_id)
        if not movie:
            return None
        
        for key, value in movie_data.items():
            setattr(movie, key, value)
        
        db.session.commit()
        return movie
    
    @staticmethod
    def delete(movie_id: int) -> bool:
        movie = Movie.query.get(movie_id)
        if not movie:
            return False
        
        db.session.delete(movie)
        db.session.commit()
        return True
    
    @staticmethod
    def delete_all() -> int:
        count = Movie.query.count()
        Movie.query.delete()
        db.session.commit()
        return count