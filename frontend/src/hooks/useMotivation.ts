/**
 * Custom hook for managing motivation-related state and operations.
 */
import { useState, useCallback, useEffect } from 'react';
import { apiClient, isApiError } from '../lib/api';
import { storage } from '../lib/utils';
import type {
  MotivationalResponse,
  AdvancedMotivationRequest,
  UserPreferences
} from '../types/api';

interface UseMotivationOptions {
  autoSave?: boolean;
  maxHistory?: number;
}

interface UseMotivationReturn {
  // State
  currentMessage: MotivationalResponse | null;
  history: MotivationalResponse[];
  categories: string[];
  loading: boolean;
  error: string | null;
  
  // Actions
  getMotivation: (name: string) => Promise<void>;
  getAdvancedMotivation: (request: AdvancedMotivationRequest) => Promise<void>;
  getRandomQuote: (name: string) => Promise<void>;
  clearError: () => void;
  clearHistory: () => void;
  loadCategories: () => Promise<void>;
  
  // Preferences
  preferences: UserPreferences;
  updatePreferences: (prefs: Partial<UserPreferences>) => void;
}

const STORAGE_KEYS = {
  HISTORY: 'motivation_history',
  PREFERENCES: 'user_preferences',
} as const;

const DEFAULT_PREFERENCES: UserPreferences = {
  defaultCategory: 'general',
  defaultIntensity: 7,
  includeTimestamp: true,
  includeMessageId: true,
};

export const useMotivation = (options: UseMotivationOptions = {}): UseMotivationReturn => {
  const { autoSave = true, maxHistory = 50 } = options;
  
  // State
  const [currentMessage, setCurrentMessage] = useState<MotivationalResponse | null>(null);
  const [history, setHistory] = useState<MotivationalResponse[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [preferences, setPreferences] = useState<UserPreferences>(DEFAULT_PREFERENCES);

  // Load saved data on mount
  useEffect(() => {
    if (autoSave) {
      const savedHistory = storage.get<MotivationalResponse[]>(STORAGE_KEYS.HISTORY, []);
      const savedPreferences = storage.get<UserPreferences>(STORAGE_KEYS.PREFERENCES, DEFAULT_PREFERENCES);
      
      setHistory(savedHistory.slice(-maxHistory));
      setPreferences(savedPreferences);
    }
  }, [autoSave, maxHistory]);

  // Save data when it changes
  useEffect(() => {
    if (autoSave) {
      storage.set(STORAGE_KEYS.HISTORY, history);
    }
  }, [history, autoSave]);

  useEffect(() => {
    if (autoSave) {
      storage.set(STORAGE_KEYS.PREFERENCES, preferences);
    }
  }, [preferences, autoSave]);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Clear history
  const clearHistory = useCallback(() => {
    setHistory([]);
    if (autoSave) {
      storage.remove(STORAGE_KEYS.HISTORY);
    }
  }, [autoSave]);

  // Get basic motivation
  const getMotivation = useCallback(async (name: string) => {
    if (!name.trim()) {
      setError('Please enter a valid name');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.getMotivation({ name: name.trim() });
      setCurrentMessage(response);
      
      // Add to history
      setHistory(prev => [response, ...prev].slice(0, maxHistory));
      
    } catch (err) {
      const errorMessage = isApiError(err) 
        ? err.message 
        : 'Failed to get motivation. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, [maxHistory]);

  // Get advanced motivation
  const getAdvancedMotivation = useCallback(async (request: AdvancedMotivationRequest) => {
    if (!request.name.trim()) {
      setError('Please enter a valid name');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.getAdvancedMotivation(request);
      setCurrentMessage(response);
      
      // Add to history
      setHistory(prev => [response, ...prev].slice(0, maxHistory));
      
    } catch (err) {
      const errorMessage = isApiError(err) 
        ? err.message 
        : 'Failed to get motivation. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, [maxHistory]);

  // Get random quote
  const getRandomQuote = useCallback(async (name: string) => {
    if (!name.trim()) {
      setError('Please enter a valid name');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.getRandomQuote(name.trim());
      const motivationalResponse: MotivationalResponse = {
        message: response.quote,
        name: response.name,
        message_id: `random_${Date.now()}`,
      };
      
      setCurrentMessage(motivationalResponse);
      setHistory(prev => [motivationalResponse, ...prev].slice(0, maxHistory));
      
    } catch (err) {
      const errorMessage = isApiError(err) 
        ? err.message 
        : 'Failed to get random quote. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, [maxHistory]);

  // Load categories
  const loadCategories = useCallback(async () => {
    try {
      const categoriesList = await apiClient.getCategories();
      setCategories(categoriesList);
    } catch (err) {
      console.error('Failed to load categories:', err);
    }
  }, []);

  // Update preferences
  const updatePreferences = useCallback((newPrefs: Partial<UserPreferences>) => {
    setPreferences(prev => ({ ...prev, ...newPrefs }));
  }, []);

  return {
    // State
    currentMessage,
    history,
    categories,
    loading,
    error,
    preferences,
    
    // Actions
    getMotivation,
    getAdvancedMotivation,
    getRandomQuote,
    clearError,
    clearHistory,
    loadCategories,
    updatePreferences,
  };
};
