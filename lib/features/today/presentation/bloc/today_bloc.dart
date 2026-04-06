import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/utils/result.dart';
import '../../../../shared/models/weather_model.dart';
import '../../data/models/daily_outfit.dart';
import '../../data/repositories/today_repository.dart';

part 'today_event.dart';
part 'today_state.dart';

class TodayBloc extends Bloc<TodayEvent, TodayState> {
  final TodayRepository _repository;

  TodayBloc({required TodayRepository repository})
      : _repository = repository,
        super(const TodayInitial()) {
    on<LoadToday>(_onLoad);
    on<RejectOutfit>(_onReject);
    on<ConfirmOutfit>(_onConfirm);
    on<SwapItem>(_onSwapItem);
  }

  Future<void> _onLoad(LoadToday event, Emitter<TodayState> emit) async {
    emit(const TodayLoading());
    final result = await _repository.loadDaily();
    result.when(
      success: (data) {
        if (data.outfits.isEmpty) {
          emit(TodayEmpty(wardrobeSize: data.wardrobeSize));
        } else {
          emit(TodayLoaded(
            outfits: data.outfits,
            weather: data.weather,
            currentIndex: 0,
            wardrobeSize: data.wardrobeSize,
          ));
        }
      },
      error: (failure) => emit(TodayError(failure.message)),
    );
  }

  Future<void> _onReject(RejectOutfit event, Emitter<TodayState> emit) async {
    final current = state;
    if (current is! TodayLoaded) return;

    _repository.rejectOutfit(event.signalKey);

    final next = current.currentIndex + 1;
    if (next >= current.outfits.length) {
      emit(TodayExhausted(weather: current.weather));
    } else {
      emit(current.copyWith(currentIndex: next));
    }
  }

  Future<void> _onConfirm(
      ConfirmOutfit event, Emitter<TodayState> emit) async {
    final current = state;
    if (current is! TodayLoaded) return;

    _repository.confirmOutfit(event.signalKey);

    emit(TodayConfirmed(
      outfit: current.outfits[current.currentIndex],
      weather: current.weather,
    ));
  }

  Future<void> _onSwapItem(SwapItem event, Emitter<TodayState> emit) async {
    final current = state;
    if (current is! TodayLoaded) return;
    _repository.rejectItem(outfitItemIds: event.signalKey, itemId: event.itemId);
  }
}
