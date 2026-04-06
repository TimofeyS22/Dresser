import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/network/api_client.dart';

part 'onboarding_event.dart';
part 'onboarding_state.dart';

class OnboardingBloc extends Bloc<OnboardingEvent, OnboardingState> {
  OnboardingBloc() : super(const OnboardingState()) {
    on<UpdateGender>((e, emit) => emit(state.copyWith(gender: e.gender)));
    on<UpdateAge>((e, emit) => emit(state.copyWith(age: e.age)));
    on<UpdateHeight>((e, emit) => emit(state.copyWith(height: e.height)));
    on<UpdateWeight>((e, emit) => emit(state.copyWith(weight: e.weight)));
    on<UpdateBodyType>((e, emit) => emit(state.copyWith(bodyType: e.bodyType)));
    on<UpdateShoulderScale>(
      (e, emit) => emit(state.copyWith(shoulderScale: e.shoulderScale)),
    );
    on<UpdateWaistScale>(
      (e, emit) => emit(state.copyWith(waistScale: e.waistScale)),
    );
    on<UpdateHipScale>(
      (e, emit) => emit(state.copyWith(hipScale: e.hipScale)),
    );
    on<UpdateMuscleTone>(
      (e, emit) => emit(state.copyWith(muscleTone: e.muscleTone)),
    );
    on<UpdateStyles>((e, emit) => emit(state.copyWith(styles: e.styles)));
    on<UpdateFavoriteColors>(
      (e, emit) => emit(state.copyWith(favoriteColors: e.colors)),
    );
    on<UpdateBudget>((e, emit) => emit(state.copyWith(budget: e.budget)));
    on<UpdateCity>((e, emit) => emit(state.copyWith(city: e.city)));
    on<UpdateMarketplaces>(
        (e, emit) => emit(state.copyWith(marketplaces: e.marketplaces)));
    on<SaveOnboardingData>(_onSave);
  }

  Future<void> _onSave(
    SaveOnboardingData event,
    Emitter<OnboardingState> emit,
  ) async {
    emit(state.copyWith(isSaving: true, error: null));

    try {
      final box = Hive.box('settings');
      final data = {
        'gender': state.gender,
        'age': state.age,
        'height': state.height,
        'weight': state.weight,
        'body_type': state.bodyType,
        'shoulder_scale': state.shoulderScale,
        'waist_scale': state.waistScale,
        'hip_scale': state.hipScale,
        'muscle_tone': state.muscleTone,
        'styles': state.styles,
        'favorite_colors': state.favoriteColors,
        'budget': state.budget,
        'city': state.city,
        'marketplaces': state.marketplaces,
      };
      await box.put('onboarding_data', data);
      await box.put('onboarding_completed', true);

      await _syncProfileToBackend(data);

      emit(state.copyWith(isSaving: false, isSaved: true));
    } catch (e) {
      emit(state.copyWith(
        isSaving: false,
        isSaved: false,
        error: 'Не удалось сохранить. Попробуйте ещё раз.',
      ));
    }
  }

  Future<void> _syncProfileToBackend(Map<String, dynamic> data) async {
    try {
      final authBox = Hive.box('auth');
      final token = authBox.get('access_token') as String?;
      if (token == null || token.isEmpty) return;

      final apiClient = getIt<ApiClient>();
      await apiClient.put('/auth/me/profile', data: {
        'gender': data['gender'],
        'age': data['age'],
        'height': data['height'],
        'weight': data['weight'],
        'body_type': data['body_type'],
        'style_preferences': {
          'favorite_styles': data['styles'] ?? [],
          'favorite_colors': data['favorite_colors'] ?? [],
        },
        'budget_level': data['budget'],
        'city': data['city'],
        'marketplaces': data['marketplaces'],
      });
    } catch (_) {
      // Profile sync is best-effort; onboarding should still complete
    }
  }
}
