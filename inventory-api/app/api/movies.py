from flask import request, jsonify
from marshmallow import ValidationError

from app.api import bp
from app.schemas.movie import movie_schema, movies_schema, movie_create_schema, movie_update_schema
from app.services.movie_service import MovieService

# GET /api/movies
# GET /api/movies?title=[name]

@bp.route('/movies', methods=['GET'])
def get_movies():
    """GET /api/movies - Récupérer tous les films"""
    title_filter = request.args.get('title')
    
    if title_filter:
        movies = MovieService.search_by_title(title_filter)
    else:
        movies = MovieService.get_all()
    
    return jsonify(movies_schema.dump(movies)), 200

# POST /api/movies

@bp.route('/movies', methods=['POST'])
def create_movie():
    """POST /api/movies - Créer un film"""
    try:
        movie_data = movie_create_schema.load(request.json)
        movie = MovieService.create(movie_data)
        return jsonify(movie_schema.dump(movie)), 201
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400


# DELETE /api/movies

@bp.route('/movies', methods=['DELETE'])
def delete_all_movies():
    """DELETE /api/movies - Supprimer tous les films"""
    count = MovieService.delete_all()
    return jsonify({'message': f'{count} films supprimés'}), 200


# GET /api/movies/:id

@bp.route('/movies/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    """GET /api/movies/:id - Récupérer un film"""
    movie = MovieService.get_by_id(movie_id)
    if not movie:
        return jsonify({'error': 'Film non trouvé'}), 404
    return jsonify(movie_schema.dump(movie)), 200


# PUT /api/movies/:id

@bp.route('/movies/<int:movie_id>', methods=['PUT'])
def update_movie(movie_id):
    """PUT /api/movies/:id - Mettre à jour un film"""
    try:
        movie_data = movie_update_schema.load(request.json)
        movie = MovieService.update(movie_id, movie_data)
        if not movie:
            return jsonify({'error': 'Film non trouvé'}), 404
        return jsonify(movie_schema.dump(movie)), 200
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400


# DELETE /api/movies/:id

@bp.route('/movies/<int:movie_id>', methods=['DELETE'])
def delete_movie(movie_id):
    """DELETE /api/movies/:id - Supprimer un film"""
    success = MovieService.delete(movie_id)
    if not success:
        return jsonify({'error': 'Film non trouvé'}), 404
    return jsonify({'message': 'Film supprimé'}), 200