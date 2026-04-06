import 'package:hive_flutter/hive_flutter.dart';

class AuthLocalDataSource {
  static const String _boxName = 'auth';
  static const String _accessTokenKey = 'access_token';
  static const String _refreshTokenKey = 'refresh_token';
  static const String _userKey = 'user';

  Box get _box => Hive.box(_boxName);

  Future<void> saveTokens(String access, String refresh) async {
    await _box.put(_accessTokenKey, access);
    await _box.put(_refreshTokenKey, refresh);
  }

  Future<void> saveUser(Map<String, dynamic> user) async {
    await _box.put(_userKey, user);
  }

  Map<String, dynamic>? getUser() {
    final user = _box.get(_userKey);
    return user is Map ? Map<String, dynamic>.from(user) : null;
  }

  String? getAccessToken() => _box.get(_accessTokenKey) as String?;

  String? getRefreshToken() => _box.get(_refreshTokenKey) as String?;

  Future<void> clearTokens() async {
    await _box.delete(_accessTokenKey);
    await _box.delete(_refreshTokenKey);
    await _box.delete(_userKey);
  }

  bool isLoggedIn() => getAccessToken() != null && getRefreshToken() != null;
}
