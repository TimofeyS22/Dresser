import 'package:dresser/shared/models/weather_model.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  Map<String, dynamic> makeWeatherJson({
    double temp = 20.0,
    double feelsLike = 18.0,
    int humidity = 65,
    double windSpeed = 3.5,
    String description = 'clear sky',
    String icon = '01d',
    String city = 'Москва',
    bool withRain = false,
    bool withSnow = false,
  }) {
    return {
      'main': {
        'temp': temp,
        'feels_like': feelsLike,
        'humidity': humidity,
      },
      'weather': [
        {'description': description, 'icon': icon},
      ],
      'wind': {'speed': windSpeed},
      'name': city,
      if (withRain) 'rain': {'1h': 0.5},
      if (withSnow) 'snow': {'1h': 1.0},
    };
  }

  group('WeatherModel.fromJson', () {
    test('parses standard OpenWeatherMap response', () {
      final weather = WeatherModel.fromJson(makeWeatherJson());

      expect(weather.temperature, 20.0);
      expect(weather.feelsLike, 18.0);
      expect(weather.humidity, 65);
      expect(weather.windSpeed, 3.5);
      expect(weather.description, 'clear sky');
      expect(weather.icon, '01d');
      expect(weather.city, 'Москва');
      expect(weather.hasRain, false);
      expect(weather.hasSnow, false);
    });

    test('detects rain presence', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(withRain: true));
      expect(weather.hasRain, true);
    });

    test('detects snow presence', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(withSnow: true));
      expect(weather.hasSnow, true);
    });

    test('handles missing city name', () {
      final json = makeWeatherJson()..remove('name');
      final weather = WeatherModel.fromJson(json);
      expect(weather.city, '');
    });

    test('handles integer values in JSON', () {
      final json = makeWeatherJson();
      (json['main'] as Map<String, dynamic>)['temp'] = 25;
      (json['wind'] as Map<String, dynamic>)['speed'] = 5;

      final weather = WeatherModel.fromJson(json);
      expect(weather.temperature, 25.0);
      expect(weather.windSpeed, 5.0);
    });
  });

  group('recommendation', () {
    test('extreme cold below -10', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: -15));
      expect(weather.recommendation, contains('Сильный мороз'));
    });

    test('freezing between -10 and 0', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: -5));
      expect(weather.recommendation, contains('Мороз'));
      expect(weather.recommendation, contains('тёплую'));
    });

    test('cool without rain (0 to 10)', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 5));
      expect(weather.recommendation, contains('многослойность'));
    });

    test('cool with rain (0 to 10)', () {
      final weather = WeatherModel.fromJson(
        makeWeatherJson(temp: 5, withRain: true),
      );
      expect(weather.recommendation, contains('зонт'));
      expect(weather.recommendation, contains('куртку'));
    });

    test('mild without rain (10 to 20)', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 15));
      expect(weather.recommendation, contains('Комфортная'));
    });

    test('mild with rain (10 to 20)', () {
      final weather = WeatherModel.fromJson(
        makeWeatherJson(temp: 15, withRain: true),
      );
      expect(weather.recommendation, contains('зонт'));
    });

    test('warm (20 to 30)', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 25));
      expect(weather.recommendation, contains('натуральных'));
    });

    test('hot above 30', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 35));
      expect(weather.recommendation, contains('Жарко'));
    });

    test('boundary at exactly 0', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 0));
      expect(weather.recommendation, contains('многослойность'));
    });

    test('boundary at exactly 10', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 10));
      expect(weather.recommendation, contains('Комфортная'));
    });

    test('boundary at exactly 20', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 20));
      expect(weather.recommendation, contains('натуральных'));
    });

    test('boundary at exactly 30', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 30));
      expect(weather.recommendation, contains('Жарко'));
    });
  });

  group('temperatureFormatted', () {
    test('positive temperature shows + sign', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 22.6));
      expect(weather.temperatureFormatted, '+23°');
    });

    test('negative temperature shows - sign', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: -8.3));
      expect(weather.temperatureFormatted, '-8°');
    });

    test('zero shows without sign', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 0));
      expect(weather.temperatureFormatted, '0°');
    });

    test('rounds correctly', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: 15.5));
      expect(weather.temperatureFormatted, '+16°');
    });

    test('small negative rounds to zero', () {
      final weather = WeatherModel.fromJson(makeWeatherJson(temp: -0.3));
      expect(weather.temperatureFormatted, '0°');
    });
  });

  group('Equality', () {
    test('two models with same data are equal', () {
      final json = makeWeatherJson();
      final a = WeatherModel.fromJson(json);
      final b = WeatherModel.fromJson(json);
      expect(a, b);
    });

    test('models with different temperatures are not equal', () {
      final a = WeatherModel.fromJson(makeWeatherJson(temp: 10));
      final b = WeatherModel.fromJson(makeWeatherJson(temp: 20));
      expect(a, isNot(b));
    });
  });
}
