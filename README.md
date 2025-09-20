# Pxyc - Behavioral Health RCM Platform

A comprehensive Revenue Cycle Management (RCM) platform specifically designed for behavioral health providers, built with Python FastAPI backend and React frontend.

## Overview

Pxyc addresses four critical operational challenges in behavioral health RCM:

1. **Session-aware CPT coding** - Automated CPT code selection based on session duration
2. **Pre-authorization tracking** - Monitoring and alerting for required pre-auth renewals  
3. **State-specific rules and regulations** - Managing state/payer-specific modifiers and codes
4. **Medical denials and appeals** - Predictive claim success and correction suggestions

## Architecture

### Backend (Python)
- **Framework**: FastAPI with async support
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI Integration**: Google Gemini API for medical coding and rule extraction
- **Authentication**: JWT with role-based access control
- **Architecture**: Modular design with clear separation of concerns

### Frontend (React)
- **Framework**: React 18 with TypeScript
- **UI Library**: Material-UI for healthcare-appropriate components
- **State Management**: Redux Toolkit
- **Routing**: React Router v6

## Project Structure

```
pxyc/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── core/              # Core business logic
│   │   │   ├── data_core/     # Data abstraction layer
│   │   │   ├── app_core/      # Application logic interfaces
│   │   │   └── ai_core/       # AI platform definitions
│   │   ├── impl/              # Implementations
│   │   │   ├── data_impl/     # Data storage implementations
│   │   │   ├── app_impl/      # Module implementations
│   │   │   └── ai_impl/       # AI business logic
│   │   ├── modules/           # Business modules
│   │   │   ├── intake/        # Patient intake
│   │   │   ├── scheduler/     # Appointment scheduling
│   │   │   ├── medical_coding/ # Clinical documentation
│   │   │   ├── claims_engine/ # Claims processing
│   │   │   └── geo_rule_engine/ # State-specific rules
│   │   ├── models/            # Database models
│   │   ├── api/               # REST API endpoints
│   │   └── services/          # External service integrations
│   └── requirements.txt
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # Redux store
│   │   └── types/             # TypeScript type definitions
│   └── package.json
└── docs/                      # Documentation
```

## Key Features

### Phase 1 MVP
- **Patient Management**: Complete patient intake and demographic capture
- **Appointment Scheduling**: Basic scheduling with pre-authorization alerts
- **Clinical Documentation**: Form-based clinical note entry with session tracking
- **Claims Generation**: Automated CPT code suggestion and claim creation
- **State Rules Engine**: One-time data fetch for medical codes and state-specific rules

### AI Integration
- **Medical Code Extraction**: Automated CPT/DSM/ICD code extraction from clinical notes
- **Modifier Suggestions**: AI-powered modifier recommendations based on session data
- **Pre-auth Analysis**: Automated pre-authorization requirement analysis
- **State Rule Extraction**: Web scraping and rule extraction for state-specific requirements
- **Claim Validation**: Automated claim compliance checking

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- Google Gemini API key

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp env.example .env
# Edit .env with your configuration
```

5. Run the application:
```bash
python main.py
```

The API will be available at `http://localhost:8001`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The application will be available at `http://localhost:3001`

## API Documentation

Once the backend is running, visit `http://localhost:8001/docs` for interactive API documentation.

## Testing

The project follows Test-Driven Development (TDD) principles:

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is proprietary software. All rights reserved.

## Support

For support and questions, please contact the development team.
