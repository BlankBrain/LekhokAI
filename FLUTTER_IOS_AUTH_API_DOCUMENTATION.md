# KarigorAI Authentication API Documentation for Flutter iOS

## Table of Contents
1. [Overview](#overview)
2. [Base Configuration](#base-configuration)
3. [Authentication Endpoints](#authentication-endpoints)
4. [Session Management](#session-management)
5. [User Management](#user-management)
6. [Error Handling](#error-handling)
7. [iOS Implementation Examples](#ios-implementation-examples)
8. [Security Best Practices](#security-best-practices)

## Overview

Complete authentication API documentation for implementing the KarigorAI authentication system in Flutter iOS applications.

**Base URL**: `http://localhost:8000`
**API Prefix**: `/auth`

## Core Authentication Endpoints

### 1. User Registration
```
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "username": "johndoe",
  "full_name": "John Doe",
  "organization_name": "Optional Org",
  "privacy_policy_accepted": true,
  "terms_of_service_accepted": true
}
```

**Success Response:**
```json
{
  "message": "User created successfully",
  "user_id": 123,
  "email_sent": true,
  "action": null
}
```

**Flutter Model:**
```dart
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
```

### 2. User Login
```
POST /auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Success Response:**
```json
{
  "message": "Login successful",
  "session_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_at": "2024-01-01T12:00:00Z",
  "user": {
    "id": 123,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "general_user",
    "status": "approved",
    "organization_id": null,
    "auth_provider": "email",
    "profile_picture_url": null,
    "is_email_verified": true,
    "last_login": "2024-01-01T12:00:00Z",
    "created_at": "2024-01-01T10:00:00Z"
  }
}
```

**Flutter Models:**
```dart
class LoginRequest {
  final String email;
  final String password;

  LoginRequest({required this.email, required this.password});

  Map<String, dynamic> toJson() => {
    'email': email,
    'password': password,
  };
}

class UserProfile {
  final int id;
  final String email;
  final String firstName;
  final String lastName;
  final String role;
  final String status;
  final int? organizationId;
  final String authProvider;
  final String? profilePictureUrl;
  final bool isEmailVerified;
  final DateTime? lastLogin;
  final DateTime createdAt;

  UserProfile({
    required this.id,
    required this.email,
    required this.firstName,
    required this.lastName,
    required this.role,
    required this.status,
    this.organizationId,
    required this.authProvider,
    this.profilePictureUrl,
    required this.isEmailVerified,
    this.lastLogin,
    required this.createdAt,
  });

  String get fullName => '$firstName $lastName'.trim();
  String get displayName => fullName.isNotEmpty ? fullName : email.split('@')[0];

  factory UserProfile.fromJson(Map<String, dynamic> json) => UserProfile(
    id: json['id'],
    email: json['email'],
    firstName: json['first_name'],
    lastName: json['last_name'],
    role: json['role'],
    status: json['status'],
    organizationId: json['organization_id'],
    authProvider: json['auth_provider'],
    profilePictureUrl: json['profile_picture_url'],
    isEmailVerified: json['is_email_verified'],
    lastLogin: json['last_login'] != null ? DateTime.parse(json['last_login']) : null,
    createdAt: DateTime.parse(json['created_at']),
  );
}
```

### 3. Google OAuth Authentication

**Get OAuth URL:**
```
GET /auth/google
```

**Response:**
```json
{
  "auth_url": "https://accounts.google.com/oauth2/auth?...",
  "state": "random_state_token"
}
```

**OAuth Callback:**
```
POST /auth/google/callback
```

**Request Body:**
```json
{
  "code": "authorization_code_from_google",
  "state": "random_state_token",
  "privacy_policy_accepted": true,
  "terms_of_service_accepted": true
}
```

**iOS Google Sign-In Implementation:**
```dart
import 'package:google_sign_in/google_sign_in.dart';

class GoogleAuthService {
  static const GoogleSignIn _googleSignIn = GoogleSignIn(
    scopes: ['email', 'profile'],
    clientId: 'your-ios-client-id.googleusercontent.com',
  );

  Future<LoginResponse> signInWithGoogle() async {
    try {
      final GoogleSignInAccount? googleUser = await _googleSignIn.signIn();
      if (googleUser == null) {
        throw AuthException('Google sign-in cancelled');
      }

      final GoogleSignInAuthentication googleAuth = await googleUser.authentication;
      
      final response = await dio.post(
        '/auth/google/callback',
        data: {
          'code': googleAuth.serverAuthCode,
          'privacy_policy_accepted': true,
          'terms_of_service_accepted': true,
        },
      );

      return LoginResponse.fromJson(response.data);
    } catch (e) {
      throw _handleAuthError(e);
    }
  }
}
```

### 4. Logout

**Single Device:**
```
POST /auth/logout
Headers: Authorization: Bearer <token>
```

**All Devices:**
```
POST /auth/logout-all
Headers: Authorization: Bearer <token>
```

**Implementation:**
```dart
Future<void> logout() async {
  final token = await secureStorage.read(key: 'session_token');
  if (token != null) {
    await dio.post(
      '/auth/logout',
      options: Options(headers: {'Authorization': 'Bearer $token'}),
    );
  }
  await _clearLocalData();
}
```

### 5. Password Reset

**Initiate Reset:**
```
POST /auth/forgot-password
```

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Complete Reset:**
```
POST /auth/reset-password
```

**Request Body:**
```json
{
  "token": "reset_token_from_email",
  "new_password": "newSecurePassword123"
}
```

### 6. Email Verification

**Verify Email:**
```
POST /auth/verify-email
```

**Request Body:**
```json
{
  "token": "verification_token_from_email"
}
```

**Resend Verification:**
```
POST /auth/resend-verification
```

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

## Protected Endpoints

All protected endpoints require authentication headers:
```
Authorization: Bearer <session_token>
X-Session-Token: <session_token>
```

### User Profile Management

**Get Profile:**
```
GET /auth/profile
```

**Update Profile:**
```
PUT /auth/profile
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "username": "johndoe",
  "preferred_language": "en",
  "timezone": "UTC"
}
```

**Change Password:**
```
POST /auth/password/change
```

**Request Body:**
```json
{
  "current_password": "currentPassword",
  "new_password": "newPassword123"
}
```

### Session Management

**Get Active Sessions:**
```
GET /auth/sessions
```

**Response:**
```json
{
  "sessions": [
    {
      "id": 1,
      "session_token": "token123...",
      "expires_at": "2024-01-01T12:00:00Z",
      "is_active": true,
      "ip_address": "192.168.1.1",
      "user_agent": "KarigorAI-iOS/1.0.0",
      "created_at": "2024-01-01T10:00:00Z",
      "is_current": true
    }
  ]
}
```

## Error Handling

### Common HTTP Status Codes
- `200` - Success
- `400` - Bad Request (validation errors)
- `401` - Unauthorized (invalid/missing token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `422` - Validation Error
- `429` - Too Many Requests (rate limited)
- `500` - Internal Server Error

### Error Response Format
```json
{
  "message": "Error description",
  "detail": "Detailed error information",
  "errors": {
    "field_name": ["Error message for field"]
  }
}
```

### Flutter Error Handling
```dart
class AuthException implements Exception {
  final String message;
  final String code;
  final Map<String, dynamic>? errors;

  AuthException(this.message, {required this.code, this.errors});

  @override
  String toString() => 'AuthException: $message (Code: $code)';
}

AuthException _handleAuthError(dynamic error) {
  if (error is DioException) {
    switch (error.response?.statusCode) {
      case 401:
        return AuthException('Invalid credentials', code: 'INVALID_CREDENTIALS');
      case 403:
        return AuthException('Access forbidden', code: 'ACCESS_FORBIDDEN');
      case 422:
        return AuthException('Validation error', code: 'VALIDATION_ERROR');
      case 429:
        return AuthException('Too many requests', code: 'RATE_LIMIT_EXCEEDED');
      default:
        return AuthException('Unknown error', code: 'UNKNOWN_ERROR');
    }
  }
  return AuthException('Network error', code: 'NETWORK_ERROR');
}
```

## Complete Flutter Implementation

### Authentication Service
```dart
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class AuthService {
  final Dio _dio;
  final FlutterSecureStorage _secureStorage;
  static const String baseUrl = 'http://localhost:8000/auth';

  AuthService({required Dio dio, required FlutterSecureStorage secureStorage})
      : _dio = dio, _secureStorage = secureStorage;

  Future<LoginResponse> login(String email, String password) async {
    try {
      final response = await _dio.post(
        '$baseUrl/login',
        data: LoginRequest(email: email, password: password).toJson(),
      );
      
      final loginResponse = LoginResponse.fromJson(response.data);
      
      // Store session token securely
      await _secureStorage.write(
        key: 'session_token',
        value: loginResponse.sessionToken,
      );
      
      // Setup authentication interceptor
      _setupAuthInterceptor(loginResponse.sessionToken);
      
      return loginResponse;
    } on DioException catch (e) {
      throw _handleAuthError(e);
    }
  }

  Future<void> register(RegisterRequest request) async {
    try {
      await _dio.post('$baseUrl/register', data: request.toJson());
    } on DioException catch (e) {
      throw _handleAuthError(e);
    }
  }

  Future<void> logout() async {
    try {
      await _dio.post('$baseUrl/logout');
    } finally {
      await _clearAuthData();
    }
  }

  Future<UserProfile?> getProfile() async {
    try {
      final response = await _dio.get('$baseUrl/profile');
      return UserProfile.fromJson(response.data['user']);
    } on DioException catch (e) {
      throw _handleAuthError(e);
    }
  }

  Future<void> _clearAuthData() async {
    await _secureStorage.delete(key: 'session_token');
    _dio.interceptors.removeWhere((i) => i is AuthInterceptor);
  }

  void _setupAuthInterceptor(String token) {
    _dio.interceptors.add(AuthInterceptor(token));
  }
}

class AuthInterceptor extends Interceptor {
  final String token;

  AuthInterceptor(this.token);

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    options.headers['Authorization'] = 'Bearer $token';
    options.headers['X-Session-Token'] = token;
    super.onRequest(options, handler);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    if (err.response?.statusCode == 401) {
      // Handle token expiration
      // Navigate to login screen
    }
    super.onError(err, handler);
  }
}
```

### State Management with Riverpod
```dart
import 'package:flutter_riverpod/flutter_riverpod.dart';

final authServiceProvider = Provider<AuthService>((ref) {
  return AuthService(
    dio: ref.read(dioProvider),
    secureStorage: ref.read(secureStorageProvider),
  );
});

final authStateProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier(ref.read(authServiceProvider));
});

class AuthState {
  final UserProfile? user;
  final bool isAuthenticated;
  final bool isLoading;
  final String? error;

  const AuthState({
    this.user,
    this.isAuthenticated = false,
    this.isLoading = false,
    this.error,
  });

  AuthState copyWith({
    UserProfile? user,
    bool? isAuthenticated,
    bool? isLoading,
    String? error,
  }) => AuthState(
    user: user ?? this.user,
    isAuthenticated: isAuthenticated ?? this.isAuthenticated,
    isLoading: isLoading ?? this.isLoading,
    error: error,
  );
}

class AuthNotifier extends StateNotifier<AuthState> {
  final AuthService _authService;

  AuthNotifier(this._authService) : super(const AuthState());

  Future<void> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);
    
    try {
      final response = await _authService.login(email, password);
      state = state.copyWith(
        user: response.user,
        isAuthenticated: true,
        isLoading: false,
      );
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: e.toString(),
      );
      rethrow;
    }
  }

  Future<void> logout() async {
    await _authService.logout();
    state = const AuthState();
  }
}
```

### Secure Storage Configuration
```dart
const FlutterSecureStorage secureStorage = FlutterSecureStorage(
  aOptions: AndroidOptions(
    encryptedSharedPreferences: true,
  ),
  iOptions: IOSOptions(
    accessibility: IOSAccessibility.first_unlock_this_device,
  ),
);
```

This documentation provides everything needed to implement secure authentication in your Flutter iOS app for KarigorAI. Make sure to handle all error cases and test thoroughly before production deployment. 