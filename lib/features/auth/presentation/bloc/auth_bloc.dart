import 'package:equatable/equatable.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../../../../core/analytics/analytics_service.dart';
import '../../../../core/constants/api_constants.dart';
import '../../../../core/di/injection.dart';
import '../../../../core/network/api_client.dart';
import '../../../../core/services/notification_service.dart';
import '../../../../core/services/subscription_service.dart';
import '../../../../core/utils/result.dart';
import '../../../../shared/models/user_model.dart';
import '../../data/datasources/auth_local_datasource.dart';
import '../../domain/entities/auth_entity.dart';
import '../../domain/usecases/login_usecase.dart';
import '../../domain/usecases/register_usecase.dart';

part 'auth_event.dart';
part 'auth_state.dart';

class AuthBloc extends Bloc<AuthEvent, AuthState> {
  final LoginUseCase _loginUseCase;
  final RegisterUseCase _registerUseCase;
  final AuthLocalDataSource _localDataSource;

  AuthBloc({
    required LoginUseCase loginUseCase,
    required RegisterUseCase registerUseCase,
    required AuthLocalDataSource localDataSource,
  })  : _loginUseCase = loginUseCase,
        _registerUseCase = registerUseCase,
        _localDataSource = localDataSource,
        super(AuthInitial()) {
    on<LoginRequested>(_onLoginRequested);
    on<RegisterRequested>(_onRegisterRequested);
    on<LogoutRequested>(_onLogoutRequested);
    on<CheckAuthStatus>(_onCheckAuthStatus);
  }

  Future<void> _syncOnboardingProfile() async {
    try {
      final box = Hive.box('settings');
      final data = box.get('onboarding_data') as Map<dynamic, dynamic>?;
      if (data == null || data.isEmpty) return;

      final api = getIt<ApiClient>();
      await api.put('/auth/me/profile', data: {
        'gender': data['gender'],
        'age': data['age'],
        'height': data['height'],
        'weight': data['weight'],
        'body_type': data['body_type'],
        'style_preferences': {
          'favorite_styles': data['styles'] ?? [],
          'favorite_colors': data['favorite_colors'] ?? [],
        },
        'budget_level': data['budget'],
        'city': data['city'],
        'marketplaces': data['marketplaces'],
      });
    } catch (e) {
      debugPrint('Onboarding profile sync failed: $e');
    }
  }

  Future<UserModel> _fetchAndSaveUser(String fallbackEmail) async {
    try {
      final api = getIt<ApiClient>();
      final resp = await api.get('/auth/me');
      final data = resp.data as Map<String, dynamic>;
      final user = UserModel.fromJson(data);
      await _localDataSource.saveUser(data);
      await SubscriptionService.syncPlanFromBackend(user.subscription.name);
      return user;
    } catch (_) {
      return UserModel(
        id: 'local',
        email: fallbackEmail,
        name: '',
        createdAt: DateTime.now(),
      );
    }
  }

  Future<void> _onLoginRequested(
    LoginRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(AuthLoading());
    final result = await _loginUseCase(event.email, event.password);
    switch (result) {
      case Success(data: final tokens):
        UserModel user;
        if (tokens.user != null) {
          user = tokens.user!;
          await _localDataSource.saveUser(user.toJson());
          await SubscriptionService.syncPlanFromBackend(user.subscription.name);
        } else {
          user = await _fetchAndSaveUser(event.email);
        }
        emit(AuthAuthenticated(user));
        NotificationService.registerDeviceToken();
        _syncOnboardingProfile();
        AnalyticsService().logLogin('email');
      case Error(failure: final failure):
        emit(AuthError(failure.message));
    }
  }

  Future<void> _onRegisterRequested(
    RegisterRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(AuthLoading());
    final result = await _registerUseCase(
      event.email,
      event.password,
      event.name,
    );
    switch (result) {
      case Success(data: final tokens):
        UserModel user;
        if (tokens.user != null) {
          user = tokens.user!;
          await _localDataSource.saveUser(user.toJson());
          await SubscriptionService.syncPlanFromBackend(user.subscription.name);
        } else {
          user = await _fetchAndSaveUser(event.email);
        }
        emit(AuthAuthenticated(user));
        NotificationService.registerDeviceToken();
        _syncOnboardingProfile();
        AnalyticsService().logRegister('email');
      case Error(failure: final failure):
        emit(AuthError(failure.message));
    }
  }

  Future<void> _onLogoutRequested(
    LogoutRequested event,
    Emitter<AuthState> emit,
  ) async {
    try {
      final refreshToken = _localDataSource.getRefreshToken();
      if (refreshToken != null) {
        final api = getIt<ApiClient>();
        await api.post('/auth/logout', data: {'refresh_token': refreshToken});
      }
    } catch (_) {}
    await _localDataSource.clearTokens();
    emit(AuthUnauthenticated());
  }

  Future<void> _onCheckAuthStatus(
    CheckAuthStatus event,
    Emitter<AuthState> emit,
  ) async {
    if (!_localDataSource.isLoggedIn()) {
      emit(AuthUnauthenticated());
      return;
    }

    final userJson = _localDataSource.getUser();
    UserModel user;
    if (userJson != null) {
      try {
        user = UserModel.fromJson(userJson);
      } catch (_) {
        user = await _fetchAndSaveUser('');
      }
    } else {
      user = await _fetchAndSaveUser('');
    }
    emit(AuthAuthenticated(user));
    NotificationService.registerDeviceToken();
  }
}
