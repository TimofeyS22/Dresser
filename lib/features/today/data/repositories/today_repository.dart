import 'package:dio/dio.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../../../../core/errors/failures.dart';
import '../../../../core/utils/result.dart';
import '../datasources/today_remote_datasource.dart';
import '../models/daily_outfit.dart';

class TodayRepository {
  final TodayRemoteDataSource _remote;

  const TodayRepository({required TodayRemoteDataSource remote})
      : _remote = remote;

  Future<Result<DailyOutfitResponse>> loadDaily() async {
    try {
      final city = _getUserCity();
      final response = await _remote.getDailyOutfits(city);
      return Success(response);
    } on DioException catch (e) {
      return Error(_handleDio(e));
    } catch (e) {
      return const Error(ServerFailure());
    }
  }

  Future<Result<void>> confirmOutfit(String outfitItemIds) async {
    try {
      await _remote.confirmOutfit(outfitItemIds);
      return const Success(null);
    } catch (_) {
      return const Error(ServerFailure(message: 'Не удалось подтвердить'));
    }
  }

  Future<Result<void>> rejectOutfit(String outfitItemIds) async {
    try {
      await _remote.rejectOutfit(outfitItemIds);
      return const Success(null);
    } catch (_) {
      return const Error(ServerFailure(message: 'Не удалось отклонить'));
    }
  }

  Future<Result<void>> rejectItem({
    required String outfitItemIds,
    required String itemId,
  }) async {
    try {
      await _remote.rejectItem(outfitItemIds: outfitItemIds, itemId: itemId);
      return const Success(null);
    } catch (_) {
      return const Error(ServerFailure());
    }
  }

  String _getUserCity() {
    try {
      final box = Hive.box('settings');
      final data = box.get('onboarding_data');
      if (data is Map) {
        final city = data['city'] as String?;
        if (city != null && city.isNotEmpty) return city;
      }
    } catch (_) {}
    return 'Москва';
  }

  Failure _handleDio(DioException e) {
    if (e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.receiveTimeout ||
        e.type == DioExceptionType.connectionError) {
      return const NetworkFailure();
    }
    return const ServerFailure();
  }
}
