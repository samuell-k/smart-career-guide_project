import React, { useState, useEffect, useRef } from 'react';

const ChatPage = ({ user, apiService, showNotification, setCurrentPage }) => {
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [dynamicSuggestions, setDynamicSuggestions] = useState([]);
  const [suggestionsLoading, setSuggestionsLoading] = useState(true);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);

  useEffect(() => {
    loadDynamicSuggestions();
  }, []);

  const loadDynamicSuggestions = async () => {
    try {
      setSuggestionsLoading(true);
      const response = await apiService.getDynamicSuggestions(user.id, 'chat_welcome');
      const suggestions = response.suggestions || [];

      // Check if suggestions indicate AI service issues
      const hasServiceIssues = suggestions.some(s =>
        s.includes('unavailable') ||
        s.includes('AI service') ||
        s.includes('service is currently') ||
        s.includes('technical difficulties')
      );

      if (hasServiceIssues || suggestions.length === 0) {
        // Provide helpful fallback suggestions
        setDynamicSuggestions([
          "What are the most in-demand careers right now?",
          "How do I choose between different career paths?",
          "What skills should I develop for my future career?",
          "How important is my college major for my career?",
          "What are some high-paying career options?"
        ]);
      } else {
        setDynamicSuggestions(suggestions);
      }
    } catch (error) {
      console.error('Failed to load dynamic suggestions:', error);
      // Fallback to helpful basic questions
      setDynamicSuggestions([
        "What are the most in-demand careers right now?",
        "How do I choose between different career paths?",
        "What skills should I develop for my future career?",
        "How important is my college major for my career?",
        "What are some high-paying career options?"
      ]);
    } finally {
      setSuggestionsLoading(false);
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;

    const userMessage = chatInput.trim();
    setChatInput('');
    setChatMessages(prev => [...prev, { type: 'user', message: userMessage, timestamp: new Date() }]);
    setChatLoading(true);

    try {
      const response = await apiService.askCareerQuestion(user.id, userMessage);
      let aiResponse = response.answer;
      let isServiceUnavailable = false;

      // Check if AI service is unavailable
      if (aiResponse && (
        aiResponse.includes('service is currently unavailable') ||
        aiResponse.includes('AI service') ||
        aiResponse.includes('technical difficulties') ||
        aiResponse.includes('service unavailable')
      )) {
        isServiceUnavailable = true;
        aiResponse = `I'm currently running in basic mode due to high AI service demand. While I can't provide detailed AI-powered insights right now, I can still help with:

• General career information and guidance
• Basic questions about different career paths
• Tips for skill development and education
• General advice about career planning

Please try asking your question in a simpler way, or try the full AI analysis again in a few minutes. What specific career topic would you like to discuss?`;
      }

      setChatMessages(prev => [...prev, {
        type: 'ai',
        message: aiResponse,
        timestamp: new Date(),
        isServiceUnavailable: isServiceUnavailable
      }]);

      if (isServiceUnavailable) {
        showNotification('AI service temporarily unavailable - basic mode active', 'warning');
      }
    } catch (error) {
      setChatMessages(prev => [...prev, {
        type: 'ai',
        message: 'Sorry, I had trouble processing your question. The service might be temporarily unavailable. Please try again in a few minutes.',
        timestamp: new Date(),
        isServiceUnavailable: true
      }]);
      showNotification('Failed to get response. Please try again.', 'error');
    } finally {
      setChatLoading(false);
    }
  };

  const handleChatKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setChatInput(suggestion);
  };

  const formatTime = (timestamp) => {
    return timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chat-page">
      <div className="chat-header">
        <div className="header-content">
          <button 
            onClick={() => setCurrentPage('suggestion')} 
            className="back-button"
          >
            ← Back to Dashboard
          </button>
          <div className="header-title">
            <h1>💬 Career Q&A Assistant</h1>
            <p>Ask me anything about your career path, skills, or professional development</p>
          </div>
        </div>
      </div>

      <div className="chat-container">
        <div className="chat-messages">
          {chatMessages.length === 0 && (
            <div className="chat-welcome">
              <div className="welcome-avatar">🤖</div>
              <h3>Hi {user.name}! I'm your AI career assistant</h3>
              <p>I'm here to help you with career guidance, skill development, job market insights, and professional growth strategies. Feel free to ask me anything!</p>
              
              {!suggestionsLoading && dynamicSuggestions.length > 0 && (
                <div className="suggested-questions">
                  <p><strong>Here are some personalized questions to get you started:</strong></p>
                  <div className="suggestions-grid">
                    {dynamicSuggestions.map((suggestion, index) => (
                      <button 
                        key={index}
                        onClick={() => handleSuggestionClick(suggestion)} 
                        className="suggestion-button"
                      >
                        {suggestion}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              
              {suggestionsLoading && (
                <div className="suggestions-loading">
                  <p>Loading personalized suggestions...</p>
                </div>
              )}
            </div>
          )}
          
          {chatMessages.map((msg, index) => (
            <div key={index} className={`chat-message ${msg.type}`}>
              <div className="message-content">
                {msg.type === 'ai' && <div className="ai-avatar">🤖</div>}
                {msg.type === 'user' && <div className="user-avatar">{user.name.charAt(0).toUpperCase()}</div>}
                <div className="message-bubble">
                  <p>{msg.message}</p>
                  <span className="message-time">{formatTime(msg.timestamp)}</span>
                </div>
              </div>
            </div>
          ))}
          
          {chatLoading && (
            <div className="chat-message ai">
              <div className="message-content">
                <div className="ai-avatar">🤖</div>
                <div className="message-bubble typing">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  <span className="message-time">Thinking...</span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-section">
          <div className="chat-input-container">
            <textarea
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyPress={handleChatKeyPress}
              placeholder="Type your career question here..."
              disabled={chatLoading}
              rows="2"
              className="chat-input"
            />
            <button
              onClick={sendChatMessage}
              disabled={chatLoading || !chatInput.trim()}
              className="send-button"
            >
              {chatLoading ? '⏳' : '📤'}
            </button>
          </div>
          
          <div className="input-hints">
            <p>💡 Try asking about: career paths, skill development, salary expectations, job market trends, or interview tips</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatPage;
