# 🚀 Cloud Monitor - Multi-Cloud Monitoring System

**Advanced Multi-Cloud Resource Monitoring with AI/ML Capabilities**

A comprehensive multi-cloud monitoring system built with FastAPI and React that provides unified resource monitoring across AWS and Azure, cost optimization, AI-powered anomaly detection, smart alerting, and chaos engineering capabilities.

## 🎯 Project Overview

This project demonstrates a production-ready multi-cloud monitoring solution that combines traditional monitoring with cutting-edge AI/ML features. It provides a unified interface to monitor AWS and Azure infrastructure, optimize costs across providers, and improve system reliability through intelligent automation and chaos engineering.

## ✨ Features Implemented

### 🌐 **Multi-Cloud Integration**
- ✅ **Unified AWS & Azure Management** - Single interface for both cloud providers
- ✅ **Provider Switching** - Seamless switching between AWS, Azure, and unified views
- ✅ **Multi-Cloud Cost Comparison** - Side-by-side cost analysis across providers
- ✅ **Centralized Resource Management** - Unified dashboard for all cloud resources

### 🔍 **Core Monitoring Features**
- ✅ **Real-time Resource Usage Monitoring** - Live monitoring of EC2 instances and Azure VMs
- ✅ **Multi-Cloud Billing and Cost Tracking** - Detailed cost analysis across AWS and Azure
- ✅ **Threshold-Based Alerting** - Configurable alerts for both cloud providers
- ✅ **Log Monitoring and Display** - Comprehensive logging system with file and console output
- ✅ **Multi-Channel Notifications** - Email, Service Bus, and Event Grid alerts
- ✅ **Responsive Web Dashboard** - Beautiful, modern React interface

### 🤖 **AI/ML Intelligence Features**
- ✅ **AI/ML-Based Anomaly Detection** - Machine learning models to detect unusual patterns in resource usage and costs
- ✅ **Auto Cost Optimization Suggestions** - Intelligent recommendations for downsizing unused resources
- ✅ **Cost Prediction** - ML-based forecasting of future cloud costs
- ✅ **Pattern Recognition** - Automated detection of usage patterns and trends

### ⚙️ **Chaos Engineering Features**
- ✅ **Chaos Monkey Testing Integration** - Simulate service/resource failures to test system resilience
- ✅ **Failure Simulation** - Various types of failure scenarios (CPU spikes, network latency, instance termination)
- ✅ **Recovery Validation** - Test and measure system recovery times
- ✅ **Resilience Testing** - Automated stress testing of cloud infrastructure

## 🛠️ Technology Stack

### **Backend Framework**
- **FastAPI** - Modern, fast web framework for building APIs with Python
- **Uvicorn** - Lightning-fast ASGI server implementation

### **Multi-Cloud Integration**
- **AWS Services**
  - **Boto3** - AWS SDK for Python
  - **CloudWatch** - Monitoring and observability  
  - **Cost Explorer** - Cost and usage analysis
  - **EC2** - Virtual server management
  - **SNS** - Simple Notification Service

- **Azure Services**
  - **Azure SDK** - Azure libraries for Python
  - **Azure Monitor** - Metrics and performance monitoring
  - **Azure Cost Management** - Billing and cost analysis
  - **Azure Compute** - Virtual machine management
  - **Azure Communication Services** - Email and notifications

### **Frontend Framework**
- **React 18** - Modern UI library with hooks and context
- **Vite** - Fast build tool and development server
- **Tailwind CSS** - Utility-first CSS framework
- **Recharts** - Composable charting library for React

### **AI/ML Libraries**
- **Scikit-learn** - Machine learning library for anomaly detection
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing
- **Matplotlib/Plotly** - Data visualization

### **Data Validation & Configuration**
- **Pydantic** - Data validation using Python type annotations
- **Pydantic-settings** - Settings management using Pydantic
- **Python-dotenv** - Environment variable management

### **Monitoring & Logging**
- **Custom Logger** - Structured logging with file and console handlers
- **Performance Monitoring** - Execution time tracking and AWS operation logging

## 📁 Project Structure

```
cloud_monitor/
├── backend/
│   ├── api/                    # API route definitions
│   │   ├── ec2_routes.py      # EC2 management endpoints
│   │   ├── cost_routes.py     # Cost management endpoints
│   │   ├── monitoring_routes.py # Resource monitoring endpoints
│   │   ├── alert_routes.py    # Alerting system endpoints
│   │   ├── ml_routes.py       # AI/ML features endpoints
│   │   └── chaos_routes.py    # Chaos engineering endpoints
│   ├── aws/                   # AWS service managers
│   │   ├── ec2_manager.py     # EC2 instance management
│   │   ├── cost_explorer.py   # Cost analysis and optimization
│   │   └── chaos_manager.py   # Chaos testing management
│   ├── ml/                    # Machine learning components
│   │   └── anomaly_detection.py # Anomaly detection models
│   ├── models/                # Data models and schemas
│   │   └── schemas.py         # Pydantic models for API
│   ├── utils/                 # Utility modules
│   │   ├── config.py          # Configuration management
│   │   ├── logger.py          # Logging setup
│   │   └── aws_client.py      # AWS client management
│   ├── main.py                # FastAPI application entry point
│   ├── requirements.txt       # Python dependencies
│   └── env_example.txt        # Environment variables template
├── frontend/
│   └── index.html             # Demo web interface
├── logs/                      # Application logs (created at runtime)
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- AWS Account with appropriate permissions
- Git

### 1. Clone the Repository
```bash
git clone <repository-url>
cd cloud_monitor
```

### 2. Set Up Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

### 3. Configure AWS Credentials
```bash
# Copy environment template
cp env_example.txt .env

# Edit .env file with your AWS credentials
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_REGION=ap-south-1
```

### 4. Run the Application
```bash
# Start the FastAPI server
python main.py

# Or using uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Access the Application
- **API Documentation**: http://localhost:8000/docs
- **Frontend Demo**: Open `frontend/index.html` in your browser
- **Health Check**: http://localhost:8000/health

## 🔌 API Endpoints

### **EC2 Management** (`/api/v1/ec2`)
- `GET /instances` - List all EC2 instances
- `POST /instances` - Create new EC2 instance
- `GET /instances/{id}/metrics` - Get instance metrics
- `PUT /instances/{id}` - Update instance configuration

### **Cost Management** (`/api/v1/costs`)
- `GET /usage` - Get cost and usage data
- `GET /optimization-suggestions` - Get cost optimization recommendations
- `GET /prediction` - Predict future costs
- `GET /summary` - Get cost summary and analytics

### **Resource Monitoring** (`/api/v1/monitoring`)
- `GET /resources/status` - Get real-time resource status
- `GET /dashboard` - Get comprehensive dashboard metrics
- `GET /alerts` - Get monitoring alerts
- `GET /health` - Check monitoring system health

### **AI/ML Features** (`/api/v1/ml`)
- `GET /anomalies/detect` - Detect anomalies in resource usage
- `GET /optimization/suggestions` - Get AI-powered optimization suggestions
- `POST /models/train` - Train ML models
- `GET /predictions/cost` - Predict future costs

### **Alerting System** (`/api/v1/alerts`)
- `GET /` - List all alerts
- `POST /` - Create new alert
- `GET /rules` - List alert rules
- `POST /test/email` - Test email notifications

### **Chaos Engineering** (`/api/v1/chaos`)
- `GET /tests` - List chaos tests
- `POST /tests` - Create new chaos test
- `POST /tests/{id}/execute` - Execute chaos test
- `GET /tests/summary` - Get chaos testing summary

## 🧪 Demo Features

### **Live API Testing**
The frontend interface includes live demo buttons that test each API endpoint:
- Health Check
- EC2 Instance Management
- Resource Monitoring
- Cost Analysis
- ML Anomaly Detection
- Alert System
- Chaos Engineering

### **Real-time Monitoring Dashboard**
- Resource status overview
- Performance metrics
- Cost analytics
- Alert summaries

## 📊 Key Capabilities Demonstrated

### **1. Real-time Resource Monitoring**
- Live CPU, memory, and network monitoring
- Resource status tracking
- Performance metrics collection
- Health checks and status reporting

### **2. Intelligent Cost Management**
- Detailed cost tracking per service
- Usage pattern analysis
- Cost optimization recommendations
- Future cost predictions

### **3. AI/ML-Powered Insights**
- Anomaly detection in resource usage
- Cost pattern analysis
- Automated optimization suggestions
- Predictive analytics

### **4. Smart Alerting System**
- Threshold-based alerts
- Multi-channel notifications (Email, Slack)
- Alert management and escalation
- Custom alert rules

### **5. Chaos Engineering**
- Failure simulation scenarios
- System resilience testing
- Recovery time measurement
- Automated stress testing

## 🔧 Configuration Options

### **Environment Variables**
- `AWS_ACCESS_KEY_ID` - AWS access key
- `AWS_SECRET_ACCESS_KEY` - AWS secret key
- `AWS_REGION` - AWS region
- `DEBUG` - Enable debug mode
- `LOG_LEVEL` - Logging level
- `SMTP_*` - Email configuration
- `SLACK_*` - Slack integration
- `CHAOS_MONKEY_ENABLED` - Enable chaos testing

### **Monitoring Thresholds**
- CPU utilization alerts
- Memory usage thresholds
- Cost alert thresholds
- Network performance limits

## 📈 Performance Features

### **Optimization**
- Asynchronous API endpoints
- Background task processing
- Efficient AWS API calls
- Caching and connection pooling

### **Scalability**
- Modular architecture
- Stateless API design
- Horizontal scaling support
- Load balancing ready

## 🚨 Security Features

### **Authentication & Authorization**
- AWS IAM integration
- Secure credential management
- API endpoint protection
- CORS configuration

### **Data Protection**
- Environment variable security
- Secure logging practices
- Input validation
- Error handling

## 🧪 Testing & Quality

### **Testing Strategy**
- Unit tests for core functions
- Integration tests for AWS services
- API endpoint testing
- Performance testing

### **Code Quality**
- Type hints throughout
- Comprehensive error handling
- Logging and monitoring
- Documentation

## 🎓 Learning Outcomes

This project demonstrates:

1. **Modern Web Development** - FastAPI, async programming, RESTful APIs
2. **Cloud Computing** - AWS integration, cloud monitoring, cost management
3. **Machine Learning** - Anomaly detection, predictive analytics, ML model training
4. **DevOps Practices** - Monitoring, alerting, chaos engineering, resilience testing
5. **System Design** - Scalable architecture, modular design, API design
6. **Production Readiness** - Logging, error handling, configuration management

## 🔮 Future Enhancements

### **Planned Features**
- Multi-cloud support (Azure, GCP)
- Advanced ML models
- Real-time dashboards with WebSockets
- Mobile application
- Advanced chaos engineering scenarios

### **Scalability Improvements**
- Database integration (PostgreSQL, Redis)
- Message queue systems
- Microservices architecture
- Kubernetes deployment

## 📚 Documentation & Resources

### **API Documentation**
- Interactive API docs at `/docs`
- OpenAPI specification
- Example requests and responses

### **Code Documentation**
- Comprehensive docstrings
- Type hints throughout
- Clear function and class documentation

### **External Resources**
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [AWS Boto3 Documentation](https://boto3.amazonaws.com/)
- [Scikit-learn Documentation](https://scikit-learn.org/)

## 🤝 Contributing

This is a college mini project, but contributions and suggestions are welcome!

### **Development Setup**
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is created for educational purposes as part of a college mini project.

## 👨‍🎓 Author

**Student Name** - College Mini Project  
**Course**: [Course Name]  
**Institution**: [Institution Name]  
**Year**: [Year]

## 🙏 Acknowledgments

- FastAPI community for the excellent framework
- AWS for cloud services and SDKs
- Open source ML libraries and tools
- College faculty for guidance and support

---

**🚀 Ready to monitor your cloud infrastructure intelligently!**

*This project demonstrates advanced cloud monitoring concepts with AI/ML capabilities, perfect for showcasing modern software development skills in a college presentation.*

## Quick Start

### Prereqs
- Python 3.10, Node 18, npm
- AWS credentials (optional for real data)

### Backend (local)
```bash
cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend (local)
```bash
cd frontend
npm ci
npm run dev
```
Open http://localhost:5173

### Environment Variables
Copy `backend/env_example.txt` to `backend/.env` and set:
- AWS keys (if needed): `aws_access_key_id`, `aws_secret_access_key`, `aws_region`
- Alerts: SMTP/Slack settings

### Docker
```bash
docker compose up --build -d
```
- Backend: http://localhost:8000
- Frontend: http://localhost:5173



