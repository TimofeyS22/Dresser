import 'package:flutter/material.dart';

abstract class AppColors {
  // Luxury core palette
  static const Color noir950 = Color(0xFF111214);
  static const Color porcelain050 = Color(0xFFF8F4EE);
  static const Color graphite700 = Color(0xFF343741);
  static const Color graphite500 = Color(0xFF6A707D);
  static const Color graphite300 = Color(0xFFB2B8C2);
  static const Color burgundy600 = Color(0xFF7E1F36);
  static const Color champagneGold400 = Color(0xFFC8A97E);
  static const Color sage500 = Color(0xFF6C8B74);

  // Primary palette
  static const Color primary = noir950;
  static const Color secondary = porcelain050;
  static const Color accent = champagneGold400;

  // Backgrounds
  static const Color background = Color(0xFFFFFFFF);
  static const Color surface = Color(0xFFFAFAFA);
  static const Color surfaceVariant = Color(0xFFF2F2F7);

  // Text
  static const Color textPrimary = Color(0xFF1A1A1A);
  static const Color textSecondary = Color(0xFF8E8E93);
  static const Color textTertiary = Color(0xFFAEAEB2);
  static const Color textOnPrimary = Color(0xFFFFFFFF);
  static const Color textOnAccent = Color(0xFFFFFFFF);

  // Semantic
  static const Color error = Color(0xFFB84A4A);
  static const Color success = Color(0xFF4F8B66);
  static const Color warning = Color(0xFFBE8A44);
  static const Color info = Color(0xFF4D7AA8);

  // Borders & Dividers
  static const Color border = Color(0xFFE5E5EA);
  static const Color divider = Color(0xFFF2F2F7);

  // Shimmer
  static const Color shimmerBase = Color(0xFFE0E0E0);
  static const Color shimmerHighlight = Color(0xFFF5F5F5);

  // Brand colors
  static const Color befree = Color(0xFF1A1A1A);
  static const Color zarina = Color(0xFFB8860B);
  static const Color lime = Color(0xFF6B8E23);
  static const Color gloriaJeans = Color(0xFF2E5090);
  static const Color twelveStoreez = Color(0xFF3C3C3C);
  static const Color oodji = Color(0xFFE91E63);
  static const Color sela = Color(0xFF00897B);
  static const Color loveRepublic = Color(0xFFC62828);
  static const Color lichi = Color(0xFFD4A373);
  static const Color monochrome = Color(0xFF212121);
  static const Color ostin = Color(0xFF009688);
  static const Color tvoe = Color(0xFFFF6F00);
  static const Color mango = Color(0xFF2D2D2D);
  static const Color finnFlare = Color(0xFF1565C0);
  static const Color henderson = Color(0xFF37474F);
  static const Color ekonika = Color(0xFFAD1457);
  static const Color respect = Color(0xFF5D4037);
  static const Color pompa = Color(0xFF880E4F);
  static const Color charuel = Color(0xFF7B1FA2);
  static const Color tezenis = Color(0xFFD50000);

  // Swipe feedback
  static const Color swipeLike = Color(0xFF4ADE80);
  static const Color swipeLikeBg = Color(0xFF2E7D4E);
  static const Color swipeDislike = Color(0xFFF87171);
  static const Color swipeDislikeBg = Color(0xFF9B2D3F);
  static const Color swipeSuperLike = Color(0xFFFFD700);

  // Context colour stories
  static const Color weatherSky = Color(0xFF6B8EAE);
  static const Color weatherSkyLight = Color(0xFFE8F0F6);
  static const Color styleDnaGold = Color(0xFFD4AF6E);
  static const Color styleDnaGoldLight = Color(0xFFFAF4EB);
  static const Color shopCool = Color(0xFF8B7EA6);
  static const Color shopCoolLight = Color(0xFFF3F0F8);
  static const Color trendRose = Color(0xFFB67B7B);
  static const Color trendRoseLight = Color(0xFFFAF2F2);
  static const Color calendarMint = Color(0xFF6BA895);
  static const Color calendarMintLight = Color(0xFFEDF7F4);

  // Brand signature gradients
  static const LinearGradient brandGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [burgundy600, Color(0xFF4A1224)],
  );
  static const LinearGradient warmGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [champagneGold400, Color(0xFFB8956A)],
  );
  static const LinearGradient subtleGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFFF8F4EE), Color(0xFFF0EAE0)],
  );

  static const LinearGradient heroGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [burgundy600, Color(0xFF3D0F1E), noir950],
    stops: [0.0, 0.6, 1.0],
  );
  static const LinearGradient luxuryShimmer = LinearGradient(
    begin: Alignment(-1, -0.3),
    end: Alignment(1, 0.3),
    colors: [champagneGold400, Color(0xFFE8D5B5), champagneGold400],
    stops: [0.0, 0.5, 1.0],
  );
  static const LinearGradient editorialGradient = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [porcelain050, Color(0xFFF5EDE2), Color(0xFFEDE3D5)],
  );
  static const LinearGradient burgundyToGold = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [burgundy600, champagneGold400],
  );
  static const LinearGradient darkHeroGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF2A0F18), Color(0xFF0A0B0D)],
  );
  static const LinearGradient premiumCta = LinearGradient(
    begin: Alignment.centerLeft,
    end: Alignment.centerRight,
    colors: [noir950, graphite700],
  );

  // Dark context tints
  static const Color darkWeatherSky = Color(0xFF3A5A78);
  static const Color darkStyleDnaGold = Color(0xFF6E5934);
  static const Color darkShopCool = Color(0xFF4A3F64);
  static const Color darkTrendRose = Color(0xFF6B3F3F);
  static const Color darkCalendarMint = Color(0xFF3A6B5A);

  // Dark theme
  static const Color darkBackground = Color(0xFF0A0B0D);
  static const Color darkSurface = Color(0xFF131519);
  static const Color darkSurfaceVariant = Color(0xFF1C1F26);
  static const Color darkAccent = Color(0xFFD2B186);
  static const Color darkTextPrimary = Color(0xFFF0F1F4);
  static const Color darkTextSecondary = Color(0xFF8A8F9B);
  static const Color darkTextTertiary = Color(0xFF5C6170);
  static const Color darkBorder = Color(0xFF262B36);
}
