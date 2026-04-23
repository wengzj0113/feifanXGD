# Database setup script
# Usage: $env:MYSQL_ROOT_PASSWORD='your_password'; $env:DB_PASSWORD='your_db_password'; .\setup_db.ps1

param(
    [string]$RootPassword = $env:MYSQL_ROOT_PASSWORD,
    [string]$DbPassword = $env:DB_PASSWORD
)

if (-not $RootPassword) {
    Write-Error "MYSQL_ROOT_PASSWORD environment variable or -RootPassword parameter is required"
    exit 1
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$CreateTablesSql = Join-Path $ScriptDir "create_tables.sql"
$mysql = "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe"
$db = "feifanxgd"

# Create database
Write-Host "Creating database..."
& $mysql -u root -p$RootPassword -e "CREATE DATABASE IF NOT EXISTS $db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Execute create_tables.sql
Write-Host "Creating tables and initial data..."
& $mysql -u root -p$RootPassword $db -e "source $CreateTablesSql"

# Grant privileges if DB_PASSWORD is set
if ($DbPassword) {
    Write-Host "Granting privileges to feifanxgd user..."
    & $mysql -u root -p$RootPassword -e "CREATE USER IF NOT EXISTS 'feifanxgd'@'localhost' IDENTIFIED BY '$DbPassword';"
    & $mysql -u root -p$RootPassword -e "GRANT ALL PRIVILEGES ON $db.* TO 'feifanxgd'@'localhost'; FLUSH PRIVILEGES;"
}

# Verify
Write-Host "`n=== Verification ==="
& $mysql -u root -p$RootPassword $db -e "SHOW TABLES;"
& $mysql -u root -p$RootPassword $db -e "SELECT id, role_name, role_code FROM role;"

Write-Host "`nIMPORTANT: Run 'python backend/init_db.py' to create the default admin user with a random password."
Write-Host "Database setup completed!"
