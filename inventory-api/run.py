# import json

# with open("movies-2010s.json", "r") as f:
#     movies = json.load(f)


# for i in range(1):
#     m = movies[i]
#     print("Title: ", m["title"])
#     print("Description: ", m["description"])
#     print("------------------")

"""
Script de lancement de l'application
"""
import os
from app import create_app
from dotenv import load_dotenv


app = create_app()

if __name__ == '__main__':
    load_dotenv()
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )