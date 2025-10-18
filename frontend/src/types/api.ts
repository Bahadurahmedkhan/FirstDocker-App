/**
 * API type definitions for the motivational application.
 */

// Base API response structure
export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  error?: string;
  timestamp?: string;
}

// Motivation API types
export interface NameRequest {
  name: string;
}

export interface MotivationalResponse {
  message: string;
  name: string;
  timestamp?: string;
  message_id?: string;
}

export interface AdvancedMotivationRequest {
  name: string;
  category?: string;
  intensity?: number;
  include_timestamp?: boolean;
  include_message_id?: boolean;
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  uptime?: number;
  dependencies?: Record<string, string>;
}

export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any>;
  path?: string;
  timestamp?: string;
}

// API endpoints
export const API_ENDPOINTS = {
  MOTIVATION: '/api/v1/motivation/motivate',
  ADVANCED_MOTIVATION: '/api/v1/motivation/motivate/advanced',
  CATEGORIES: '/api/v1/motivation/categories',
  RANDOM_QUOTE: '/api/v1/motivation/random',
  STATS: '/api/v1/motivation/stats',
  HEALTH: '/api/v1/health/',
  READINESS: '/api/v1/health/ready',
  LIVENESS: '/api/v1/health/live',
} as const;

// Application state types
export interface AppState {
  user: UserState;
  motivation: MotivationState;
  ui: UIState;
}

export interface UserState {
  name: string;
  preferences: UserPreferences;
}

export interface UserPreferences {
  defaultCategory: string;
  defaultIntensity: number;
  includeTimestamp: boolean;
  includeMessageId: boolean;
}

export interface MotivationState {
  currentMessage: MotivationalResponse | null;
  history: MotivationalResponse[];
  categories: string[];
  loading: boolean;
  error: string | null;
}

export interface UIState {
  theme: 'light' | 'dark';
  language: string;
  notifications: Notification[];
}

export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  message: string;
  timestamp: Date;
  duration?: number;
}

// Component prop types
export interface ButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  loading?: boolean;
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'small' | 'medium' | 'large';
  className?: string;
}

export interface InputProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  disabled?: boolean;
  error?: string;
  required?: boolean;
  type?: 'text' | 'email' | 'password' | 'number';
  className?: string;
}

export interface CardProps {
  children: React.ReactNode;
  title?: string;
  className?: string;
  variant?: 'default' | 'elevated' | 'outlined';
}
