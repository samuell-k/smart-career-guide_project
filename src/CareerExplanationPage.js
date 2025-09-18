import React, { useState, useEffect } from 'react';

const CareerExplanationPage = ({ user, apiService, showNotification, setCurrentPage, careerPath }) => {
  const [explanationData, setExplanationData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (careerPath) {
      loadCareerExplanation();
    }
  }, [careerPath]);

  const loadCareerExplanation = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getCareerExplanation(user.id, careerPath);
      setExplanationData(response);
    } catch (error) {
      setError('Failed to load career explanation. Please try again.');
      showNotification('Failed to load career explanation.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const getSkillColor = (percentage) => {
    if (percentage >= 80) return 'skill-high';
    if (percentage >= 60) return 'skill-medium';
    return 'skill-low';
  };

  if (loading) {
    return (
      <div className="explanation-page">
        <div className="explanation-header">
          <button 
            onClick={() => setCurrentPage('suggestion')} 
            className="back-button"
          >
            ← Back to Dashboard
          </button>
        </div>
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Generating detailed career analysis...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="explanation-page">
        <div className="explanation-header">
          <button 
            onClick={() => setCurrentPage('suggestion')} 
            className="back-button"
          >
            ← Back to Dashboard
          </button>
        </div>
        <div className="error-container">
          <h2>⚠️ Error Loading Explanation</h2>
          <p>{error}</p>
          <button onClick={loadCareerExplanation} className="retry-button">
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="explanation-page">
      <div className="explanation-header">
        <div className="header-content">
          <button 
            onClick={() => setCurrentPage('suggestion')} 
            className="back-button"
          >
            ← Back to Dashboard
          </button>
          <div className="header-title">
            <h1>🔍 Career Analysis</h1>
            <p>Detailed insights powered by AI</p>
          </div>
        </div>
      </div>

      <div className="explanation-content">
        <div className="career-title-section">
          <h2>{explanationData.career_path}</h2>
          <div className="analysis-badge">
            <span>🤖 AI-Powered Analysis</span>
          </div>
        </div>

        <div className="explanation-grid">
          <div className="explanation-card main-explanation">
            <div className="card-header">
              <h3>📝 Why This Career Fits You</h3>
            </div>
            <div className="card-content">
              <p>{explanationData.explanation}</p>
            </div>
          </div>

          <div className="explanation-card growth-outlook">
            <div className="card-header">
              <h3>📈 Growth Outlook</h3>
            </div>
            <div className="card-content">
              <p>{explanationData.growth_outlook}</p>
            </div>
          </div>

          <div className="explanation-card salary-info">
            <div className="card-header">
              <h3>💰 Salary Range</h3>
            </div>
            <div className="card-content">
              <p>{explanationData.salary_range}</p>
            </div>
          </div>

          {explanationData.skills_breakdown && Object.keys(explanationData.skills_breakdown).length > 0 && (
            <div className="explanation-card skills-breakdown">
              <div className="card-header">
                <h3>🎯 Skills Alignment</h3>
              </div>
              <div className="card-content">
                <div className="skills-grid">
                  {Object.entries(explanationData.skills_breakdown).map(([skill, percentage]) => (
                    <div key={skill} className={`skill-item ${getSkillColor(percentage)}`}>
                      <div className="skill-header">
                        <span className="skill-name">{skill}</span>
                        <span className="skill-percentage">{percentage}%</span>
                      </div>
                      <div className="skill-progress">
                        <div 
                          className="skill-progress-fill" 
                          style={{ width: `${percentage}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {explanationData.alternative_paths && explanationData.alternative_paths.length > 0 && (
            <div className="explanation-card alternative-paths">
              <div className="card-header">
                <h3>🔄 Alternative Career Paths</h3>
              </div>
              <div className="card-content">
                <div className="alternatives-list">
                  {explanationData.alternative_paths.map((path, index) => (
                    <div key={index} className="alternative-item">
                      <h4>{path.career || path}</h4>
                      {path.reason && <p>{path.reason}</p>}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="action-section">
          <div className="action-buttons">
            <button 
              onClick={() => setCurrentPage('chat')} 
              className="primary-button"
            >
              💬 Ask Questions About This Career
            </button>
            <button 
              onClick={() => setCurrentPage('suggestion')} 
              className="secondary-button"
            >
              🔍 Explore More Careers
            </button>
          </div>
          
          <div className="analysis-info">
            <p>
              <strong>Analysis generated:</strong> {new Date(explanationData.timestamp).toLocaleString()}
            </p>
            <p>This analysis is personalized based on your profile, skills, and interests using advanced AI.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CareerExplanationPage;
