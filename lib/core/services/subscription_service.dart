import 'package:hive_flutter/hive_flutter.dart';

enum SubscriptionPlan { free, premium, pro }

class SubscriptionLimits {
  final int dailyOutfits;
  final int dailySwipes;
  final int dailyAiMessages;
  final int maxWardrobeItems;
  final int maxCapsules;
  final bool hasAiStylist;
  final bool hasStyleDna;
  final bool hasVirtualTryOn;
  final bool hasWeatherRecommendations;
  final bool adFree;

  const SubscriptionLimits({
    required this.dailyOutfits,
    required this.dailySwipes,
    required this.dailyAiMessages,
    required this.maxWardrobeItems,
    required this.maxCapsules,
    required this.hasAiStylist,
    required this.hasStyleDna,
    required this.hasVirtualTryOn,
    required this.hasWeatherRecommendations,
    required this.adFree,
  });
}

class SubscriptionService {
  static const _limitsMap = {
    SubscriptionPlan.free: SubscriptionLimits(
      dailyOutfits: 5,
      dailySwipes: 10,
      dailyAiMessages: 3,
      maxWardrobeItems: 20,
      maxCapsules: 0,
      hasAiStylist: true,
      hasStyleDna: false,
      hasVirtualTryOn: false,
      hasWeatherRecommendations: false,
      adFree: false,
    ),
    SubscriptionPlan.premium: SubscriptionLimits(
      dailyOutfits: -1,
      dailySwipes: -1,
      dailyAiMessages: 15,
      maxWardrobeItems: 200,
      maxCapsules: 5,
      hasAiStylist: true,
      hasStyleDna: true,
      hasVirtualTryOn: false,
      hasWeatherRecommendations: true,
      adFree: true,
    ),
    SubscriptionPlan.pro: SubscriptionLimits(
      dailyOutfits: -1,
      dailySwipes: -1,
      dailyAiMessages: -1,
      maxWardrobeItems: -1,
      maxCapsules: -1,
      hasAiStylist: true,
      hasStyleDna: true,
      hasVirtualTryOn: true,
      hasWeatherRecommendations: true,
      adFree: true,
    ),
  };

  static SubscriptionPlan get currentPlan {
    try {
      final box = Hive.box('settings');
      final planStr = box.get('subscription_plan', defaultValue: 'free') as String;
      return SubscriptionPlan.values.firstWhere(
        (p) => p.name == planStr,
        orElse: () => SubscriptionPlan.free,
      );
    } catch (_) {
      return SubscriptionPlan.free;
    }
  }

  static SubscriptionLimits get limits => _limitsMap[currentPlan]!;

  static bool get isPremiumOrHigher =>
      currentPlan == SubscriptionPlan.premium || currentPlan == SubscriptionPlan.pro;

  static bool get isPro => currentPlan == SubscriptionPlan.pro;

  static bool canUseFeature(String feature) {
    final l = limits;
    switch (feature) {
      case 'ai_stylist':
        return l.hasAiStylist;
      case 'style_dna':
        return l.hasStyleDna;
      case 'virtual_tryon':
        return l.hasVirtualTryOn;
      case 'weather_recommendations':
        return l.hasWeatherRecommendations;
      case 'capsules':
        return l.maxCapsules != 0;
      default:
        return true;
    }
  }

  static bool isWithinDailyLimit(String resource, int currentCount) {
    final l = limits;
    switch (resource) {
      case 'outfits':
        return l.dailyOutfits < 0 || currentCount < l.dailyOutfits;
      case 'swipes':
        return l.dailySwipes < 0 || currentCount < l.dailySwipes;
      case 'ai_messages':
        return l.dailyAiMessages < 0 || currentCount < l.dailyAiMessages;
      default:
        return true;
    }
  }

  static String get planDisplayName {
    switch (currentPlan) {
      case SubscriptionPlan.free:
        return 'Базовый';
      case SubscriptionPlan.premium:
        return 'Premium';
      case SubscriptionPlan.pro:
        return 'Pro';
    }
  }

  static String get planPrice {
    switch (currentPlan) {
      case SubscriptionPlan.free:
        return 'Бесплатно';
      case SubscriptionPlan.premium:
        return '449 ₽/мес';
      case SubscriptionPlan.pro:
        return '899 ₽/мес';
    }
  }

  /// Syncs the local plan from backend response after a web-based purchase.
  static Future<void> syncPlanFromBackend(String planName) async {
    try {
      final box = Hive.box('settings');
      await box.put('subscription_plan', planName);
    } catch (_) {}
  }
}
