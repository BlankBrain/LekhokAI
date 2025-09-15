# KarigorAI Flutter App - API Integration Guide

## 🔗 API Configuration

### Base URLs and Endpoints
```dart
class ApiEndpoints {
  // Base Configuration
  static const String productionUrl = 'https://api.karigorai.com';
  static const String developmentUrl = 'http://localhost:8000';
  static const String apiVersion = '/api/v1';
  
  // Authentication Endpoints
  static const String register = '/auth/register';
  static const String login = '/auth/login';
  static const String logout = '/auth/logout';
  static const String profile = '/auth/profile';
  static const String forgotPassword = '/auth/forgot-password';
  static const String resetPassword = '/auth/reset-password';
  
  // Story Generation Endpoints
  static const String generateStory = '/api/v1/generate';
  static const String generateImage = '/generate-image';
  
  // Caption Generation
  static const String generateCaption = '/generate-caption';
  
  // Character Management
  static const String characters = '/characters';
  static const String characterById = '/characters/{id}';
  
  // History Management
  static const String history = '/history';
  static const String historyById = '/history/{id}';
  static const String toggleFavorite = '/history/{id}/favourite';
  
  // System Health
  static const String health = '/api/v1/health';
  static const String status = '/api/v1/status';
}
```

### HTTP Client Setup with Dio
```dart
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class ApiClient {
  late Dio _dio;
  final FlutterSecureStorage _secureStorage = const FlutterSecureStorage();
  
  ApiClient() {
    _dio = Dio(BaseOptions(
      baseUrl: ApiEndpoints.developmentUrl, // Change for production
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
    // Request Interceptor - Add authentication token
    _dio.interceptors.add(InterceptorsWrapper(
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
          // Token expired, clear stored token
          await _secureStorage.delete(key: 'session_token');
          // Navigate to login screen
        }
        handler.next(error);
      },
    ));
    
    // Logging Interceptor (only in debug mode)
    if (kDebugMode) {
      _dio.interceptors.add(LogInterceptor(
        requestBody: true,
        responseBody: true,
        requestHeader: true,
        responseHeader: false,
      ));
    }
  }
  
  // Generic HTTP methods
  Future<Response> get(String path, {Map<String, dynamic>? queryParameters}) {
    return _dio.get(path, queryParameters: queryParameters);
  }
  
  Future<Response> post(String path, {dynamic data}) {
    return _dio.post(path, data: data);
  }
  
  Future<Response> put(String path, {dynamic data}) {
    return _dio.put(path, data: data);
  }
  
  Future<Response> delete(String path) {
    return _dio.delete(path);
  }
  
  // Multipart form data for file uploads
  Future<Response> postMultipart(String path, FormData formData) {
    return _dio.post(path, data: formData);
  }
}
```

## 🔐 Authentication Implementation

### Data Models
```dart
// User Registration Model
class RegisterRequest {
  final String email;
  final String password;
  final String username;
  final String fullName;
  final String? organizationName;
  final bool privacyPolicyAccepted;
  final bool termsOfServiceAccepted;

  RegisterRequest({
    required this.email,
    required this.password,
    required this.username,
    required this.fullName,
    this.organizationName,
    this.privacyPolicyAccepted = true,
    this.termsOfServiceAccepted = true,
  });

  Map<String, dynamic> toJson() => {
    'email': email,
    'password': password,
    'username': username,
    'full_name': fullName,
    'organization_name': organizationName,
    'privacy_policy_accepted': privacyPolicyAccepted,
    'terms_of_service_accepted': termsOfServiceAccepted,
  };
}

// User Login Model
class LoginRequest {
  final String email;
  final String password;

  LoginRequest({required this.email, required this.password});

  Map<String, dynamic> toJson() => {
    'email': email,
    'password': password,
  };
}

// User Model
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
  final String? createdAt;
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

  factory User.fromJson(Map<String, dynamic> json) => User(
    id: json['id'],
    email: json['email'],
    firstName: json['first_name'],
    lastName: json['last_name'],
    username: json['username'],
    fullName: json['full_name'],
    role: json['role'],
    organizationId: json['organization_id'],
    organizationName: json['organization_name'],
    isEmailVerified: json['is_email_verified'],
    isActive: json['is_active'],
    createdAt: json['created_at'],
    lastLogin: json['last_login'],
  );
}

// Authentication Response Models
class LoginResponse {
  final String message;
  final User user;
  final String sessionToken;

  LoginResponse({
    required this.message,
    required this.user,
    required this.sessionToken,
  });

  factory LoginResponse.fromJson(Map<String, dynamic> json) => LoginResponse(
    message: json['message'],
    user: User.fromJson(json['user']),
    sessionToken: json['session_token'],
  );
}

class RegisterResponse {
  final String message;
  final int? userId;
  final bool? emailSent;
  final String? action;

  RegisterResponse({
    required this.message,
    this.userId,
    this.emailSent,
    this.action,
  });

  factory RegisterResponse.fromJson(Map<String, dynamic> json) => RegisterResponse(
    message: json['message'],
    userId: json['user_id'],
    emailSent: json['email_sent'],
    action: json['action'],
  );
}
```

### Authentication Repository
```dart
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class AuthRepository {
  final ApiClient _apiClient;
  final FlutterSecureStorage _secureStorage;

  AuthRepository(this._apiClient) : _secureStorage = const FlutterSecureStorage();

  // Register new user
  Future<RegisterResponse> register(RegisterRequest request) async {
    try {
      final response = await _apiClient.post(
        ApiEndpoints.register,
        data: request.toJson(),
      );
      return RegisterResponse.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  // Login user
  Future<LoginResponse> login(LoginRequest request) async {
    try {
      final response = await _apiClient.post(
        ApiEndpoints.login,
        data: request.toJson(),
      );
      
      final loginResponse = LoginResponse.fromJson(response.data);
      
      // Store session token securely
      await _secureStorage.write(
        key: 'session_token',
        value: loginResponse.sessionToken,
      );
      
      return loginResponse;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  // Get current user profile
  Future<User> getProfile() async {
    try {
      final response = await _apiClient.get(ApiEndpoints.profile);
      return User.fromJson(response.data['user']);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  // Logout
  Future<void> logout() async {
    try {
      await _apiClient.post(ApiEndpoints.logout);
    } catch (e) {
      // Continue with logout even if API call fails
      print('Logout API call failed: $e');
    } finally {
      // Always clear stored token
      await _secureStorage.delete(key: 'session_token');
    }
  }

  // Check if user is authenticated
  Future<bool> isAuthenticated() async {
    final token = await _secureStorage.read(key: 'session_token');
    return token != null;
  }

  // Get stored session token
  Future<String?> getSessionToken() async {
    return await _secureStorage.read(key: 'session_token');
  }

  // Error handling
  AppError _handleError(DioException e) {
    if (e.response != null) {
      final statusCode = e.response!.statusCode;
      final data = e.response!.data;
      
      switch (statusCode) {
        case 400:
          return AppError(
            message: data['detail'] ?? 'Invalid request',
            type: ErrorType.validation,
          );
        case 401:
          return AppError(
            message: 'Invalid credentials',
            type: ErrorType.authentication,
          );
        case 409:
          return AppError(
            message: data['detail'] ?? 'User already exists',
            type: ErrorType.conflict,
          );
        case 500:
          return AppError(
            message: 'Server error. Please try again later.',
            type: ErrorType.server,
          );
        default:
          return AppError(
            message: data['detail'] ?? 'Unknown error occurred',
            type: ErrorType.unknown,
          );
      }
    } else {
      return AppError(
        message: 'Network error. Please check your connection.',
        type: ErrorType.network,
      );
    }
  }
}
```

## ✍️ Story Generation Implementation

### Story Models
```dart
// Story Generation Request
class GenerateStoryRequest {
  final String storyIdea;
  final String? character;

  GenerateStoryRequest({
    required this.storyIdea,
    this.character,
  });

  Map<String, dynamic> toJson() => {
    'storyIdea': storyIdea,
    if (character != null) 'character': character,
  };
}

// Story Generation Response
class GenerateStoryResponse {
  final String story;
  final String imagePrompt;
  final String modelName;
  final int inputTokens;
  final int outputTokens;

  GenerateStoryResponse({
    required this.story,
    required this.imagePrompt,
    required this.modelName,
    required this.inputTokens,
    required this.outputTokens,
  });

  factory GenerateStoryResponse.fromJson(Map<String, dynamic> json) => GenerateStoryResponse(
    story: json['story'],
    imagePrompt: json['imagePrompt'],
    modelName: json['modelName'],
    inputTokens: json['inputTokens'],
    outputTokens: json['outputTokens'],
  );
}

// Character Model
class Character {
  final String id;
  final String name;
  final String createdAt;
  final int? createdBy;
  final int usageCount;
  final String? lastUsed;

  Character({
    required this.id,
    required this.name,
    required this.createdAt,
    this.createdBy,
    required this.usageCount,
    this.lastUsed,
  });

  factory Character.fromJson(Map<String, dynamic> json) => Character(
    id: json['id'],
    name: json['name'],
    createdAt: json['created_at'],
    createdBy: json['created_by'],
    usageCount: json['usage_count'],
    lastUsed: json['last_used'],
  );
}
```

### Story Repository
```dart
class StoryRepository {
  final ApiClient _apiClient;

  StoryRepository(this._apiClient);

  // Generate story
  Future<GenerateStoryResponse> generateStory(GenerateStoryRequest request) async {
    try {
      final response = await _apiClient.post(
        ApiEndpoints.generateStory,
        data: request.toJson(),
      );
      return GenerateStoryResponse.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleStoryError(e);
    }
  }

  // Get available characters
  Future<List<Character>> getCharacters() async {
    try {
      final response = await _apiClient.get(ApiEndpoints.characters);
      final List<dynamic> charactersData = response.data['characters'];
      return charactersData.map((json) => Character.fromJson(json)).toList();
    } on DioException catch (e) {
      throw _handleStoryError(e);
    }
  }

  // Load specific character
  Future<bool> loadCharacter(String characterId) async {
    try {
      final response = await _apiClient.post(
        '/load_character',
        data: {'character': characterId},
      );
      return response.data['success'] ?? false;
    } on DioException catch (e) {
      throw _handleStoryError(e);
    }
  }

  AppError _handleStoryError(DioException e) {
    if (e.response != null) {
      final statusCode = e.response!.statusCode;
      final data = e.response!.data;
      
      switch (statusCode) {
        case 400:
          return AppError(
            message: data['detail'] ?? 'Invalid story request',
            type: ErrorType.validation,
          );
        case 401:
          return AppError(
            message: 'Please log in to generate stories',
            type: ErrorType.authentication,
          );
        case 403:
          return AppError(
            message: 'You don\'t have permission to generate stories',
            type: ErrorType.permission,
          );
        case 503:
          return AppError(
            message: 'Story generation service is temporarily unavailable',
            type: ErrorType.service,
          );
        default:
          return AppError(
            message: 'Failed to generate story. Please try again.',
            type: ErrorType.unknown,
          );
      }
    } else {
      return AppError(
        message: 'Network error. Please check your connection.',
        type: ErrorType.network,
      );
    }
  }
}
```

## 🖼️ Image Caption Generation

### Caption Models
```dart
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

  GenerateCaptionRequest({
    required this.image,
    required this.characterId,
    required this.outputFormat,
    required this.tone,
    required this.length,
    this.temperature,
    this.topP,
    this.topK,
    this.exampleText,
  });

  Future<FormData> toFormData() async {
    final formData = FormData();
    
    // Add image file
    formData.files.add(MapEntry(
      'image',
      await MultipartFile.fromFile(
        image.path,
        filename: 'image.${image.path.split('.').last}',
      ),
    ));
    
    // Add other fields
    formData.fields.addAll([
      MapEntry('character_id', characterId),
      MapEntry('output_format', outputFormat),
      MapEntry('tone', tone),
      MapEntry('length', length.toString()),
      if (temperature != null) MapEntry('temperature', temperature.toString()),
      if (topP != null) MapEntry('top_p', topP.toString()),
      if (topK != null) MapEntry('top_k', topK.toString()),
    ]);
    
    // Add example text file if provided
    if (exampleText != null) {
      formData.files.add(MapEntry(
        'example_text',
        await MultipartFile.fromFile(
          exampleText!.path,
          filename: 'example.txt',
        ),
      ));
    }
    
    return formData;
  }
}

class GenerateCaptionResponse {
  final bool success;
  final String caption;
  final CaptionMetadata metadata;

  GenerateCaptionResponse({
    required this.success,
    required this.caption,
    required this.metadata,
  });

  factory GenerateCaptionResponse.fromJson(Map<String, dynamic> json) => GenerateCaptionResponse(
    success: json['success'],
    caption: json['caption'],
    metadata: CaptionMetadata.fromJson(json['metadata']),
  );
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

  CaptionMetadata({
    required this.character,
    required this.outputFormat,
    required this.tone,
    required this.length,
    required this.modelUsed,
    required this.inputTokens,
    required this.outputTokens,
    required this.generationTimeMs,
    required this.hasExample,
  });

  factory CaptionMetadata.fromJson(Map<String, dynamic> json) => CaptionMetadata(
    character: json['character'],
    outputFormat: json['output_format'],
    tone: json['tone'],
    length: json['length'],
    modelUsed: json['model_used'],
    inputTokens: json['input_tokens'],
    outputTokens: json['output_tokens'],
    generationTimeMs: json['generation_time_ms'].toDouble(),
    hasExample: json['has_example'],
  );
}
```

### Caption Repository
```dart
class CaptionRepository {
  final ApiClient _apiClient;

  CaptionRepository(this._apiClient);

  Future<GenerateCaptionResponse> generateCaption(GenerateCaptionRequest request) async {
    try {
      final formData = await request.toFormData();
      final response = await _apiClient.postMultipart(
        ApiEndpoints.generateCaption,
        formData,
      );
      return GenerateCaptionResponse.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleCaptionError(e);
    }
  }

  AppError _handleCaptionError(DioException e) {
    if (e.response != null) {
      final statusCode = e.response!.statusCode;
      final data = e.response!.data;
      
      switch (statusCode) {
        case 400:
          return AppError(
            message: data['detail'] ?? 'Invalid image or parameters',
            type: ErrorType.validation,
          );
        case 401:
          return AppError(
            message: 'Please log in to generate captions',
            type: ErrorType.authentication,
          );
        case 413:
          return AppError(
            message: 'Image file is too large',
            type: ErrorType.validation,
          );
        default:
          return AppError(
            message: 'Failed to generate caption. Please try again.',
            type: ErrorType.unknown,
          );
      }
    } else {
      return AppError(
        message: 'Network error. Please check your connection.',
        type: ErrorType.network,
      );
    }
  }
}
```

## 📚 History Management

### History Models
```dart
class HistoryItem {
  final int id;
  final String timestamp;
  final String storyPrompt;
  final String? character;
  final String story;
  final String? imagePrompt;
  final bool isFavourite;
  final String? modelName;
  final int? inputTokens;
  final int? outputTokens;

  HistoryItem({
    required this.id,
    required this.timestamp,
    required this.storyPrompt,
    this.character,
    required this.story,
    this.imagePrompt,
    required this.isFavourite,
    this.modelName,
    this.inputTokens,
    this.outputTokens,
  });

  factory HistoryItem.fromJson(Map<String, dynamic> json) => HistoryItem(
    id: json['id'],
    timestamp: json['timestamp'],
    storyPrompt: json['story_prompt'] ?? json['storyPrompt'] ?? '',
    character: json['character'],
    story: json['story'],
    imagePrompt: json['image_prompt'] ?? json['imagePrompt'],
    isFavourite: json['favourite'] ?? json['isFavourite'] ?? false,
    modelName: json['model_name'] ?? json['modelName'],
    inputTokens: json['input_tokens'] ?? json['inputTokens'],
    outputTokens: json['output_tokens'] ?? json['outputTokens'],
  );
}

class HistoryResponse {
  final List<HistoryItem> history;
  final int totalCount;
  final int currentPage;
  final int totalPages;

  HistoryResponse({
    required this.history,
    required this.totalCount,
    required this.currentPage,
    required this.totalPages,
  });

  factory HistoryResponse.fromJson(Map<String, dynamic> json) {
    final List<dynamic> historyData = json['history'] ?? [];
    return HistoryResponse(
      history: historyData.map((item) => HistoryItem.fromJson(item)).toList(),
      totalCount: json['total_count'] ?? historyData.length,
      currentPage: json['current_page'] ?? 1,
      totalPages: json['total_pages'] ?? 1,
    );
  }
}
```

### History Repository
```dart
class HistoryRepository {
  final ApiClient _apiClient;

  HistoryRepository(this._apiClient);

  Future<HistoryResponse> getHistory({
    int page = 1,
    int limit = 20,
    String? sort,
    bool? favouritesOnly,
    String? search,
  }) async {
    try {
      final queryParams = <String, dynamic>{
        'page': page,
        'limit': limit,
        if (sort != null) 'sort': sort,
        if (favouritesOnly != null) 'favourites_only': favouritesOnly,
        if (search != null) 'search': search,
      };

      final response = await _apiClient.get(
        ApiEndpoints.history,
        queryParameters: queryParams,
      );
      
      return HistoryResponse.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleHistoryError(e);
    }
  }

  Future<bool> toggleFavorite(int historyId) async {
    try {
      final response = await _apiClient.post(
        ApiEndpoints.toggleFavorite.replaceAll('{id}', historyId.toString()),
      );
      return response.data['success'] ?? false;
    } on DioException catch (e) {
      throw _handleHistoryError(e);
    }
  }

  Future<bool> deleteHistoryItem(int historyId) async {
    try {
      final response = await _apiClient.delete(
        ApiEndpoints.historyById.replaceAll('{id}', historyId.toString()),
      );
      return response.statusCode == 200;
    } on DioException catch (e) {
      throw _handleHistoryError(e);
    }
  }

  AppError _handleHistoryError(DioException e) {
    if (e.response != null) {
      final statusCode = e.response!.statusCode;
      final data = e.response!.data;
      
      switch (statusCode) {
        case 401:
          return AppError(
            message: 'Please log in to access your history',
            type: ErrorType.authentication,
          );
        case 404:
          return AppError(
            message: 'History item not found',
            type: ErrorType.notFound,
          );
        default:
          return AppError(
            message: data['detail'] ?? 'Failed to load history',
            type: ErrorType.unknown,
          );
      }
    } else {
      return AppError(
        message: 'Network error. Please check your connection.',
        type: ErrorType.network,
      );
    }
  }
}
```

## 🚀 System Health & Monitoring

### Health Check Implementation
```dart
class SystemRepository {
  final ApiClient _apiClient;

  SystemRepository(this._apiClient);

  Future<HealthStatus> checkHealth() async {
    try {
      final response = await _apiClient.get(ApiEndpoints.health);
      return HealthStatus.fromJson(response.data);
    } on DioException catch (e) {
      throw AppError(
        message: 'Unable to connect to server',
        type: ErrorType.network,
      );
    }
  }

  Future<SystemStatus> getSystemStatus() async {
    try {
      final response = await _apiClient.get(ApiEndpoints.status);
      return SystemStatus.fromJson(response.data);
    } on DioException catch (e) {
      throw AppError(
        message: 'Unable to get system status',
        type: ErrorType.network,
      );
    }
  }
}

class HealthStatus {
  final String status;
  final String timestamp;
  final double responseTimeMs;
  final String version;

  HealthStatus({
    required this.status,
    required this.timestamp,
    required this.responseTimeMs,
    required this.version,
  });

  factory HealthStatus.fromJson(Map<String, dynamic> json) => HealthStatus(
    status: json['status'],
    timestamp: json['timestamp'],
    responseTimeMs: json['response_time_ms']?.toDouble() ?? 0.0,
    version: json['version'],
  );

  bool get isHealthy => status == 'healthy';
}
```

## 🔧 Error Handling Framework

### Custom Error Classes
```dart
enum ErrorType {
  network,
  authentication,
  validation,
  permission,
  notFound,
  conflict,
  server,
  service,
  unknown,
}

class AppError implements Exception {
  final String message;
  final ErrorType type;
  final String? code;
  final Map<String, dynamic>? details;

  AppError({
    required this.message,
    required this.type,
    this.code,
    this.details,
  });

  @override
  String toString() => 'AppError: $message';
}

// Global error handler for UI
class ErrorHandler {
  static String getDisplayMessage(AppError error) {
    switch (error.type) {
      case ErrorType.network:
        return 'Please check your internet connection and try again.';
      case ErrorType.authentication:
        return 'Please log in to continue.';
      case ErrorType.validation:
        return error.message;
      case ErrorType.permission:
        return 'You don\'t have permission to perform this action.';
      case ErrorType.server:
        return 'Server error. Please try again later.';
      case ErrorType.service:
        return 'Service temporarily unavailable. Please try again.';
      default:
        return error.message;
    }
  }

  static void showError(BuildContext context, AppError error) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(getDisplayMessage(error)),
        backgroundColor: Colors.red,
        action: error.type == ErrorType.network
            ? SnackBarAction(
                label: 'Retry',
                onPressed: () {
                  // Implement retry logic
                },
              )
            : null,
      ),
    );
  }
}
```

## 📱 Implementation Example - Complete Story Generation Flow

```dart
// Complete implementation example
class StoryGenerationScreen extends ConsumerStatefulWidget {
  const StoryGenerationScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<StoryGenerationScreen> createState() => _StoryGenerationScreenState();
}

class _StoryGenerationScreenState extends ConsumerState<StoryGenerationScreen> {
  final _storyController = TextEditingController();
  String? _selectedCharacter;
  bool _isGenerating = false;
  GenerateStoryResponse? _result;

  @override
  void initState() {
    super.initState();
    _loadCharacters();
  }

  Future<void> _loadCharacters() async {
    try {
      final storyRepo = ref.read(storyRepositoryProvider);
      final characters = await storyRepo.getCharacters();
      // Update characters state
      ref.read(charactersProvider.notifier).setCharacters(characters);
    } catch (e) {
      if (e is AppError) {
        ErrorHandler.showError(context, e);
      }
    }
  }

  Future<void> _generateStory() async {
    if (_storyController.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter a story idea')),
      );
      return;
    }

    setState(() => _isGenerating = true);

    try {
      final storyRepo = ref.read(storyRepositoryProvider);
      final request = GenerateStoryRequest(
        storyIdea: _storyController.text.trim(),
        character: _selectedCharacter,
      );

      final result = await storyRepo.generateStory(request);
      setState(() => _result = result);
    } catch (e) {
      if (e is AppError) {
        ErrorHandler.showError(context, e);
      }
    } finally {
      setState(() => _isGenerating = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final characters = ref.watch(charactersProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Generate Story')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            // Story input
            TextField(
              controller: _storyController,
              maxLines: 3,
              decoration: const InputDecoration(
                labelText: 'Story Idea',
                hintText: 'Enter your story concept...',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 16),

            // Character selection
            DropdownButtonFormField<String>(
              value: _selectedCharacter,
              decoration: const InputDecoration(
                labelText: 'Character',
                border: OutlineInputBorder(),
              ),
              items: characters.map((character) => 
                DropdownMenuItem(
                  value: character.id,
                  child: Text(character.name),
                ),
              ).toList(),
              onChanged: (value) => setState(() => _selectedCharacter = value),
            ),
            const SizedBox(height: 24),

            // Generate button
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _isGenerating ? null : _generateStory,
                child: _isGenerating
                    ? const CircularProgressIndicator()
                    : const Text('Generate Story'),
              ),
            ),

            // Results
            if (_result != null) ...[
              const SizedBox(height: 24),
              Expanded(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Generated Story',
                          style: Theme.of(context).textTheme.headlineSmall,
                        ),
                        const SizedBox(height: 8),
                        Expanded(
                          child: SingleChildScrollView(
                            child: Text(_result!.story),
                          ),
                        ),
                        const SizedBox(height: 16),
                        Row(
                          children: [
                            ElevatedButton.icon(
                              onPressed: () => _copyToClipboard(_result!.story),
                              icon: const Icon(Icons.copy),
                              label: const Text('Copy'),
                            ),
                            const SizedBox(width: 8),
                            ElevatedButton.icon(
                              onPressed: () => _shareStory(_result!.story),
                              icon: const Icon(Icons.share),
                              label: const Text('Share'),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  void _copyToClipboard(String text) {
    Clipboard.setData(ClipboardData(text: text));
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Story copied to clipboard')),
    );
  }

  void _shareStory(String story) {
    Share.share(story, subject: 'Generated Story from KarigorAI');
  }

  @override
  void dispose() {
    _storyController.dispose();
    super.dispose();
  }
}
```

This comprehensive API integration guide provides all the necessary code examples and implementation patterns for building the KarigorAI Flutter mobile application with proper error handling, state management, and user experience considerations. 