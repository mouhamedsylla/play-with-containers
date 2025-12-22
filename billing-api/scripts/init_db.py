import os
import subprocess
from dotenv import load_dotenv


def initDB():
    """Initialise la base de données et applique les migrations"""
    
    # Charger les variables d'environnement
    load_dotenv()
    
    DB_NAME = os.environ.get("DB_NAME")
    DB_USER = os.environ.get("DB_USER") 
    DB_PASSWORD = os.environ.get("DB_PASSWORD")
    DB_URL = os.environ.get("DB_URL")
    
    print("🚀 Initialisation de la base de données...")
    print(f"📋 Base: {DB_NAME}, Utilisateur: {DB_USER}")
    
    # Étapes d'initialisation
    COMMANDS_BATCH = [
        # 1. Créer la DB et l'utilisateur
        ["bash", "db_create.sh", "-n", DB_NAME, "-u", DB_USER, "-p", DB_PASSWORD],
        
        # 2. Générer la migration automatiquement à partir des modèles
        ["alembic", "revision", "--autogenerate", "-m", "Création table orders"],
        
        # 3. Appliquer les migrations à la base
        ["alembic", "upgrade", "head"],
    ]

    for i, batch in enumerate(COMMANDS_BATCH, 1):
        try:
            print(f"\n📋 Étape {i}/{len(COMMANDS_BATCH)}: {' '.join(batch[:3])}")
            
            # Définir les variables d'environnement pour Alembic
            env = os.environ.copy()
            env["DB_URL"] = DB_URL
            env["PYTHONPATH"] = os.path.dirname(os.path.dirname(__file__))  # Répertoire billing-api
            
            # Définir le répertoire de travail selon la commande
            if batch[0] == "bash" and "db_create.sh" in batch[1]:
                # Pour db_create.sh, exécuter depuis scripts/
                work_dir = os.path.dirname(__file__)
            else:
                # Pour alembic, exécuter depuis billing-api/
                work_dir = os.path.dirname(os.path.dirname(__file__))
            
            process_result = subprocess.run(
                batch,
                capture_output=True,
                text=True,
                timeout=60,
                env=env,
                cwd=work_dir
            )

            if process_result.returncode != 0:
                print(f"❌ Erreur dans la commande: {' '.join(batch)}")
                print(f"STDERR: {process_result.stderr}")
                return 1

            print(f"✅ Étape {i} terminée avec succès")
            
            # Afficher la sortie si elle existe
            if process_result.stdout.strip():
                print(f"STDOUT:\n{process_result.stdout}")
            if process_result.stderr.strip():
                print(f"INFO:\n{process_result.stderr}")
                
        except subprocess.TimeoutExpired:
            print(f"❌ Timeout pour la commande: {' '.join(batch)}")
            return 1
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return 1

    print("\n🎉 Initialisation terminée avec succès!")
    return 0



def main():
    return initDB()



if __name__ == "__main__":
    exit(main())