# 🎯 Creative MVP - Fashion AI Platform

> **Fashion content platform with AI-powered image generation and style recommendations**

![Project Status](https://img.shields.io/badge/Status-Redesigning-yellow)
![Platform](https://img.shields.io/badge/Platform-FastAPI-green)
![AI](https://img.shields.io/badge/AI-FAL%20AI-blue)
![Frontend](https://img.shields.io/badge/Frontend-HTML%2FCSS%2FJS-orange)

## 🌟 Project Overview

Creative MVP is a fashion content platform that combines:
- **Fashion content aggregation** from multiple sources
- **AI-powered image generation** for style inspiration  
- **Personalized recommendations** based on user preferences
- **Interactive UI** for exploring fashion trends

## 🚨 Current Status: Project Redesign

**Why redesigning?** 
The original implementation relied on Telegram API, which proved unstable on VPS deployment with frequent connection issues:
- `database is locked` errors
- Session authentication failures  
- Rate limiting problems
- Inconsistent data fetching

**What's working perfectly:**
- ✅ FastAPI backend infrastructure
- ✅ Beautiful responsive UI
- ✅ FAL AI integration
- ✅ VPS deployment setup

## 🚀 New Implementation Plan

### Proposed Architecture

```mermaid
graph TD
    A[Fashion RSS Feeds] --> B[Content Aggregator]
    C[Unsplash API] --> B
    B --> D[FastAPI Backend]
    D --> E[FAL AI Image Generation]
    D --> F[Frontend UI]
    F --> G[User Interface]
```

### Data Sources (New Approach)
- **RSS Feeds**: Vogue, Elle, Harper's Bazaar fashion content
- **Unsplash API**: High-quality fashion photography
- **FAL AI**: Custom image generation and style prompts
- **Curated Content**: Hand-picked fashion trends

## 📁 Repository Structure

```
creative-mvp/
├── docs/                          # Documentation
│   ├── CREATIVE_MVP_DOCUMENTATION.md
│   ├── КРАТКАЯ_СВОДКА.md
│   └── ПЛАН_ДЕЙСТВИЙ.md
├── backend/                       # FastAPI backend
│   ├── main.py
│   ├── models/
│   ├── services/
│   └── api/
├── frontend/                      # UI components
│   ├── index.html
│   ├── css/
│   └── js/
├── deployment/                    # VPS deployment files
│   ├── requirements.txt
│   ├── docker-compose.yml
│   └── nginx.conf
├── archive/                       # Previous Telegram implementation
│   ├── telegram_servers/
│   └── session_attempts/
└── README.md
```

## 🛠️ Technologies

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Requests** - HTTP client for API integrations
- **Feedparser** - RSS feed parsing
- **Pydantic** - Data validation

### AI & APIs
- **FAL AI** - Image generation and processing
- **Unsplash API** - Professional fashion photography
- **RSS Feeds** - Fashion news and trends

### Frontend
- **HTML5/CSS3** - Modern responsive design
- **Vanilla JavaScript** - Interactive features
- **CSS Grid/Flexbox** - Layout systems

### Deployment
- **VPS (HostVDS)** - Production server
- **CentOS** - Operating system
- **Nginx** - Reverse proxy (optional)

## 🏃‍♂️ Quick Start

### Development Setup
```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/creative-mvp.git
cd creative-mvp

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your API keys

# Run development server
python backend/main.py
```

### Environment Variables
```env
UNSPLASH_ACCESS_KEY=your_unsplash_key
FAL_KEY=your_fal_ai_key
DEBUG=True
```

## 📖 Documentation

- **[📋 Full Documentation](docs/CREATIVE_MVP_DOCUMENTATION.md)** - Complete project history and technical details
- **[⚡ Quick Summary](docs/КРАТКАЯ_СВОДКА.md)** - Problem analysis and solutions (Russian)
- **[🎯 Action Plan](docs/ПЛАН_ДЕЙСТВИЙ.md)** - Step-by-step implementation plan (Russian)

## 🎨 Features (Planned)

### Core Features
- [ ] Fashion content aggregation from RSS feeds
- [ ] AI-powered image generation
- [ ] Style recommendation engine
- [ ] User photo upload and processing
- [ ] Trend analysis and insights

### UI Features
- [ ] Responsive grid layout for fashion posts
- [ ] Interactive image gallery
- [ ] AI prompt generation interface
- [ ] User preference settings
- [ ] Mobile-optimized design

## 🚀 Deployment

### VPS Deployment
```bash
# SSH to VPS
ssh root@31.58.87.15

# Deploy application
git pull origin main
python3 main.py

# Run in background
nohup python3 main.py &
```

### Production Configuration
- **Server**: HostVDS VPS
- **IP**: 31.58.87.15
- **Port**: 8081
- **SSL**: TBD

## 🤝 Contributing

This is currently a private project in redesign phase. 

### Development Workflow
1. **Analysis** - Review current problems and solutions
2. **Planning** - Choose final architecture approach  
3. **Implementation** - Build new stable version
4. **Testing** - Ensure reliability and performance
5. **Deployment** - Launch production version

## 📊 Project Timeline

| Phase | Duration | Status |
|-------|----------|---------|
| Problem Analysis | ✅ Complete | Done |
| Documentation | ✅ Complete | Done |
| Architecture Design | 🟡 1-2 days | In Progress |
| Backend Development | ⏳ 3-4 days | Planned |
| Frontend Updates | ⏳ 2-3 days | Planned |
| Testing & Deployment | ⏳ 1-2 days | Planned |

## 🐛 Known Issues (Previous Implementation)

### Telegram API Issues (Deprecated)
- ❌ Unstable connections on VPS
- ❌ Session management problems
- ❌ Rate limiting complications
- ❌ Database locking errors

### Resolution
- ✅ Moving to RSS + Unsplash API approach
- ✅ Eliminating external API dependencies
- ✅ Implementing robust caching
- ✅ Adding comprehensive error handling

## 📞 Support & Contact

For technical questions or collaboration:
- **Project Owner**: Maya Likhareva
- **VPS Access**: Available for authorized contributors
- **API Keys**: Managed through environment variables

## 📜 License

This project is currently private. License terms TBD.

## 🏆 Acknowledgments

- **FastAPI** community for excellent framework
- **FAL AI** for reliable image generation services
- **Unsplash** for high-quality fashion photography
- **Fashion RSS sources** for content inspiration

---

**Last Updated**: September 17, 2025  
**Project Status**: 🔄 Redesigning for stability and reliability
