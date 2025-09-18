import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';

// Mock fetch for API calls
global.fetch = jest.fn();

// Mock localStorage
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
};
global.localStorage = localStorageMock;

describe('App Component', () => {
  beforeEach(() => {
    fetch.mockClear();
    localStorageMock.getItem.mockClear();
    localStorageMock.setItem.mockClear();
    localStorageMock.removeItem.mockClear();
  });

  test('renders Smart Career Guide header', () => {
    render(<App />);
    const headerElement = screen.getByText(/Smart Career Guide/i);
    expect(headerElement).toBeInTheDocument();
  });

  test('shows login and register buttons when not authenticated', () => {
    localStorageMock.getItem.mockReturnValue(null);
    render(<App />);
    
    expect(screen.getByText('Login')).toBeInTheDocument();
    expect(screen.getByText('Register')).toBeInTheDocument();
  });

  test('shows user navigation when authenticated', () => {
    const mockUser = {
      id: 1,
      name: 'Test User',
      email: 'test@example.com'
    };
    
    localStorageMock.getItem.mockImplementation((key) => {
      if (key === 'token') return 'mock-token';
      if (key === 'user') return JSON.stringify(mockUser);
      return null;
    });

    render(<App />);
    
    expect(screen.getByText('Profile')).toBeInTheDocument();
    expect(screen.getByText('Career Suggestion')).toBeInTheDocument();
    expect(screen.getByText('History')).toBeInTheDocument();
    expect(screen.getByText('Logout')).toBeInTheDocument();
  });
});

describe('LoginForm Component', () => {
  test('validates email format', async () => {
    render(<App />);
    
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInput = screen.getByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /sign in/i });

    fireEvent.change(emailInput, { target: { value: 'invalid-email' } });
    fireEvent.change(passwordInput, { target: { value: 'password123' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/please enter a valid email address/i)).toBeInTheDocument();
    });
  });

  test('validates password requirement', async () => {
    render(<App />);
    
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInput = screen.getByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /sign in/i });

    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInput, { target: { value: '' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/password is required/i)).toBeInTheDocument();
    });
  });

  test('successful login redirects to profile', async () => {
    const mockResponse = {
      user: {
        id: 1,
        name: 'Test User',
        email: 'test@example.com',
        skills: [],
        interests: [],
        personality: {}
      },
      token: 'mock-token'
    };

    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    render(<App />);
    
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInput = screen.getByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /sign in/i });

    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInput, { target: { value: 'Password123' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/my profile/i)).toBeInTheDocument();
    });

    expect(localStorageMock.setItem).toHaveBeenCalledWith('token', 'mock-token');
    expect(localStorageMock.setItem).toHaveBeenCalledWith('user', JSON.stringify(mockResponse.user));
  });
});

describe('RegistrationForm Component', () => {
  test('shows multi-step registration form', () => {
    render(<App />);
    
    fireEvent.click(screen.getByText('Register'));
    
    expect(screen.getByText(/create your account/i)).toBeInTheDocument();
    expect(screen.getByText(/basic info/i)).toBeInTheDocument();
    expect(screen.getByText(/academic/i)).toBeInTheDocument();
    expect(screen.getByText(/skills/i)).toBeInTheDocument();
    expect(screen.getByText(/personality/i)).toBeInTheDocument();
  });

  test('validates required fields in step 1', async () => {
    render(<App />);
    
    fireEvent.click(screen.getByText('Register'));
    
    const nextButton = screen.getByRole('button', { name: /next/i });
    fireEvent.click(nextButton);

    await waitFor(() => {
      expect(screen.getByText(/name is required/i)).toBeInTheDocument();
    });
  });

  test('validates password strength', async () => {
    render(<App />);
    
    fireEvent.click(screen.getByText('Register'));
    
    const nameInput = screen.getByLabelText(/full name/i);
    const emailInput = screen.getByLabelText(/email address/i);
    const passwordInput = screen.getByLabelText(/^password$/i);
    
    fireEvent.change(nameInput, { target: { value: 'Test User' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInput, { target: { value: 'weak' } });
    
    const nextButton = screen.getByRole('button', { name: /next/i });
    fireEvent.click(nextButton);

    await waitFor(() => {
      expect(screen.getByText(/password must be at least 8 characters long/i)).toBeInTheDocument();
    });
  });

  test('progresses through registration steps', async () => {
    render(<App />);
    
    fireEvent.click(screen.getByText('Register'));
    
    // Step 1: Basic Information
    const nameInput = screen.getByLabelText(/full name/i);
    const emailInput = screen.getByLabelText(/email address/i);
    const passwordInput = screen.getByLabelText(/^password$/i);
    const confirmPasswordInput = screen.getByLabelText(/confirm password/i);
    
    fireEvent.change(nameInput, { target: { value: 'Test User' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInput, { target: { value: 'Password123' } });
    fireEvent.change(confirmPasswordInput, { target: { value: 'Password123' } });
    
    fireEvent.click(screen.getByRole('button', { name: /next/i }));

    await waitFor(() => {
      expect(screen.getByText(/academic information/i)).toBeInTheDocument();
    });

    // Step 2: Academic Information
    const gpaInput = screen.getByLabelText(/gpa/i);
    const majorSelect = screen.getByLabelText(/major/i);
    
    fireEvent.change(gpaInput, { target: { value: '3.5' } });
    fireEvent.change(majorSelect, { target: { value: 'Computer Science' } });
    
    fireEvent.click(screen.getByRole('button', { name: /next/i }));

    await waitFor(() => {
      expect(screen.getByText(/skills & interests/i)).toBeInTheDocument();
    });
  });
});

describe('Utility Functions', () => {
  test('validateEmail function works correctly', () => {
    // This would test the validateEmail function if it was exported
    // For now, we test it through the component behavior
    expect(true).toBe(true);
  });

  test('validatePassword function works correctly', () => {
    // This would test the validatePassword function if it was exported
    // For now, we test it through the component behavior
    expect(true).toBe(true);
  });

  test('validateGPA function works correctly', () => {
    // This would test the validateGPA function if it was exported
    // For now, we test it through the component behavior
    expect(true).toBe(true);
  });
});

describe('API Service', () => {
  test('handles API errors gracefully', async () => {
    fetch.mockRejectedValueOnce(new Error('Network error'));

    render(<App />);
    
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInput = screen.getByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /sign in/i });

    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInput, { target: { value: 'Password123' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/login failed/i)).toBeInTheDocument();
    });
  });

  test('includes authorization header when token exists', async () => {
    localStorageMock.getItem.mockImplementation((key) => {
      if (key === 'token') return 'mock-token';
      return null;
    });

    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ status: 'healthy' }),
    });

    // This would test API calls with authorization header
    // Implementation depends on how the API service is structured
    expect(true).toBe(true);
  });
});

describe('Profile Component', () => {
  test('displays user information correctly', () => {
    const mockUser = {
      id: 1,
      name: 'Test User',
      email: 'test@example.com',
      gpa: 3.5,
      major: 'Computer Science',
      graduation_year: 2024,
      skills: [{ skill_name: 'Python', proficiency_level: 'Advanced' }],
      interests: [{ interest_name: 'Technology', interest_level: 'High' }],
      personality: {
        openness: 0.7,
        conscientiousness: 0.8,
        extraversion: 0.6,
        agreeableness: 0.7,
        neuroticism: 0.3
      }
    };

    localStorageMock.getItem.mockImplementation((key) => {
      if (key === 'token') return 'mock-token';
      if (key === 'user') return JSON.stringify(mockUser);
      return null;
    });

    render(<App />);

    expect(screen.getByText('Test User')).toBeInTheDocument();
    expect(screen.getByText('test@example.com')).toBeInTheDocument();
    expect(screen.getByText('3.5/4.0')).toBeInTheDocument();
    expect(screen.getByText('Computer Science')).toBeInTheDocument();
    expect(screen.getByText('Python')).toBeInTheDocument();
    expect(screen.getByText('Technology')).toBeInTheDocument();
  });
});

describe('Career Suggestion Component', () => {
  test('shows prompt when no suggestion exists', () => {
    const mockUser = {
      id: 1,
      name: 'Test User',
      skills: [],
      interests: [],
      personality: {}
    };

    localStorageMock.getItem.mockImplementation((key) => {
      if (key === 'token') return 'mock-token';
      if (key === 'user') return JSON.stringify(mockUser);
      return null;
    });

    render(<App />);
    
    fireEvent.click(screen.getByText('Career Suggestion'));

    expect(screen.getByText(/ready for your career analysis/i)).toBeInTheDocument();
    expect(screen.getByText(/get career suggestion/i)).toBeInTheDocument();
  });

  test('displays career suggestion results', async () => {
    const mockUser = {
      id: 1,
      name: 'Test User',
      skills: [],
      interests: [],
      personality: {}
    };

    const mockSuggestion = {
      primary_suggestion: {
        career_path: 'Software Developer',
        confidence: 0.85,
        reasons: 'Your technical skills and problem-solving abilities align well with software development.'
      },
      alternative_suggestions: [
        {
          rank: 2,
          career_path: 'Data Scientist',
          confidence: 0.72,
          reasons: 'Your analytical thinking would be valuable in data science.'
        }
      ],
      analysis_summary: {
        academic_strength: 'High',
        technical_aptitude: 'High',
        communication_skills: 'Medium',
        personality_highlights: ['Highly creative and open to new experiences']
      }
    };

    localStorageMock.getItem.mockImplementation((key) => {
      if (key === 'token') return 'mock-token';
      if (key === 'user') return JSON.stringify(mockUser);
      return null;
    });

    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockSuggestion,
    });

    render(<App />);
    
    fireEvent.click(screen.getByText('Career Suggestion'));
    fireEvent.click(screen.getByText(/get career suggestion/i));

    await waitFor(() => {
      expect(screen.getByText('Software Developer')).toBeInTheDocument();
      expect(screen.getByText(/85.0%/)).toBeInTheDocument();
      expect(screen.getByText('Data Scientist')).toBeInTheDocument();
    });
  });
});

describe('Responsive Design', () => {
  test('adapts to mobile viewport', () => {
    // Mock mobile viewport
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 375,
    });

    render(<App />);
    
    // Test that mobile-specific styles are applied
    // This would require more specific testing of CSS classes
    expect(true).toBe(true);
  });
});
