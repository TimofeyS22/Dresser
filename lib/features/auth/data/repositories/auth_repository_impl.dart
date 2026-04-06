import 'package:dio/dio.dart';

import '../../../../core/errors/exceptions.dart';
import '../../../../core/errors/failures.dart';
import '../../../../core/utils/result.dart';
import '../../../../shared/models/user_model.dart';
import '../../domain/entities/auth_entity.dart';
import '../datasources/auth_local_datasource.dart';
import '../datasources/auth_remote_datasource.dart';

class AuthRepositoryImpl {
  final AuthRemoteDataSource _remoteDataSource;
  final AuthLocalDataSource _localDataSource;

  const AuthRepositoryImpl({
    required AuthRemoteDataSource remoteDataSource,
    required AuthLocalDataSource localDataSource,
  })  : _remoteDataSource = remoteDataSource,
        _localDataSource = localDataSource;

  Future<Result<AuthTokens>> login(String email, String password) async {
    try {
      final response = await _remoteDataSource.login(email, password);
      final accessToken = response['access_token'] as String?;
      final refreshToken = response['refresh_token'] as String?;

      if (accessToken == null || refreshToken == null) {
        return const Error(AuthFailure(message: 'Неверный формат ответа'));
      }

      await _localDataSource.saveTokens(accessToken, refreshToken);

      UserModel? user;
      if (response['user'] != null) {
        final userJson = response['user'] as Map<String, dynamic>;
        user = UserModel.fromJson(userJson);
        await _localDataSource.saveUser(userJson);
      }

      return Success(AuthTokens(
        accessToken: accessToken,
        refreshToken: refreshToken,
        user: user,
      ));
    } on DioException catch (e) {
      return Error(_handleDioException(e));
    } on ServerException catch (e) {
      return Error(ServerFailure(message: e.message));
    } on NetworkException catch (e) {
      return Error(NetworkFailure(message: e.message));
    } on UnauthorizedException catch (e) {
      return Error(AuthFailure(message: e.message));
    } catch (e) {
      return const Error(ServerFailure());
    }
  }

  Future<Result<AuthTokens>> register(
    String email,
    String password,
    String name,
  ) async {
    try {
      final response = await _remoteDataSource.register(
        email,
        password,
        name,
      );
      final accessToken = response['access_token'] as String?;
      final refreshToken = response['refresh_token'] as String?;

      if (accessToken == null || refreshToken == null) {
        return const Error(AuthFailure(message: 'Неверный формат ответа'));
      }

      await _localDataSource.saveTokens(accessToken, refreshToken);

      UserModel? user;
      if (response['user'] != null) {
        final userJson = response['user'] as Map<String, dynamic>;
        user = UserModel.fromJson(userJson);
        await _localDataSource.saveUser(userJson);
      }

      return Success(AuthTokens(
        accessToken: accessToken,
        refreshToken: refreshToken,
        user: user,
      ));
    } on DioException catch (e) {
      return Error(_handleDioException(e));
    } on ServerException catch (e) {
      return Error(ServerFailure(message: e.message));
    } on NetworkException catch (e) {
      return Error(NetworkFailure(message: e.message));
    } on UnauthorizedException catch (e) {
      return Error(AuthFailure(message: e.message));
    } catch (e) {
      return const Error(ServerFailure());
    }
  }

  Failure _handleDioException(DioException e) {
    if (e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.receiveTimeout ||
        e.type == DioExceptionType.connectionError) {
      return const NetworkFailure();
    }
    final statusCode = e.response?.statusCode;
    final responseData = e.response?.data;
    final message = responseData is Map
        ? (responseData['detail']?.toString() ??
            responseData['message']?.toString() ??
            responseData['error']?.toString())
        : null;
    if (statusCode == 401) {
      return AuthFailure(message: message ?? 'Неверный email или пароль');
    }
    if (statusCode == 409) {
      return AuthFailure(message: message ?? 'Этот email уже зарегистрирован');
    }
    if (statusCode != null && statusCode >= 500) {
      return const ServerFailure();
    }
    return ServerFailure(
      message: message ?? 'Ошибка при выполнении запроса',
    );
  }
}
