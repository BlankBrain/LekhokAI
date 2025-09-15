/**
 * Comprehensive test suite for the Generate Caption page component.
 * Tests cover UI interactions, form validation, API integration, and user workflows.
 */

import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';
import { jest } from '@jest/globals';

// Mock Next.js router
const mockPush = jest.fn();
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
    back: jest.fn(),
    forward: jest.fn(),
    refresh: jest.fn(),
  }),
}));

// Mock fetch globally
global.fetch = jest.fn() as jest.MockedFunction<typeof fetch>;

// Import the component to test
import GenerateCaptionPage from '../app/generate-caption/page';

// Mock data
const mockCharacters = [
  {
    id: 'char1',
    name: 'Creative Writer',
    description: 'A creative storyteller with vivid imagination',
    avatar: '/avatars/writer.png'
  },
  {
    id: 'char2', 
    name: 'Marketing Expert',
    description: 'Expert in creating compelling marketing content',
    avatar: '/avatars/marketer.png'
  }
];

const mockCaptionResponse = {
  success: true,
  caption: 'A beautiful sunset over the mountains with golden light streaming through the clouds.',
  metadata: {
    character: 'Creative Writer',
    output_format: 'Short Caption',
    tone: 'Neutral',
    model_used: 'gemini-1.5-flash-latest',
    input_tokens: 150,
    output_tokens: 25,
    generation_time_ms: 1500
  }
};

describe('GenerateCaptionPage', () => {
  beforeEach(() => {
    // Reset all mocks before each test
    jest.clearAllMocks();
    
    // Mock successful characters fetch
    (global.fetch as jest.MockedFunction<typeof fetch>).mockImplementation((url: string | URL | Request) => {
      if (typeof url === 'string' && url.includes('/characters')) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockCharacters)
        } as Response);
      }
      return Promise.resolve({
        ok: true,
        json: () => Promise.resolve({})
      } as Response);
    });
  });

  describe('Component Rendering', () => {
    test('renders main page elements', async () => {
      render(<GenerateCaptionPage />);
      
      // Check for main heading
      expect(screen.getByText('Generate Caption')).toBeInTheDocument();
      
      // Check for main sections
      expect(screen.getByText('Upload Image')).toBeInTheDocument();
      expect(screen.getByText('Select Character')).toBeInTheDocument();
      expect(screen.getByText('Output Settings')).toBeInTheDocument();
      expect(screen.getByText('AI Parameters')).toBeInTheDocument();
    });

    test('renders upload area with drag and drop functionality', () => {
      render(<GenerateCaptionPage />);
      
      const uploadArea = screen.getByText(/Drag and drop an image here/);
      expect(uploadArea).toBeInTheDocument();
      
      const browseButton = screen.getByText('Browse Files');
      expect(browseButton).toBeInTheDocument();
    });

    test('renders character selection dropdown', async () => {
      render(<GenerateCaptionPage />);
      
      await waitFor(() => {
        expect(screen.getByText('Select a character...')).toBeInTheDocument();
      });
    });

    test('renders output format and tone selectors', () => {
      render(<GenerateCaptionPage />);
      
      expect(screen.getByText('Output Format')).toBeInTheDocument();
      expect(screen.getByText('Tone')).toBeInTheDocument();
      
      // Check for default selections
      expect(screen.getByDisplayValue('Short Caption')).toBeInTheDocument();
      expect(screen.getByDisplayValue('Neutral')).toBeInTheDocument();
    });

    test('renders AI parameter sliders', () => {
      render(<GenerateCaptionPage />);
      
      expect(screen.getByText('Temperature')).toBeInTheDocument();
      expect(screen.getByText('Top P')).toBeInTheDocument();
      expect(screen.getByText('Top K')).toBeInTheDocument();
      expect(screen.getByText('Length')).toBeInTheDocument();
    });
  });

  describe('Image Upload Functionality', () => {
    test('handles file selection via input', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      // Create a mock file
      const file = new File(['test image content'], 'test.jpg', { type: 'image/jpeg' });
      
      // Find the hidden file input
      const fileInput = screen.getByTestId('image-upload-input');
      
      await user.upload(fileInput, file);
      
      // Check if file is displayed
      await waitFor(() => {
        expect(screen.getByText('test.jpg')).toBeInTheDocument();
      });
    });

    test('validates file type on upload', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      // Create an invalid file type
      const file = new File(['test content'], 'test.txt', { type: 'text/plain' });
      
      const fileInput = screen.getByTestId('image-upload-input');
      
      await user.upload(fileInput, file);
      
      // Should show error message
      await waitFor(() => {
        expect(screen.getByText(/Please select a valid image file/)).toBeInTheDocument();
      });
    });

    test('validates file size on upload', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      // Create a large file (mock 6MB file)
      const largeContent = 'x'.repeat(6 * 1024 * 1024);
      const file = new File([largeContent], 'large.jpg', { type: 'image/jpeg' });
      
      const fileInput = screen.getByTestId('image-upload-input');
      
      await user.upload(fileInput, file);
      
      // Should show error message
      await waitFor(() => {
        expect(screen.getByText(/File size must be less than 5MB/)).toBeInTheDocument();
      });
    });

    test('handles drag and drop events', async () => {
      render(<GenerateCaptionPage />);
      
      const dropZone = screen.getByTestId('image-drop-zone');
      
      // Test drag enter
      fireEvent.dragEnter(dropZone);
      expect(dropZone).toHaveClass('border-blue-500');
      
      // Test drag leave
      fireEvent.dragLeave(dropZone);
      expect(dropZone).not.toHaveClass('border-blue-500');
      
      // Test drop
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const dropEvent = new Event('drop', { bubbles: true });
      Object.defineProperty(dropEvent, 'dataTransfer', {
        value: {
          files: [file]
        }
      });
      
      fireEvent(dropZone, dropEvent);
      
      await waitFor(() => {
        expect(screen.getByText('test.jpg')).toBeInTheDocument();
      });
    });
  });

  describe('Character Selection', () => {
    test('loads and displays characters', async () => {
      render(<GenerateCaptionPage />);
      
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
        expect(screen.getByText('Marketing Expert')).toBeInTheDocument();
      });
    });

    test('handles character selection', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
      });
      
      // Select a character
      await user.click(screen.getByText('Creative Writer'));
      
      // Verify selection
      expect(screen.getByDisplayValue('Creative Writer')).toBeInTheDocument();
    });

    test('shows error when characters fail to load', async () => {
      // Mock failed fetch
      (global.fetch as jest.Mock).mockImplementationOnce(() => 
        Promise.resolve({
          ok: false,
          status: 500
        })
      );
      
      render(<GenerateCaptionPage />);
      
      await waitFor(() => {
        expect(screen.getByText(/Failed to load characters/)).toBeInTheDocument();
      });
    });
  });

  describe('Form Controls', () => {
    test('updates output format selection', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      const formatSelect = screen.getByDisplayValue('Short Caption');
      
      await user.selectOptions(formatSelect, 'Poem');
      
      expect(screen.getByDisplayValue('Poem')).toBeInTheDocument();
    });

    test('updates tone selection', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      const toneSelect = screen.getByDisplayValue('Neutral');
      
      await user.selectOptions(toneSelect, 'Humorous');
      
      expect(screen.getByDisplayValue('Humorous')).toBeInTheDocument();
    });

    test('updates AI parameter sliders', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      const temperatureSlider = screen.getByLabelText(/Temperature/);
      
      await user.clear(temperatureSlider);
      await user.type(temperatureSlider, '0.8');
      
      expect(temperatureSlider).toHaveValue(0.8);
    });

    test('handles example text upload', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      // Find the example text file input
      const exampleInput = screen.getByTestId('example-text-input');
      
      const textFile = new File(['Example caption style'], 'example.txt', { type: 'text/plain' });
      
      await user.upload(exampleInput, textFile);
      
      await waitFor(() => {
        expect(screen.getByText('example.txt')).toBeInTheDocument();
      });
    });
  });

  describe('Caption Generation', () => {
    test('generates caption successfully', async () => {
      const user = userEvent.setup();
      
      // Mock successful caption generation
      (global.fetch as jest.MockedFunction<typeof fetch>).mockImplementationOnce((url: string | URL | Request) => {
        if (typeof url === 'string' && url.includes('/generate-caption')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve(mockCaptionResponse)
          } as Response);
        }
        return Promise.resolve({ ok: true, json: () => Promise.resolve({}) } as Response);
      });
      
      render(<GenerateCaptionPage />);
      
      // Wait for characters to load
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
      });
      
      // Upload an image
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      // Select character
      await user.click(screen.getByText('Creative Writer'));
      
      // Click generate button
      const generateButton = screen.getByText('Generate Caption');
      await user.click(generateButton);
      
      // Wait for result
      await waitFor(() => {
        expect(screen.getByText(mockCaptionResponse.caption)).toBeInTheDocument();
      });
      
      // Check metadata display
      expect(screen.getByText(/Model: gemini-1.5-flash-latest/)).toBeInTheDocument();
      expect(screen.getByText(/Generation Time: 1.5s/)).toBeInTheDocument();
    });

    test('shows loading state during generation', async () => {
      const user = userEvent.setup();
      
      // Mock delayed response
      (global.fetch as jest.Mock).mockImplementationOnce(() => 
        new Promise(resolve => 
          setTimeout(() => resolve({
            ok: true,
            json: () => Promise.resolve(mockCaptionResponse)
          }), 1000)
        )
      );
      
      render(<GenerateCaptionPage />);
      
      // Setup and trigger generation
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
      });
      
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      await user.click(screen.getByText('Creative Writer'));
      
      const generateButton = screen.getByText('Generate Caption');
      await user.click(generateButton);
      
      // Check loading state
      expect(screen.getByText('Generating...')).toBeInTheDocument();
      expect(generateButton).toBeDisabled();
    });

    test('handles generation errors', async () => {
      const user = userEvent.setup();
      
      // Mock error response
      (global.fetch as jest.Mock).mockImplementationOnce(() => 
        Promise.resolve({
          ok: false,
          status: 500,
          json: () => Promise.resolve({ detail: 'Internal server error' })
        })
      );
      
      render(<GenerateCaptionPage />);
      
      // Setup and trigger generation
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
      });
      
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      await user.click(screen.getByText('Creative Writer'));
      
      const generateButton = screen.getByText('Generate Caption');
      await user.click(generateButton);
      
      // Wait for error message
      await waitFor(() => {
        expect(screen.getByText(/Failed to generate caption/)).toBeInTheDocument();
      });
    });

    test('validates required fields before generation', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      const generateButton = screen.getByText('Generate Caption');
      
      // Try to generate without image
      await user.click(generateButton);
      
      expect(screen.getByText(/Please upload an image/)).toBeInTheDocument();
      
      // Upload image but don't select character
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      await user.click(generateButton);
      
      expect(screen.getByText(/Please select a character/)).toBeInTheDocument();
    });
  });

  describe('Caption Display and Actions', () => {
    test('displays generated caption with copy functionality', async () => {
      const user = userEvent.setup();
      
      // Mock clipboard API
      Object.assign(navigator, {
        clipboard: {
          writeText: jest.fn().mockResolvedValue(void 0)
        }
      });
      
      render(<GenerateCaptionPage />);
      
      // Simulate having a generated caption
      const captionText = 'Test generated caption';
      
      // This would normally be set through the generation process
      // For testing, we'll simulate the state
      const captionDisplay = screen.getByTestId('caption-display');
      
      // Simulate caption being present
      fireEvent.change(captionDisplay, { target: { value: captionText } });
      
      // Find and click copy button
      const copyButton = screen.getByText('Copy');
      await user.click(copyButton);
      
      // Verify clipboard was called
      expect(navigator.clipboard.writeText).toHaveBeenCalledWith(captionText);
    });

    test('shows generation metadata', async () => {
      render(<GenerateCaptionPage />);
      
      // Simulate having generation metadata
      // This would be displayed after successful generation
      const metadataSection = screen.getByTestId('generation-metadata');
      expect(metadataSection).toBeInTheDocument();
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
      
      render(<GenerateCaptionPage />);
      
      // Check that mobile-specific classes are applied
      const container = screen.getByTestId('main-container');
      expect(container).toHaveClass('px-4'); // Mobile padding
    });

    test('shows desktop layout on larger screens', () => {
      // Mock desktop viewport
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 1024,
      });
      
      render(<GenerateCaptionPage />);
      
      const container = screen.getByTestId('main-container');
      expect(container).toHaveClass('lg:px-8'); // Desktop padding
    });
  });

  describe('Accessibility', () => {
    test('has proper ARIA labels', () => {
      render(<GenerateCaptionPage />);
      
      expect(screen.getByLabelText('Upload image file')).toBeInTheDocument();
      expect(screen.getByLabelText('Select character')).toBeInTheDocument();
      expect(screen.getByLabelText('Output format')).toBeInTheDocument();
      expect(screen.getByLabelText('Tone')).toBeInTheDocument();
    });

    test('supports keyboard navigation', async () => {
      const user = userEvent.setup();
      render(<GenerateCaptionPage />);
      
      // Tab through form elements
      await user.tab();
      expect(screen.getByTestId('image-upload-input')).toHaveFocus();
      
      await user.tab();
      expect(screen.getByDisplayValue('Select a character...')).toHaveFocus();
    });

    test('has proper heading hierarchy', () => {
      render(<GenerateCaptionPage />);
      
      const mainHeading = screen.getByRole('heading', { level: 1 });
      expect(mainHeading).toHaveTextContent('Generate Caption');
      
      const sectionHeadings = screen.getAllByRole('heading', { level: 2 });
      expect(sectionHeadings.length).toBeGreaterThan(0);
    });
  });

  describe('Error Handling', () => {
    test('handles network errors gracefully', async () => {
      const user = userEvent.setup();
      
      // Mock network error
      (global.fetch as jest.MockedFunction<typeof fetch>).mockRejectedValueOnce(new Error('Network error'));
      
      render(<GenerateCaptionPage />);
      
      // Try to generate caption
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      const generateButton = screen.getByText('Generate Caption');
      await user.click(generateButton);
      
      await waitFor(() => {
        expect(screen.getByText(/Network error occurred/)).toBeInTheDocument();
      });
    });

    test('recovers from errors and allows retry', async () => {
      const user = userEvent.setup();
      
      // Mock error then success
      (global.fetch as jest.Mock)
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce({
          ok: true,
          json: () => Promise.resolve(mockCaptionResponse)
        });
      
      render(<GenerateCaptionPage />);
      
      // Setup
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const fileInput = screen.getByTestId('image-upload-input');
      await user.upload(fileInput, file);
      
      await waitFor(() => {
        expect(screen.getByText('Creative Writer')).toBeInTheDocument();
      });
      await user.click(screen.getByText('Creative Writer'));
      
      const generateButton = screen.getByText('Generate Caption');
      
      // First attempt - error
      await user.click(generateButton);
      
      await waitFor(() => {
        expect(screen.getByText(/Network error occurred/)).toBeInTheDocument();
      });
      
      // Second attempt - success
      await user.click(generateButton);
      
      await waitFor(() => {
        expect(screen.getByText(mockCaptionResponse.caption)).toBeInTheDocument();
      });
    });
  });
}); 