'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { CopyField } from '@/components/ui/copy-field';
import LoadingSpinner from '@/components/LoadingSpinner';
import { ClerkProtectedRoute } from '@/components/ClerkProtectedRoute';
import { useClerkApi } from '@/lib/clerk-utils';
import { Upload, Image as ImageIcon, Settings, Sparkles, Clock, User, FileText } from 'lucide-react';
import { useRateLimit, formatTimeRemaining } from '@/lib/rate-limiter';

interface Character {
  id: string;
  name: string;
  description?: string;
}

interface CaptionResult {
  caption: string;
  metadata: {
    character: string;
    output_format: string;
    tone: string;
    length: number;
    model_used: string;
    input_tokens: number;
    output_tokens: number;
    generation_time_ms: number;
    has_example: boolean;
  };
}

export default function GenerateCaptionPage() {
  const { apiCall, getUserHeaders } = useClerkApi();
  const [characters, setCharacters] = useState<Character[]>([]);
  const [selectedCharacter, setSelectedCharacter] = useState<string>('');
  const [isLoadingCharacters, setIsLoadingCharacters] = useState(true);
  
  // Rate limiting
  const { remainingRequests, timeUntilNextRequest, canMakeRequest, makeRequest, isBlocked } = useRateLimit('caption');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string>('');
  const [outputFormat, setOutputFormat] = useState<string>('Short Caption');
  const [tone, setTone] = useState<string>('Neutral');
  const [length, setLength] = useState<number>(100);
  const [exampleFile, setExampleFile] = useState<File | null>(null);
  const [temperature, setTemperature] = useState<number>(0.7);
  const [topP, setTopP] = useState<number>(0.9);
  const [topK, setTopK] = useState<number>(40);
  const [isGenerating, setIsGenerating] = useState(false);
  const [result, setResult] = useState<CaptionResult | null>(null);
  const [error, setError] = useState<string>('');
  const [config, setConfig] = useState<any>(null);

  // Available options (will be loaded from config)
  const [outputFormats, setOutputFormats] = useState<string[]>([
    'Short Caption', 'Descriptive Paragraph', 'Short Story', 'Poem', 'Marketing Snippet', 'Product Description'
  ]);
  const [tones, setTones] = useState<string[]>([
    'Neutral', 'Humorous', 'Formal', 'Mysterious', 'Optimistic', 'Casual'
  ]);

  useEffect(() => {
    loadCharacters();
    loadConfig();
  }, []);

  const loadCharacters = async () => {
    setIsLoadingCharacters(true);
    setError('');
    
    try {
      const data = await apiCall('/characters');
      const charactersData = data?.characters || data || [];
      setCharacters(Array.isArray(charactersData) ? charactersData : []);
      
      if (charactersData.length === 0) {
        setError('No characters available. Please create a character first.');
      }
    } catch (error) {
      console.error('Error loading characters:', error);
      setError('Failed to load characters. Please check your connection and try again.');
      setCharacters([]);
    } finally {
      setIsLoadingCharacters(false);
    }
  };

  const loadConfig = async () => {
    try {
      const data = await apiCall('/settings/caption-generation');
      const captionConfig = data.caption_generation || {};
      setConfig(captionConfig);
      
      if (captionConfig.default_output_formats) {
        setOutputFormats(captionConfig.default_output_formats);
        setOutputFormat(captionConfig.default_output_formats[0]);
      }
      
      if (captionConfig.default_tones) {
        setTones(captionConfig.default_tones);
        setTone(captionConfig.default_tones[0]);
      }
      
      if (captionConfig.default_settings) {
        setTemperature(captionConfig.default_settings.temperature || 0.7);
        setTopP(captionConfig.default_settings.top_p || 0.9);
        setTopK(captionConfig.default_settings.top_k || 40);
        setLength(captionConfig.default_settings.default_length || 100);
      }
    } catch (error) {
      console.error('Error loading config:', error);
    }
  };

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('image/')) {
        setError('Please select a valid image file');
        return;
      }

      // Validate file size (5MB default)
      const maxSize = (config?.max_image_size_mb || 5) * 1024 * 1024;
      if (file.size > maxSize) {
        setError(`Image file too large. Maximum size: ${config?.max_image_size_mb || 5}MB`);
        return;
      }

      setSelectedImage(file);
      setError('');

      // Create preview
      const reader = new FileReader();
      reader.onload = (e) => {
        setImagePreview(e.target?.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleExampleUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('text/')) {
        setError('Please select a valid text file for examples');
        return;
      }

      // Validate file size (10KB default)
      const maxSize = (config?.max_example_file_size_kb || 10) * 1024;
      if (file.size > maxSize) {
        setError(`Example file too large. Maximum size: ${config?.max_example_file_size_kb || 10}KB`);
        return;
      }

      setExampleFile(file);
      setError('');
    }
  };

  const generateCaption = async () => {
    if (!selectedImage || !selectedCharacter) {
      setError('Please select an image and character');
      return;
    }

    // Check rate limit
    if (!canMakeRequest) {
      const timeRemaining = formatTimeRemaining(timeUntilNextRequest);
      setError(`Rate limit exceeded. Please wait ${timeRemaining} before generating another caption.`);
      return;
    }

    setIsGenerating(true);
    setError('');
    setResult(null);

    try {
      const result = await makeRequest(async () => {
        const formData = new FormData();
        formData.append('image', selectedImage);
        formData.append('character_id', selectedCharacter);
        formData.append('output_format', outputFormat);
        formData.append('tone', tone);
        formData.append('length', length.toString());
        formData.append('temperature', temperature.toString());
        formData.append('top_p', topP.toString());
        formData.append('top_k', topK.toString());

        if (exampleFile) {
          formData.append('example_text', exampleFile);
        }

        const headers = await getUserHeaders();
        delete headers['Content-Type']; // Let browser set Content-Type for FormData
        
        const response = await fetch('http://localhost:8000/generate-caption', {
          method: 'POST',
          headers: {
            'Authorization': headers.Authorization,
            'X-Clerk-Token': headers['X-Clerk-Token']
          },
          body: formData,
        });

        const data = await response.json();

        if (response.ok && data.success) {
          return data;
        } else {
          throw new Error(data.detail || 'Failed to generate caption');
        }
      });

      setResult(result);
    } catch (error: any) {
      console.error('Error generating caption:', error);
      setError(error.message || 'An error occurred while generating the caption');
    } finally {
      setIsGenerating(false);
    }
  };

  const resetForm = () => {
    setSelectedImage(null);
    setImagePreview('');
    setExampleFile(null);
    setResult(null);
    setError('');
  };

  return (
    <ClerkProtectedRoute>
      <div className="min-h-screen bg-gradient-to-br from-purple-50 via-blue-50 to-indigo-100 p-4 sm:p-6">
        <div className="max-w-6xl mx-auto">
          {/* Header */}
          <div className="text-center mb-8">
            <h1 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Generate Captions
            </h1>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Upload an image and let AI create engaging captions in your chosen character's voice
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left Column - Input */}
            <div className="space-y-6">
              {/* Image Upload */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <ImageIcon className="h-5 w-5" />
                    Upload Image
                  </CardTitle>
                  <CardDescription>
                    Select an image to generate captions for (max {config?.max_image_size_mb || 5}MB)
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 transition-colors">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={handleImageUpload}
                        className="hidden"
                        id="image-upload"
                      />
                      <label htmlFor="image-upload" className="cursor-pointer">
                        <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                        <p className="text-sm text-gray-600">
                          Click to upload or drag and drop
                        </p>
                        <p className="text-xs text-gray-500 mt-1">
                          JPEG, PNG, WEBP up to {config?.max_image_size_mb || 5}MB
                        </p>
                      </label>
                    </div>

                    {imagePreview && (
                      <div className="relative">
                        <img
                          src={imagePreview}
                          alt="Preview"
                          className="w-full h-48 object-cover rounded-lg"
                        />
                        <Button
                          variant="destructive"
                          size="sm"
                          className="absolute top-2 right-2"
                          onClick={() => {
                            setSelectedImage(null);
                            setImagePreview('');
                          }}
                        >
                          Remove
                        </Button>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Character & Format Selection */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <User className="h-5 w-5" />
                    Character & Format
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label htmlFor="character">Character</Label>
                    {isLoadingCharacters ? (
                      <div className="w-full mt-1 p-2 border border-gray-300 rounded-md bg-gray-50 text-gray-500 flex items-center">
                        <LoadingSpinner />
                        <span className="ml-2">Loading characters...</span>
                      </div>
                    ) : characters.length === 0 ? (
                      <div className="w-full mt-1 p-2 border border-red-300 rounded-md bg-red-50">
                        <div className="text-red-700 mb-2">
                          {error.includes('Failed to load characters') ? 
                            'Failed to load characters. Please check your connection and try again.' :
                            'No characters available. Please create a character first.'
                          }
                        </div>
                        {error.includes('Failed to load characters') && (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={loadCharacters}
                            className="text-red-700 border-red-300 hover:bg-red-100"
                          >
                            Retry Loading Characters
                          </Button>
                        )}
                      </div>
                    ) : (
                      <select
                        id="character"
                        value={selectedCharacter}
                        onChange={(e) => setSelectedCharacter(e.target.value)}
                        className="w-full mt-1 p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      >
                        {characters.map((char) => (
                          <option key={char.id} value={char.id}>
                            {char.name}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>

                  <div>
                    <Label htmlFor="format">Output Format</Label>
                    <select
                      id="format"
                      value={outputFormat}
                      onChange={(e) => setOutputFormat(e.target.value)}
                      className="w-full mt-1 p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      {outputFormats.map((format) => (
                        <option key={format} value={format}>
                          {format}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <Label htmlFor="tone">Tone</Label>
                    <select
                      id="tone"
                      value={tone}
                      onChange={(e) => setTone(e.target.value)}
                      className="w-full mt-1 p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      {tones.map((t) => (
                        <option key={t} value={t}>
                          {t}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <Label htmlFor="length">Approximate Length (words)</Label>
                    <Input
                      id="length"
                      type="number"
                      value={length}
                      onChange={(e) => setLength(parseInt(e.target.value) || 100)}
                      min="10"
                      max="500"
                      className="mt-1"
                    />
                  </div>
                </CardContent>
              </Card>

              {/* Advanced Settings */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Settings className="h-5 w-5" />
                    Advanced Settings
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="ai-params" className="w-full">
                    <TabsList className="grid w-full grid-cols-2">
                      <TabsTrigger value="ai-params">AI Parameters</TabsTrigger>
                      <TabsTrigger value="examples">Examples</TabsTrigger>
                    </TabsList>
                    
                    <TabsContent value="ai-params" className="space-y-4">
                      <div>
                        <Label htmlFor="temperature">Temperature: {temperature}</Label>
                        <input
                          id="temperature"
                          type="range"
                          min="0.1"
                          max="1.0"
                          step="0.1"
                          value={temperature}
                          onChange={(e) => setTemperature(parseFloat(e.target.value))}
                          className="w-full mt-1"
                        />
                      </div>
                      
                      <div>
                        <Label htmlFor="top-p">Top P: {topP}</Label>
                        <input
                          id="top-p"
                          type="range"
                          min="0.1"
                          max="1.0"
                          step="0.1"
                          value={topP}
                          onChange={(e) => setTopP(parseFloat(e.target.value))}
                          className="w-full mt-1"
                        />
                      </div>
                      
                      <div>
                        <Label htmlFor="top-k">Top K: {topK}</Label>
                        <input
                          id="top-k"
                          type="range"
                          min="1"
                          max="100"
                          step="1"
                          value={topK}
                          onChange={(e) => setTopK(parseInt(e.target.value))}
                          className="w-full mt-1"
                        />
                      </div>
                    </TabsContent>
                    
                    <TabsContent value="examples" className="space-y-4">
                      <div>
                        <Label htmlFor="example-upload">Example Text File (Optional)</Label>
                        <input
                          id="example-upload"
                          type="file"
                          accept=".txt"
                          onChange={handleExampleUpload}
                          className="w-full mt-1 p-2 border border-gray-300 rounded-md"
                        />
                        <p className="text-xs text-gray-500 mt-1">
                          Upload a text file with examples of your desired style (max {config?.max_example_file_size_kb || 10}KB)
                        </p>
                        {exampleFile && (
                          <Badge variant="secondary" className="mt-2">
                            <FileText className="h-3 w-3 mr-1" />
                            {exampleFile.name}
                          </Badge>
                        )}
                      </div>
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>

              {/* Rate Limit Status */}
              {(!canMakeRequest || isBlocked) && (
                <Alert>
                  <Clock className="h-4 w-4" />
                  <AlertDescription>
                    Rate limit reached. {remainingRequests} requests remaining. 
                    {timeUntilNextRequest > 0 && ` Next request available in ${formatTimeRemaining(timeUntilNextRequest)}.`}
                  </AlertDescription>
                </Alert>
              )}

              {/* Generate Button */}
              <div className="flex gap-3">
                <Button
                  onClick={generateCaption}
                  disabled={!selectedImage || !selectedCharacter || isGenerating || isLoadingCharacters || characters.length === 0 || !canMakeRequest}
                  className="flex-1"
                  size="lg"
                >
                  {isGenerating ? (
                    <>
                      <LoadingSpinner />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-4 w-4 mr-2" />
                      Generate Caption
                    </>
                  )}
                </Button>
                
                <Button
                  variant="outline"
                  onClick={resetForm}
                  size="lg"
                >
                  Reset
                </Button>
              </div>
            </div>

            {/* Right Column - Output */}
            <div className="space-y-6">
              {error && (
                <Alert variant="destructive">
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              {result && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Sparkles className="h-5 w-5" />
                      Generated Caption
                    </CardTitle>
                    <CardDescription>
                      Created by {result.metadata.character} in {result.metadata.tone.toLowerCase()} tone
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <Textarea
                        value={result.caption}
                        readOnly
                        className="min-h-[200px] bg-transparent border-none resize-none focus:ring-0"
                      />
                    </div>
                    
                    <CopyField label="Generated Caption" value={result.caption} />
                    
                    {/* Metadata */}
                    <div className="grid grid-cols-2 gap-4 text-sm text-gray-600">
                      <div className="flex items-center gap-2">
                        <Clock className="h-4 w-4" />
                        {(result.metadata.generation_time_ms / 1000).toFixed(1)}s
                      </div>
                      <div>
                        Model: {result.metadata.model_used}
                      </div>
                      <div>
                        Tokens: {result.metadata.input_tokens} → {result.metadata.output_tokens}
                      </div>
                      <div>
                        Format: {result.metadata.output_format}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Help Card */}
              <Card>
                <CardHeader>
                  <CardTitle>How to Use</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3 text-sm text-gray-600">
                  <div className="flex gap-3">
                    <div className="bg-blue-100 text-blue-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">1</div>
                    <p>Upload an image (JPEG, PNG, or WEBP format)</p>
                  </div>
                  <div className="flex gap-3">
                    <div className="bg-blue-100 text-blue-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">2</div>
                    <p>Select a character to determine the writing style</p>
                  </div>
                  <div className="flex gap-3">
                    <div className="bg-blue-100 text-blue-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">3</div>
                    <p>Choose output format and tone</p>
                  </div>
                  <div className="flex gap-3">
                    <div className="bg-blue-100 text-blue-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">4</div>
                    <p>Optionally adjust AI parameters or upload example text</p>
                  </div>
                  <div className="flex gap-3">
                    <div className="bg-blue-100 text-blue-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">5</div>
                    <p>Click "Generate Caption" and wait for the AI to create your content</p>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </ClerkProtectedRoute>
  );
} 