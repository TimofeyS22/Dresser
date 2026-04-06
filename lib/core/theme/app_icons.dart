import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

abstract class AppIcons {
  static Widget home({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_home_filled' : 'ic_home', size, color);

  static Widget discover({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_discover_filled' : 'ic_discover', size, color);

  static Widget stylist({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_stylist_filled' : 'ic_stylist', size, color);

  static Widget shop({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_shop_filled' : 'ic_shop', size, color);

  static Widget wardrobe({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_wardrobe_filled' : 'ic_wardrobe', size, color);

  static Widget heart({double size = 24, Color? color, bool filled = false}) =>
      _svg(filled ? 'ic_heart_filled' : 'ic_heart', size, color);

  static Widget search({double size = 24, Color? color}) =>
      _svg('ic_search', size, color);

  static Widget profile({double size = 24, Color? color}) =>
      _svg('ic_profile', size, color);

  static Widget share({double size = 24, Color? color}) =>
      _svg('ic_share', size, color);

  static Widget settings({double size = 24, Color? color}) =>
      _svg('ic_settings', size, color);

  static Widget back({double size = 24, Color? color}) =>
      _svg('ic_back', size, color);

  static Widget _svg(String name, double size, Color? color) => SvgPicture.asset(
        'assets/icons/$name.svg',
        width: size,
        height: size,
        colorFilter: color != null
            ? ColorFilter.mode(color, BlendMode.srcIn)
            : null,
      );
}
