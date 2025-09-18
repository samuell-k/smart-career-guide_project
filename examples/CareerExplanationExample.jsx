// Example React component showing how to use the new Gemini-powered features
import React, { useState } from 'react';

const CareerExplanationExample = ({ user, apiService, showNotification }) => {
  const [explanationData, setExplanationData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');

  // Example career suggestion from ML model
  const careerSuggestion = {
    career_path: "Software Developer",
    confidence: 0.85,
    reasons: "Your Computer Science background and programming skills align well with this role"
  };

  const getDetailedExplanation = async () => {
    setLoading(true);
    try {
      const response = await apiService.getCareerExplanation(user.id, careerSuggestion.career_path);
      setExplanationData(response);
      showNotification('Detailed explanation loaded!', 'success');
    } catch (error) {
      showNotification('Failed to load explanation', 'error');
    } finally {
      setLoading(false);
    }
  };

  const askQuestion = async () => {
    if (!chatInput.trim()) return;
    
    const question = chatInput.trim();
    setChatInput('');
    setChatMessages(prev => [...prev, { type: 'user', message: question }]);
    
    try {
      const response = await apiService.askCareerQuestion(user.id, question);
      setChatMessages(prev => [...prev, { type: 'ai', message: response.answer }]);
    } catch (error) {
      setChatMessages(prev => [...prev, { type: 'ai', message: 'Sorry, I had trouble processing your question.' }]);
    }
  };

  return (
    <div className="career-explanation-example">
      <h2>🎯 Career Recommendation with AI Insights</h2>
      
      {/* ML Model Prediction */}
      <div className="ml-prediction">
        <h3>🤖 ML Model Prediction</h3>
        <div className="career-card">
          <h4>{careerSuggestion.career_path}</h4>
          <div className="confidence-score">
            Confidence: {(careerSuggestion.confidence * 100).toFixed(1)}%
          </div>
          <p>{careerSuggestion.reasons}</p>
          
          <button 
            onClick={getDetailedExplanation}
            disabled={loading}
            className="explanation-button"
          >
            {loading ? 'Loading...' : '🔍 View Detailed Explanation'}
          </button>
        </div>
      </div>

      {/* Gemini AI Explanation */}
      {explanationData && (
        <div className="gemini-explanation">
          <h3>🧠 AI-Powered Detailed Analysis</h3>
          
          <div className="explanation-section">
            <h4>📝 Why This Career Fits You</h4>
            <p>{explanationData.explanation}</p>
          </div>
          
          <div className="explanation-section">
            <h4>📈 Growth Outlook</h4>
            <p>{explanationData.growth_outlook}</p>
          </div>
          
          <div className="explanation-section">
            <h4>💰 Salary Range</h4>
            <p>{explanationData.salary_range}</p>
          </div>
          
          {explanationData.skills_breakdown && (
            <div className="explanation-section">
              <h4>🎯 Skills Alignment</h4>
              {Object.entries(explanationData.skills_breakdown).map(([skill, percentage]) => (
                <div key={skill} className="skill-alignment">
                  <span>{skill}</span>
                  <div className="progress-bar">
                    <div 
                      className="progress-fill" 
                      style={{ width: `${percentage}%` }}
                    ></div>
                  </div>
                  <span>{percentage}%</span>
                </div>
              ))}
            </div>
          )}
          
          {explanationData.alternative_paths && (
            <div className="explanation-section">
              <h4>🔄 Alternative Career Paths</h4>
              {explanationData.alternative_paths.map((path, index) => (
                <div key={index} className="alternative-path">
                  <strong>{path.career}</strong>
                  <p>{path.reason}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Chat Interface */}
      <div className="chat-interface">
        <h3>💬 Ask Career Questions</h3>
        
        <div className="chat-messages">
          {chatMessages.map((msg, index) => (
            <div key={index} className={`message ${msg.type}`}>
              {msg.type === 'ai' && <span className="ai-icon">🤖</span>}
              <p>{msg.message}</p>
            </div>
          ))}
        </div>
        
        <div className="chat-input">
          <input
            type="text"
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            placeholder="Ask about career requirements, growth prospects, etc..."
            onKeyPress={(e) => e.key === 'Enter' && askQuestion()}
          />
          <button onClick={askQuestion} disabled={!chatInput.trim()}>
            Send
          </button>
        </div>
        
        <div className="suggested-questions">
          <p><strong>Try asking:</strong></p>
          <button onClick={() => setChatInput("What skills should I develop for this career?")}>
            What skills should I develop?
          </button>
          <button onClick={() => setChatInput("What's the typical career progression?")}>
            Career progression?
          </button>
          <button onClick={() => setChatInput("How competitive is this field?")}>
            How competitive is this field?
          </button>
        </div>
      </div>
    </div>
  );
};

export default CareerExplanationExample;
