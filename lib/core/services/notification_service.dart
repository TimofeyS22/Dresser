import 'dart:io';

import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:get_it/get_it.dart';
import 'package:hive/hive.dart';
import 'package:permission_handler/permission_handler.dart';

import '../constants/api_constants.dart';
import '../network/api_client.dart';

class NotificationService {
  static final _plugin = FlutterLocalNotificationsPlugin();
  static bool _initialized = false;

  static Future<void> init() async {
    if (_initialized) return;

    const android = AndroidInitializationSettings('@mipmap/ic_launcher');
    const ios = DarwinInitializationSettings(
      requestAlertPermission: false,
      requestBadgePermission: false,
      requestSoundPermission: false,
    );
    await _plugin.initialize(
      const InitializationSettings(android: android, iOS: ios),
    );
    _initialized = true;
  }

  static Future<bool> requestPermission() async {
    final status = await Permission.notification.request();
    return status.isGranted;
  }

  static Future<void> registerDeviceToken() async {
    final box = Hive.box('settings');
    final alreadyRegistered = box.get('device_token_registered', defaultValue: false) as bool;
    if (alreadyRegistered) return;

    final granted = await requestPermission();
    if (!granted) return;

    final token = _generateLocalToken();

    try {
      final api = GetIt.instance<ApiClient>();
      await api.post(
        ApiConstants.registerDevice,
        data: {
          'device_token': token,
          'platform': Platform.isIOS ? 'ios' : 'android',
        },
      );
      await box.put('device_token_registered', true);
      await box.put('device_token', token);
    } catch (_) {
      // Best effort; will retry on next app launch
    }
  }

  static String _generateLocalToken() {
    final box = Hive.box('settings');
    final existing = box.get('device_token') as String?;
    if (existing != null && existing.isNotEmpty) return existing;

    final token = 'dresser_${DateTime.now().millisecondsSinceEpoch}_'
        '${Object().hashCode.abs()}';
    return token;
  }
}
