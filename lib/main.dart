import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'package:intl/date_symbol_data_local.dart';

import 'core/di/injection.dart';
import 'core/network/api_client.dart';
import 'core/services/connectivity_service.dart';
import 'core/services/notification_service.dart';
import 'core/services/subscription_service.dart';
import 'core/theme/app_theme.dart';
import 'core/theme/theme_mode_controller.dart';
import 'core/routing/app_router.dart';
import 'features/auth/presentation/bloc/auth_bloc.dart';
import 'features/onboarding/presentation/bloc/onboarding_bloc.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  await SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
  ]);

  SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);

  await Hive.initFlutter();
  await initializeDateFormatting('ru');
  await configureDependencies();
  await ThemeModeController.loadFromStorage();
  await NotificationService.init();
  await ConnectivityService.instance.init();

  runApp(const DresserApp());
}

class DresserApp extends StatefulWidget {
  const DresserApp({super.key});

  @override
  State<DresserApp> createState() => _DresserAppState();
}

class _DresserAppState extends State<DresserApp> with WidgetsBindingObserver {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _syncSubscriptionFromBackend();
    }
  }

  Future<void> _syncSubscriptionFromBackend() async {
    try {
      final authBox = Hive.box('auth');
      final token = (authBox.get('access_token') as String?)?.trim();
      if (token == null || token.isEmpty) return;

      final api = getIt<ApiClient>();
      final resp = await api.get('/auth/me');
      final data = resp.data as Map<String, dynamic>;
      final plan = data['subscription_plan'] ?? data['subscription'] ?? 'free';
      await SubscriptionService.syncPlanFromBackend(plan.toString());
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        BlocProvider(
            create: (_) => getIt<AuthBloc>()..add(const CheckAuthStatus())),
        BlocProvider(create: (_) => getIt<OnboardingBloc>()),
      ],
      child: ValueListenableBuilder<ThemeMode>(
        valueListenable: ThemeModeController.mode,
        builder: (context, themeMode, _) => MaterialApp.router(
          title: 'Dresser',
          debugShowCheckedModeBanner: false,
          theme: AppTheme.light,
          darkTheme: AppTheme.dark,
          themeMode: themeMode,
          routerConfig: appRouter,
        ),
      ),
    );
  }
}
