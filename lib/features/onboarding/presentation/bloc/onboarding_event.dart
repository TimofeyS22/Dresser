part of 'onboarding_bloc.dart';

sealed class OnboardingEvent extends Equatable {
  const OnboardingEvent();

  @override
  List<Object?> get props => [];
}

final class UpdateGender extends OnboardingEvent {
  final String gender;
  const UpdateGender(this.gender);
  @override
  List<Object?> get props => [gender];
}

final class UpdateAge extends OnboardingEvent {
  final int age;
  const UpdateAge(this.age);
  @override
  List<Object?> get props => [age];
}

final class UpdateHeight extends OnboardingEvent {
  final double height;
  const UpdateHeight(this.height);
  @override
  List<Object?> get props => [height];
}

final class UpdateWeight extends OnboardingEvent {
  final double weight;
  const UpdateWeight(this.weight);
  @override
  List<Object?> get props => [weight];
}

final class UpdateBodyType extends OnboardingEvent {
  final String bodyType;
  const UpdateBodyType(this.bodyType);
  @override
  List<Object?> get props => [bodyType];
}

final class UpdateShoulderScale extends OnboardingEvent {
  final double shoulderScale;
  const UpdateShoulderScale(this.shoulderScale);
  @override
  List<Object?> get props => [shoulderScale];
}

final class UpdateWaistScale extends OnboardingEvent {
  final double waistScale;
  const UpdateWaistScale(this.waistScale);
  @override
  List<Object?> get props => [waistScale];
}

final class UpdateHipScale extends OnboardingEvent {
  final double hipScale;
  const UpdateHipScale(this.hipScale);
  @override
  List<Object?> get props => [hipScale];
}

final class UpdateMuscleTone extends OnboardingEvent {
  final double muscleTone;
  const UpdateMuscleTone(this.muscleTone);
  @override
  List<Object?> get props => [muscleTone];
}

final class UpdateStyles extends OnboardingEvent {
  final List<String> styles;
  const UpdateStyles(this.styles);
  @override
  List<Object?> get props => [styles];
}

final class UpdateFavoriteColors extends OnboardingEvent {
  final List<String> colors;
  const UpdateFavoriteColors(this.colors);
  @override
  List<Object?> get props => [colors];
}

final class UpdateBudget extends OnboardingEvent {
  final String budget;
  const UpdateBudget(this.budget);
  @override
  List<Object?> get props => [budget];
}

final class UpdateCity extends OnboardingEvent {
  final String city;
  const UpdateCity(this.city);
  @override
  List<Object?> get props => [city];
}

final class UpdateMarketplaces extends OnboardingEvent {
  final List<String> marketplaces;
  const UpdateMarketplaces(this.marketplaces);
  @override
  List<Object?> get props => [marketplaces];
}

final class SaveOnboardingData extends OnboardingEvent {
  const SaveOnboardingData();
}
