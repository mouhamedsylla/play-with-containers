from marshmallow import Schema, fields, validate

class MovieSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(validate=validate.Length(max=255))
    description = fields.Str()

class MovieCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    description = fields.Str(required=True)

class MovieUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=255))
    description = fields.Str()

# Instances
movie_schema = MovieSchema()
movies_schema = MovieSchema(many=True)
movie_create_schema = MovieCreateSchema()
movie_update_schema = MovieUpdateSchema()