part of 'today_bloc.dart';

sealed class TodayEvent extends Equatable {
  const TodayEvent();

  @override
  List<Object?> get props => [];
}

class LoadToday extends TodayEvent {
  const LoadToday();
}

class RejectOutfit extends TodayEvent {
  /// The comma-separated wardrobe item IDs (from OutfitModel.signalKey)
  final String signalKey;
  const RejectOutfit(this.signalKey);

  @override
  List<Object?> get props => [signalKey];
}

class ConfirmOutfit extends TodayEvent {
  final String signalKey;
  const ConfirmOutfit(this.signalKey);

  @override
  List<Object?> get props => [signalKey];
}

class SwapItem extends TodayEvent {
  final String signalKey;
  final String itemId;
  const SwapItem({required this.signalKey, required this.itemId});

  @override
  List<Object?> get props => [signalKey, itemId];
}
