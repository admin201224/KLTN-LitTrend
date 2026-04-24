# LitTrend AI - Deployment Guide

## 📋 Quick Summary

Your project is now ready to deploy! Here are three deployment options:

### Option 1: Local Docker Compose (Fastest for Testing) ⚡
```powershell
cd c:\Users\ACER\Documents\KLTN
docker-compose up -d
```
Then access: http://localhost:8000

**Pros:** Instant, no cloud account needed
**Cons:** Only available locally

---

## Option 2: Azure Container Instances (Recommended for Cloud) ☁️

### Prerequisites
1. **Azure Account**: https://azure.microsoft.com/free (Free $200 credit)
2. **Azure CLI**: https://learn.microsoft.com/en-us/cli/azure/install-azure-cli
3. **Docker Desktop**: Already installed ✓

### Setup Steps

#### Step 1: Create Azure Account
- Go to https://azure.microsoft.com/free
- Sign up with your Microsoft account
- Verify via email
- You'll get $200 free credits (valid 30 days)

#### Step 2: Install Azure CLI
```powershell
# Windows - using PowerShell
choco install azure-cli  # If you have Chocolatey
# OR download: https://aka.ms/installazurecliwindows

# Verify installation
az --version
```

#### Step 3: Login to Azure
```powershell
az login
# This opens a browser to authenticate
```

#### Step 4: Set Environment Variables
```powershell
# Add your API keys to environment
$env:OPENAI_API_KEY = "your-key-here"
$env:LANGSMITH_API_KEY = "your-key-here"
$env:GEMINI_API_KEY = "your-key-here"
```

#### Step 5: Run Deployment Script
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\deploy-to-azure.ps1
```

This will:
- ✅ Create a resource group
- ✅ Create a container registry
- ✅ Push your Docker image
- ✅ Deploy to Container Instances
- ✅ Provide you with a public URL

#### Step 6: Access Your Application
After deployment, you'll get:
```
URL: http://littrendai-backend.eastus.azurecontainer.io:8000
```

---

## Option 3: Alternative Cloud Platforms

### Google Cloud Run
```bash
# Build image
docker build -f backend.Dockerfile -t littrendai:latest .

# Push to GCR
docker tag littrendai:latest gcr.io/YOUR_PROJECT_ID/littrendai:latest
docker push gcr.io/YOUR_PROJECT_ID/littrendai:latest

# Deploy
gcloud run deploy littrendai-backend \
  --image gcr.io/YOUR_PROJECT_ID/littrendai:latest \
  --platform managed \
  --region us-central1 \
  --port 8000 \
  --memory 2Gi \
  --cpu 1
```

### AWS ECS
```bash
# Create ECR repository
aws ecr create-repository --repository-name littrendai

# Tag and push image
docker tag littrendai:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/littrendai:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/littrendai:latest

# Deploy with ECS/Fargate using AWS Console
```

---

## 📊 Deployment Status

| Component | Status | Location |
|-----------|--------|----------|
| Backend Code | ✅ Ready | `/backend` |
| Frontend | ✅ Ready | `/frontend` |
| Docker Image | ✅ Built | `littrendai:latest` |
| Tests | ✅ Passing | 3/3 passed |
| Git Commit | ✅ Saved | `fcb89ce` |

---

## 🔧 Post-Deployment Management

### View Logs
```powershell
# Azure Container Instances
az container logs --resource-group littrendai-rg --name littrendai-backend --follow
```

### Stop Container
```powershell
az container stop --resource-group littrendai-rg --name littrendai-backend
```

### Delete Resources (to avoid charges)
```powershell
az group delete --name littrendai-rg --yes --no-wait
```

---

## 💡 Cost Estimation (Azure)

| Service | Tier | Approx Cost/Month |
|---------|------|-------------------|
| Container Instances | 2 vCPU, 2GB RAM | $20-40 |
| Container Registry (Basic) | — | ~$5 |
| Qdrant Database | Self-hosted in container | Included |
| **Total** | **—** | **~$25-45** |

*Note: First month free with $200 credit*

---

## 🚀 What's Next?

1. **Domain Setup**: Add a custom domain (e.g., littrendai.yourdomain.com)
2. **SSL Certificate**: Azure provides automatic HTTPS
3. **CI/CD Pipeline**: Set up GitHub Actions for auto-deployment
4. **Monitoring**: Enable Azure Monitor for alerts
5. **Scaling**: Set up auto-scale if needed

---

## ❓ Troubleshooting

### Docker image push fails
```powershell
az acr login --name littrendairegistry
```

### Container doesn't start
```powershell
az container logs --resource-group littrendai-rg --name littrendai-backend
```

### Qdrant connection fails
- Ensure `QDRANT_URL` matches the service name in docker-compose
- For cloud: May need to use managed Qdrant service

---

## 📞 Support

For issues:
1. Check logs: `az container logs ...`
2. Review deployment script output
3. Verify API keys are set correctly
4. Check Azure portal for resource errors

Good luck! 🎉
