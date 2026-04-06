import 'package:equatable/equatable.dart';

class WeatherModel extends Equatable {
  final double temperature;
  final double feelsLike;
  final int humidity;
  final double windSpeed;
  final String description;
  final String icon;
  final String city;
  final bool hasRain;
  final bool hasSnow;

  const WeatherModel({
    required this.temperature,
    required this.feelsLike,
    required this.humidity,
    required this.windSpeed,
    required this.description,
    required this.icon,
    required this.city,
    this.hasRain = false,
    this.hasSnow = false,
  });

  String get recommendation {
    if (temperature < -10) {
      return 'Сильный мороз — утепляйтесь по максимуму';
    } else if (temperature < 0) {
      return 'Мороз — не забудьте тёплую верхнюю одежду';
    } else if (temperature < 10) {
      return hasRain
          ? 'Прохладно и дождливо — возьмите зонт и куртку'
          : 'Прохладно — рекомендуем многослойность';
    } else if (temperature < 20) {
      return hasRain
          ? 'Тепло, но дождливо — лёгкая куртка и зонт'
          : 'Комфортная погода — идеально для лёгких слоёв';
    } else if (temperature < 30) {
      return 'Тепло — лёгкая одежда из натуральных тканей';
    } else {
      return 'Жарко — выбирайте максимально лёгкие вещи';
    }
  }

  String get temperatureFormatted =>
      '${temperature > 0 ? '+' : ''}${temperature.round()}°';

  factory WeatherModel.fromJson(Map<String, dynamic> json) {
    final main = json['main'] as Map<String, dynamic>;
    final weather =
        (json['weather'] as List).first as Map<String, dynamic>;
    final wind = json['wind'] as Map<String, dynamic>;

    return WeatherModel(
      temperature: (main['temp'] as num).toDouble(),
      feelsLike: (main['feels_like'] as num).toDouble(),
      humidity: main['humidity'] as int,
      windSpeed: (wind['speed'] as num).toDouble(),
      description: weather['description'] as String,
      icon: weather['icon'] as String,
      city: json['name'] as String? ?? '',
      hasRain: json['rain'] != null,
      hasSnow: json['snow'] != null,
    );
  }

  @override
  List<Object?> get props =>
      [temperature, feelsLike, humidity, windSpeed, city];
}
