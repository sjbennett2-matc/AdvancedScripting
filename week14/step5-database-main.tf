module "sql-database" {
  source              = "Azure/database/azurerm"
  version             = "1.1.0"
  resource_group_name = var.resourceGroupName
  location            = var.location
  db_name             = "scott-db"
  sql_admin_username  = "adminuser"
  sql_password        = "Password01"
}