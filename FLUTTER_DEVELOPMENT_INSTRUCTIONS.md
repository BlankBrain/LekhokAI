# KarigorAI Flutter App - Development Instructions for Cursor Agent

## 🚀 Project Setup and Initialization

### Step 1: Create Flutter Project
```bash
# Create new Flutter project
flutter create karigorai_mobile --platforms android,ios
cd karigorai_mobile

# Verify Flutter setup
flutter doctor
flutter pub get
```

### Step 2: Update pubspec.yaml
```yaml
name: karigorai_mobile
description: KarigorAI mobile application for AI-powered story generation
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: '>=3.1.0 <4.0.0'
  flutter: ">=3.13.0"

dependencies:
  flutter:
    sdk: flutter
  
  # State Management
  flutter_riverpod: ^2.4.9
  riverpod_annotation: ^2.3.3
  
  # HTTP Client
  dio: ^5.3.4
  retrofit: ^4.0.3
  json_annotation: ^4.8.1
  
  # Local Storage
  flutter_secure_storage: ^9.0.0
  shared_preferences: ^2.2.2
  sqflite: ^2.3.0
  
  # Navigation
  go_router: ^12.1.3
  
  # UI Components
  cupertino_icons: ^1.0.2
  google_fonts: ^6.1.0
  flutter_svg: ^2.0.9
  cached_network_image: ^3.3.0
  
  # Image Handling
  image_picker: ^1.0.4
  image_cropper: ^5.0.1
  
  # Utilities
  intl: ^0.18.1
  uuid: ^4.1.0
  share_plus: ^7.2.1
  url_launcher: ^6.2.1
  
  # Development
  flutter_launcher_icons: ^0.13.1

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^3.0.0
  
  # Code Generation
  build_runner: ^2.4.7
  retrofit_generator: ^8.0.4
  riverpod_generator: ^2.3.9
  json_serializable: ^6.7.1

flutter:
  uses-material-design: true
  assets:
    - assets/images/
    - assets/icons/
    - assets/fonts/
  fonts:
    - family: Inter
      fonts:
        - asset: assets/fonts/Inter-Regular.ttf
        - asset: assets/fonts/Inter-Bold.ttf
          weight: 700
```

### Step 3: Project Structure Setup
```bash
# Create the complete folder structure
mkdir -p lib/{core,features,shared}
mkdir -p lib/core/{api,constants,storage,utils,router}
mkdir -p lib/features/{auth,dashboard,story,character,history,profile,caption}
mkdir -p lib/shared/{widgets,models,providers,theme}

# Create subdirectories for each feature
for feature in auth dashboard story character history profile caption; do
  mkdir -p lib/features/$feature/{models,providers,repositories,screens,widgets}
done

# Create assets directories
mkdir -p assets/{images,icons,fonts}

# Create test directories
mkdir -p test/{unit,widget,integration}
```

## 📁 Detailed Folder Structure

```
lib/
├── main.dart                          # App entry point
├── app.dart                          # Root app widget
├── core/
│   ├── api/
│   │   ├── api_client.dart           # Dio HTTP client setup
│   │   ├── api_endpoints.dart        # API endpoint constants
│   │   ├── interceptors/
│   │   │   ├── auth_interceptor.dart # Authentication token handling
│   │   │   ├── error_interceptor.dart# Error response handling
│   │   │   └── logging_interceptor.dart # Request/response logging
│   │   └── models/
│   │       ├── api_response.dart     # Generic API response wrapper
│   │       └── api_error.dart        # Error handling models
│   ├── constants/
│   │   ├── app_constants.dart        # App-wide constants
│   │   ├── api_constants.dart        # API-related constants
│   │   ├── storage_keys.dart         # Local storage keys
│   │   └── app_strings.dart          # UI text constants
│   ├── router/
│   │   ├── app_router.dart           # GoRouter configuration
│   │   ├── route_names.dart          # Route name constants
│   │   └── route_guards.dart         # Authentication guards
│   ├── storage/
│   │   ├── secure_storage.dart       # Secure storage service
│   │   ├── local_storage.dart        # SharedPreferences wrapper
│   │   └── database/
│   │       ├── app_database.dart     # SQLite database setup
│   │       └── tables/               # Database table definitions
│   └── utils/
│       ├── validators.dart           # Input validation utilities
│       ├── formatters.dart           # Data formatting utilities
│       ├── helpers.dart              # Helper functions
│       ├── extensions.dart           # Dart extensions
│       └── logger.dart               # Logging utility
├── features/
│   ├── auth/
│   │   ├── models/
│   │   │   ├── user.dart            # User data model
│   │   │   ├── login_request.dart   # Login request model
│   │   │   ├── register_request.dart# Registration request model
│   │   │   └── auth_response.dart   # Authentication response model
│   │   ├── providers/
│   │   │   ├── auth_provider.dart   # Authentication state management
│   │   │   └── auth_notifier.dart   # Authentication business logic
│   │   ├── repositories/
│   │   │   └── auth_repository.dart # Authentication API calls
│   │   ├── screens/
│   │   │   ├── welcome_screen.dart  # Welcome/onboarding screen
│   │   │   ├── login_screen.dart    # Login screen
│   │   │   ├── register_screen.dart # Registration screen
│   │   │   └── forgot_password_screen.dart # Password reset
│   │   └── widgets/
│   │       ├── auth_form.dart       # Reusable auth form
│   │       ├── social_login_button.dart # Social login buttons
│   │       └── password_field.dart  # Password input with visibility toggle
│   ├── dashboard/
│   │   ├── models/
│   │   │   ├── dashboard_stats.dart # Dashboard statistics model
│   │   │   └── quick_action.dart    # Quick action model
│   │   ├── providers/
│   │   │   └── dashboard_provider.dart # Dashboard state management
│   │   ├── repositories/
│   │   │   └── dashboard_repository.dart # Dashboard data API
│   │   ├── screens/
│   │   │   └── dashboard_screen.dart # Main dashboard screen
│   │   └── widgets/
│   │       ├── stats_card.dart      # Statistics display card
│   │       ├── quick_actions.dart   # Quick action buttons
│   │       ├── recent_activity.dart # Recent activity feed
│   │       └── featured_characters.dart # Character carousel
│   ├── story/
│   │   ├── models/
│   │   │   ├── generate_request.dart# Story generation request
│   │   │   ├── generate_response.dart# Story generation response
│   │   │   └── story_metadata.dart  # Story metadata model
│   │   ├── providers/
│   │   │   └── story_provider.dart  # Story generation state
│   │   ├── repositories/
│   │   │   └── story_repository.dart# Story generation API
│   │   ├── screens/
│   │   │   ├── generate_story_screen.dart # Story generation interface
│   │   │   └── story_result_screen.dart # Generated story display
│   │   └── widgets/
│   │       ├── story_input.dart     # Story idea input widget
│   │       ├── character_selector.dart # Character selection dropdown
│   │       ├── story_display.dart   # Generated story display
│   │       └── generation_controls.dart # Generation settings
│   ├── character/
│   │   ├── models/
│   │   │   ├── character.dart       # Character model
│   │   │   ├── character_config.dart# Character configuration
│   │   │   └── character_stats.dart # Character usage statistics
│   │   ├── providers/
│   │   │   └── character_provider.dart # Character state management
│   │   ├── repositories/
│   │   │   └── character_repository.dart # Character API calls
│   │   ├── screens/
│   │   │   ├── characters_list_screen.dart # Character list view
│   │   │   ├── character_detail_screen.dart # Character details
│   │   │   └── edit_character_screen.dart # Add/edit character
│   │   └── widgets/
│   │       ├── character_card.dart  # Character display card
│   │       ├── character_grid.dart  # Character grid layout
│   │       ├── character_form.dart  # Character creation form
│   │       └── usage_stats.dart     # Character usage statistics
│   ├── caption/
│   │   ├── models/
│   │   │   ├── caption_request.dart # Caption generation request
│   │   │   ├── caption_response.dart# Caption generation response
│   │   │   └── caption_settings.dart # Caption generation settings
│   │   ├── providers/
│   │   │   └── caption_provider.dart# Caption generation state
│   │   ├── repositories/
│   │   │   └── caption_repository.dart # Caption API calls
│   │   ├── screens/
│   │   │   ├── caption_generation_screen.dart # Caption interface
│   │   │   └── caption_result_screen.dart # Caption result display
│   │   └── widgets/
│   │       ├── image_picker_widget.dart # Image selection widget
│   │       ├── caption_settings.dart # Caption generation settings
│   │       ├── format_selector.dart # Output format selection
│   │       └── tone_selector.dart   # Tone selection widget
│   ├── history/
│   │   ├── models/
│   │   │   ├── history_item.dart    # History item model
│   │   │   ├── history_response.dart# History API response
│   │   │   └── history_filter.dart  # History filtering options
│   │   ├── providers/
│   │   │   └── history_provider.dart# History state management
│   │   ├── repositories/
│   │   │   └── history_repository.dart # History API calls
│   │   ├── screens/
│   │   │   ├── history_list_screen.dart # History list view
│   │   │   └── story_detail_screen.dart # Individual story details
│   │   └── widgets/
│   │       ├── history_card.dart    # History item card
│   │       ├── history_filters.dart # Filter controls
│   │       ├── search_bar.dart      # Search functionality
│   │       └── favorite_button.dart # Favorite toggle button
│   └── profile/
│       ├── models/
│       │   ├── profile_data.dart    # User profile model
│       │   └── app_settings.dart    # App settings model
│       ├── providers/
│       │   └── profile_provider.dart# Profile state management
│       ├── repositories/
│       │   └── profile_repository.dart # Profile API calls
│       ├── screens/
│       │   ├── profile_screen.dart  # User profile screen
│       │   └── settings_screen.dart # App settings screen
│       └── widgets/
│           ├── profile_avatar.dart  # User avatar widget
│           ├── profile_info.dart    # Profile information display
│           ├── settings_tile.dart   # Settings list item
│           └── logout_button.dart   # Logout functionality
└── shared/
    ├── models/
    │   ├── base_model.dart          # Base model class
    │   ├── api_response.dart        # Generic API response
    │   └── pagination.dart          # Pagination model
    ├── providers/
    │   ├── app_state_provider.dart  # Global app state
    │   └── connectivity_provider.dart # Network connectivity
    ├── theme/
    │   ├── app_theme.dart           # Material theme configuration
    │   ├── colors.dart              # Color palette
    │   ├── typography.dart          # Text styles
    │   └── dimensions.dart          # Spacing and sizing
    └── widgets/
        ├── common/
        │   ├── app_button.dart      # Reusable button component
        │   ├── app_text_field.dart  # Reusable text field
        │   ├── loading_indicator.dart # Loading spinner
        │   ├── error_widget.dart    # Error display widget
        │   └── empty_state.dart     # Empty state widget
        ├── navigation/
        │   ├── bottom_nav_bar.dart  # Bottom navigation
        │   └── app_drawer.dart      # Navigation drawer
        └── layout/
            ├── page_wrapper.dart    # Common page layout
            ├── section_header.dart  # Section title widget
            └── divider_line.dart    # Custom dividers
```

## 🔧 Implementation Steps

### Step 1: Core Infrastructure Setup

#### 1.1 Create API Client (lib/core/api/api_client.dart)
```dart
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:karigorai_mobile/core/constants/api_constants.dart';

class ApiClient {
  static final ApiClient _instance = ApiClient._internal();
  factory ApiClient() => _instance;
  ApiClient._internal();

  late Dio _dio;
  final _secureStorage = const FlutterSecureStorage();

  void initialize() {
    _dio = Dio(BaseOptions(
      baseUrl: ApiConstants.baseUrl,
      connectTimeout: const Duration(seconds: 30),
      receiveTimeout: const Duration(seconds: 30),
      sendTimeout: const Duration(seconds: 30),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ));

    _setupInterceptors();
  }

  void _setupInterceptors() {
    // Add auth interceptor
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _secureStorage.read(key: 'session_token');
          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
            options.headers['X-Session-Token'] = token;
          }
          handler.next(options);
        },
        onError: (error, handler) async {
          if (error.response?.statusCode == 401) {
            await _secureStorage.delete(key: 'session_token');
            // Navigate to login
          }
          handler.next(error);
        },
      ),
    );

    // Add logging interceptor in debug mode
    if (kDebugMode) {
      _dio.interceptors.add(LogInterceptor(
        requestBody: true,
        responseBody: true,
        requestHeader: true,
        responseHeader: false,
      ));
    }
  }

  Dio get dio => _dio;
}
```

#### 1.2 Create Constants (lib/core/constants/api_constants.dart)
```dart
class ApiConstants {
  static const String baseUrl = 'http://localhost:8000'; // Development
  // static const String baseUrl = 'https://api.karigorai.com'; // Production
  
  static const String apiVersion = '/api/v1';
  
  // Authentication endpoints
  static const String register = '/auth/register';
  static const String login = '/auth/login';
  static const String logout = '/auth/logout';
  static const String profile = '/auth/profile';
  
  // Story generation endpoints
  static const String generateStory = '$apiVersion/generate';
  static const String characters = '/characters';
  
  // Caption generation
  static const String generateCaption = '/generate-caption';
  
  // History endpoints
  static const String history = '/history';
  
  // System endpoints
  static const String health = '$apiVersion/health';
  static const String status = '$apiVersion/status';
}

class StorageKeys {
  static const String sessionToken = 'session_token';
  static const String userId = 'user_id';
  static const String userProfile = 'user_profile';
  static const String appSettings = 'app_settings';
}

class AppStrings {
  static const String appName = 'KarigorAI';
  static const String tagline = 'AI-Powered Storytelling';
  
  // Error messages
  static const String networkError = 'Please check your internet connection';
  static const String serverError = 'Server error. Please try again later';
  static const String authError = 'Please log in to continue';
  
  // Success messages
  static const String loginSuccess = 'Login successful';
  static const String storyGenerated = 'Story generated successfully';
  static const String captionGenerated = 'Caption generated successfully';
}
```

#### 1.3 Create Router (lib/core/router/app_router.dart)
```dart
import 'package:go_router/go_router.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:karigorai_mobile/features/auth/providers/auth_provider.dart';
import 'package:karigorai_mobile/features/auth/screens/welcome_screen.dart';
import 'package:karigorai_mobile/features/auth/screens/login_screen.dart';
import 'package:karigorai_mobile/features/dashboard/screens/dashboard_screen.dart';
// Import other screens...

final routerProvider = Provider<GoRouter>((ref) {
  final authState = ref.watch(authProvider);
  
  return GoRouter(
    initialLocation: '/welcome',
    redirect: (context, state) {
      final isAuthenticated = authState.isAuthenticated;
      final isOnAuthPages = state.location.startsWith('/auth') || 
                           state.location == '/welcome';
      
      if (!isAuthenticated && !isOnAuthPages) {
        return '/welcome';
      }
      
      if (isAuthenticated && isOnAuthPages) {
        return '/dashboard';
      }
      
      return null;
    },
    routes: [
      GoRoute(
        path: '/welcome',
        builder: (context, state) => const WelcomeScreen(),
      ),
      GoRoute(
        path: '/auth/login',
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: '/auth/register',
        builder: (context, state) => const RegisterScreen(),
      ),
      ShellRoute(
        builder: (context, state, child) => MainNavigationWrapper(child: child),
        routes: [
          GoRoute(
            path: '/dashboard',
            builder: (context, state) => const DashboardScreen(),
          ),
          GoRoute(
            path: '/generate',
            builder: (context, state) => const GenerateStoryScreen(),
          ),
          GoRoute(
            path: '/characters',
            builder: (context, state) => const CharactersListScreen(),
          ),
          GoRoute(
            path: '/history',
            builder: (context, state) => const HistoryListScreen(),
          ),
          GoRoute(
            path: '/profile',
            builder: (context, state) => const ProfileScreen(),
          ),
        ],
      ),
    ],
  );
});
```

### Step 2: Authentication Implementation

#### 2.1 Create User Model (lib/features/auth/models/user.dart)
```dart
import 'package:json_annotation/json_annotation.dart';

part 'user.g.dart';

@JsonSerializable()
class User {
  final int id;
  final String email;
  @JsonKey(name: 'first_name')
  final String firstName;
  @JsonKey(name: 'last_name')
  final String lastName;
  final String? username;
  @JsonKey(name: 'full_name')
  final String? fullName;
  final String role;
  @JsonKey(name: 'organization_id')
  final int? organizationId;
  @JsonKey(name: 'organization_name')
  final String? organizationName;
  @JsonKey(name: 'is_email_verified')
  final bool isEmailVerified;
  @JsonKey(name: 'is_active')
  final bool isActive;
  @JsonKey(name: 'created_at')
  final String? createdAt;
  @JsonKey(name: 'last_login')
  final String? lastLogin;

  User({
    required this.id,
    required this.email,
    required this.firstName,
    required this.lastName,
    this.username,
    this.fullName,
    required this.role,
    this.organizationId,
    this.organizationName,
    required this.isEmailVerified,
    required this.isActive,
    this.createdAt,
    this.lastLogin,
  });

  factory User.fromJson(Map<String, dynamic> json) => _$UserFromJson(json);
  Map<String, dynamic> toJson() => _$UserToJson(this);

  String get displayName => fullName ?? '$firstName $lastName';
}
```

#### 2.2 Create Auth Provider (lib/features/auth/providers/auth_provider.dart)
```dart
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:karigorai_mobile/features/auth/models/user.dart';
import 'package:karigorai_mobile/features/auth/repositories/auth_repository.dart';

// Provider instances
final authRepositoryProvider = Provider<AuthRepository>((ref) {
  return AuthRepository();
});

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier(ref.read(authRepositoryProvider));
});

// Auth state model
class AuthState {
  final bool isAuthenticated;
  final bool isLoading;
  final User? user;
  final String? error;

  AuthState({
    required this.isAuthenticated,
    required this.isLoading,
    this.user,
    this.error,
  });

  AuthState copyWith({
    bool? isAuthenticated,
    bool? isLoading,
    User? user,
    String? error,
  }) {
    return AuthState(
      isAuthenticated: isAuthenticated ?? this.isAuthenticated,
      isLoading: isLoading ?? this.isLoading,
      user: user ?? this.user,
      error: error,
    );
  }
}

// Auth notifier (business logic)
class AuthNotifier extends StateNotifier<AuthState> {
  final AuthRepository _authRepository;

  AuthNotifier(this._authRepository) : super(AuthState(
    isAuthenticated: false,
    isLoading: true,
  )) {
    _checkAuthStatus();
  }

  Future<void> _checkAuthStatus() async {
    try {
      final isAuthenticated = await _authRepository.isAuthenticated();
      if (isAuthenticated) {
        final user = await _authRepository.getCurrentUser();
        state = state.copyWith(
          isAuthenticated: true,
          isLoading: false,
          user: user,
        );
      } else {
        state = state.copyWith(
          isAuthenticated: false,
          isLoading: false,
        );
      }
    } catch (e) {
      state = state.copyWith(
        isAuthenticated: false,
        isLoading: false,
        error: e.toString(),
      );
    }
  }

  Future<void> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);
    
    try {
      final response = await _authRepository.login(email, password);
      state = state.copyWith(
        isAuthenticated: true,
        isLoading: false,
        user: response.user,
      );
    } catch (e) {
      state = state.copyWith(
        isAuthenticated: false,
        isLoading: false,
        error: e.toString(),
      );
      rethrow;
    }
  }

  Future<void> register({
    required String email,
    required String password,
    required String username,
    required String fullName,
    String? organizationName,
  }) async {
    state = state.copyWith(isLoading: true, error: null);
    
    try {
      await _authRepository.register(
        email: email,
        password: password,
        username: username,
        fullName: fullName,
        organizationName: organizationName,
      );
      
      state = state.copyWith(isLoading: false);
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: e.toString(),
      );
      rethrow;
    }
  }

  Future<void> logout() async {
    try {
      await _authRepository.logout();
    } finally {
      state = AuthState(
        isAuthenticated: false,
        isLoading: false,
      );
    }
  }

  void clearError() {
    state = state.copyWith(error: null);
  }
}
```

### Step 3: Story Generation Implementation

#### 3.1 Create Story Models (lib/features/story/models/)
```dart
// generate_request.dart
@JsonSerializable()
class GenerateStoryRequest {
  @JsonKey(name: 'storyIdea')
  final String storyIdea;
  final String? character;

  GenerateStoryRequest({
    required this.storyIdea,
    this.character,
  });

  factory GenerateStoryRequest.fromJson(Map<String, dynamic> json) => 
      _$GenerateStoryRequestFromJson(json);
  Map<String, dynamic> toJson() => _$GenerateStoryRequestToJson(this);
}

// generate_response.dart
@JsonSerializable()
class GenerateStoryResponse {
  final String story;
  @JsonKey(name: 'imagePrompt')
  final String imagePrompt;
  @JsonKey(name: 'modelName')
  final String modelName;
  @JsonKey(name: 'inputTokens')
  final int inputTokens;
  @JsonKey(name: 'outputTokens')
  final int outputTokens;

  GenerateStoryResponse({
    required this.story,
    required this.imagePrompt,
    required this.modelName,
    required this.inputTokens,
    required this.outputTokens,
  });

  factory GenerateStoryResponse.fromJson(Map<String, dynamic> json) => 
      _$GenerateStoryResponseFromJson(json);
  Map<String, dynamic> toJson() => _$GenerateStoryResponseToJson(this);
}
```

#### 3.2 Create Story Repository (lib/features/story/repositories/story_repository.dart)
```dart
import 'package:karigorai_mobile/core/api/api_client.dart';
import 'package:karigorai_mobile/core/constants/api_constants.dart';
import 'package:karigorai_mobile/features/story/models/generate_request.dart';
import 'package:karigorai_mobile/features/story/models/generate_response.dart';
import 'package:karigorai_mobile/features/character/models/character.dart';

class StoryRepository {
  final ApiClient _apiClient = ApiClient();

  Future<GenerateStoryResponse> generateStory(GenerateStoryRequest request) async {
    try {
      final response = await _apiClient.dio.post(
        ApiConstants.generateStory,
        data: request.toJson(),
      );
      return GenerateStoryResponse.fromJson(response.data);
    } catch (e) {
      throw _handleError(e);
    }
  }

  Future<List<Character>> getCharacters() async {
    try {
      final response = await _apiClient.dio.get(ApiConstants.characters);
      final List<dynamic> charactersData = response.data['characters'];
      return charactersData.map((json) => Character.fromJson(json)).toList();
    } catch (e) {
      throw _handleError(e);
    }
  }

  Exception _handleError(dynamic error) {
    // Implement error handling logic
    if (error is DioException) {
      switch (error.response?.statusCode) {
        case 400:
          return Exception('Invalid story request');
        case 401:
          return Exception('Please log in to generate stories');
        case 503:
          return Exception('Story generation service unavailable');
        default:
          return Exception('Failed to generate story');
      }
    }
    return Exception('Network error');
  }
}
```

### Step 4: Main App Setup

#### 4.1 Create App Entry Point (lib/main.dart)
```dart
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:karigorai_mobile/app.dart';
import 'package:karigorai_mobile/core/api/api_client.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize API client
  ApiClient().initialize();
  
  runApp(
    const ProviderScope(
      child: KarigorAIApp(),
    ),
  );
}
```

#### 4.2 Create App Widget (lib/app.dart)
```dart
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:karigorai_mobile/core/router/app_router.dart';
import 'package:karigorai_mobile/shared/theme/app_theme.dart';

class KarigorAIApp extends ConsumerWidget {
  const KarigorAIApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);
    
    return MaterialApp.router(
      title: 'KarigorAI',
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: ThemeMode.system,
      routerConfig: router,
      debugShowCheckedModeBanner: false,
    );
  }
}
```

## 🧪 Testing Strategy

### Unit Tests Structure
```dart
// test/unit/auth/auth_repository_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:mockito/mockito.dart';
import 'package:karigorai_mobile/features/auth/repositories/auth_repository.dart';

void main() {
  group('AuthRepository', () {
    late AuthRepository authRepository;
    
    setUp(() {
      authRepository = AuthRepository();
    });
    
    test('should login successfully with valid credentials', () async {
      // Test implementation
    });
    
    test('should throw exception for invalid credentials', () async {
      // Test implementation
    });
  });
}
```

### Widget Tests
```dart
// test/widget/auth/login_screen_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:karigorai_mobile/features/auth/screens/login_screen.dart';

void main() {
  testWidgets('Login screen shows email and password fields', (tester) async {
    await tester.pumpWidget(
      const ProviderScope(
        child: MaterialApp(
          home: LoginScreen(),
        ),
      ),
    );
    
    expect(find.byType(TextFormField), findsNWidgets(2));
    expect(find.text('Email'), findsOneWidget);
    expect(find.text('Password'), findsOneWidget);
  });
}
```

### Integration Tests
```dart
// test/integration/story_generation_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:karigorai_mobile/main.dart' as app;

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  
  group('Story Generation Flow', () {
    testWidgets('should generate story end-to-end', (tester) async {
      app.main();
      await tester.pumpAndSettle();
      
      // Navigate to story generation
      await tester.tap(find.text('Generate'));
      await tester.pumpAndSettle();
      
      // Enter story idea
      await tester.enterText(
        find.byType(TextField).first,
        'A brave cat saves a village',
      );
      
      // Tap generate button
      await tester.tap(find.text('Generate Story'));
      await tester.pumpAndSettle();
      
      // Verify story is generated
      expect(find.text('Generated Story'), findsOneWidget);
    });
  });
}
```

## 🚀 Build and Deployment

### Android Build Configuration
```bash
# Generate app icons
flutter pub run flutter_launcher_icons:main

# Build APK for testing
flutter build apk --debug

# Build AAB for Play Store
flutter build appbundle --release
```

### iOS Build Configuration
```bash
# Generate iOS icons
flutter pub run flutter_launcher_icons:main

# Build for iOS Simulator
flutter build ios --simulator

# Build for App Store
flutter build ios --release
```

### Environment Configuration
```dart
// lib/core/config/environment.dart
enum Environment { development, staging, production }

class EnvironmentConfig {
  static const Environment currentEnvironment = Environment.development;
  
  static String get apiBaseUrl {
    switch (currentEnvironment) {
      case Environment.development:
        return 'http://localhost:8000';
      case Environment.staging:
        return 'https://staging-api.karigorai.com';
      case Environment.production:
        return 'https://api.karigorai.com';
    }
  }
  
  static bool get enableLogging => currentEnvironment != Environment.production;
}
```

## 📋 Implementation Checklist

### Phase 1: Core Setup (Week 1)
- [ ] ✅ Project initialization and dependencies
- [ ] ✅ Folder structure creation
- [ ] ✅ API client setup with Dio
- [ ] ✅ Authentication system implementation
- [ ] ✅ Router configuration with GoRouter
- [ ] ✅ Theme and design system setup
- [ ] ✅ Error handling framework

### Phase 2: Authentication (Week 2)
- [ ] ✅ Login/Register screens
- [ ] ✅ Form validation
- [ ] ✅ Secure token storage
- [ ] ✅ Session management
- [ ] ✅ Authentication guards
- [ ] ✅ Error states and loading indicators

### Phase 3: Story Generation (Week 3-4)
- [ ] ✅ Story generation interface
- [ ] ✅ Character selection
- [ ] ✅ API integration for story generation
- [ ] ✅ Result display and sharing
- [ ] ✅ Loading states and error handling

### Phase 4: Image Caption Generation (Week 5)
- [ ] ✅ Image picker implementation
- [ ] ✅ Caption settings interface
- [ ] ✅ Multipart file upload
- [ ] ✅ Caption result display

### Phase 5: Character Management (Week 6)
- [ ] ✅ Character list view
- [ ] ✅ Character detail screens
- [ ] ✅ Character creation/editing
- [ ] ✅ Usage statistics display

### Phase 6: History Management (Week 7)
- [ ] ✅ History list with pagination
- [ ] ✅ Search and filter functionality
- [ ] ✅ Favorite management
- [ ] ✅ Story detail view

### Phase 7: Polish and Testing (Week 8)
- [ ] ✅ UI/UX refinement
- [ ] ✅ Performance optimization
- [ ] ✅ Comprehensive testing
- [ ] ✅ Error boundary implementation
- [ ] ✅ Accessibility improvements
- [ ] ✅ Final QA and bug fixes

This comprehensive guide provides everything needed to build the KarigorAI Flutter mobile application with proper architecture, error handling, and user experience. 