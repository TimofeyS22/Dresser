import 'package:dresser/core/services/subscription_service.dart';
import 'package:dresser/shared/models/user_model.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final testDate = DateTime.utc(2025, 6, 15, 12, 0, 0);

  final fullJson = <String, dynamic>{
    'id': 'user-123',
    'email': 'test@example.com',
    'name': 'Иван Петров',
    'avatar_url': 'https://cdn.example.com/avatar.jpg',
    'profile': {
      'gender': 'male',
      'age': 28,
      'height': 180,
      'weight': 75,
      'body_type': 'athletic',
      'style_preferences': ['casual', 'streetwear'],
      'budget_level': 'medium',
      'city': 'Москва',
      'marketplaces': ['wildberries', 'ozon'],
    },
    'subscription': 'premium',
    'created_at': testDate.toIso8601String(),
  };

  group('UserModel.fromJson', () {
    test('parses a complete JSON object', () {
      final user = UserModel.fromJson(fullJson);

      expect(user.id, 'user-123');
      expect(user.email, 'test@example.com');
      expect(user.name, 'Иван Петров');
      expect(user.avatarUrl, 'https://cdn.example.com/avatar.jpg');
      expect(user.subscription, SubscriptionPlan.premium);
      expect(user.createdAt, testDate);
    });

    test('parses profile nested object', () {
      final user = UserModel.fromJson(fullJson);
      final profile = user.profile!;

      expect(profile.gender, Gender.male);
      expect(profile.age, 28);
      expect(profile.height, 180);
      expect(profile.weight, 75);
      expect(profile.bodyType, 'athletic');
      expect(profile.favoriteStyles, ['casual', 'streetwear']);
      expect(profile.budgetLevel, 'medium');
      expect(profile.city, 'Москва');
      expect(profile.marketplaces, ['wildberries', 'ozon']);
    });

    test('handles null optional fields', () {
      final minimalJson = <String, dynamic>{
        'id': 'user-456',
        'email': 'minimal@example.com',
        'created_at': testDate.toIso8601String(),
      };

      final user = UserModel.fromJson(minimalJson);

      expect(user.name, isNull);
      expect(user.avatarUrl, isNull);
      expect(user.profile, isNull);
      expect(user.subscription, SubscriptionPlan.free);
    });

    test('defaults subscription to free for unknown value', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..['subscription'] = 'nonexistent';

      final user = UserModel.fromJson(json);
      expect(user.subscription, SubscriptionPlan.free);
    });
  });

  group('UserModel.toJson', () {
    test('serializes all fields', () {
      final user = UserModel.fromJson(fullJson);
      final json = user.toJson();

      expect(json['id'], 'user-123');
      expect(json['email'], 'test@example.com');
      expect(json['name'], 'Иван Петров');
      expect(json['avatar_url'], 'https://cdn.example.com/avatar.jpg');
      expect(json['subscription'], 'premium');
      expect(json['created_at'], testDate.toIso8601String());
    });

    test('serializes nested profile', () {
      final user = UserModel.fromJson(fullJson);
      final profileJson = user.toJson()['profile'] as Map<String, dynamic>;

      expect(profileJson['gender'], 'male');
      expect(profileJson['age'], 28);
      expect(profileJson['city'], 'Москва');
    });

    test('profile is null when not provided', () {
      final user = UserModel(
        id: 'x',
        email: 'x@test.com',
        createdAt: testDate,
      );
      expect(user.toJson()['profile'], isNull);
    });
  });

  group('UserModel.toJson / fromJson roundtrip', () {
    test('produces identical model', () {
      final original = UserModel.fromJson(fullJson);
      final roundTripped = UserModel.fromJson(original.toJson());

      expect(roundTripped, original);
    });
  });

  group('Equality', () {
    test('two models with same data are equal', () {
      final a = UserModel.fromJson(fullJson);
      final b = UserModel.fromJson(fullJson);
      expect(a, b);
    });

    test('models with different ids are not equal', () {
      final other = Map<String, dynamic>.from(fullJson)..['id'] = 'different';
      final a = UserModel.fromJson(fullJson);
      final b = UserModel.fromJson(other);
      expect(a, isNot(b));
    });
  });

  group('UserProfile equality', () {
    test('two profiles with same data are equal', () {
      final jsonProfile = fullJson['profile'] as Map<String, dynamic>;
      final a = UserProfile.fromJson(jsonProfile);
      final b = UserProfile.fromJson(jsonProfile);
      expect(a, b);
    });
  });

  group('Gender enum', () {
    test('has expected values', () {
      expect(Gender.values.length, 3);
      expect(Gender.values, contains(Gender.male));
      expect(Gender.values, contains(Gender.female));
      expect(Gender.values, contains(Gender.unisex));
    });
  });
}
