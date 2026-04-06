import 'package:equatable/equatable.dart';
import '../../../../shared/models/outfit_model.dart';
import '../../../../shared/models/weather_model.dart';

class DailyOutfit extends Equatable {
  final OutfitModel outfit;
  final String explanation;
  final double confidenceScore;
  final String? improvementSuggestion;

  const DailyOutfit({
    required this.outfit,
    required this.explanation,
    required this.confidenceScore,
    this.improvementSuggestion,
  });

  factory DailyOutfit.fromJson(Map<String, dynamic> json) {
    return DailyOutfit(
      outfit: OutfitModel.fromJson(json['outfit'] as Map<String, dynamic>),
      explanation: json['explanation'] as String? ?? '',
      confidenceScore: (json['confidence_score'] as num?)?.toDouble() ?? 0.5,
      improvementSuggestion: json['improvement_suggestion'] as String?,
    );
  }

  @override
  List<Object?> get props => [outfit.id, explanation, confidenceScore];
}

class DailyOutfitResponse extends Equatable {
  final List<DailyOutfit> outfits;
  final WeatherModel weather;
  final int wardrobeSize;

  const DailyOutfitResponse({
    required this.outfits,
    required this.weather,
    required this.wardrobeSize,
  });

  factory DailyOutfitResponse.fromJson(Map<String, dynamic> json) {
    final outfitsRaw = json['outfits'] as List? ?? [];
    final outfits = outfitsRaw
        .map((e) => DailyOutfit.fromJson(e as Map<String, dynamic>))
        .toList();

    WeatherModel weather;
    if (json['weather'] != null) {
      weather =
          WeatherModel.fromJson(json['weather'] as Map<String, dynamic>);
    } else {
      weather = const WeatherModel(
        temperature: 15,
        feelsLike: 13,
        humidity: 60,
        windSpeed: 3,
        description: '',
        icon: '03d',
        city: '',
      );
    }

    return DailyOutfitResponse(
      outfits: outfits,
      weather: weather,
      wardrobeSize: (json['wardrobe_size'] as num?)?.toInt() ?? 0,
    );
  }

  @override
  List<Object?> get props => [outfits, weather, wardrobeSize];
}
