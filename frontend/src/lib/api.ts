/**
 * API client with comprehensive error handling and request management.
 */
import { API_ENDPOINTS } from '../types/api';
import type {
  NameRequest,
  MotivationalResponse,
  AdvancedMotivationRequest,
  HealthResponse,
  ErrorResponse,
  ApiResponse
} from '../types/api';

// API configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const REQUEST_TIMEOUT = 10000; // 10 seconds
const MAX_RETRIES = 3;

// Request configuration interface
interface RequestConfig {
  timeout?: number;
  retries?: number;
  headers?: Record<string, string>;
}

// Custom error class for API errors
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public response?: ErrorResponse
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

// HTTP client class
class ApiClient {
  private baseURL: string;
  private defaultHeaders: Record<string, string>;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    };
  }

  /**
   * Make an HTTP request with retry logic and error handling.
   */
  private async request<T>(
    endpoint: string,
    options: RequestInit & RequestConfig = {}
  ): Promise<T> {
    const {
      timeout = REQUEST_TIMEOUT,
      retries = MAX_RETRIES,
      headers = {},
      ...fetchOptions
    } = options;

    const url = `${this.baseURL}${endpoint}`;
    const requestHeaders = {
      ...this.defaultHeaders,
      ...headers,
    };

    // Create AbortController for timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    try {
      const response = await fetch(url, {
        ...fetchOptions,
        headers: requestHeaders,
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      // Handle HTTP errors
      if (!response.ok) {
        let errorData: ErrorResponse;
        try {
          errorData = await response.json();
        } catch {
          errorData = {
            error: 'Unknown Error',
            message: `HTTP ${response.status}: ${response.statusText}`,
          };
        }

        throw new ApiError(
          errorData.message || `HTTP ${response.status}`,
          response.status,
          errorData
        );
      }

      // Parse response
      const data = await response.json();
      return data;

    } catch (error) {
      clearTimeout(timeoutId);

      if (error instanceof ApiError) {
        throw error;
      }

      if (error instanceof Error) {
        if (error.name === 'AbortError') {
          throw new ApiError('Request timeout', 408);
        }
        throw new ApiError(error.message, 0);
      }

      throw new ApiError('Unknown error occurred', 0);
    }
  }

  /**
   * Make a request with automatic retries.
   */
  private async requestWithRetry<T>(
    endpoint: string,
    options: RequestInit & RequestConfig = {}
  ): Promise<T> {
    const { retries = MAX_RETRIES } = options;
    let lastError: Error;

    for (let attempt = 0; attempt <= retries; attempt++) {
      try {
        return await this.request<T>(endpoint, options);
      } catch (error) {
        lastError = error as Error;
        
        // Don't retry on client errors (4xx) or if it's the last attempt
        if (error instanceof ApiError && error.status >= 400 && error.status < 500) {
          throw error;
        }
        
        if (attempt === retries) {
          throw error;
        }

        // Exponential backoff
        const delay = Math.pow(2, attempt) * 1000;
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }

    throw lastError!;
  }

  // Public API methods

  /**
   * Get a motivational message.
   */
  async getMotivation(request: NameRequest): Promise<MotivationalResponse> {
    return this.requestWithRetry<MotivationalResponse>(
      API_ENDPOINTS.MOTIVATION,
      {
        method: 'POST',
        body: JSON.stringify(request),
      }
    );
  }

  /**
   * Get an advanced motivational message.
   */
  async getAdvancedMotivation(request: AdvancedMotivationRequest): Promise<MotivationalResponse> {
    return this.requestWithRetry<MotivationalResponse>(
      API_ENDPOINTS.ADVANCED_MOTIVATION,
      {
        method: 'POST',
        body: JSON.stringify(request),
      }
    );
  }

  /**
   * Get available categories.
   */
  async getCategories(): Promise<string[]> {
    return this.requestWithRetry<string[]>(API_ENDPOINTS.CATEGORIES);
  }

  /**
   * Get a random quote.
   */
  async getRandomQuote(name: string): Promise<{ quote: string; name: string }> {
    return this.requestWithRetry<{ quote: string; name: string }>(
      `${API_ENDPOINTS.RANDOM_QUOTE}?name=${encodeURIComponent(name)}`
    );
  }

  /**
   * Get service statistics.
   */
  async getStats(): Promise<Record<string, any>> {
    return this.requestWithRetry<Record<string, any>>(API_ENDPOINTS.STATS);
  }

  /**
   * Check service health.
   */
  async getHealth(): Promise<HealthResponse> {
    return this.requestWithRetry<HealthResponse>(API_ENDPOINTS.HEALTH);
  }

  /**
   * Check service readiness.
   */
  async getReadiness(): Promise<{ status: string; checks: Record<string, string> }> {
    return this.requestWithRetry<{ status: string; checks: Record<string, string> }>(
      API_ENDPOINTS.READINESS
    );
  }

  /**
   * Check service liveness.
   */
  async getLiveness(): Promise<{ status: string; uptime: number }> {
    return this.requestWithRetry<{ status: string; uptime: number }>(
      API_ENDPOINTS.LIVENESS
    );
  }
}

// Export singleton instance
export const apiClient = new ApiClient();

// Export utility functions
export const isApiError = (error: any): error is ApiError => {
  return error instanceof ApiError;
};

export const getErrorMessage = (error: unknown): string => {
  if (isApiError(error)) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unknown error occurred';
};
