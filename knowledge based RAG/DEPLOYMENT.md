# 🚀 GitHub Deployment Guide

## 📋 Prerequisites

1. **Git Installed**
   ```bash
   # Check if git is installed
   git --version
   ```

2. **GitHub Account**
   - Create a free account at [github.com](https://github.com)
   - Create a new repository: `knowledge-graph-rag`

## 🛠️ Step-by-Step Deployment

### 1. **Initialize Git Repository**
```bash
cd "c:\Users\Thejaa\Downloads\knowledge based RAG"
git init
```

### 2. **Add All Files to Git**
```bash
git add .
git status
```

### 3. **Create Initial Commit**
```bash
git commit -m "🚀 Initial commit: Enhanced Knowledge Graph RAG System

Features:
- Advanced question answering with semantic matching
- Multi-hop reasoning and LLM integration
- Interactive graph visualization with clustering
- Enhanced entity extraction with multiple methods
- Support for PDF, Word, and text files
- Beautiful UI with real-time feedback

Technical Stack:
- Python, Streamlit, NetworkX, spaCy
- Sentence Transformers, Plotly, OpenAI integration
- Docker support and cloud-ready deployment"
```

### 4. **Add Remote Repository**
```bash
# Replace YOUR_USERNAME with your GitHub username
git remote add origin https://github.com/YOUR_USERNAME/knowledge-graph-rag.git
```

### 5. **Push to GitHub**
```bash
git branch -M main
git push -u origin main
```

## 🌐 Deployment Options

### Option 1: **Streamlit Community Cloud** (Recommended)

1. **Go to** [streamlit.io/cloud](https://streamlit.io/cloud)
2. **Sign up/login** with your GitHub account
3. **Click "New app"**
4. **Select your repository**: `knowledge-graph-rag`
5. **Configure**:
   - Main file path: `app.py`
   - Python version: `3.9`
   - Hardware: `Standard` (free tier)
6. **Deploy!**

### Option 2: **Heroku**

1. **Install Heroku CLI**
   ```bash
   npm install -g heroku
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create Heroku App**
   ```bash
   heroku create your-app-name
   ```

4. **Add Buildpack**
   ```bash
   heroku buildpacks:add heroku/python
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

### Option 3: **Docker Deployment**

1. **Build Docker Image**
   ```bash
   docker build -t knowledge-graph-rag .
   ```

2. **Run Container**
   ```bash
   docker run -p 8501:8501 -e OPENAI_API_KEY=your_key knowledge-graph-rag
   ```

3. **Using Docker Compose**
   ```bash
   docker-compose up -d
   ```

### Option 4: **VPS/Cloud Server**

1. **Server Setup** (Ubuntu example)
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and pip
   sudo apt install python3 python3-pip
   
   # Clone repository
   git clone https://github.com/YOUR_USERNAME/knowledge-graph-rag.git
   cd knowledge-graph-rag
   
   # Install dependencies
   pip3 install -r requirements.txt
   
   # Install PM2 for process management
   npm install -g pm2
   
   # Start application
   pm2 start streamlit --name "knowledge-graph-rag" -- start "streamlit run app.py"
   ```

## 🔧 Configuration for Production

### Environment Variables
Create `.env` file for production:
```bash
# OpenAI API Key (optional)
OPENAI_API_KEY=your_openai_api_key_here

# Server Configuration
SERVER_PORT=8501
SERVER_ADDRESS=0.0.0.0
```

### Security Considerations
1. **Never commit API keys** to version control
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Regular updates** of dependencies

## 📊 Monitoring and Scaling

### Resource Monitoring
```bash
# Monitor resource usage
docker stats

# Check application logs
docker-compose logs -f
```

### Scaling Options
1. **Horizontal Scaling**: Multiple instances behind load balancer
2. **Vertical Scaling**: Increase CPU/memory allocation
3. **Database Scaling**: Add persistent storage for large graphs

## 🔍 Testing Deployment

### Health Check
```bash
# Test if application is running
curl http://your-domain.com/_stcore/health
```

### Load Testing
```bash
# Install Apache Bench
sudo apt install apache2-utils

# Test application performance
ab -n 100 -c 10 http://your-domain.com/
```

## 🚨 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Find process using port 8501
   netstat -tulpn | grep :8501
   
   # Kill process
   kill -9 <PID>
   ```

2. **Memory Issues**
   ```bash
   # Increase swap space
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

3. **Dependency Issues**
   ```bash
   # Clear pip cache
   pip cache purge
   
   # Reinstall dependencies
   pip install -r requirements.txt --force-reinstall
   ```

## 📈 Performance Optimization

### Production Tips
1. **Enable Gzip compression** for static assets
2. **Use CDN** for Plotly.js and other libraries
3. **Implement caching** for repeated queries
4. **Optimize images** and file sizes
5. **Use Redis** for session storage

## 🔄 CI/CD Pipeline

### GitHub Actions Example
Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Streamlit Cloud

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Setup Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Deploy to Streamlit
      uses: streamlit/streamlit-app-deploy@v0.16.3
      with:
        app-name: your-app-name
        repo-token: ${{ secrets.STREAMLIT_APP_TOKEN }}
```

## 📞 Support

For deployment issues:
- Check GitHub Issues
- Review logs: `docker-compose logs`
- Monitor resource usage
- Test with different browsers

---

**🎉 Your Enhanced Knowledge Graph RAG is ready for production deployment!**
