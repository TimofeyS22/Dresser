import 'package:dio/dio.dart';
import 'package:hive/hive.dart';

class AuthInterceptor extends Interceptor {
  @override
  void onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    final box = Hive.box('auth');
    final token = box.get('access_token');

    if (token != null) {
      options.headers['Authorization'] = 'Bearer $token';
    }

    handler.next(options);
  }

  @override
  void onError(
    DioException err,
    ErrorInterceptorHandler handler,
  ) async {
    if (err.response?.statusCode == 401) {
      final refreshed = await _refreshToken();
      if (refreshed) {
        final retryResponse = await _retry(err.requestOptions);
        return handler.resolve(retryResponse);
      }
    }
    handler.next(err);
  }

  Future<bool> _refreshToken() async {
    try {
      final box = Hive.box('auth');
      final refreshToken = box.get('refresh_token');
      final baseUrl = (box.get('base_url') as String?)?.trim();

      if (refreshToken == null || baseUrl == null || baseUrl.isEmpty) {
        return false;
      }

      final dio = Dio();
      final response = await dio.post(
        '$baseUrl/auth/refresh',
        data: {'refresh_token': refreshToken},
      );

      if (response.statusCode == 200) {
        await box.put('access_token', response.data['access_token']);
        await box.put('refresh_token', response.data['refresh_token']);
        return true;
      }
      return false;
    } catch (_) {
      return false;
    }
  }

  Future<Response> _retry(RequestOptions requestOptions) async {
    final box = Hive.box('auth');
    final token = box.get('access_token');
    final baseUrl = (box.get('base_url') as String?)?.trim() ?? '';

    final options = Options(
      method: requestOptions.method,
      headers: {
        ...requestOptions.headers,
        'Authorization': 'Bearer $token',
      },
    );

    final dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
      ),
    );

    return dio.request(
      requestOptions.path,
      data: requestOptions.data,
      queryParameters: requestOptions.queryParameters,
      options: options,
    );
  }
}
