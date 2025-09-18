import React, { useState, useEffect } from 'react';
import './App.css';
import ChatPage from './ChatPage';
import CareerExplanationPage from './CareerExplanationPage';

// API configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

// Utility functions
const validateEmail = (email) => {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
};

const validatePassword = (password) => {
  if (password.length < 8) return { valid: false, message: "Password must be at least 8 characters long" };
  if (!/[A-Za-z]/.test(password)) return { valid: false, message: "Password must contain at least one letter" };
  if (!/\d/.test(password)) return { valid: false, message: "Password must contain at least one number" };
  return { valid: true, message: "" };
};

const validatePercentage = (percentage) => {
  const percentageNum = parseFloat(percentage);
  return !isNaN(percentageNum) && percentageNum >= 0 && percentageNum <= 100;
};

// API service functions
const apiService = {
  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Request failed');
      }

      return data;
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  },

  async login(credentials) {
    return this.request('/api/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
  },

  async register(userData) {
    return this.request('/api/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  },

  async getProfile(userId) {
    return this.request(`/api/profile/${userId}`);
  },

  async predictCareer(userId) {
    return this.request(`/api/predict-career/${userId}`);
  },

  async getCareerHistory(userId) {
    return this.request(`/api/career-suggestions/${userId}`);
  },

  async updateProfile(userId, profileData) {
    return this.request(`/api/update-profile/${userId}`, {
      method: 'PUT',
      body: JSON.stringify(profileData),
    });
  },

  async askCareerQuestion(userId, question) {
    return this.request(`/api/career-qa/${userId}`, {
      method: 'POST',
      body: JSON.stringify({ question }),
    });
  },

  async getCareerExplanation(userId, careerPath) {
    return this.request(`/api/career-explanation/${userId}`, {
      method: 'POST',
      body: JSON.stringify({ career_path: careerPath }),
    });
  },

  async getDynamicSuggestions(userId, context = '') {
    return this.request(`/api/dynamic-suggestions/${userId}`, {
      method: 'POST',
      body: JSON.stringify({ context }),
    });
  }
};

function App() {
  const [currentPage, setCurrentPage] = useState('login');
  const [user, setUser] = useState(null);
  const [careerSuggestion, setCareerSuggestion] = useState(null);
  const [loading, setLoading] = useState(true);
  const [notification, setNotification] = useState(null);
  const [selectedCareerPath, setSelectedCareerPath] = useState(null);

  // Check for existing token on app load
  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');

    if (token && userData) {
      try {
        const parsedUser = JSON.parse(userData);
        setUser(parsedUser);
        setCurrentPage('profile');
      } catch (error) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
      }
    }
    setLoading(false);
  }, []);

  const showNotification = (message, type = 'info') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 5000);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
    setCareerSuggestion(null);
    setCurrentPage('login');
    showNotification('Logged out successfully', 'success');
  };

  if (loading) {
    return (
      <div className="App">
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="App">
      <header className="App-header">
        <h1>🎓 Smart Career Guide</h1>
        <nav>
          {!user ? (
            <>
              <button
                className={currentPage === 'login' ? 'active' : ''}
                onClick={() => setCurrentPage('login')}
              >
                Login
              </button>
              <button
                className={currentPage === 'register' ? 'active' : ''}
                onClick={() => setCurrentPage('register')}
              >
                Register
              </button>
            </>
          ) : (
            <>
              <button
                className={currentPage === 'profile' ? 'active' : ''}
                onClick={() => setCurrentPage('profile')}
              >
                Profile
              </button>
              <button
                className={currentPage === 'suggestion' ? 'active' : ''}
                onClick={() => setCurrentPage('suggestion')}
              >
                Career Suggestion
              </button>
              <button
                className={currentPage === 'chat' ? 'active' : ''}
                onClick={() => setCurrentPage('chat')}
              >
                💬 AI Chat
              </button>
              <button
                className={currentPage === 'history' ? 'active' : ''}
                onClick={() => setCurrentPage('history')}
              >
                History
              </button>
              {user.is_admin && (
                <button
                  className={currentPage === 'admin' ? 'active' : ''}
                  onClick={() => setCurrentPage('admin')}
                >
                  Admin Dashboard
                </button>
              )}
              <button onClick={logout} className="logout-btn">
                Logout
              </button>
            </>
          )}
        </nav>
      </header>

      {notification && (
        <div className={`notification ${notification.type}`}>
          {notification.message}
          <button onClick={() => setNotification(null)}>×</button>
        </div>
      )}

      <main>
        {currentPage === 'login' && (
          <LoginForm
            setUser={setUser}
            setCurrentPage={setCurrentPage}
            showNotification={showNotification}
            apiService={apiService}
          />
        )}
        {currentPage === 'register' && (
          <RegistrationForm
            setCurrentPage={setCurrentPage}
            showNotification={showNotification}
            apiService={apiService}
          />
        )}
        {currentPage === 'profile' && user && (
          <Profile
            user={user}
            setUser={setUser}
            showNotification={showNotification}
            apiService={apiService}
          />
        )}
        {currentPage === 'suggestion' && user && (
          <CareerSuggestion
            user={user}
            careerSuggestion={careerSuggestion}
            setCareerSuggestion={setCareerSuggestion}
            showNotification={showNotification}
            apiService={apiService}
            setCurrentPage={setCurrentPage}
            setSelectedCareerPath={setSelectedCareerPath}
          />
        )}
        {currentPage === 'chat' && user && (
          <ChatPage
            user={user}
            apiService={apiService}
            showNotification={showNotification}
            setCurrentPage={setCurrentPage}
          />
        )}
        {currentPage === 'explanation' && user && selectedCareerPath && (
          <CareerExplanationPage
            user={user}
            apiService={apiService}
            showNotification={showNotification}
            setCurrentPage={setCurrentPage}
            careerPath={selectedCareerPath}
          />
        )}
        {currentPage === 'history' && user && (
          <CareerHistory
            user={user}
            showNotification={showNotification}
            apiService={apiService}
          />
        )}
        {currentPage === 'admin' && user && user.is_admin && (
          <AdminDashboard
            user={user}
            showNotification={showNotification}
            apiService={apiService}
          />
        )}
      </main>
    </div>
  );
}

function LoginForm({ setUser, setCurrentPage, showNotification, apiService }) {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const validateForm = () => {
    const newErrors = {};

    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!validateEmail(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setErrors({});

    try {
      const response = await apiService.login(formData);

      // Store token and user data
      localStorage.setItem('token', response.token);
      localStorage.setItem('user', JSON.stringify(response.user));

      setUser(response.user);
      setCurrentPage('profile');
      showNotification('Login successful! Welcome back.', 'success');

    } catch (error) {
      setErrors({ general: error.message || 'Login failed. Please try again.' });
      showNotification('Login failed. Please check your credentials.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
    // Clear field error when user starts typing
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };

  return (
    <div className="form-container">
      <div className="form-header">
        <h2>Welcome Back</h2>
        <p>Sign in to your account to get personalized career guidance</p>
      </div>

      {errors.general && <div className="error">{errors.general}</div>}

      <form onSubmit={handleSubmit} className="enhanced-form">
        <div className="form-group">
          <label htmlFor="email">Email Address</label>
          <input
            id="email"
            type="email"
            value={formData.email}
            onChange={(e) => handleInputChange('email', e.target.value)}
            className={errors.email ? 'error-input' : ''}
            placeholder="Enter your email address"
            disabled={loading}
          />
          {errors.email && <span className="field-error">{errors.email}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={formData.password}
            onChange={(e) => handleInputChange('password', e.target.value)}
            className={errors.password ? 'error-input' : ''}
            placeholder="Enter your password"
            disabled={loading}
          />
          {errors.password && <span className="field-error">{errors.password}</span>}
        </div>

        <button type="submit" disabled={loading} className="primary-button">
          {loading ? (
            <>
              <span className="spinner"></span>
              Signing in...
            </>
          ) : (
            'Sign In'
          )}
        </button>
      </form>

      <div className="form-footer">
        <p>
          Don't have an account?{' '}
          <button
            type="button"
            onClick={() => setCurrentPage('register')}
            className="link-button"
            disabled={loading}
          >
            Create one here
          </button>
        </p>
      </div>
    </div>
  );
}

function RegistrationForm({ setCurrentPage, showNotification, apiService }) {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    percentage: 75,
    major: 'Computer Science',
    customMajor: '',
    graduation_year: new Date().getFullYear(),
    skills: [{ name: '', level: 'Intermediate' }],
    interests: [{ name: '', level: 'Medium' }]
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [currentStep, setCurrentStep] = useState(1);
  const totalSteps = 3;

  const validateStep = (step) => {
    const newErrors = {};

    switch (step) {
      case 1: // Basic Information
        if (!formData.name.trim()) newErrors.name = 'Name is required';
        if (!formData.email) {
          newErrors.email = 'Email is required';
        } else if (!validateEmail(formData.email)) {
          newErrors.email = 'Please enter a valid email address';
        }

        const passwordValidation = validatePassword(formData.password);
        if (!passwordValidation.valid) {
          newErrors.password = passwordValidation.message;
        }

        if (formData.password !== formData.confirmPassword) {
          newErrors.confirmPassword = 'Passwords do not match';
        }
        break;

      case 2: // Academic Information
        if (!validatePercentage(formData.percentage)) {
          newErrors.percentage = 'Percentage must be between 0 and 100';
        }
        if (!formData.major) newErrors.major = 'Major is required';
        if (formData.major === 'Other' && !formData.customMajor.trim()) {
          newErrors.customMajor = 'Please specify your major';
        }
        const currentYear = new Date().getFullYear();
        if (formData.graduation_year < 2020 || formData.graduation_year > currentYear) {
          newErrors.graduation_year = `Please enter a valid graduation year (2020-${currentYear})`;
        }
        break;

      case 3: // Skills and Interests
        const validSkills = formData.skills.filter(skill => skill.name.trim());
        if (validSkills.length === 0) {
          newErrors.skills = 'Please add at least one skill';
        }

        const validInterests = formData.interests.filter(interest => interest.name.trim());
        if (validInterests.length === 0) {
          newErrors.interests = 'Please add at least one interest';
        }
        break;

      default:
        break;
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (validateStep(currentStep)) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handlePrevious = () => {
    setCurrentStep(currentStep - 1);
    setErrors({});
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    // Only allow submission on the final step (step 3 - Skills & Interests)
    if (currentStep !== totalSteps) {
      return;
    }

    if (!validateStep(currentStep)) {
      return;
    }

    setLoading(true);
    setErrors({});

    try {
      // Filter out empty skills and interests
      const cleanedData = {
        ...formData,
        skills: formData.skills.filter(skill => skill.name.trim()),
        interests: formData.interests.filter(interest => interest.name.trim()),
        // Use custom major if "Other" is selected
        major: formData.major === 'Other' ? formData.customMajor : formData.major
      };

      delete cleanedData.confirmPassword; // Remove confirm password field
      delete cleanedData.customMajor; // Remove custom major field as it's now in major

      const response = await apiService.register(cleanedData);

      showNotification('Registration successful! Please log in with your credentials.', 'success');
      setCurrentPage('login');

    } catch (error) {
      setErrors({ general: error.message || 'Registration failed. Please try again.' });
      showNotification('Registration failed. Please check your information and try again.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const addSkill = () => {
    setFormData({
      ...formData,
      skills: [...formData.skills, { name: '', level: 'Intermediate' }]
    });
  };

  const removeSkill = (index) => {
    const newSkills = formData.skills.filter((_, i) => i !== index);
    setFormData({ ...formData, skills: newSkills });
  };

  const updateSkill = (index, field, value) => {
    const newSkills = [...formData.skills];
    newSkills[index][field] = value;
    setFormData({ ...formData, skills: newSkills });
  };

  const addInterest = () => {
    setFormData({
      ...formData,
      interests: [...formData.interests, { name: '', level: 'Medium' }]
    });
  };

  const removeInterest = (index) => {
    const newInterests = formData.interests.filter((_, i) => i !== index);
    setFormData({ ...formData, interests: newInterests });
  };

  const updateInterest = (index, field, value) => {
    const newInterests = [...formData.interests];
    newInterests[index][field] = value;
    setFormData({ ...formData, interests: newInterests });
  };

  const handleInputChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
    // Clear field error when user starts typing
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };



  const renderStep = () => {
    switch (currentStep) {
      case 1:
        return (
          <div className="step-content">
            <h3>Basic Information</h3>
            <div className="form-group">
              <label htmlFor="name">Full Name</label>
              <input
                id="name"
                type="text"
                value={formData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                className={errors.name ? 'error-input' : ''}
                placeholder="Enter your full name"
                disabled={loading}
              />
              {errors.name && <span className="field-error">{errors.name}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => handleInputChange('email', e.target.value)}
                className={errors.email ? 'error-input' : ''}
                placeholder="Enter your email address"
                disabled={loading}
              />
              {errors.email && <span className="field-error">{errors.email}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                value={formData.password}
                onChange={(e) => handleInputChange('password', e.target.value)}
                className={errors.password ? 'error-input' : ''}
                placeholder="Create a strong password"
                disabled={loading}
              />
              {errors.password && <span className="field-error">{errors.password}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm Password</label>
              <input
                id="confirmPassword"
                type="password"
                value={formData.confirmPassword}
                onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
                className={errors.confirmPassword ? 'error-input' : ''}
                placeholder="Confirm your password"
                disabled={loading}
              />
              {errors.confirmPassword && <span className="field-error">{errors.confirmPassword}</span>}
            </div>
          </div>
        );

      case 2:
        return (
          <div className="step-content">
            <h3>Academic Information</h3>
            <div className="form-group">
              <label htmlFor="percentage">Academic Percentage (0 - 100%)</label>
              <input
                id="percentage"
                type="number"
                min="0" max="100" step="0.1"
                value={formData.percentage}
                onChange={(e) => handleInputChange('percentage', parseFloat(e.target.value))}
                className={errors.percentage ? 'error-input' : ''}
                disabled={loading}
                placeholder="Enter your academic percentage"
              />
              {errors.percentage && <span className="field-error">{errors.percentage}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="major">Major</label>
              <select
                id="major"
                value={formData.major}
                onChange={(e) => handleInputChange('major', e.target.value)}
                className={errors.major ? 'error-input' : ''}
                disabled={loading}
              >
                <option value="Computer Science">Computer Science</option>
                <option value="Engineering">Engineering</option>
                <option value="Business">Business</option>
                <option value="Arts">Arts</option>
                <option value="Science">Science</option>
                <option value="Mathematics">Mathematics</option>
                <option value="Psychology">Psychology</option>
                <option value="Medicine">Medicine</option>
                <option value="Law">Law</option>
                <option value="Education">Education</option>
                <option value="Other">Other</option>
              </select>
              {errors.major && <span className="field-error">{errors.major}</span>}
            </div>

            {formData.major === 'Other' && (
              <div className="form-group">
                <label htmlFor="customMajor">Please specify your major</label>
                <input
                  id="customMajor"
                  type="text"
                  value={formData.customMajor}
                  onChange={(e) => handleInputChange('customMajor', e.target.value)}
                  className={errors.customMajor ? 'error-input' : ''}
                  disabled={loading}
                  placeholder="Enter your major"
                />
                {errors.customMajor && <span className="field-error">{errors.customMajor}</span>}
              </div>
            )}

            <div className="form-group">
              <label htmlFor="graduation_year">Graduation Year</label>
              <input
                id="graduation_year"
                type="number"
                min="2020" max={new Date().getFullYear()}
                value={formData.graduation_year}
                onChange={(e) => handleInputChange('graduation_year', parseInt(e.target.value))}
                className={errors.graduation_year ? 'error-input' : ''}
                disabled={loading}
              />
              {errors.graduation_year && <span className="field-error">{errors.graduation_year}</span>}
            </div>
          </div>
        );

      case 3:
        return (
          <div className="step-content">
            <h3>Skills & Interests</h3>

            <div className="section">
              <h4>Skills</h4>
              {errors.skills && <span className="field-error">{errors.skills}</span>}
              {formData.skills.map((skill, index) => (
                <div key={index} className="skill-interest-item">
                  <input
                    type="text"
                    placeholder="e.g., Programming, Leadership, Communication"
                    value={skill.name}
                    onChange={(e) => updateSkill(index, 'name', e.target.value)}
                    disabled={loading}
                  />
                  <select
                    value={skill.level}
                    onChange={(e) => updateSkill(index, 'level', e.target.value)}
                    disabled={loading}
                  >
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                  {formData.skills.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeSkill(index)}
                      className="remove-btn"
                      disabled={loading}
                    >
                      ×
                    </button>
                  )}
                </div>
              ))}
              <button type="button" onClick={addSkill} className="add-btn" disabled={loading}>
                + Add Skill
              </button>
            </div>

            <div className="section">
              <h4>Interests</h4>
              {errors.interests && <span className="field-error">{errors.interests}</span>}
              {formData.interests.map((interest, index) => (
                <div key={index} className="skill-interest-item">
                  <input
                    type="text"
                    placeholder="e.g., Technology, Healthcare, Arts"
                    value={interest.name}
                    onChange={(e) => updateInterest(index, 'name', e.target.value)}
                    disabled={loading}
                  />
                  <select
                    value={interest.level}
                    onChange={(e) => updateInterest(index, 'level', e.target.value)}
                    disabled={loading}
                  >
                    <option value="Low">Low</option>
                    <option value="Medium">Medium</option>
                    <option value="High">High</option>
                  </select>
                  {formData.interests.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeInterest(index)}
                      className="remove-btn"
                      disabled={loading}
                    >
                      ×
                    </button>
                  )}
                </div>
              ))}
              <button type="button" onClick={addInterest} className="add-btn" disabled={loading}>
                + Add Interest
              </button>
            </div>
          </div>
        );



      default:
        return null;
    }
  };

  return (
    <div className="form-container registration-form">
      <div className="form-header">
        <h2>Create Your Account</h2>
        <p>Join Smart Career Guide to get personalized career recommendations</p>
      </div>

      <div className="progress-bar">
        <div className="progress-steps">
          {[1, 2, 3].map(step => (
            <div
              key={step}
              className={`progress-step ${step <= currentStep ? 'active' : ''} ${step < currentStep ? 'completed' : ''}`}
            >
              {step}
            </div>
          ))}
        </div>
        <div className="progress-labels">
          <span>Basic Info</span>
          <span>Academic</span>
          <span>Skills & Interests</span>
        </div>
      </div>

      {errors.general && <div className="error">{errors.general}</div>}

      <form onSubmit={handleSubmit} className="enhanced-form multi-step-form" onKeyDown={(e) => {
        // Prevent Enter key from submitting the form unless we're on the final step
        if (e.key === 'Enter' && currentStep !== totalSteps) {
          e.preventDefault();
        }
      }}>
        {renderStep()}

        <div className="form-navigation">
          {currentStep > 1 && (
            <button
              type="button"
              onClick={handlePrevious}
              className="secondary-button"
              disabled={loading}
            >
              Previous
            </button>
          )}

          {currentStep < totalSteps ? (
            <button
              type="button"
              onClick={handleNext}
              className="primary-button"
              disabled={loading}
            >
              Next
            </button>
          ) : (
            <button
              type="submit"
              className="primary-button"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="spinner"></span>
                  Creating Account...
                </>
              ) : (
                'Create Account'
              )}
            </button>
          )}
        </div>
      </form>

      <div className="form-footer">
        <p>
          Already have an account?{' '}
          <button
            type="button"
            onClick={() => setCurrentPage('login')}
            className="link-button"
            disabled={loading}
          >
            Sign in here
          </button>
        </p>
      </div>
    </div>
  );
}

function Profile({ user, setUser, showNotification, apiService }) {
  const [editing, setEditing] = useState(false);
  const [editData, setEditData] = useState(null);
  const [loading, setLoading] = useState(false);

  // Add null check for user
  if (!user) {
    return <div>Loading profile...</div>;
  }

  // Initialize editData when user data is available
  const initializeEditData = () => {
    return {
      name: user.name || '',
      percentage: user.percentage || '',
      major: user.major || '',
      skills: (user.skills || []).map(skill => ({
        name: skill.skill_name || '',
        level: skill.proficiency_level || 'Beginner'
      })),
      interests: (user.interests || []).map(interest => ({
        name: interest.interest_name || '',
        level: interest.interest_level || 'Low'
      }))
    };
  };

  useEffect(() => {
    if (editing && !editData && user) {
      setEditData(initializeEditData());
    }
  }, [editing, editData, user]);

  const handleSave = async () => {
    if (!editData) {
      showNotification('No data to save. Please try again.', 'error');
      return;
    }

    setLoading(true);
    try {
      await apiService.updateProfile(user.id, editData);

      // Update local user data
      const updatedUser = {
        ...user,
        name: editData.name || user.name,
        percentage: editData.percentage || user.percentage,
        major: editData.major || user.major,
        skills: (editData.skills || []).map(skill => ({
          skill_name: skill.name || '',
          proficiency_level: skill.level || 'Beginner'
        })),
        interests: (editData.interests || []).map(interest => ({
          interest_name: interest.name || '',
          interest_level: interest.level || 'Low'
        }))
      };

      setUser(updatedUser);
      localStorage.setItem('user', JSON.stringify(updatedUser));

      setEditing(false);
      setEditData(null);
      showNotification('Profile updated successfully!', 'success');

    } catch (error) {
      showNotification('Failed to update profile. Please try again.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    setEditing(false);
    setEditData(null);
  };

  const handleEdit = () => {
    // Initialize editData immediately when entering edit mode
    setEditData(initializeEditData());
    setEditing(true);
  };

  const addSkill = () => {
    if (!editData) return;
    setEditData({
      ...editData,
      skills: [...(editData.skills || []), { name: '', level: 'Intermediate' }]
    });
  };

  const removeSkill = (index) => {
    if (!editData || !editData.skills) return;
    const newSkills = editData.skills.filter((_, i) => i !== index);
    setEditData({ ...editData, skills: newSkills });
  };

  const updateSkill = (index, field, value) => {
    if (!editData || !editData.skills) return;
    const newSkills = [...editData.skills];
    newSkills[index][field] = value;
    setEditData({ ...editData, skills: newSkills });
  };

  const addInterest = () => {
    if (!editData) return;
    setEditData({
      ...editData,
      interests: [...(editData.interests || []), { name: '', level: 'Medium' }]
    });
  };

  const removeInterest = (index) => {
    if (!editData || !editData.interests) return;
    const newInterests = editData.interests.filter((_, i) => i !== index);
    setEditData({ ...editData, interests: newInterests });
  };

  const updateInterest = (index, field, value) => {
    if (!editData || !editData.interests) return;
    const newInterests = [...editData.interests];
    newInterests[index][field] = value;
    setEditData({ ...editData, interests: newInterests });
  };



  if (editing) {
    // Add null check for editData to prevent errors
    if (!editData) {
      return <div>Loading edit form...</div>;
    }

    return (
      <div className="profile-container editing">
        <div className="profile-header">
          <h2>Edit Profile</h2>
          <div className="profile-actions">
            <button onClick={handleCancel} className="secondary-button" disabled={loading}>
              Cancel
            </button>
            <button onClick={handleSave} className="primary-button" disabled={loading}>
              {loading ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </div>

        <div className="edit-form">
          <div className="form-section">
            <h3>Basic Information</h3>
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                value={editData.name || ''}
                onChange={(e) => setEditData({ ...editData, name: e.target.value })}
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label>Academic Percentage</label>
              <input
                type="number"
                min="0" max="100" step="0.1"
                value={editData.percentage || ''}
                onChange={(e) => setEditData({ ...editData, percentage: parseFloat(e.target.value) || 0 })}
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label>Major</label>
              <select
                value={editData.major || ''}
                onChange={(e) => setEditData({ ...editData, major: e.target.value })}
                disabled={loading}
              >
                <option value="Computer Science">Computer Science</option>
                <option value="Engineering">Engineering</option>
                <option value="Business">Business</option>
                <option value="Arts">Arts</option>
                <option value="Science">Science</option>
                <option value="Mathematics">Mathematics</option>
                <option value="Psychology">Psychology</option>
                <option value="Medicine">Medicine</option>
                <option value="Law">Law</option>
                <option value="Education">Education</option>
                <option value="Other">Other</option>
              </select>
            </div>
          </div>

          <div className="form-section">
            <h3>Skills</h3>
            {(editData.skills || []).map((skill, index) => (
              <div key={index} className="skill-interest-item">
                <input
                  type="text"
                  placeholder="Skill name"
                  value={skill.name || ''}
                  onChange={(e) => updateSkill(index, 'name', e.target.value)}
                  disabled={loading}
                />
                <select
                  value={skill.level || 'Beginner'}
                  onChange={(e) => updateSkill(index, 'level', e.target.value)}
                  disabled={loading}
                >
                  <option value="Beginner">Beginner</option>
                  <option value="Intermediate">Intermediate</option>
                  <option value="Advanced">Advanced</option>
                </select>
                <button
                  type="button"
                  onClick={() => removeSkill(index)}
                  className="remove-btn"
                  disabled={loading}
                >
                  ×
                </button>
              </div>
            ))}
            <button type="button" onClick={addSkill} className="add-btn" disabled={loading}>
              + Add Skill
            </button>
          </div>

          <div className="form-section">
            <h3>Interests</h3>
            {(editData.interests || []).map((interest, index) => (
              <div key={index} className="skill-interest-item">
                <input
                  type="text"
                  placeholder="Interest"
                  value={interest.name || ''}
                  onChange={(e) => updateInterest(index, 'name', e.target.value)}
                  disabled={loading}
                />
                <select
                  value={interest.level || 'Medium'}
                  onChange={(e) => updateInterest(index, 'level', e.target.value)}
                  disabled={loading}
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                </select>
                <button
                  type="button"
                  onClick={() => removeInterest(index)}
                  className="remove-btn"
                  disabled={loading}
                >
                  ×
                </button>
              </div>
            ))}
            <button type="button" onClick={addInterest} className="add-btn" disabled={loading}>
              + Add Interest
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="profile-container">
      <div className="profile-header">
        <div>
          <h2>👤 My Profile</h2>
          <p className="profile-subtitle">Your academic and personal information</p>
        </div>
        <button onClick={handleEdit} className="primary-button">
          Edit Profile
        </button>
      </div>

      <div className="profile-content">
        <div className="profile-section">
          <h3>📚 Academic Information</h3>
          <div className="info-grid">
            <div className="info-item">
              <label>Name</label>
              <span>{user.name || 'Not provided'}</span>
            </div>
            <div className="info-item">
              <label>Email</label>
              <span>{user.email || 'Not provided'}</span>
            </div>
            <div className="info-item">
              <label>Academic Percentage</label>
              <span className="percentage-badge">{user.percentage || 'N/A'}%</span>
            </div>
            <div className="info-item">
              <label>Major</label>
              <span>{user.major || 'Not provided'}</span>
            </div>
            <div className="info-item">
              <label>Graduation Year</label>
              <span>{user.graduation_year || 'Not provided'}</span>
            </div>
          </div>
        </div>

        <div className="profile-section">
          <h3>🛠️ Skills</h3>
          <div className="skills-grid">
            {user.skills && user.skills.length > 0 ? (
              user.skills.map((skill, index) => (
                <div key={index} className={`skill-badge ${(skill.proficiency_level || 'beginner').toLowerCase()}`}>
                  <span className="skill-name">{skill.skill_name || 'Unknown Skill'}</span>
                  <span className="skill-level">{skill.proficiency_level || 'Beginner'}</span>
                </div>
              ))
            ) : (
              <p className="empty-state">No skills added yet</p>
            )}
          </div>
        </div>

        <div className="profile-section">
          <h3>❤️ Interests</h3>
          <div className="interests-grid">
            {user.interests && user.interests.length > 0 ? (
              user.interests.map((interest, index) => (
                <div key={index} className={`interest-badge ${(interest.interest_level || 'low').toLowerCase()}`}>
                  <span className="interest-name">{interest.interest_name || 'Unknown Interest'}</span>
                  <span className="interest-level">{interest.interest_level || 'Low'}</span>
                </div>
              ))
            ) : (
              <p className="empty-state">No interests added yet</p>
            )}
          </div>
        </div>


      </div>
    </div>
  );
}

function CareerSuggestion({ user, careerSuggestion, setCareerSuggestion, showNotification, apiService, setCurrentPage, setSelectedCareerPath }) {
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState(null);

  const getSuggestion = async () => {
    setLoading(true);
    try {
      const response = await apiService.predictCareer(user.id);

      // Check if AI service is unavailable
      const primarySuggestion = response.primary_suggestion;
      if (primarySuggestion && (
        primarySuggestion.career_path === 'AI Service Unavailable' ||
        primarySuggestion.career_path === 'AI Service Error' ||
        primarySuggestion.career_path === 'AI Service Required' ||
        primarySuggestion.reasons?.includes('AI service') ||
        primarySuggestion.reasons?.includes('service is currently unavailable')
      )) {
        // AI service is unavailable, show fallback
        setCareerSuggestion({
          career_path: 'Career Analysis Available',
          confidence: 0.75,
          reasons: 'Our AI-powered career analysis system is temporarily experiencing high demand. While we work to restore full AI capabilities, you can still explore career options, ask questions, and get basic guidance. Please try the AI analysis again in a few minutes.',
          ai_service_unavailable: true
        });
        setAnalysisData({
          primary_suggestion: {
            career_path: 'Career Analysis Available',
            confidence: 0.75,
            reasons: 'Our AI-powered career analysis system is temporarily experiencing high demand. While we work to restore full AI capabilities, you can still explore career options, ask questions, and get basic guidance. Please try the AI analysis again in a few minutes.',
            ai_service_unavailable: true
          },
          alternative_suggestions: [],
          analysis_summary: {
            academic_strength: 'Good',
            personality_match: 'Analyzing',
            skills_alignment: 'Pending'
          }
        });
        showNotification('AI service temporarily unavailable. Basic features still available.', 'warning');
      } else {
        setCareerSuggestion(response.primary_suggestion);
        setAnalysisData(response);
        showNotification('Career analysis complete!', 'success');
      }
    } catch (error) {
      showNotification('Failed to get career suggestion. Please try again.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'high';
    if (confidence >= 0.6) return 'medium';
    return 'low';
  };

  const getConfidenceText = (confidence) => {
    if (confidence >= 0.8) return 'High Confidence';
    if (confidence >= 0.6) return 'Medium Confidence';
    return 'Low Confidence';
  };

  const navigateToExplanation = (careerPath) => {
    setSelectedCareerPath(careerPath);
    setCurrentPage('explanation');
  };

  const navigateToChat = () => {
    setCurrentPage('chat');
  };

  return (
    <div className="suggestion-container">
      <div className="suggestion-header">
        <div>
          <h2>🎯 Career Recommendation</h2>
          <p>Get AI-powered career suggestions based on your profile</p>
        </div>
        <button
          onClick={getSuggestion}
          disabled={loading}
          className="primary-button"
        >
          {loading ? (
            <>
              <span className="spinner"></span>
              Analyzing...
            </>
          ) : (
            careerSuggestion ? 'Get New Analysis' : 'Get Career Suggestion'
          )}
        </button>
      </div>

      {!careerSuggestion && !loading && (
        <div className="suggestion-prompt">
          <div className="prompt-icon">🤖</div>
          <h3>Ready for Your Career Analysis?</h3>
          <p>
            Our AI will analyze your academic performance, skills, interests, and personality
            to provide personalized career recommendations tailored just for you.
          </p>
          <ul className="analysis-features">
            <li>✅ Comprehensive personality assessment</li>
            <li>✅ Skills and interests matching</li>
            <li>✅ Multiple career options</li>
            <li>✅ Detailed reasoning for each suggestion</li>
          </ul>
        </div>
      )}

      {careerSuggestion && analysisData && (
        <div className="suggestion-results">
          <div className="primary-suggestion">
            <div className={`suggestion-card ${careerSuggestion.ai_service_unavailable ? 'service-unavailable' : 'primary'}`}>
              <div className="card-header">
                <h3>{careerSuggestion.ai_service_unavailable ? '⚠️ Service Status' : '🏆 Top Recommendation'}</h3>
                {!careerSuggestion.ai_service_unavailable && (
                  <div className={`confidence-badge ${getConfidenceColor(careerSuggestion.confidence)}`}>
                    {getConfidenceText(careerSuggestion.confidence)}
                  </div>
                )}
              </div>
              <div className="career-title">
                {careerSuggestion.ai_service_unavailable ? 'AI Service Temporarily Unavailable' : careerSuggestion.career_path}
              </div>
              {!careerSuggestion.ai_service_unavailable && (
                <div className="confidence-score">
                  <span>Match Score: {(careerSuggestion.confidence * 100).toFixed(1)}%</span>
                  <div className="confidence-bar">
                    <div
                      className="confidence-fill"
                      style={{ width: `${careerSuggestion.confidence * 100}%` }}
                    ></div>
                  </div>
                </div>
              )}
              <div className="reasons">
                <h4>{careerSuggestion.ai_service_unavailable ? 'What you can do now:' : 'Why this career fits you:'}</h4>
                <p>{careerSuggestion.reasons}</p>
                {careerSuggestion.ai_service_unavailable && (
                  <div className="fallback-options">
                    <ul>
                      <li>✅ Browse general career information</li>
                      <li>✅ Ask basic career questions in chat</li>
                      <li>✅ Update your profile information</li>
                      <li>🔄 Try AI analysis again in a few minutes</li>
                    </ul>
                  </div>
                )}
              </div>
              <div className="career-actions">
                {careerSuggestion.ai_service_unavailable ? (
                  <>
                    <button
                      onClick={getSuggestion}
                      className="primary-button"
                    >
                      🔄 Retry AI Analysis
                    </button>
                    <button
                      onClick={navigateToChat}
                      className="secondary-button"
                    >
                      💬 Ask Questions (Basic Mode)
                    </button>
                  </>
                ) : (
                  <>
                    <button
                      onClick={() => navigateToExplanation(careerSuggestion.career_path)}
                      className="secondary-button"
                    >
                      🔍 View Detailed Explanation
                    </button>
                    <button
                      onClick={navigateToChat}
                      className="secondary-button"
                    >
                      💬 Ask Questions
                    </button>
                  </>
                )}
              </div>
            </div>
          </div>

          {analysisData.alternative_suggestions &&
           Array.isArray(analysisData.alternative_suggestions) &&
           analysisData.alternative_suggestions.length > 0 &&
           !careerSuggestion.ai_service_unavailable && (
            <div className="alternative-suggestions">
              <h3>🎯 Alternative Options</h3>
              <div className="suggestions-grid">
                {analysisData.alternative_suggestions.map((suggestion, index) => (
                  <div key={index} className="suggestion-card alternative">
                    <div className="card-header">
                      <h4>#{(suggestion.rank || index) + 1} Choice</h4>
                      <div className={`confidence-badge ${getConfidenceColor(suggestion.confidence || 0)}`}>
                        {((suggestion.confidence || 0) * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div className="career-title">{suggestion.career_path || 'Career Option'}</div>
                    <div className="reasons">
                      <p>{suggestion.reasons || 'Career analysis available when AI service is restored.'}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysisData.analysis_summary && !careerSuggestion.ai_service_unavailable && (
            <div className="analysis-summary">
              <h3>📊 Your Profile Analysis</h3>
              <div className="summary-grid">
                <div className="summary-item">
                  <label>Academic Strength</label>
                  <span className={`strength-badge ${(analysisData.analysis_summary.academic_strength || 'good').toLowerCase()}`}>
                    {analysisData.analysis_summary.academic_strength || 'Good'}
                  </span>
                </div>
                <div className="summary-item">
                  <label>Technical Aptitude</label>
                  <span className={`strength-badge ${(analysisData.analysis_summary.technical_aptitude || 'analyzing').toLowerCase()}`}>
                    {analysisData.analysis_summary.technical_aptitude || 'Analyzing'}
                  </span>
                </div>
                <div className="summary-item">
                  <label>Communication Skills</label>
                  <span className={`strength-badge ${(analysisData.analysis_summary.communication_skills || 'pending').toLowerCase()}`}>
                    {analysisData.analysis_summary.communication_skills || 'Pending'}
                  </span>
                </div>
              </div>

              {analysisData.analysis_summary.personality_highlights &&
               Array.isArray(analysisData.analysis_summary.personality_highlights) &&
               analysisData.analysis_summary.personality_highlights.length > 0 && (
                <div className="personality-highlights">
                  <h4>🌟 Your Personality Strengths</h4>
                  <ul>
                    {analysisData.analysis_summary.personality_highlights.map((highlight, index) => (
                      <li key={index}>{highlight}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <div className="suggestion-actions">
            <button
              onClick={() => window.open(`https://www.google.com/search?q=${encodeURIComponent(careerSuggestion.career_path + ' career information')}`, '_blank')}
              className="secondary-button"
            >
              🔍 Research This Career
            </button>
            <button
              onClick={() => window.open(`https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(careerSuggestion.career_path)}`, '_blank')}
              className="secondary-button"
            >
              💼 Find Jobs
            </button>
          </div>
        </div>
      )}




    </div>
  );
}

function CareerHistory({ user, showNotification, apiService }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await apiService.getCareerHistory(user.id);
        setHistory(response);
      } catch (error) {
        showNotification('Failed to load career history.', 'error');
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, [user.id, apiService, showNotification]);

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'high';
    if (confidence >= 0.6) return 'medium';
    return 'low';
  };

  if (loading) {
    return (
      <div className="history-container">
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading your career history...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="history-container">
      <div className="history-header">
        <h2>📈 Career Suggestion History</h2>
        <p>Track your career exploration journey</p>
      </div>

      {history.length === 0 ? (
        <div className="empty-history">
          <div className="empty-icon">📋</div>
          <h3>No Career Suggestions Yet</h3>
          <p>Get your first career suggestion to start building your history!</p>
        </div>
      ) : (
        <div className="history-timeline">
          {history.map((suggestion, index) => (
            <div key={index} className="history-item">
              <div className="history-date">
                {formatDate(suggestion.generated_at)}
              </div>
              <div className="history-card">
                <div className="card-header">
                  <h3>{suggestion.career_path}</h3>
                  <div className={`confidence-badge ${getConfidenceColor(suggestion.confidence_score)}`}>
                    {(suggestion.confidence_score * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="card-content">
                  <p><strong>Analysis:</strong> {suggestion.reasons}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function AdminDashboard({ user, showNotification, apiService }) {
  const [activeTab, setActiveTab] = useState('overview');
  const [users, setUsers] = useState([]);
  const [systemStats, setSystemStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [modelMetrics, setModelMetrics] = useState(null);
  const [systemLogs, setSystemLogs] = useState([]);
  const [uploadingDataset, setUploadingDataset] = useState(false);

  // Add admin API methods to apiService
  const adminApiService = {
    ...apiService,
    async getAllUsers() {
      return this.request('/api/admin/users');
    },
    async getSystemStats() {
      return this.request('/api/admin/system-stats');
    },
    async updateUser(userId, userData) {
      return this.request(`/api/admin/users/${userId}`, {
        method: 'PUT',
        body: JSON.stringify(userData),
      });
    },
    async deleteUser(userId) {
      return this.request(`/api/admin/users/${userId}`, {
        method: 'DELETE',
      });
    },
    async trainModel() {
      return this.request('/api/train-model', {
        method: 'POST',
      });
    },
    async reloadModels() {
      return this.request('/api/reload-models', {
        method: 'POST',
      });
    },
    async getModelMetrics() {
      return this.request('/api/admin/model-metrics');
    },
    async getSystemLogs() {
      return this.request('/api/admin/system-logs');
    },
    async uploadDataset(formData) {
      return this.request('/api/admin/upload-dataset', {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
    }
  };

  useEffect(() => {
    if (activeTab === 'users') {
      loadUsers();
    } else if (activeTab === 'overview') {
      loadSystemStats();
    } else if (activeTab === 'models') {
      loadModelMetrics();
    } else if (activeTab === 'logs') {
      loadSystemLogs();
    }
  }, [activeTab]);

  const loadUsers = async () => {
    setLoading(true);
    try {
      const response = await adminApiService.getAllUsers();
      setUsers(response.users || []);
    } catch (error) {
      showNotification('Failed to load users', 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadSystemStats = async () => {
    setLoading(true);
    try {
      const response = await adminApiService.getSystemStats();
      setSystemStats(response);
    } catch (error) {
      showNotification('Failed to load system statistics', 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadModelMetrics = async () => {
    setLoading(true);
    try {
      const response = await adminApiService.getModelMetrics();
      setModelMetrics(response);
    } catch (error) {
      showNotification('Failed to load model metrics', 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadSystemLogs = async () => {
    setLoading(true);
    try {
      const response = await adminApiService.getSystemLogs();
      setSystemLogs(response.logs || []);
    } catch (error) {
      showNotification('Failed to load system logs', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleTrainModel = async () => {
    setLoading(true);
    try {
      await adminApiService.trainModel();
      showNotification('Model training completed successfully!', 'success');
      loadSystemStats(); // Refresh stats
      loadModelMetrics(); // Refresh model metrics
    } catch (error) {
      showNotification('Model training failed: ' + error.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleReloadModels = async () => {
    setLoading(true);
    try {
      await adminApiService.reloadModels();
      showNotification('Models reloaded successfully!', 'success');
      loadSystemStats(); // Refresh stats
    } catch (error) {
      showNotification('Model reload failed: ' + error.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleEditUser = (user) => {
    setEditingUser({ ...user });
  };

  const handleSaveUser = async () => {
    if (!editingUser) return;

    setLoading(true);
    try {
      await adminApiService.updateUser(editingUser.id, {
        name: editingUser.name,
        email: editingUser.email,
        major: editingUser.major,
        percentage: editingUser.percentage,
        is_admin: editingUser.is_admin
      });
      showNotification('User updated successfully!', 'success');
      setEditingUser(null);
      loadUsers();
    } catch (error) {
      showNotification('Failed to update user: ' + error.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteUser = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user?')) return;

    setLoading(true);
    try {
      await adminApiService.deleteUser(userId);
      showNotification('User deleted successfully!', 'success');
      loadUsers();
    } catch (error) {
      showNotification('Failed to delete user: ' + error.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleDatasetUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setUploadingDataset(true);
    try {
      const formData = new FormData();
      formData.append('dataset', file);

      await adminApiService.uploadDataset(formData);
      showNotification('Dataset uploaded successfully!', 'success');
    } catch (error) {
      showNotification('Failed to upload dataset: ' + error.message, 'error');
    } finally {
      setUploadingDataset(false);
    }
  };

  const renderOverview = () => (
    <div className="admin-overview">
      <div className="admin-header">
        <h2>🎛️ Admin Dashboard</h2>
        <p>System overview and management</p>
      </div>

      {systemStats && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon">👥</div>
              <div className="stat-content">
                <h3>{systemStats.user_stats.total_users}</h3>
                <p>Total Users</p>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon">🎯</div>
              <div className="stat-content">
                <h3>{systemStats.user_stats.predictions_made}</h3>
                <p>Predictions Made</p>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon">🤖</div>
              <div className="stat-content">
                <h3>{systemStats.model_metrics.model_loaded ? 'Active' : 'Inactive'}</h3>
                <p>ML Model Status</p>
              </div>
            </div>
          </div>

          <div className="admin-actions">
            <h3>🔧 System Actions</h3>
            <div className="action-buttons">
              <button
                onClick={handleTrainModel}
                className="primary-button"
                disabled={loading}
              >
                {loading ? 'Training...' : '🎓 Retrain Model'}
              </button>
              <button
                onClick={handleReloadModels}
                className="secondary-button"
                disabled={loading}
              >
                {loading ? 'Reloading...' : '🔄 Reload Models'}
              </button>
            </div>
          </div>

          {systemStats.popular_majors && (
            <div className="popular-majors">
              <h3>📚 Popular Majors</h3>
              <div className="majors-grid">
                {systemStats.popular_majors.slice(0, 5).map((major, index) => (
                  <div key={index} className="major-item">
                    <span className="major-name">{major.major}</span>
                    <span className="major-count">{major.count} students</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );

  const renderUsers = () => (
    <div className="admin-users">
      <div className="admin-header">
        <h2>👥 User Management</h2>
        <p>Manage registered users - {users.length} total users</p>
      </div>

      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading users...</p>
        </div>
      ) : (
        <div className="users-table">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Major</th>
                <th>Percentage</th>
                <th>Admin</th>
                <th>Joined</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map(user => (
                <tr key={user.id}>
                  <td>{user.id}</td>
                  <td>{user.name}</td>
                  <td>{user.email}</td>
                  <td>{user.major}</td>
                  <td>{user.percentage}%</td>
                  <td>{user.is_admin ? '✅' : '❌'}</td>
                  <td>{new Date(user.created_at).toLocaleDateString()}</td>
                  <td>
                    <div className="user-actions">
                      <button
                        onClick={() => handleEditUser(user)}
                        className="edit-btn"
                        title="Edit User"
                      >
                        ✏️
                      </button>
                      <button
                        onClick={() => handleDeleteUser(user.id)}
                        className="delete-btn"
                        title="Delete User"
                        disabled={user.id === user.id} // Prevent self-deletion
                      >
                        🗑️
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {editingUser && (
        <div className="edit-user-modal">
          <div className="modal-content">
            <div className="modal-header">
              <h3>✏️ Edit User</h3>
              <button onClick={() => setEditingUser(null)} className="close-btn">×</button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>Name:</label>
                <input
                  type="text"
                  value={editingUser.name}
                  onChange={(e) => setEditingUser({...editingUser, name: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Email:</label>
                <input
                  type="email"
                  value={editingUser.email}
                  onChange={(e) => setEditingUser({...editingUser, email: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Major:</label>
                <input
                  type="text"
                  value={editingUser.major}
                  onChange={(e) => setEditingUser({...editingUser, major: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Percentage:</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  value={editingUser.percentage}
                  onChange={(e) => setEditingUser({...editingUser, percentage: parseFloat(e.target.value)})}
                />
              </div>
              <div className="form-group">
                <label>
                  <input
                    type="checkbox"
                    checked={editingUser.is_admin}
                    onChange={(e) => setEditingUser({...editingUser, is_admin: e.target.checked})}
                  />
                  Admin User
                </label>
              </div>
            </div>
            <div className="modal-footer">
              <button onClick={() => setEditingUser(null)} className="secondary-button">
                Cancel
              </button>
              <button onClick={handleSaveUser} className="primary-button" disabled={loading}>
                {loading ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderModels = () => (
    <div className="admin-models">
      <div className="admin-header">
        <h2>🤖 Model Management</h2>
        <p>Manage ML models and training data</p>
      </div>

      <div className="model-actions">
        <div className="action-section">
          <h3>📊 Model Training</h3>
          <div className="action-buttons">
            <button
              onClick={handleTrainModel}
              className="primary-button"
              disabled={loading}
            >
              {loading ? 'Training...' : '🎓 Retrain Model'}
            </button>
            <button
              onClick={handleReloadModels}
              className="secondary-button"
              disabled={loading}
            >
              {loading ? 'Reloading...' : '🔄 Reload Models'}
            </button>
          </div>
        </div>

        <div className="action-section">
          <h3>📁 Dataset Management</h3>
          <div className="upload-section">
            <label htmlFor="dataset-upload" className="upload-label">
              📤 Upload Training Dataset (CSV)
            </label>
            <input
              id="dataset-upload"
              type="file"
              accept=".csv"
              onChange={handleDatasetUpload}
              disabled={uploadingDataset}
            />
            {uploadingDataset && <p>Uploading dataset...</p>}
          </div>
        </div>
      </div>

      {modelMetrics && (
        <div className="model-metrics">
          <h3>📈 Model Performance</h3>
          <div className="metrics-grid">
            <div className="metric-card">
              <h4>Accuracy</h4>
              <div className="metric-value">{(modelMetrics.accuracy * 100).toFixed(1)}%</div>
            </div>
            <div className="metric-card">
              <h4>Training Samples</h4>
              <div className="metric-value">{modelMetrics.training_samples}</div>
            </div>
            <div className="metric-card">
              <h4>Features</h4>
              <div className="metric-value">{modelMetrics.feature_count}</div>
            </div>
            <div className="metric-card">
              <h4>Classes</h4>
              <div className="metric-value">{modelMetrics.class_count}</div>
            </div>
          </div>

          {modelMetrics.feature_importance && (
            <div className="feature-importance">
              <h4>🎯 Top Feature Importance</h4>
              <div className="importance-list">
                {modelMetrics.feature_importance.slice(0, 10).map((feature, index) => (
                  <div key={index} className="importance-item">
                    <span className="feature-name">{feature.feature}</span>
                    <div className="importance-bar">
                      <div
                        className="importance-fill"
                        style={{ width: `${feature.importance * 100}%` }}
                      ></div>
                    </div>
                    <span className="importance-value">{(feature.importance * 100).toFixed(1)}%</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const renderLogs = () => (
    <div className="admin-logs">
      <div className="admin-header">
        <h2>📋 System Logs</h2>
        <p>Monitor system activity and events</p>
      </div>

      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading system logs...</p>
        </div>
      ) : (
        <div className="logs-container">
          {systemLogs.length === 0 ? (
            <div className="empty-logs">
              <p>No system logs available</p>
            </div>
          ) : (
            <div className="logs-list">
              {systemLogs.map((log, index) => (
                <div key={index} className={`log-entry ${log.level}`}>
                  <div className="log-timestamp">
                    {new Date(log.timestamp).toLocaleString()}
                  </div>
                  <div className="log-level">{log.level.toUpperCase()}</div>
                  <div className="log-message">{log.message}</div>
                  {log.user_id && (
                    <div className="log-user">User: {log.user_id}</div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div className="admin-dashboard">
      <div className="admin-tabs">
        <button
          className={activeTab === 'overview' ? 'active' : ''}
          onClick={() => setActiveTab('overview')}
        >
          📊 Overview
        </button>
        <button
          className={activeTab === 'users' ? 'active' : ''}
          onClick={() => setActiveTab('users')}
        >
          👥 Users
        </button>
        <button
          className={activeTab === 'models' ? 'active' : ''}
          onClick={() => setActiveTab('models')}
        >
          🤖 Models
        </button>
        <button
          className={activeTab === 'logs' ? 'active' : ''}
          onClick={() => setActiveTab('logs')}
        >
          📋 Logs
        </button>
      </div>

      <div className="admin-content">
        {activeTab === 'overview' && renderOverview()}
        {activeTab === 'users' && renderUsers()}
        {activeTab === 'models' && renderModels()}
        {activeTab === 'logs' && renderLogs()}
      </div>
    </div>
  );
}

export default App;