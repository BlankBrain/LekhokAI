// No-auth API utilities for development
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001'

export async function apiCall(endpoint: string, options: RequestInit = {}) {
  const url = `${API_BASE}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`
  
  const defaultOptions: RequestInit = {
    mode: 'cors',
    credentials: 'omit', // Don't send credentials
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }

  console.log('Making API call to:', url)
  console.log('Request options:', defaultOptions)
  
  try {
    const response = await fetch(url, defaultOptions)
    
    console.log('Response status:', response.status)
    console.log('Response headers:', Object.fromEntries(response.headers.entries()))
    
    if (!response.ok) {
      const errorText = await response.text()
      console.error('Error response text:', errorText)
      throw new Error(`HTTP ${response.status}: ${errorText}`)
    }
    
    const data = await response.json()
    console.log('Response data:', data)
    return data
  } catch (error) {
    console.error('API call failed:', error)
    console.error('Error details:', {
      url,
      options: defaultOptions,
      error: error instanceof Error ? error.message : String(error)
    })
    throw error
  }
}

// Create AbortController with extended timeout
function createTimeoutController(timeoutMs: number = 60000) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  return { controller, timeoutId };
}

// Specific API functions
export const api = {
  health: () => apiCall('/health'),
  
  generate: (data: { storyIdea: string; character: string }) => {
    const { controller, timeoutId } = createTimeoutController(120000); // 2 minutes for generation
    return apiCall('/generate', { 
      method: 'POST', 
      body: JSON.stringify(data),
      signal: controller.signal 
    }).finally(() => clearTimeout(timeoutId));
  },
  
  characters: () => {
    const { controller, timeoutId } = createTimeoutController(60000); // 1 minute for first load
    return apiCall('/characters', { signal: controller.signal })
      .finally(() => clearTimeout(timeoutId));
  },
  
  history: (sort?: string) => 
    apiCall(`/history${sort ? `?sort=${sort}` : ''}`),
  
  generateImage: (data: { imagePrompt: string }) =>
    apiCall('/generate-image', { method: 'POST', body: JSON.stringify(data) }),
    
  toggleFavourite: (historyId: number) =>
    apiCall(`/history/${historyId}/favourite`, { method: 'POST' }),
}