# LitTrend AI - Azure Container Instances Deployment Script
# Prerequisites: Azure CLI installed and logged in (az login)

param(
    [string]$ResourceGroup = "littrendai-rg",
    [string]$RegistryName = "littrendairegistry",
    [string]$Location = "eastus",
    [string]$ContainerName = "littrendai-backend",
    [string]$ImageTag = "latest"
)

Write-Host "🚀 LitTrend AI - Azure Container Instances Deployment" -ForegroundColor Cyan
Write-Host "═" * 60

# Step 1: Create Resource Group
Write-Host "`n[1/5] Creating Resource Group: $ResourceGroup" -ForegroundColor Green
az group create `
    --name $ResourceGroup `
    --location $Location

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to create resource group" -ForegroundColor Red
    exit 1
}

# Step 2: Create Container Registry
Write-Host "`n[2/5] Creating Container Registry: $RegistryName" -ForegroundColor Green
az acr create `
    --resource-group $ResourceGroup `
    --name $RegistryName `
    --sku Basic

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to create container registry" -ForegroundColor Red
    exit 1
}

# Step 3: Get Registry Login Credentials
Write-Host "`n[3/5] Logging in to Container Registry" -ForegroundColor Green
az acr login --name $RegistryName

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to login to container registry" -ForegroundColor Red
    exit 1
}

# Step 4: Tag and Push Docker Image
Write-Host "`n[4/5] Pushing Docker image to registry" -ForegroundColor Green
$RegistryUrl = "$RegistryName.azurecr.io"
$FullImageName = "$RegistryUrl/littrendai:$ImageTag"

docker tag littrendai:latest $FullImageName
docker push $FullImageName

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to push Docker image" -ForegroundColor Red
    exit 1
}

# Step 5: Deploy to Container Instances
Write-Host "`n[5/5] Deploying to Azure Container Instances" -ForegroundColor Green

# Get registry password for ACI
$RegistryPassword = az acr credential show `
    --name $RegistryName `
    --query "passwords[0].value" `
    -o tsv

az container create `
    --resource-group $ResourceGroup `
    --name $ContainerName `
    --image $FullImageName `
    --ports 8000 `
    --memory 2 `
    --cpu 1 `
    --environment-variables `
        QDRANT_URL="http://qdrant:6333" `
        OPENAI_API_KEY="$env:OPENAI_API_KEY" `
        LANGSMITH_API_KEY="$env:LANGSMITH_API_KEY" `
        GEMINI_API_KEY="$env:GEMINI_API_KEY" `
    --registry-login-server $RegistryUrl `
    --registry-username $RegistryName `
    --registry-password $RegistryPassword

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to deploy to Container Instances" -ForegroundColor Red
    exit 1
}

# Step 6: Get Container URL
Write-Host "`n✅ Deployment successful!" -ForegroundColor Green
Write-Host "`nℹ️  Fetching container URL..." -ForegroundColor Yellow

$ContainerIP = az container show `
    --resource-group $ResourceGroup `
    --name $ContainerName `
    --query "ipAddress.ip" `
    -o tsv

$ContainerFqdn = az container show `
    --resource-group $ResourceGroup `
    --name $ContainerName `
    --query "ipAddress.fqdn" `
    -o tsv

Write-Host "`n📊 LitTrend AI is now running on Azure!" -ForegroundColor Cyan
Write-Host "URL: http://$ContainerFqdn`:8000" -ForegroundColor Yellow
Write-Host "IP: $ContainerIP" -ForegroundColor Yellow

Write-Host "`n📌 To manage your deployment:" -ForegroundColor Cyan
Write-Host "  View logs: az container logs --resource-group $ResourceGroup --name $ContainerName"
Write-Host "  Delete: az container delete --resource-group $ResourceGroup --name $ContainerName -y"
Write-Host "  Stop: az container stop --resource-group $ResourceGroup --name $ContainerName"
