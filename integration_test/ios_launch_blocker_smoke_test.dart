import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import 'package:dresser/main.dart' as app;

Future<void> _pumpUntilVisible(
  WidgetTester tester,
  Finder finder, {
  Duration timeout = const Duration(seconds: 20),
}) async {
  final end = DateTime.now().add(timeout);
  while (DateTime.now().isBefore(end)) {
    await tester.pump(const Duration(milliseconds: 200));
    if (finder.evaluate().isNotEmpty) {
      return;
    }
  }
  expect(finder, findsOneWidget);
}

Future<void> _tapWhenVisible(
  WidgetTester tester,
  Finder finder, {
  Duration timeout = const Duration(seconds: 20),
}) async {
  await _pumpUntilVisible(tester, finder, timeout: timeout);
  await tester.tap(finder);
  await tester.pumpAndSettle(const Duration(seconds: 1));
}

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('iOS launch blocker smoke: onboarding and main tabs', (tester) async {
    app.main();
    await tester.pumpAndSettle(const Duration(seconds: 2));

    final nextButton = find.byKey(const Key('onboarding-next-button'));
    await _pumpUntilVisible(tester, nextButton);

    // 7 steps: 6x "Далее" + final "Начать".
    for (var i = 0; i < 7; i++) {
      await tester.tap(nextButton);
      await tester.pumpAndSettle(const Duration(seconds: 1));
    }

    await _pumpUntilVisible(tester, find.byKey(const Key('nav-home')));
    expect(find.byKey(const Key('nav-explore')), findsOneWidget);
    expect(find.byKey(const Key('nav-stylist')), findsOneWidget);
    expect(find.byKey(const Key('nav-wardrobe')), findsOneWidget);
    expect(find.byKey(const Key('nav-profile')), findsOneWidget);

    await tester.tap(find.byKey(const Key('nav-profile')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.byKey(const Key('nav-profile')), findsOneWidget);

    await tester.tap(find.byKey(const Key('nav-explore')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.byKey(const Key('nav-explore')), findsOneWidget);

    await tester.tap(find.byKey(const Key('nav-wardrobe')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.byKey(const Key('nav-wardrobe')), findsOneWidget);

    await _tapWhenVisible(tester, find.byKey(const Key('nav-home')));
    await _tapWhenVisible(tester, find.byKey(const Key('home-hero-card-0')));
    await _pumpUntilVisible(tester, find.text('Вещи в образе'));
    await _tapWhenVisible(tester, find.byKey(const Key('outfit-detail-back')));
    await _pumpUntilVisible(tester, find.byKey(const Key('nav-home')));

    await _tapWhenVisible(tester, find.byKey(const Key('nav-explore')));
    await _tapWhenVisible(tester, find.byKey(const Key('explore-filter-1')));
    await _pumpUntilVisible(tester, find.text('Подборки'));

    await _tapWhenVisible(tester, find.byKey(const Key('nav-profile')));
    await _tapWhenVisible(tester, find.byKey(const Key('profile-setting-about')));
    await _pumpUntilVisible(tester, find.text('Dresser v1.0\nAI-стилист и подбор образов.'));
    await _tapWhenVisible(tester, find.text('OK'));
    await _pumpUntilVisible(tester, find.byKey(const Key('nav-profile')));
  });
}
