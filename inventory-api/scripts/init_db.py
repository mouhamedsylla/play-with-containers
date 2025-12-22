import os
import subprocess
from dotenv import load_dotenv


def initDB():
    load_dotenv()

    DB_NAME = os.environ.get("DB_NAME")
    DB_USER = os.environ.get("DB_USER")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")
    SQL_FILE = os.environ.get("SQL_FILE")


    COMMANDS_BATCH = [
        ["bash", "db_create.sh", "-n", DB_NAME, "-u", DB_USER, "-p", DB_PASSWORD],
        ["flask", "db", "init"],
        ["flask", "db", "migrate"],
        ["flask", "db", "upgrade"],
        ["bash", "db_seed.sh", "-n", DB_NAME, "-u", DB_USER, "-f", SQL_FILE],
    ]

    for batch in COMMANDS_BATCH:
        try:
            process_result = subprocess.run(
                batch,
                capture_output=True,
                text=True,
                timeout=30
            )

            if process_result.returncode != 0:
                print(f"❌ Error in command: {' '.join(batch)}")
                print(f"STDERR: {process_result.stderr}")
                return 1

            print(f"✅ Command successful: {' '.join(batch[:2])}")
            if process_result.stdout.strip():
                print(f"STDOUT: {process_result.stdout}")
            if process_result.stderr.strip():
                print(f"STDERR: {process_result.stderr}")
        
        except Exception as e:
            print(f"Error: {e}")
            break




def main():
    initDB()



if __name__ == "__main__":
    main()