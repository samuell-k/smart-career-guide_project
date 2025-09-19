# Smart Career Guide

A comprehensive AI-powered career guidance system that helps graduating students discover personalized career paths using machine learning and artificial intelligence.

## Features

- **AI-Powered Career Analysis** - Get personalized career recommendations
- **Interactive Chat System** - Ask questions to AI career counselor
- **Detailed Career Insights** - Comprehensive explanations with growth outlook
- **Skills Alignment Analysis** - See how your skills match career requirements
- **Career History Tracking** - Track your career exploration journey
- **Secure Authentication** - JWT-based user authentication

## 🛠️ Tech Stack

**Frontend:**
- React 18
- Chart.js for data visualization
- Modern CSS with responsive design

**Backend:**
- Python Flask
- MySQL Database
- JWT Authentication
- Machine Learning (scikit-learn)

**AI Integration:**
- Random Forest Classifier
- Natural Language Processing

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.8+** ([Download here](https://www.python.org/downloads/))
- **Node.js 16+** ([Download here](https://nodejs.org/))
- **MySQL 8.0+** ([Download here](https://dev.mysql.com/downloads/))
- **Git** ([Download here](https://git-scm.com/))

### 1. Clone the Repository

```bash
git clone https://github.com/samuell-k/smart-career-guide.git
cd smart-career-guide
```

### 2. Install Dependencies

#### Install Python Dependencies

pip install -r requirements.txt


#### Install Node.js Dependencies
```bash
npm install
```

### 3. Database Setup

1. **Create MySQL Database:**
   ```sql
   CREATE DATABASE career_guide;
   ```

2. **Import Database Schema:**
   ```bash
   mysql -u your_username -p career_guide < database/career_guide.sql
   ```

### 4. Environment Configuration

Create a `.env` file in the project root:

```env
# Database Configuration
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=career_guide

# Security Keys
SECRET_KEY=your-super-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=3600

# Frontend URL
FRONTEND_URL=http://localhost:3000


### 5. Start the Application

#### Terminal 1 - Start Backend Server
```bash
# cd backend
# python app.py
```
Backend will run on: `http://localhost:5000`

#### Terminal 2 - Start Frontend Server
```bash
npm start
```
Frontend will run on: `http://localhost:3000`

### 6. Access the Application

Open your browser and navigate to: `http://localhost:3000`

## 📱 Usage Guide

### For Students

1. **Register** - Create your account with academic information
2. **Complete Profile** - Add your skills, interests, and academic details
3. **Get Career Analysis** - Receive AI-powered career recommendations
4. **Explore Details** - View comprehensive career explanations
5. **Ask Questions** - Chat with AI career counselor
6. **Track Progress** - View your career exploration history


## 🔧 Configuration

### Database Configuration

The application uses MySQL. Make sure your database configuration in `.env` matches your MySQL setup:

```env
DB_HOST=localhost          # Your MySQL host
DB_USER=root              # Your MySQL username
DB_PASSWORD=your_password # Your MySQL password
DB_NAME=career_guide      # Database name
```

## 📁 Project Structure

```
smart-career-guide/
├── backend/                 # Python Flask backend
│   ├── app.py              # Main Flask application
│   ├── apifreellm_helper.py # AI service integration
│   ├── train_model.py      # ML model training
│   └── test_api.py         # API testing
├── src/                    # React frontend
│   ├── App.js              # Main React component
│   ├── ChatPage.js         # Chat interface
│   ├── CareerExplanationPage.js # Career details
│   └── App.css             # Styling
├── database/               # Database files
│   └── career_guide.sql    # Database schema
├── models/                 # ML models
│   ├── career_model.pkl    # Trained model
│   ├── scaler.pkl          # Data scaler
│   └── label_encoder.pkl   # Label encoder
├── data/                   # Training data
│   └── career_data.csv     # Sample dataset
├── examples/               # Usage examples
├── tests/                  # Test files
├── requirements.txt        # Python dependencies
├── package.json           # Node.js dependencies
└── README.md              # This file
```

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check MySQL is running
   - Verify database credentials in `.env`
   - Ensure database exists

2. **Python Dependencies Error**
   - Run: `pip install -r requirements.txt`
   - Check Python version (3.8+ required)

3. **Node.js Dependencies Error**
   - Run: `npm install`
   - Check Node.js version (16+ required)

**Happy Career Planning!**

Made with  by the Smart Career Guide Team

$ pip install --upgrade numpy scikit-
$ pip install scikit-learn==1.7.1
