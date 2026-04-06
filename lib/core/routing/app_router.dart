import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../di/injection.dart';
import '../../features/auth/presentation/pages/login_page.dart';
import '../../features/auth/presentation/pages/register_page.dart';
import '../../features/auth/presentation/pages/forgot_password_page.dart';
import '../../features/closet/presentation/pages/closet_capture_page.dart';
import '../../features/onboarding/presentation/pages/onboarding_page.dart';
import '../../features/today/presentation/bloc/today_bloc.dart';
import '../../features/today/presentation/pages/today_page.dart';
import '../../features/profile/presentation/pages/profile_page.dart';
import '../../features/profile/presentation/pages/subscription_page.dart';
import 'page_transitions.dart';

bool _isOnboardingCompleted() {
  try {
    final box = Hive.box('settings');
    return box.get('onboarding_completed', defaultValue: false) as bool;
  } catch (_) {
    return false;
  }
}

bool _isAuthenticated() {
  try {
    final box = Hive.box('auth');
    final token = (box.get('access_token') as String?)?.trim();
    return token != null && token.isNotEmpty;
  } catch (_) {
    return false;
  }
}

const _publicPaths = {'/login', '/register', '/forgot-password', '/onboarding'};

final _rootNavigatorKey = GlobalKey<NavigatorState>();

final appRouter = GoRouter(
  navigatorKey: _rootNavigatorKey,
  initialLocation: '/onboarding',
  redirect: (context, state) {
    final path = state.uri.path;
    final onboardingDone = _isOnboardingCompleted();
    final loggedIn = _isAuthenticated();
    final isPublic = _publicPaths.contains(path);

    if (!onboardingDone && path != '/onboarding') {
      return '/onboarding';
    }

    if (onboardingDone && !loggedIn && !isPublic) {
      return '/login';
    }

    final isEditMode = state.uri.queryParameters.containsKey('edit');
    if (onboardingDone &&
        loggedIn &&
        (path == '/login' ||
            path == '/register' ||
            (path == '/onboarding' && !isEditMode))) {
      return '/today';
    }

    return null;
  },
  routes: [
    GoRoute(
      path: '/login',
      pageBuilder: (context, state) =>
          fadeThrough(state: state, child: const LoginPage()),
    ),
    GoRoute(
      path: '/register',
      pageBuilder: (context, state) =>
          sharedAxisVertical(state: state, child: const RegisterPage()),
    ),
    GoRoute(
      path: '/forgot-password',
      pageBuilder: (context, state) =>
          sharedAxisVertical(state: state, child: const ForgotPasswordPage()),
    ),
    GoRoute(
      path: '/onboarding',
      pageBuilder: (context, state) =>
          fadeThrough(state: state, child: const OnboardingPage()),
    ),

    GoRoute(
      path: '/today',
      pageBuilder: (context, state) => fadeThrough(
        state: state,
        child: BlocProvider(
          create: (_) => getIt<TodayBloc>()..add(const LoadToday()),
          child: const TodayPage(),
        ),
      ),
    ),

    GoRoute(
      path: '/closet-capture',
      pageBuilder: (context, state) => sharedAxisVertical(
        state: state,
        child: const ClosetCapturePage(),
      ),
    ),

    GoRoute(
      path: '/settings',
      pageBuilder: (context, state) => sharedAxisVertical(
        state: state,
        child: const ProfilePage(),
      ),
    ),
    GoRoute(
      path: '/subscription',
      pageBuilder: (context, state) => sharedAxisVertical(
        state: state,
        child: const SubscriptionPage(),
      ),
    ),
    GoRoute(
      path: '/premium',
      redirect: (_, __) => '/subscription',
    ),
  ],
);
