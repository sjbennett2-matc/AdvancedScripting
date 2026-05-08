data "azurerm_key_vault_secret" "example" {
  name         = "mySecretName"
  key_vault_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/mygroup/providers/Microsoft.KeyVault/vaults/myvault"
}