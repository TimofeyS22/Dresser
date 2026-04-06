import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../theme/app_motion.dart';

CustomTransitionPage<T> fadeThrough<T>({
  required Widget child,
  required GoRouterState state,
}) {
  return CustomTransitionPage<T>(
    key: state.pageKey,
    child: child,
    transitionDuration: AppMotion.pageTransition,
    reverseTransitionDuration: const Duration(milliseconds: 250),
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final fadeIn = CurvedAnimation(
        parent: animation,
        curve: const Interval(0.3, 1.0, curve: Curves.easeOut),
      );
      final fadeOut = CurvedAnimation(
        parent: animation,
        curve: const Interval(0.0, 0.3, curve: Curves.easeIn),
      );
      final scaleIn = Tween<double>(begin: 0.92, end: 1.0).animate(
        CurvedAnimation(
          parent: animation,
          curve: const Interval(0.3, 1.0, curve: AppMotion.emphasized),
        ),
      );

      return FadeTransition(
        opacity: fadeIn,
        child: ScaleTransition(
          scale: scaleIn,
          child: child,
        ),
      );
    },
  );
}

CustomTransitionPage<T> sharedAxisVertical<T>({
  required Widget child,
  required GoRouterState state,
}) {
  return CustomTransitionPage<T>(
    key: state.pageKey,
    child: child,
    transitionDuration: AppMotion.pageTransition,
    reverseTransitionDuration: const Duration(milliseconds: 280),
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final slideIn = Tween<Offset>(
        begin: const Offset(0, 0.08),
        end: Offset.zero,
      ).animate(CurvedAnimation(
        parent: animation,
        curve: AppMotion.emphasized,
      ));
      final fadeIn = CurvedAnimation(
        parent: animation,
        curve: const Interval(0.1, 0.7, curve: Curves.easeOut),
      );

      return FadeTransition(
        opacity: fadeIn,
        child: SlideTransition(
          position: slideIn,
          child: child,
        ),
      );
    },
  );
}

CustomTransitionPage<T> containerTransform<T>({
  required Widget child,
  required GoRouterState state,
}) {
  return CustomTransitionPage<T>(
    key: state.pageKey,
    child: child,
    transitionDuration: const Duration(milliseconds: 400),
    reverseTransitionDuration: const Duration(milliseconds: 350),
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final scaleIn = Tween<double>(begin: 0.85, end: 1.0).animate(
        CurvedAnimation(
          parent: animation,
          curve: AppMotion.emphasized,
        ),
      );
      final fadeIn = CurvedAnimation(
        parent: animation,
        curve: const Interval(0.0, 0.6, curve: Curves.easeOut),
      );

      return FadeTransition(
        opacity: fadeIn,
        child: ScaleTransition(
          scale: scaleIn,
          alignment: Alignment.center,
          child: child,
        ),
      );
    },
  );
}

CustomTransitionPage<T> modalSheet<T>({
  required Widget child,
  required GoRouterState state,
}) {
  return CustomTransitionPage<T>(
    key: state.pageKey,
    child: child,
    opaque: false,
    barrierColor: Colors.black54,
    barrierDismissible: true,
    transitionDuration: AppMotion.sheetEnter,
    reverseTransitionDuration: AppMotion.sheetExit,
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final slide = Tween<Offset>(
        begin: const Offset(0, 1),
        end: Offset.zero,
      ).animate(CurvedAnimation(
        parent: animation,
        curve: AppMotion.sheetCurve,
      ));

      return SlideTransition(position: slide, child: child);
    },
  );
}
