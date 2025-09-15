# KarigorAI Flutter Mobile Application - Product Requirements Document (PRD)

## 📱 Executive Summary

**Product Name**: KarigorAI Mobile App  
**Platform**: Flutter (iOS & Android)  
**Target Users**: General users seeking AI-powered story generation and image captioning  
**Primary Goal**: Provide mobile access to all KarigorAI features with an intuitive, modern interface  

### Key Features
- 🔐 **Authentication & User Management**
- ✍️ **AI Story Generation** with character personas
- 🖼️ **Image Caption Generation** with customizable formats
- 👥 **Character Management** (view, create, edit)
- 📚 **Story History** with favorites and search
- ⚙️ **Settings & Preferences**
- 📊 **Usage Analytics** (personal dashboard)

---

## 🎯 Target Audience

### Primary Users
- **Creative Writers**: Looking for inspiration and character-driven narratives
- **Content Creators**: Needing quick story concepts and image captions
- **Educators**: Using AI for creative writing exercises
- **General Users**: Interested in AI-powered storytelling

### User Personas
1. **Sarah the Writer** (25-35) - Needs character-consistent story generation
2. **Mike the Content Creator** (22-40) - Requires quick image captions for social media
3. **Emma the Teacher** (30-50) - Uses app for classroom creative writing activities
4. **Alex the Explorer** (18-60) - Curious about AI capabilities and storytelling

---

## 🏗️ Application Architecture

### Technology Stack
- **Framework**: Flutter 3.x
- **State Management**: Riverpod / Provider
- **HTTP Client**: Dio with interceptors
- **Storage**: SQLite (via sqflite) + SharedPreferences
- **Authentication**: JWT token-based
- **Image Handling**: image_picker, cached_network_image
- **UI/UX**: Material 3 design system

### Core Dependencies
```yaml
dependencies:
  flutter: ^3.16.0
  dio: ^5.3.2
  riverpod: ^2.4.0
  shared_preferences: ^2.2.2
  sqflite: ^2.3.0
  image_picker: ^1.0.4
  cached_network_image: ^3.3.0
  json_annotation: ^4.8.1
  go_router: ^12.1.1
  flutter_secure_storage: ^9.0.0
```

---

## 📊 API Documentation

### Base Configuration
```dart
class ApiConfig {
  static const String baseUrl = 'https://api.karigorai.com'; // Production
  static const String devUrl = 'http://localhost:8000'; // Development
  static const String apiVersion = '/api/v1';
  static const Duration timeout = Duration(seconds: 30);
}
```

### 🔐 Authentication APIs

#### 1. User Registration
**Endpoint**: `POST /auth/register`
```dart
// Request Model
class RegisterRequest {
  final String email;
  final String password;
  final String username;
  final String fullName;
  final String? organizationName;
  final bool privacyPolicyAccepted;
  final bool termsOfServiceAccepted;
}

// Response Model
class RegisterResponse {
  final String message;
  final int? userId;
  final bool? emailSent;
  final String? action;
}
```

#### 2. User Login
**Endpoint**: `POST /auth/login`
```dart
// Request Model
class LoginRequest {
  final String email;
  final String password;
}

// Response Model  
class LoginResponse {
  final String message;
  final User user;
  final String sessionToken;
}
```

#### 3. Get User Profile
**Endpoint**: `GET /auth/profile`
```dart
// Response Model
class ProfileResponse {
  final User user;
}

class User {
  final int id;
  final String email;
  final String firstName;
  final String lastName;
  final String? username;
  final String? fullName;
  final String role;
  final int? organizationId;
  final String? organizationName;
  final bool isEmailVerified;
  final bool isActive;
}
```

### ✍️ Story Generation APIs

#### 1. Generate Story
**Endpoint**: `POST /api/v1/generate`
```dart
// Request Model
class GenerateStoryRequest {
  final String storyIdea;
  final String? character;
}

// Response Model
class GenerateStoryResponse {
  final String story;
  final String imagePrompt;
  final String modelName;
  final int inputTokens;
  final int outputTokens;
}
```

#### 2. Get Characters
**Endpoint**: `GET /characters`
```dart
// Response Model
class CharactersResponse {
  final List<Character> characters;
}

class Character {
  final String id;
  final String name;
  final String createdAt;
  final int? createdBy;
  final int usageCount;
  final String? lastUsed;
}
```

### 🖼️ Image Caption APIs

#### 1. Generate Caption
**Endpoint**: `POST /generate-caption`
```dart
// Request (Multipart Form)
class GenerateCaptionRequest {
  final File image;
  final String characterId;
  final String outputFormat;
  final String tone;
  final int length;
  final double? temperature;
  final double? topP;
  final int? topK;
  final File? exampleText;
}

// Response Model
class GenerateCaptionResponse {
  final bool success;
  final String caption;
  final CaptionMetadata metadata;
}

class CaptionMetadata {
  final String character;
  final String outputFormat;
  final String tone;
  final int length;
  final String modelUsed;
  final int inputTokens;
  final int outputTokens;
  final double generationTimeMs;
  final bool hasExample;
}
```

### 📚 History APIs

#### 1. Get Story History
**Endpoint**: `GET /history`
```dart
// Query Parameters
class HistoryQuery {
  final int page;
  final int limit;
  final String? sort; // 'asc' or 'desc'
  final bool? favouritesOnly;
  final String? search;
}

// Response Model
class HistoryResponse {
  final List<HistoryItem> history;
  final int totalCount;
  final int currentPage;
  final int totalPages;
}

class HistoryItem {
  final int id;
  final String timestamp;
  final String storyPrompt;
  final String? character;
  final String story;
  final String? imagePrompt;
  final bool isFavourite;
  final String? modelName;
}
```

#### 2. Toggle Favorite
**Endpoint**: `POST /history/{id}/favourite`
```dart
// Response Model
class ToggleFavoriteResponse {
  final bool success;
  final bool isFavourite;
}
```

---

## 🎨 User Interface Design

### Design System
- **Primary Color**: Deep Blue (#1E3A8A)
- **Secondary Color**: Gold (#F59E0B)
- **Accent Color**: Light Blue (#3B82F6)
- **Success**: Green (#10B981)
- **Warning**: Orange (#F97316)
- **Error**: Red (#EF4444)
- **Typography**: Inter font family
- **Corner Radius**: 12px for cards, 8px for buttons
- **Shadows**: Material 3 elevation system

### Screen Specifications

#### 1. 🔐 Authentication Screens

##### 1.1 Welcome/Onboarding Screen
```dart
class WelcomeScreen extends StatelessWidget {
  // Features:
  // - App logo and branding
  // - Feature highlights carousel
  // - "Get Started" and "I have an account" buttons
  // - Terms and Privacy links
}
```

##### 1.2 Login Screen
```dart
class LoginScreen extends StatefulWidget {
  // Features:
  // - Email and password fields
  // - Remember me checkbox
  // - Login button with loading state
  // - "Forgot Password" link
  // - "Create Account" navigation
  // - Google Sign-In button (future)
}
```

##### 1.3 Registration Screen
```dart
class RegistrationScreen extends StatefulWidget {
  // Features:
  // - Full name, email, username, password fields
  // - Password strength indicator
  // - Terms acceptance checkboxes
  // - Register button with loading state
  // - Navigation back to login
}
```

#### 2. 🏠 Main Navigation

##### 2.1 Bottom Navigation Bar
```dart
class MainNavigationScreen extends StatefulWidget {
  // Tabs:
  // 1. Home/Dashboard (🏠)
  // 2. Generate (✍️)
  // 3. Characters (👥)
  // 4. History (📚)
  // 5. Profile (👤)
}
```

#### 3. 🏠 Home/Dashboard Screen

##### 3.1 Dashboard Layout
```dart
class DashboardScreen extends StatefulWidget {
  // Sections:
  // - Welcome header with user name
  // - Quick stats cards (stories generated, favorites, characters)
  // - Recent activity feed
  // - Quick action buttons (Generate Story, Add Character)
  // - Featured characters carousel
}
```

#### 4. ✍️ Story Generation Screens

##### 4.1 Generate Story Screen
```dart
class GenerateStoryScreen extends StatefulWidget {
  // Features:
  // - Story idea text input (expandable)
  // - Character selection dropdown
  // - Generate button with loading animation
  // - Generated story display with copy button
  // - Image prompt display
  // - Save to favorites button
  // - Share functionality
  // - Regenerate option
}
```

##### 4.2 Story Result Screen
```dart
class StoryResultScreen extends StatefulWidget {
  // Features:
  // - Full story text with formatting
  // - Character info badge
  // - Generation metadata (tokens, time)
  // - Action buttons (Save, Share, Regenerate)
  // - Image prompt section
  // - Related suggestions
}
```

#### 5. 🖼️ Image Caption Screens

##### 5.1 Caption Generation Screen
```dart
class CaptionGenerationScreen extends StatefulWidget {
  // Features:
  // - Image picker (camera/gallery)
  // - Image preview with crop option
  // - Character selection
  // - Output format selection (Caption, Story, Poem, etc.)
  // - Tone selection (Neutral, Humorous, Formal, etc.)
  // - Length slider
  // - Advanced settings (temperature, top_p, top_k)
  // - Example text upload option
  // - Generate button
}
```

##### 5.2 Caption Result Screen
```dart
class CaptionResultScreen extends StatefulWidget {
  // Features:
  // - Original image display
  // - Generated caption/content
  // - Format and tone indicators
  // - Copy and share buttons
  // - Save to history
  // - Regenerate with different settings
}
```

#### 6. 👥 Character Management Screens

##### 6.1 Characters List Screen
```dart
class CharactersListScreen extends StatefulWidget {
  // Features:
  // - Character grid/list view toggle
  // - Search and filter options
  // - Character cards with usage stats
  // - "Add Character" floating button
  // - Sort options (name, usage, date)
  // - Character quick actions (edit, delete)
}
```

##### 6.2 Character Detail Screen
```dart
class CharacterDetailScreen extends StatefulWidget {
  // Features:
  // - Character name and description
  // - Usage statistics
  // - Persona preview
  // - Edit character button
  // - Delete character option
  // - Recent stories using this character
  // - Character avatar/image
}
```

##### 6.3 Add/Edit Character Screen
```dart
class EditCharacterScreen extends StatefulWidget {
  // Features:
  // - Character name input
  // - Description text area
  // - Persona file upload/text input
  // - Character traits configuration
  // - Save and cancel buttons
  // - Validation and error handling
}
```

#### 7. 📚 History Screens

##### 7.1 History List Screen
```dart
class HistoryListScreen extends StatefulWidget {
  // Features:
  // - Search functionality
  // - Filter options (favorites, character, date)
  // - Sort options (newest, oldest, favorites)
  // - Story preview cards
  // - Infinite scroll pagination
  // - Swipe actions (favorite, delete)
  // - Bulk selection mode
}
```

##### 7.2 Story Detail Screen
```dart
class StoryDetailScreen extends StatefulWidget {
  // Features:
  // - Full story text with formatting
  // - Story metadata (character, date, tokens)
  // - Favorite toggle
  // - Share functionality
  // - Edit/regenerate options
  // - Delete confirmation
  // - Related stories
}
```

#### 8. 👤 Profile & Settings Screens

##### 8.1 Profile Screen
```dart
class ProfileScreen extends StatefulWidget {
  // Features:
  // - User avatar and name
  // - Account information
  // - Usage statistics
  // - Settings navigation
  // - Logout option
  // - Account management links
}
```

##### 8.2 Settings Screen
```dart
class SettingsScreen extends StatefulWidget {
  // Sections:
  // - Account settings
  // - App preferences (theme, language)
  // - Generation settings (default character, creativity)
  // - Privacy settings
  // - About and support
  // - Data management (export, delete)
}
```

---

## 🔄 User Flows

### 1. First-Time User Flow
```
1. App Launch → Welcome Screen
2. Welcome → Registration Screen
3. Fill Form → Email Verification
4. Verify Email → Login Screen
5. Login → Onboarding Tutorial
6. Tutorial → Dashboard
7. Dashboard → First Story Generation
```

### 2. Story Generation Flow
```
1. Dashboard/Generate Tab → Generate Story Screen
2. Enter Story Idea → Select Character
3. Tap Generate → Loading State
4. View Results → Story Result Screen
5. Save/Share → Return to Dashboard/History
```

### 3. Image Caption Flow
```
1. Generate Tab → Caption Tab
2. Select Image → Image Preview
3. Choose Settings → Character Selection
4. Generate Caption → Loading State
5. View Results → Caption Result Screen
6. Save/Share → Return to Screen
```

### 4. Character Management Flow
```
1. Characters Tab → Characters List
2. View Character → Character Detail
3. Edit Character → Edit Character Screen
4. Save Changes → Updated Character List
```

### 5. History Management Flow
```
1. History Tab → History List
2. Search/Filter → Filtered Results
3. Select Story → Story Detail
4. Read/Share/Favorite → Updated History
```

---

## 🏛️ Application State Management

### State Architecture (using Riverpod)

```dart
// Authentication State
final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier(ref.read(authRepositoryProvider));
});

// User State
final userProvider = StateProvider<User?>((ref) => null);

// Characters State
final charactersProvider = StateNotifierProvider<CharactersNotifier, CharactersState>((ref) {
  return CharactersNotifier(ref.read(charactersRepositoryProvider));
});

// Story Generation State
final storyGenerationProvider = StateNotifierProvider<StoryGenerationNotifier, StoryGenerationState>((ref) {
  return StoryGenerationNotifier(ref.read(storyRepositoryProvider));
});

// History State
final historyProvider = StateNotifierProvider<HistoryNotifier, HistoryState>((ref) {
  return HistoryNotifier(ref.read(historyRepositoryProvider));
});
```

### Data Models

```dart
// Core data models for the application

class AuthState {
  final bool isAuthenticated;
  final bool isLoading;
  final String? error;
  final User? user;
}

class CharactersState {
  final List<Character> characters;
  final bool isLoading;
  final String? error;
  final Character? selectedCharacter;
}

class StoryGenerationState {
  final bool isGenerating;
  final String? generatedStory;
  final String? imagePrompt;
  final String? error;
  final GenerationMetadata? metadata;
}

class HistoryState {
  final List<HistoryItem> items;
  final bool isLoading;
  final String? error;
  final int currentPage;
  final bool hasMore;
}
```

---

## 🔧 Development Instructions for Cursor Agent

### Project Setup
```bash
# 1. Create Flutter project
flutter create karigorai_mobile
cd karigorai_mobile

# 2. Update pubspec.yaml with dependencies
# 3. Set up folder structure
mkdir -p lib/{core,features,shared}
mkdir -p lib/core/{api,constants,utils,storage}
mkdir -p lib/features/{auth,dashboard,story,character,history,profile}
mkdir -p lib/shared/{widgets,models,providers}

# 4. Configure API endpoints and constants
```

### Required Files Structure
```
lib/
├── main.dart
├── app.dart
├── core/
│   ├── api/
│   │   ├── api_client.dart
│   │   ├── api_endpoints.dart
│   │   └── interceptors/
│   ├── constants/
│   │   ├── app_constants.dart
│   │   ├── api_constants.dart
│   │   └── design_constants.dart
│   ├── storage/
│   │   ├── secure_storage.dart
│   │   └── local_storage.dart
│   └── utils/
│       ├── validators.dart
│       ├── formatters.dart
│       └── helpers.dart
├── features/
│   ├── auth/
│   │   ├── models/
│   │   ├── providers/
│   │   ├── repositories/
│   │   ├── screens/
│   │   └── widgets/
│   ├── story/
│   │   ├── models/
│   │   ├── providers/
│   │   ├── repositories/
│   │   ├── screens/
│   │   └── widgets/
│   └── [other features...]
└── shared/
    ├── widgets/
    ├── models/
    └── providers/
```

### Implementation Priority
1. **Phase 1** (Week 1-2): Core setup, API integration, authentication
2. **Phase 2** (Week 3-4): Story generation, character management
3. **Phase 3** (Week 5-6): Image caption generation, history management
4. **Phase 4** (Week 7-8): Polish, testing, performance optimization

### Key Implementation Tasks

#### 1. API Integration
```dart
// Create API client with proper error handling
class ApiClient {
  static const String baseUrl = ApiConstants.baseUrl;
  late Dio _dio;
  
  ApiClient() {
    _dio = Dio(BaseOptions(
      baseUrl: baseUrl,
      connectTimeout: Duration(seconds: 30),
      receiveTimeout: Duration(seconds: 30),
    ));
    
    _dio.interceptors.add(AuthInterceptor());
    _dio.interceptors.add(LoggingInterceptor());
    _dio.interceptors.add(ErrorInterceptor());
  }
  
  // Implement all API endpoints
  Future<Response> post(String path, {Map<String, dynamic>? data}) async {
    return await _dio.post(path, data: data);
  }
  
  Future<Response> get(String path, {Map<String, dynamic>? queryParameters}) async {
    return await _dio.get(path, queryParameters: queryParameters);
  }
}
```

#### 2. Authentication Implementation
```dart
// Implement complete authentication flow
class AuthRepository {
  final ApiClient _apiClient;
  final SecureStorage _secureStorage;
  
  Future<LoginResponse> login(LoginRequest request) async {
    final response = await _apiClient.post('/auth/login', data: request.toJson());
    final loginResponse = LoginResponse.fromJson(response.data);
    
    // Store session token securely
    await _secureStorage.write('session_token', loginResponse.sessionToken);
    
    return loginResponse;
  }
  
  Future<void> logout() async {
    await _apiClient.post('/auth/logout');
    await _secureStorage.delete('session_token');
  }
}
```

#### 3. UI Component Library
```dart
// Create reusable UI components
class AppButton extends StatelessWidget {
  final String text;
  final VoidCallback? onPressed;
  final bool isLoading;
  final ButtonType type;
  
  // Implement consistent button styling
}

class AppTextField extends StatelessWidget {
  final String label;
  final String? hint;
  final TextEditingController controller;
  final String? Function(String?)? validator;
  
  // Implement consistent text field styling
}

class StoryCard extends StatelessWidget {
  final HistoryItem story;
  final VoidCallback? onTap;
  final VoidCallback? onFavorite;
  
  // Implement story display card
}
```

#### 4. Error Handling
```dart
// Implement comprehensive error handling
class AppError {
  final String message;
  final String? code;
  final ErrorType type;
  
  static AppError fromApiError(Response response) {
    // Parse API errors and return user-friendly messages
  }
}

class ErrorInterceptor extends Interceptor {
  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    final appError = AppError.fromDioError(err);
    handler.next(DioException(
      requestOptions: err.requestOptions,
      response: err.response,
      type: err.type,
      error: appError,
    ));
  }
}
```

### Testing Strategy
```dart
// Unit tests for all business logic
// Widget tests for all UI components  
// Integration tests for critical user flows

void main() {
  group('AuthRepository Tests', () {
    test('should login successfully with valid credentials', () async {
      // Test implementation
    });
    
    test('should handle login failure correctly', () async {
      // Test implementation
    });
  });
  
  group('StoryGeneration Tests', () {
    test('should generate story with valid input', () async {
      // Test implementation
    });
  });
}
```

### Performance Optimization
1. **Image Optimization**: Compress images before upload
2. **Caching**: Implement proper caching for API responses
3. **Lazy Loading**: Load content as needed
4. **State Management**: Optimize state updates and rebuilds
5. **Memory Management**: Proper disposal of controllers and listeners

### Security Considerations
1. **Token Storage**: Use flutter_secure_storage for session tokens
2. **API Security**: Implement proper request signing if needed
3. **Input Validation**: Validate all user inputs
4. **Error Messages**: Don't expose sensitive information in errors
5. **Biometric Auth**: Implement fingerprint/face unlock for app access

---

This PRD provides a comprehensive foundation for building the KarigorAI Flutter mobile application with all the features from the web application, properly structured API integration, and modern mobile UX patterns. 