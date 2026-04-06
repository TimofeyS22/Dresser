part of 'today_bloc.dart';

sealed class TodayState extends Equatable {
  const TodayState();

  @override
  List<Object?> get props => [];
}

class TodayInitial extends TodayState {
  const TodayInitial();
}

class TodayLoading extends TodayState {
  const TodayLoading();
}

class TodayLoaded extends TodayState {
  final List<DailyOutfit> outfits;
  final WeatherModel weather;
  final int currentIndex;
  final int wardrobeSize;

  const TodayLoaded({
    required this.outfits,
    required this.weather,
    required this.currentIndex,
    required this.wardrobeSize,
  });

  DailyOutfit get current => outfits[currentIndex];
  bool get hasNext => currentIndex < outfits.length - 1;
  int get totalOutfits => outfits.length;

  TodayLoaded copyWith({int? currentIndex}) => TodayLoaded(
        outfits: outfits,
        weather: weather,
        currentIndex: currentIndex ?? this.currentIndex,
        wardrobeSize: wardrobeSize,
      );

  @override
  List<Object?> get props => [outfits, weather, currentIndex, wardrobeSize];
}

class TodayEmpty extends TodayState {
  final int wardrobeSize;
  const TodayEmpty({required this.wardrobeSize});

  int get itemsNeeded => (10 - wardrobeSize).clamp(0, 10);

  @override
  List<Object?> get props => [wardrobeSize];
}

class TodayError extends TodayState {
  final String message;
  const TodayError(this.message);

  @override
  List<Object?> get props => [message];
}

class TodayExhausted extends TodayState {
  final WeatherModel weather;
  const TodayExhausted({required this.weather});

  @override
  List<Object?> get props => [weather];
}

class TodayConfirmed extends TodayState {
  final DailyOutfit outfit;
  final WeatherModel weather;
  const TodayConfirmed({required this.outfit, required this.weather});

  @override
  List<Object?> get props => [outfit, weather];
}
