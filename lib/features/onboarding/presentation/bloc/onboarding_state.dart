part of 'onboarding_bloc.dart';

class OnboardingState extends Equatable {
  final String gender;
  final int age;
  final double height;
  final double weight;
  final String bodyType;
  final double shoulderScale;
  final double waistScale;
  final double hipScale;
  final double muscleTone;
  final List<String> styles;
  final List<String> favoriteColors;
  final String budget;
  final String city;
  final List<String> marketplaces;
  final bool isSaving;
  final bool isSaved;
  final String? error;

  const OnboardingState({
    this.gender = 'Мужской',
    this.age = 25,
    this.height = 170,
    this.weight = 65,
    this.bodyType = 'Прямоугольник',
    this.shoulderScale = 0.5,
    this.waistScale = 0.5,
    this.hipScale = 0.5,
    this.muscleTone = 0.5,
    this.styles = const [],
    this.favoriteColors = const [],
    this.budget = 'Средний',
    this.city = '',
    this.marketplaces = const [],
    this.isSaving = false,
    this.isSaved = false,
    this.error,
  });

  OnboardingState copyWith({
    String? gender,
    int? age,
    double? height,
    double? weight,
    String? bodyType,
    double? shoulderScale,
    double? waistScale,
    double? hipScale,
    double? muscleTone,
    List<String>? styles,
    List<String>? favoriteColors,
    String? budget,
    String? city,
    List<String>? marketplaces,
    bool? isSaving,
    bool? isSaved,
    String? error,
  }) =>
      OnboardingState(
        gender: gender ?? this.gender,
        age: age ?? this.age,
        height: height ?? this.height,
        weight: weight ?? this.weight,
        bodyType: bodyType ?? this.bodyType,
        shoulderScale: shoulderScale ?? this.shoulderScale,
        waistScale: waistScale ?? this.waistScale,
        hipScale: hipScale ?? this.hipScale,
        muscleTone: muscleTone ?? this.muscleTone,
        styles: styles ?? this.styles,
        favoriteColors: favoriteColors ?? this.favoriteColors,
        budget: budget ?? this.budget,
        city: city ?? this.city,
        marketplaces: marketplaces ?? this.marketplaces,
        isSaving: isSaving ?? this.isSaving,
        isSaved: isSaved ?? this.isSaved,
        error: error,
      );

  @override
  List<Object?> get props => [
        gender,
        age,
        height,
        weight,
        bodyType,
        shoulderScale,
        waistScale,
        hipScale,
        muscleTone,
        styles,
        favoriteColors,
        budget,
        city,
        marketplaces,
        isSaving,
        isSaved,
        error,
      ];
}
