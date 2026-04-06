import 'package:dio/dio.dart';
import 'package:dresser/core/errors/exceptions.dart';
import 'package:dresser/core/errors/failures.dart';
import 'package:dresser/core/utils/result.dart';
import 'package:dresser/features/auth/data/datasources/auth_local_datasource.dart';
import 'package:dresser/features/auth/data/datasources/auth_remote_datasource.dart';
import 'package:dresser/features/auth/data/repositories/auth_repository_impl.dart';
import 'package:dresser/features/auth/domain/entities/auth_entity.dart';
import 'package:flutter_test/flutter_test.dart';

// ---------------------------------------------------------------------------
// Lightweight mocks (no mockito dependency required)
// ---------------------------------------------------------------------------

class MockAuthRemoteDataSource implements AuthRemoteDataSource {
  Map<String, dynamic> Function(String, String)? onLogin;
  Map<String, dynamic> Function(String, String, String)? onRegister;
  Map<String, dynamic> Function(String)? onRefresh;
  Exception? loginException;
  Exception? registerException;

  @override
  Future<Map<String, dynamic>> login(String email, String password) async {
    if (loginException != null) throw loginException!;
    return onLogin!(email, password);
  }

  @override
  Future<Map<String, dynamic>> register(
      String email, String password, String name) async {
    if (registerException != null) throw registerException!;
    return onRegister!(email, password, name);
  }

  @override
  Future<Map<String, dynamic>> refreshToken(String token) async {
    if (onRefresh != null) return onRefresh!(token);
    return {};
  }
}

class MockAuthLocalDataSource implements AuthLocalDataSource {
  String? savedAccess;
  String? savedRefresh;
  Map<String, dynamic>? savedUser;

  @override
  Future<void> saveTokens(String access, String refresh) async {
    savedAccess = access;
    savedRefresh = refresh;
  }

  @override
  Future<void> saveUser(Map<String, dynamic> user) async {
    savedUser = user;
  }

  @override
  String? getAccessToken() => savedAccess;

  @override
  String? getRefreshToken() => savedRefresh;

  @override
  Map<String, dynamic>? getUser() => savedUser;

  @override
  bool isLoggedIn() => savedAccess != null && savedRefresh != null;

  @override
  Future<void> clearTokens() async {
    savedAccess = null;
    savedRefresh = null;
    savedUser = null;
  }
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

void main() {
  late MockAuthRemoteDataSource remote;
  late MockAuthLocalDataSource local;
  late AuthRepositoryImpl repository;

  setUp(() {
    remote = MockAuthRemoteDataSource();
    local = MockAuthLocalDataSource();
    repository = AuthRepositoryImpl(
      remoteDataSource: remote,
      localDataSource: local,
    );
  });

  final tokenResponse = <String, dynamic>{
    'access_token': 'access-abc',
    'refresh_token': 'refresh-xyz',
    'user': {
      'id': 'user-1',
      'email': 'test@example.com',
      'name': 'Тест',
      'created_at': '2025-01-01T00:00:00.000Z',
    },
  };

  // ------- LOGIN -------

  group('login', () {
    test('returns Success with tokens on valid response', () async {
      remote.onLogin = (_, __) => tokenResponse;

      final result = await repository.login('test@example.com', 'pass123');

      expect(result, isA<Success<AuthTokens>>());
      final tokens = (result as Success<AuthTokens>).data;
      expect(tokens.accessToken, 'access-abc');
      expect(tokens.refreshToken, 'refresh-xyz');
      expect(tokens.user, isNotNull);
      expect(tokens.user!.email, 'test@example.com');
    });

    test('saves tokens and user locally', () async {
      remote.onLogin = (_, __) => tokenResponse;

      await repository.login('test@example.com', 'pass123');

      expect(local.savedAccess, 'access-abc');
      expect(local.savedRefresh, 'refresh-xyz');
      expect(local.savedUser, isNotNull);
      expect(local.savedUser!['email'], 'test@example.com');
    });

    test('returns AuthFailure when tokens are missing', () async {
      remote.onLogin = (_, __) => {'some': 'data'};

      final result = await repository.login('test@example.com', 'pass');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<AuthFailure>());
    });

    test('handles response without user gracefully', () async {
      remote.onLogin = (_, __) => {
            'access_token': 'a',
            'refresh_token': 'r',
          };

      final result = await repository.login('t@t.com', 'p');

      expect(result, isA<Success<AuthTokens>>());
      expect((result as Success<AuthTokens>).data.user, isNull);
      expect(local.savedUser, isNull);
    });

    test('returns NetworkFailure on connection timeout DioException', () async {
      remote.loginException = DioException(
        type: DioExceptionType.connectionTimeout,
        requestOptions: RequestOptions(path: '/auth/login'),
      );

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<NetworkFailure>());
    });

    test('returns AuthFailure on 401 DioException', () async {
      remote.loginException = DioException(
        type: DioExceptionType.badResponse,
        requestOptions: RequestOptions(path: '/auth/login'),
        response: Response(
          statusCode: 401,
          data: {'message': 'Bad creds'},
          requestOptions: RequestOptions(path: '/auth/login'),
        ),
      );

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<AuthFailure>());
    });

    test('returns ServerFailure on 500 DioException', () async {
      remote.loginException = DioException(
        type: DioExceptionType.badResponse,
        requestOptions: RequestOptions(path: '/auth/login'),
        response: Response(
          statusCode: 500,
          data: 'Internal Error',
          requestOptions: RequestOptions(path: '/auth/login'),
        ),
      );

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<ServerFailure>());
    });

    test('returns ServerFailure on ServerException', () async {
      remote.loginException =
          const ServerException(message: 'server down');

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<ServerFailure>());
      expect((result as Error).failure.message, 'server down');
    });

    test('returns NetworkFailure on NetworkException', () async {
      remote.loginException = const NetworkException();

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<NetworkFailure>());
    });

    test('returns AuthFailure on UnauthorizedException', () async {
      remote.loginException =
          const UnauthorizedException(message: 'expired');

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<AuthFailure>());
    });

    test('returns ServerFailure on unexpected exception', () async {
      remote.loginException = Exception('random');

      final result = await repository.login('e', 'p');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<ServerFailure>());
    });
  });

  // ------- REGISTER -------

  group('register', () {
    test('returns Success with tokens on valid response', () async {
      remote.onRegister = (_, __, ___) => tokenResponse;

      final result =
          await repository.register('test@example.com', 'pass123', 'Имя');

      expect(result, isA<Success<AuthTokens>>());
      final tokens = (result as Success<AuthTokens>).data;
      expect(tokens.accessToken, 'access-abc');
      expect(tokens.refreshToken, 'refresh-xyz');
    });

    test('saves tokens locally on register', () async {
      remote.onRegister = (_, __, ___) => tokenResponse;

      await repository.register('e@e.com', 'p', 'Name');

      expect(local.savedAccess, 'access-abc');
      expect(local.savedRefresh, 'refresh-xyz');
    });

    test('returns AuthFailure when tokens missing', () async {
      remote.onRegister = (_, __, ___) => {'ok': true};

      final result = await repository.register('e@e.com', 'p', 'N');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<AuthFailure>());
    });

    test('returns NetworkFailure on NetworkException', () async {
      remote.registerException = const NetworkException();

      final result = await repository.register('e', 'p', 'n');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<NetworkFailure>());
    });

    test('returns ServerFailure on generic exception', () async {
      remote.registerException = Exception('oops');

      final result = await repository.register('e', 'p', 'n');

      expect(result, isA<Error<AuthTokens>>());
      expect((result as Error).failure, isA<ServerFailure>());
    });
  });
}
