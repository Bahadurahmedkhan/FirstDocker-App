/**
 * useMotivation hook tests.
 */
import { renderHook, act } from '@testing-library/react'
import { useMotivation } from '../../hooks/useMotivation'
import { apiClient } from '../../lib/api'

// Mock the API client
jest.mock('../../lib/api', () => ({
  apiClient: {
    getMotivation: jest.fn(),
    getAdvancedMotivation: jest.fn(),
    getRandomQuote: jest.fn(),
    getCategories: jest.fn(),
  },
}))

const mockApiClient = apiClient as jest.Mocked<typeof apiClient>

describe('useMotivation Hook', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('initializes with default state', () => {
    const { result } = renderHook(() => useMotivation())
    
    expect(result.current.currentMessage).toBeNull()
    expect(result.current.history).toEqual([])
    expect(result.current.categories).toEqual([])
    expect(result.current.loading).toBe(false)
    expect(result.current.error).toBeNull()
  })

  it('gets motivation successfully', async () => {
    const mockResponse = {
      message: 'You can do it, John!',
      name: 'John',
      timestamp: new Date().toISOString(),
      message_id: 'msg_123',
    }
    
    mockApiClient.getMotivation.mockResolvedValue(mockResponse)
    
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.getMotivation('John')
    })
    
    expect(result.current.currentMessage).toEqual(mockResponse)
    expect(result.current.history).toContain(mockResponse)
    expect(result.current.loading).toBe(false)
    expect(result.current.error).toBeNull()
  })

  it('handles motivation request error', async () => {
    const errorMessage = 'Network error'
    mockApiClient.getMotivation.mockRejectedValue(new Error(errorMessage))
    
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.getMotivation('John')
    })
    
    expect(result.current.currentMessage).toBeNull()
    expect(result.current.error).toBe(errorMessage)
    expect(result.current.loading).toBe(false)
  })

  it('gets advanced motivation successfully', async () => {
    const mockResponse = {
      message: 'Crush your goals, Jane!',
      name: 'Jane',
      timestamp: new Date().toISOString(),
      message_id: 'msg_456',
    }
    
    mockApiClient.getAdvancedMotivation.mockResolvedValue(mockResponse)
    
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.getAdvancedMotivation({
        name: 'Jane',
        category: 'fitness',
        intensity: 8,
        include_timestamp: true,
        include_message_id: true,
      })
    })
    
    expect(result.current.currentMessage).toEqual(mockResponse)
    expect(result.current.history).toContain(mockResponse)
  })

  it('gets random quote successfully', async () => {
    const mockResponse = {
      quote: 'Believe in yourself!',
      name: 'Test User',
    }
    
    mockApiClient.getRandomQuote.mockResolvedValue(mockResponse)
    
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.getRandomQuote('Test User')
    })
    
    expect(result.current.currentMessage).toEqual({
      message: mockResponse.quote,
      name: mockResponse.name,
      message_id: expect.stringMatching(/^random_\d+$/),
    })
  })

  it('loads categories successfully', async () => {
    const mockCategories = ['general', 'fitness', 'career', 'personal']
    mockApiClient.getCategories.mockResolvedValue(mockCategories)
    
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.loadCategories()
    })
    
    expect(result.current.categories).toEqual(mockCategories)
  })

  it('clears error', () => {
    const { result } = renderHook(() => useMotivation())
    
    act(() => {
      result.current.clearError()
    })
    
    expect(result.current.error).toBeNull()
  })

  it('clears history', () => {
    const { result } = renderHook(() => useMotivation())
    
    // First add some history
    act(() => {
      result.current.getMotivation('Test')
    })
    
    act(() => {
      result.current.clearHistory()
    })
    
    expect(result.current.history).toEqual([])
  })

  it('updates preferences', () => {
    const { result } = renderHook(() => useMotivation())
    
    act(() => {
      result.current.updatePreferences({
        defaultCategory: 'fitness',
        defaultIntensity: 9,
      })
    })
    
    expect(result.current.preferences.defaultCategory).toBe('fitness')
    expect(result.current.preferences.defaultIntensity).toBe(9)
  })

  it('validates name before making request', async () => {
    const { result } = renderHook(() => useMotivation())
    
    await act(async () => {
      await result.current.getMotivation('')
    })
    
    expect(mockApiClient.getMotivation).not.toHaveBeenCalled()
    expect(result.current.error).toBe('Please enter a valid name')
  })
})
