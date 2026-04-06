import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';

import 'package:dresser/core/routing/shell_scaffold.dart';

void main() {
  testWidgets('Shell navigation smoke test', (WidgetTester tester) async {
    final router = GoRouter(
      initialLocation: '/home',
      routes: [
        ShellRoute(
          builder: (context, state, child) => ShellScaffold(child: child),
          routes: [
            GoRoute(
              path: '/home',
              builder: (context, state) => const Scaffold(
                body: Center(child: Text('home-screen')),
              ),
            ),
            GoRoute(
              path: '/explore',
              builder: (context, state) => const Scaffold(
                body: Center(child: Text('explore-screen')),
              ),
            ),
            GoRoute(
              path: '/stylist',
              builder: (context, state) => const Scaffold(
                body: Center(child: Text('stylist-screen')),
              ),
            ),
            GoRoute(
              path: '/wardrobe',
              builder: (context, state) => const Scaffold(
                body: Center(child: Text('wardrobe-screen')),
              ),
            ),
            GoRoute(
              path: '/profile',
              builder: (context, state) => const Scaffold(
                body: Center(child: Text('profile-screen')),
              ),
            ),
          ],
        ),
      ],
    );

    await tester.pumpWidget(
      MaterialApp.router(
        routerConfig: router,
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('home-screen'), findsOneWidget);
    expect(find.text('Главная'), findsOneWidget);
    expect(find.text('Поиск'), findsOneWidget);
    expect(find.text('Стилист'), findsOneWidget);
    expect(find.text('Гардероб'), findsOneWidget);
    expect(find.text('Профиль'), findsOneWidget);

    await tester.tap(find.text('Профиль'));
    await tester.pumpAndSettle();
    expect(find.text('profile-screen'), findsOneWidget);

    await tester.tap(find.text('Поиск'));
    await tester.pumpAndSettle();
    expect(find.text('explore-screen'), findsOneWidget);

    await tester.tap(find.text('Стилист'));
    await tester.pumpAndSettle();
    expect(find.text('stylist-screen'), findsOneWidget);
  });
}
