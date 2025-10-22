# CalmCloud - Digital Psychological Intervention System

A comprehensive mental health platform designed for college students, addressing the critical gap in mental health support through evidence-based digital interventions.

## 🎯 Problem Statement (SIH)

**Context:** Mental health issues among college students have significantly increased, including anxiety, depression, burnout, sleep disorders, academic stress, and social isolation. There's a major gap in availability, accessibility, and stigma-free delivery of mental health support in higher education institutions.

**Solution:** CalmCloud provides a scalable, culturally-sensitive digital psychological intervention system with AI-guided support, professional counseling integration, peer communities, and comprehensive analytics.

## 🚀 Features

### Core Capabilities
- **AI-Guided First-Aid Support**: 24/7 interactive chatbot with coping strategies and professional referrals
- **Confidential Booking System**: Secure appointment scheduling with on-campus counselors
- **Psychoeducational Resource Hub**: Videos, audio guides, and wellness resources in regional languages
- **Peer Support Platform**: Moderated community forum with trained student volunteers
- **Mental Health Screening**: Evidence-based assessments (PHQ-9, GAD-7, GHQ)
- **Admin Analytics Dashboard**: Anonymous data insights for institutional planning

### Key Innovations
- **Cultural Context Integration**: Resources tailored for Indian educational environment
- **Multi-language Support**: Content available in regional languages
- **Early Detection System**: Proactive screening and intervention tools
- **Stigma-free Access**: Anonymous participation options
- **Real-time Analytics**: Data-driven insights for administrators

## 🏗️ Architecture

### Backend (FastAPI)
```
backend/
├── main.py              # FastAPI application entry point
├── database.py          # Database configuration
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── auth.py              # Authentication utilities
└── routers/
    ├── auth.py          # Authentication endpoints
    ├── users.py         # User management
    ├── appointments.py  # Appointment booking
    ├── resources.py     # Educational resources
    ├── forum.py         # Community forum
    ├── screening.py     # Mental health assessments
    ├── chat.py          # AI chat interface
    └── admin.py         # Analytics dashboard
```

### Frontend
```
├── index.html           # Landing page
├── login.html           # User authentication
├── register.html        # User registration
├── dashboard.html       # User dashboard
├── screening.html       # Mental health assessments
├── chat.html           # AI support interface
├── emergency.html      # Crisis support resources
├── style.css           # Comprehensive styling
└── app.js              # Frontend functionality
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL (optional, SQLite for development)
- Node.js (for frontend dependencies)

### Backend Setup
1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CalmCloud
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Database setup**
   ```bash
   # For development (SQLite)
   cd backend
   python -c "from database import engine; from models import Base; Base.metadata.create_all(bind=engine)"
   ```

6. **Run the application**
   ```bash
   cd backend
   python main.py
   # Or using uvicorn
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup
1. **Serve static files**
   ```bash
   # Simple HTTP server
   python -m http.server 3000
   # Or use any static file server
   ```

2. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 📊 Database Schema

### Core Models
- **User**: Student/counselor profiles with role-based access
- **Appointment**: Counseling session scheduling
- **ScreeningResult**: Mental health assessment data
- **ForumPost/Reply**: Community interaction
- **ChatSession**: AI conversation history
- **Resource**: Educational content management
- **Analytics**: System usage metrics

## 🔐 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt encryption for user passwords
- **CORS Protection**: Cross-origin request security
- **Data Anonymization**: Privacy-preserving analytics
- **Confidential Sessions**: Encrypted chat and assessment data

## 🎨 UI/UX Design

### Design Principles
- **Accessibility First**: WCAG 2.1 compliant interface
- **Mobile Responsive**: Optimized for all device sizes
- **Calming Aesthetics**: Soothing colors and typography
- **Intuitive Navigation**: Clear user journey flows
- **Cultural Sensitivity**: Appropriate visual language

### Key Components
- Modern card-based layouts
- Smooth animations and transitions
- Interactive assessment interfaces
- Real-time chat experience
- Comprehensive dashboard views

## 🧪 Testing

### Manual Testing Checklist
- [ ] User registration and authentication
- [ ] Mental health screening workflows
- [ ] AI chat functionality
- [ ] Appointment booking system
- [ ] Forum interactions
- [ ] Admin dashboard analytics
- [ ] Emergency support access
- [ ] Mobile responsiveness

### API Testing
```bash
# Test authentication
curl -X POST "http://localhost:8000/api/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"email": "test@example.com", "password": "password"}'

# Test screening endpoints
curl -X GET "http://localhost:8000/api/screening/phq9/questions"
```

## 🚀 Deployment

### Production Setup
1. **Environment Variables**
   ```bash
   DATABASE_URL=postgresql://user:pass@localhost/calmcloud_prod
   SECRET_KEY=your-production-secret-key
   ENVIRONMENT=production
   DEBUG=False
   ```

2. **Database Migration**
   ```bash
   alembic upgrade head
   ```

3. **Static File Serving**
   - Configure nginx/Apache for static files
   - Set up SSL certificates
   - Enable HTTPS redirect

4. **Process Management**
   ```bash
   # Using gunicorn
   gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
   ```

## 📈 Analytics & Monitoring

### Key Metrics
- User registration and engagement rates
- Screening completion and severity trends
- Appointment booking patterns
- Forum activity and peer support usage
- Crisis intervention effectiveness
- Resource utilization statistics

### Privacy Compliance
- All analytics are anonymized
- GDPR/data protection compliant
- Opt-in consent mechanisms
- Data retention policies

## 🤝 Contributing

### Development Guidelines
1. Follow PEP 8 for Python code
2. Use semantic commit messages
3. Write comprehensive tests
4. Update documentation
5. Ensure accessibility compliance

### Feature Requests
- Mental health screening tools
- AI chatbot improvements
- Resource content expansion
- Mobile app development
- Integration capabilities

## 📞 Support & Resources

### Emergency Contacts
- **National Crisis Helpline**: 9152987821 (Vandrevala Foundation)
- **Emergency Services**: 108
- **Crisis Text Line**: Text "HELLO" to 741741

### Technical Support
- Documentation: `/docs` endpoint
- Issue Tracking: GitHub Issues
- Community: Discussion forums

## 📄 License

This project is developed for the Smart India Hackathon and is intended for educational and social impact purposes.

## 🏆 SIH Impact

### Problem Solved
- Addresses mental health crisis in educational institutions
- Provides scalable, stigma-free support system
- Enables early detection and intervention
- Supports institutional policy making with data insights

### Innovation Highlights
- AI-powered first aid support
- Evidence-based screening integration
- Cultural and linguistic adaptation
- Comprehensive analytics for administrators
- Peer support community platform

### Scalability
- Cloud-native architecture
- Multi-tenant support
- Regional customization capabilities
- Integration with existing campus systems

---

**Built with ❤️ for student mental health and well-being**
