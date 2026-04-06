import '../../../../core/network/api_client.dart';
import '../models/daily_outfit.dart';

class TodayRemoteDataSource {
  final ApiClient _apiClient;

  const TodayRemoteDataSource(this._apiClient);

  Future<DailyOutfitResponse> getDailyOutfits(String city) async {
    final response = await _apiClient.get(
      '/outfits/daily',
      queryParameters: {'city': city},
    );
    final data = response.data;
    if (data is Map<String, dynamic>) {
      return DailyOutfitResponse.fromJson(data);
    }
    throw FormatException('Unexpected response format for /outfits/daily');
  }

  /// [outfitItemIds] is the comma-separated wardrobe item UUIDs from
  /// the outfit's `item_ids` field, used by the backend to track which
  /// real items were confirmed.
  Future<void> confirmOutfit(String outfitItemIds) async {
    await _apiClient.post(
      '/outfits/daily/confirm',
      data: {'outfit_id': outfitItemIds},
    );
  }

  Future<void> rejectOutfit(String outfitItemIds) async {
    await _apiClient.post(
      '/outfits/daily/reject',
      data: {'outfit_id': outfitItemIds},
    );
  }

  Future<void> rejectItem({
    required String outfitItemIds,
    required String itemId,
  }) async {
    await _apiClient.post(
      '/outfits/daily/reject-item',
      data: {'outfit_id': outfitItemIds, 'item_id': itemId},
    );
  }
}
