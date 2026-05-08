module "aks" {
  source             = "Azure/aks/azurerm"
  version            = "9.1.0"
  resource_group_name = var.resourceGroupName
  prefix             = "lb-cluster"
}