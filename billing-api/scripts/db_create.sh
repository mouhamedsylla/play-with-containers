#!/bin/bash

DB_NAME=""
DB_USER=""
DB_PASSWORD=""

while getopts "n:u:p:" opt; do
    case $opt in
        n)DB_NAME=$OPTARG;;
        u)DB_USER=$OPTARG;;
        p)DB_PASSWORD=$OPTARG;;
        *) echo "USAGE: $0 -n DB_NAME -u DB_USER -p DB_PASSWORD"; exit 1;;
    esac
done

create_database() {

    if [ -z "$DB_NAME" ] || [ -z "$DB_USER" ] || [ -z "$DB_PASSWORD" ]; then
        echo -e "❌ All fields are required!"
        return 1
    fi
    
    SQL_FILE="/tmp/dbUser_${DB_NAME}_$(date +%s).sql"
    
    echo -e "\n📝 Generating SQL commands..."
    
    cat <<EOF > "$SQL_FILE"
-- PostgreSQL Database and User Creation Script
-- Generated on $(date)

CREATE DATABASE "$DB_NAME";
CREATE USER "$DB_USER" WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE "$DB_NAME" TO "$DB_USER";

    
    echo -e "\n${PURPLE}🚀 Importing data...${NC}"
    
    if psql -U "$DB_USER" -h localhost -d "$DB_NAME" -f "$SQL_FILE"; then
        echo -e "\n${GREEN}✅ Data imported successfully!${NC}"
    else
      
\c "$DB_NAME"
GRANT ALL ON SCHEMA public TO "$DB_USER";
GRANT CREATE ON SCHEMA public TO ${DB_USER};
GRANT USAGE ON SCHEMA public TO ${DB_USER};
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO "$DB_USER";
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO "$DB_USER";
EOF

    echo -e "⚡ Executing SQL commands..."
    
    if sudo -u postgres psql -f "$SQL_FILE" > /dev/null 2>&1; then
        echo -e "✅ Database '${DB_NAME}' created successfully!"
        echo -e "✅ User '${DB_USER}' created successfully!"
        echo -e "✅ Privileges granted successfully!"
        echo ""
        echo -e "🔗 Connection command:"
        echo -e "psql -U ${DB_USER} -d ${DB_NAME} -h localhost"
    else
        echo -e "❌ Error occurred during database creation$"
    fi
    
    rm -f "$SQL_FILE"
}




create_database
