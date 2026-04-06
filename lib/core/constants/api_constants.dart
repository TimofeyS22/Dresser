abstract class ApiConstants {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://drssr.ru/api/v1',
  );
  static const bool enableWardrobeApi = bool.fromEnvironment(
    'ENABLE_WARDROBE_API',
    defaultValue: true,
  );
  static const String weatherBaseUrl = 'https://api.openweathermap.org/data/2.5';

  static const Duration connectTimeout = Duration(seconds: 20);
  static const Duration receiveTimeout = Duration(seconds: 30);

  // Endpoints
  static const String login = '/auth/login';
  static const String register = '/auth/register';
  static const String refreshToken = '/auth/refresh';
  static const String profile = '/users/profile';
  static const String onboarding = '/users/onboarding';
  static const String outfitOfDay = '/outfits/today';
  static const String outfitFeed = '/outfits/feed';
  static const String outfitDetail = '/outfits';
  static const String searchProducts = '/marketplace/search';
  static const String similarProducts = '/marketplace/similar';
  static const String wardrobe = '/wardrobe';
  static const String capsules = '/wardrobe/capsules';
  static const String savedLooks = '/looks/saved';
  static const String savedProducts = '/products/saved';
  static const String priceHistory = '/products';
  static const String aiChat = '/stylist/chat';
  static const String weather = '/weather';
  static const String subscription = '/subscription';
  static const String styleDna = '/auth/me/style-dna';
  static const String registerDevice = '/notifications/register-device';
  static const String achievements = '/auth/me/achievements';
  static const String streak = '/auth/me/streak';
  static const String activity = '/auth/me/activity';
  static const String profileStats = '/auth/me/stats';
  static const String explore = '/outfits/explore';

  // Brand product URL prefixes (used when deep_link is missing)
  static String brandProductUrl(String marketplace) => switch (marketplace) {
        'befree' => 'https://www.befree.ru/catalog/',
        'zarina' => 'https://www.zarina.ru/catalog/',
        'lime' => 'https://www.lime-shop.com/product/',
        'gloriaJeans' => 'https://www.gloria-jeans.ru/product/',
        'twelveStoreez' => 'https://12storeez.com/product/',
        'oodji' => 'https://www.oodji.com/product/',
        'sela' => 'https://www.sela.ru/eshop/',
        'loveRepublic' => 'https://www.loverepublic.ru/catalog/',
        'lichi' => 'https://lichi.com/ru/ru/product/',
        'monochrome' => 'https://monochrome.ru/catalog/',
        'ostin' => 'https://www.ostin.com/catalog/',
        'tvoe' => 'https://www.tvoe.ru/catalog/',
        'mango' => 'https://shop.mango.com/ru/',
        'finnFlare' => 'https://www.finn-flare.ru/catalog/',
        'henderson' => 'https://henderson.ru/catalog/',
        'ekonika' => 'https://www.ekonika.ru/catalog/',
        'respect' => 'https://respect-shoes.ru/catalog/',
        'pompa' => 'https://pompafashion.ru/catalog/',
        'charuel' => 'https://www.charuel.ru/catalog/',
        'tezenis' => 'https://www.tezenis.com/ru/',
        _ => '',
      };

  // Limits
  static const int freeOutfitsPerDay = 5;
  static const int feedPageSize = 20;
  static const int searchResultsLimit = 10;

  static String get apiRootUrl {
    const suffix = '/api/v1';
    if (baseUrl.endsWith(suffix)) {
      return baseUrl.substring(0, baseUrl.length - suffix.length);
    }
    return baseUrl;
  }
}
