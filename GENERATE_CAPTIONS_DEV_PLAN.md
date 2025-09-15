# Generate Captions Feature - Development Plan & Documentation

## Overview
This document outlines the development plan for implementing the "Generate Captions" feature in Karigor AI, which enables users to generate various forms of textual content based on uploaded images and selected AI character personas.

## Current System Analysis

### Existing Components
- **LLM Handler**: Already supports Gemini models with basic multimodal capabilities
- **Character System**: Persona processor and character configurations are in place
- **API Server**: FastAPI with authentication and existing endpoints
- **Frontend**: Next.js with responsive design and UI components
- **Configuration**: YAML-based configuration system

### Technical Stack
- **Backend**: Python, FastAPI, Google Gemini API
- **Frontend**: Next.js, React, TypeScript, Tailwind CSS
- **Database**: SQLite with authentication
- **LLM**: Google Gemini 1.5 Flash/Pro (multimodal)

## Development Phases

### Phase 1: Backend Foundation (Priority: HIGH)
**Estimated Time**: 2-3 days

#### 1.1 Configuration Enhancement
- [ ] Update `agent_config.yaml` with caption generation settings
- [ ] Add output formats, tones, and model configurations
- [ ] Set file size limits and supported formats

#### 1.2 LLM Handler Multimodal Enhancement
- [ ] Create abstract `LLMClient` interface
- [ ] Implement `GeminiMultimodalClient` 
- [ ] Add `generate_caption_from_image()` method
- [ ] Implement prompt engineering for different output formats
- [ ] Add image processing utilities

#### 1.3 Main Agent Integration
- [ ] Add caption generation orchestration method
- [ ] Integrate with existing character system
- [ ] Add example text processing
- [ ] Implement parameter validation

### Phase 2: API Development (Priority: HIGH)
**Estimated Time**: 2-3 days

#### 2.1 New API Endpoints
- [ ] `POST /api/v1/generate-caption` - Main caption generation
- [ ] `GET/POST /settings/caption-generation` - Settings management
- [ ] File upload handling with validation

#### 2.2 Request/Response Models
- [ ] Create Pydantic models for validation
- [ ] Implement multipart form data handling
- [ ] Add comprehensive error handling

#### 2.3 Security & Validation
- [ ] File type validation (magic number checking)
- [ ] Size limit enforcement
- [ ] Input sanitization
- [ ] Rate limiting integration

### Phase 3: Frontend Development (Priority: HIGH)
**Estimated Time**: 3-4 days

#### 3.1 Page Structure Decision
**Option A**: New dedicated page `/generate-caption`
**Option B**: New tab in existing `/generate` page
**Decision**: Option A for better UX separation

#### 3.2 Core Components
- [ ] Image upload with drag-and-drop
- [ ] Character selection dropdown
- [ ] Output format selection
- [ ] Advanced settings panel
- [ ] Generated caption display
- [ ] Copy to clipboard functionality

#### 3.3 Responsive Design
- [ ] Mobile-first approach
- [ ] Touch-friendly controls
- [ ] Collapsible sections for mobile

### Phase 4: Testing & Quality Assurance (Priority: MEDIUM)
**Estimated Time**: 2 days

#### 4.1 Backend Testing
- [ ] Unit tests for new LLM methods
- [ ] API endpoint testing
- [ ] File upload validation testing
- [ ] Error scenario testing

#### 4.2 Frontend Testing
- [ ] Component testing
- [ ] User interaction testing
- [ ] Responsive design testing
- [ ] Cross-browser compatibility

#### 4.3 Integration Testing
- [ ] End-to-end caption generation flow
- [ ] Authentication integration
- [ ] Performance testing

### Phase 5: Documentation & Deployment (Priority: LOW)
**Estimated Time**: 1 day

#### 5.1 Documentation
- [ ] API documentation updates
- [ ] User guide creation
- [ ] Configuration documentation

#### 5.2 Deployment Preparation
- [ ] Production configuration
- [ ] Security review
- [ ] Performance optimization

## Technical Specifications

### API Endpoint Design

```python
POST /api/v1/generate-caption
Content-Type: multipart/form-data

# Form Data:
- image: File (JPEG/PNG/WEBP, max 5MB)
- character_id: string
- output_format: string
- tone: string (optional)
- length: integer (optional)
- example_text: File (optional, .txt, max 10KB)
- temperature: float (optional)
- top_p: float (optional)
- top_k: integer (optional)

# Response:
{
  "success": true,
  "caption": "Generated caption text...",
  "metadata": {
    "model_used": "gemini-1.5-flash-latest",
    "character": "character_name",
    "output_format": "Short Caption",
    "generation_time_ms": 1500,
    "input_tokens": 150,
    "output_tokens": 75
  }
}
```

### Configuration Structure

```yaml
caption_generation:
  default_model: "gemini-1.5-flash-latest"
  alternative_model: "gemini-1.5-pro-latest"
  max_image_size_mb: 5
  supported_image_formats: ["jpeg", "png", "webp"]
  max_example_file_size_kb: 10
  default_output_formats:
    - "Short Caption"
    - "Descriptive Paragraph"
    - "Short Story"
    - "Poem"
    - "Marketing Snippet"
    - "Product Description"
  default_tones:
    - "Neutral"
    - "Humorous"
    - "Formal"
    - "Mysterious"
    - "Optimistic"
    - "Casual"
  default_settings:
    temperature: 0.7
    top_p: 0.9
    top_k: 40
    max_output_tokens: 1000
    default_length: 100
```

### Frontend Component Structure

```
ui/app/generate-caption/
├── page.tsx                 # Main caption generation page
├── components/
│   ├── ImageUpload.tsx      # Drag-and-drop image upload
│   ├── CharacterSelect.tsx  # Character selection dropdown
│   ├── FormatSelect.tsx     # Output format selection
│   ├── AdvancedSettings.tsx # Collapsible settings panel
│   ├── CaptionDisplay.tsx   # Generated caption display
│   └── ExampleUpload.tsx    # Optional example text upload
└── types.ts                 # TypeScript type definitions
```

## Implementation Priority

### Critical Path (Must Have)
1. Backend multimodal LLM integration
2. API endpoint for caption generation
3. Basic frontend with image upload
4. Character and format selection
5. Caption display and copy functionality

### Important (Should Have)
1. Advanced settings panel
2. Example text upload
3. Comprehensive error handling
4. Responsive design optimization
5. Loading states and feedback

### Nice to Have (Could Have)
1. Multiple caption variations
2. Caption history/saving
3. Batch processing
4. Social media integration
5. Advanced image preprocessing

## Risk Assessment

### Technical Risks
- **Gemini API Rate Limits**: Implement proper rate limiting and error handling
- **Image Processing Performance**: Optimize for large image files
- **Memory Usage**: Implement proper cleanup for temporary files

### UX Risks
- **Complex Interface**: Keep UI simple and intuitive
- **Mobile Experience**: Ensure touch-friendly design
- **Loading Times**: Provide clear feedback during processing

### Security Risks
- **File Upload Vulnerabilities**: Implement comprehensive validation
- **Image Content**: Consider content moderation
- **API Key Exposure**: Secure API key management

## Success Metrics

### Technical Metrics
- Caption generation success rate: >95%
- Average response time: <15 seconds
- API uptime: >99%
- Error rate: <5%

### User Experience Metrics
- Feature adoption rate: >30% of active users
- Task completion rate: >90%
- User satisfaction: >4/5 rating
- Mobile usage: >40% of total usage

## Development Timeline

### Week 1
- Days 1-2: Backend foundation and configuration
- Days 3-4: LLM handler enhancement and API development
- Day 5: Initial testing and debugging

### Week 2
- Days 1-3: Frontend development (core components)
- Days 4-5: Integration and responsive design

### Week 3
- Days 1-2: Testing and quality assurance
- Days 3-4: Documentation and deployment preparation
- Day 5: Final testing and release preparation

## Next Steps

1. **Immediate**: Start with Phase 1 - Backend foundation
2. **Configuration**: Update `agent_config.yaml` with caption settings
3. **LLM Enhancement**: Implement multimodal capabilities
4. **API Development**: Create caption generation endpoint
5. **Frontend**: Build user interface components

This plan provides a structured approach to implementing the Generate Captions feature while maintaining code quality and user experience standards. 