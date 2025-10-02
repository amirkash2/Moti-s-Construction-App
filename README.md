# DrawingReviewer - Construction Drawing Review Platform

A specialized web-based application for construction engineering managers in California to review AutoCAD drawings and construction documents for building code compliance.

## 🏗️ Features

### Core Functionality
- **Multi-format Support**: Upload and review .dwg, .dxf, and .pdf files
- **California Building Code Compliance**: Automated checks for CBC, seismic (Zone 4), and Title 24 requirements
- **Intelligent Review Workflow**: Track submissions from pending to approved with detailed feedback
- **Professional Collaboration**: Role-based access for admins, reviewers, and submitters
- **Drawing Annotation**: Mark up drawings with comments, stamps, and categorized feedback

### California-Specific Features
- Seismic requirements verification (Zone 4 standards)
- Automated formwork and shoring design issue detection
- California accessibility compliance checking (CBC Chapter 11B)
- Title 24 energy efficiency validation
- Local jurisdiction requirement tracking
- DSA and OSHPD project templates

### Review Management
- **Status Tracking**: Pending → In Review → Approved/Rejected workflow
- **Comment Categories**: Critical, Major, Minor, and Notes with code references
- **Revision Comparison**: Side-by-side drawing comparison tools
- **Email Notifications**: Automated updates to submitters and reviewers
- **Reusable Comments**: Library of common review feedback

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 13+
- Redis (optional, for background tasks)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Moti-s-Construction-App
   ```

2. **Backend Setup**
   ```bash
   # Install Python dependencies
   pip install -r requirements.txt

   # Create environment file
   cp .env.example .env
   # Edit .env with your database credentials and settings

   # Run database migrations
   cd backend
   python run.py
   ```

3. **Frontend Setup**
   ```bash
   # Install Node.js dependencies
   npm install

   # Start development server
   cd frontend
   npm run dev
   ```

4. **Database Setup**
   ```bash
   # Create PostgreSQL database
   createdb drawing_reviewer

   # The application will automatically create tables on first run
   ```

### Docker Development

```bash
# Start all services with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🏛️ Architecture

### Backend (Flask + PostgreSQL)
```
backend/
├── app/
│   ├── models/          # Database models
│   │   ├── user.py      # User management
│   │   ├── project.py   # Project organization
│   │   ├── drawing.py   # Drawing file management
│   │   ├── review.py    # Review workflow
│   │   └── compliance.py # CBC compliance rules
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   │   ├── file_processor.py    # CAD/PDF processing
│   │   └── compliance_checker.py # Automated compliance
│   └── utils/           # Helper functions
└── run.py              # Application entry point
```

### Frontend (React + Tailwind)
```
frontend/src/
├── components/         # Reusable UI components
├── pages/             # Route-specific pages
│   ├── auth/          # Login/Register
│   ├── Dashboard.jsx  # Main dashboard
│   ├── Projects.jsx   # Project management
│   └── DrawingReview.jsx # Review interface
├── hooks/             # Custom React hooks
├── services/          # API communication
└── styles/            # Tailwind CSS
```

## 📋 User Roles

### Administrator
- Full system access
- User management
- Compliance rule configuration
- System monitoring

### Reviewer (Engineering Manager)
- Review submitted drawings
- Add comments and annotations
- Approve/reject submissions
- Generate review reports
- Access compliance checking tools

### Submitter (Contractor/Architect)
- Upload drawings and documents
- View review feedback
- Track submission status
- Receive email notifications
- Submit revisions

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/drawing_reviewer

# Security
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# File Storage
UPLOAD_FOLDER=./uploads
MAX_CONTENT_LENGTH=104857600  # 100MB

# Email (for notifications)
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# California Building Code API (if available)
CBC_API_KEY=your-api-key
```

### Supported File Types
- **AutoCAD**: .dwg, .dxf (using ezdxf library)
- **PDF**: .pdf (using PyPDF2 for text extraction)
- **Maximum file size**: 100MB per file
- **Batch uploads**: Multiple files per submission

## 🚀 Deployment

### Render.com (Recommended)
1. Connect your GitHub repository to Render
2. Use the included `render.yaml` configuration
3. Set environment variables in the Render dashboard
4. Deploy automatically on git push

### Docker Production
```bash
# Build production images
docker build -f Dockerfile.backend -t drawing-reviewer-backend .
docker build -f Dockerfile.frontend -t drawing-reviewer-frontend .

# Run with production compose file
docker-compose -f docker-compose.prod.yml up -d
```

### Manual Deployment
1. Set up PostgreSQL database
2. Configure reverse proxy (nginx)
3. Set environment variables
4. Start backend with gunicorn
5. Serve frontend with nginx

## 🔍 California Building Code Integration

### Automated Compliance Checks
- **Seismic Requirements** (CBC 1613): Lateral force analysis, shear wall design
- **Foundation Design** (CBC 1807): Soil bearing, reinforcement requirements
- **Accessibility** (CBC 11B): ADA compliance, path of travel
- **Fire Safety** (CBC 503-705): Egress, fire ratings, separations
- **Energy Efficiency** (Title 24): Insulation, window performance, HVAC

### Compliance Rules Engine
```python
# Example compliance rule
{
  "code_section": "CBC 1613.1",
  "title": "Seismic Design Requirements",
  "applies_to": ["structural"],
  "severity": "critical",
  "keywords": ["seismic", "earthquake", "lateral force"],
  "california_specific": true
}
```

## 🔧 API Documentation

### Authentication
```bash
POST /api/auth/login
POST /api/auth/register
GET  /api/auth/me
POST /api/auth/refresh
```

### Projects
```bash
GET    /api/projects           # List projects
POST   /api/projects           # Create project
GET    /api/projects/:id       # Get project details
PUT    /api/projects/:id       # Update project
```

### Drawings
```bash
POST   /api/drawings/upload    # Upload drawings
GET    /api/drawings/:id       # Get drawing details
GET    /api/drawings/:id/file  # Download drawing file
PUT    /api/drawings/:id       # Update drawing metadata
```

### Reviews
```bash
POST   /api/reviews            # Create review
GET    /api/reviews/:id        # Get review details
POST   /api/reviews/:id/comments # Add comment
GET    /api/reviews/drawing/:id  # Get drawing reviews
```

## 🧪 Testing

```bash
# Backend tests
cd backend
python -m pytest tests/

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

## 📊 Monitoring

### Health Checks
- **Backend**: `/api/health`
- **Database**: Connection monitoring
- **File Storage**: Upload directory access
- **Email**: SMTP connectivity

### Logging
- Application logs: `/var/log/drawing-reviewer/`
- Error tracking: Integration with Sentry (optional)
- Performance monitoring: Built-in metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Common Issues

**Database Connection Error**
- Verify PostgreSQL is running
- Check DATABASE_URL environment variable
- Ensure database exists and user has permissions

**File Upload Failures**
- Check UPLOAD_FOLDER permissions
- Verify MAX_CONTENT_LENGTH setting
- Ensure disk space availability

**California Code Updates**
- Compliance rules are configurable
- Update rules in admin panel
- Contact support for bulk rule updates

### Getting Help
- 📧 Email: support@drawingreviewer.com
- 📖 Documentation: [docs.drawingreviewer.com](https://docs.drawingreviewer.com)
- 🐛 Issues: GitHub Issues page
- 💬 Community: Discord server

## 🏗️ Roadmap

### Phase 1 ✅
- [x] Basic drawing upload and review
- [x] User authentication and roles
- [x] California compliance checking
- [x] Project management

### Phase 2 🚧
- [ ] Advanced drawing annotation tools
- [ ] Real-time collaboration
- [ ] Mobile-responsive interface
- [ ] Advanced reporting

### Phase 3 📋
- [ ] AI-powered code compliance
- [ ] Integration with CAD software
- [ ] Advanced workflow automation
- [ ] Multi-state building codes

---

**DrawingReviewer** - Streamlining California construction review processes with intelligent automation and professional collaboration tools.