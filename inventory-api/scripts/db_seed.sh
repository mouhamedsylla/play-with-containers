
DB_NAME=""
DB_USER=""
SQL_FILE=""

while getopts "n:u:f:" opt; do
    case $opt in
        n)DB_NAME=$OPTARG;;
        u)DB_USER=$OPTARG;;
        f)SQL_FILE=$OPTARG;;
        *) echo "USAGE: $0 -n DB_NAME -u DB_USER -f SQL_FILE"; exit 1;;
    esac
done

# Add seed data
add_seed_data() {
    echo -e "\n🌱 ADD SEED DATA"
    echo -e "═════════════════"
        
    echo -e "\n🚀 Importing data..."
    
    if psql -U "$DB_USER" -h localhost -d "$DB_NAME" -f "$SQL_FILE"; then
        echo -e "\n✅ Data imported successfully!"
    else
        echo -e "\n❌ Error importing data"
    fi
}

add_seed_data