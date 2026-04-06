import 'package:flutter/foundation.dart';

class AnalyticsService {
  static final _instance = AnalyticsService._();
  factory AnalyticsService() => _instance;
  AnalyticsService._();

  void initialize() {
    debugPrint('Analytics: running in no-op mode (Firebase not configured)');
  }

  // Auth
  Future<void> logRegister(String method) async {}
  Future<void> logLogin(String method) async {}

  // Onboarding
  Future<void> logOnboardingComplete({
    required String gender,
    required String bodyType,
    required String budget,
  }) async {}

  // Swipe / Discovery
  Future<void> logSwipe(String outfitId, String direction) async {}
  Future<void> logOutfitView(String outfitId) async {}
  Future<void> logOutfitSaved(String outfitId) async {}

  // Marketplace
  Future<void> logProductTap(String productId, String marketplace) async {}
  Future<void> logBuyTap(String productId, String marketplace) async {}
  Future<void> logSearchQuery(String query) async {}
  Future<void> logFilterUsed(String filterType, String value) async {}

  // AI Stylist
  Future<void> logStylistMessage() async {}

  // Subscription
  Future<void> logSubscriptionView() async {}
  Future<void> logSubscriptionPurchase(String plan, String method) async {}

  // Social
  Future<void> logShareOutfit(String outfitId) async {}
}
