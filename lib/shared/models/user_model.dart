import 'package:equatable/equatable.dart';

import '../../core/services/subscription_service.dart';

class UserModel extends Equatable {
  final String id;
  final String email;
  final String? name;
  final String? avatarUrl;
  final UserProfile? profile;
  final SubscriptionPlan subscription;
  final DateTime createdAt;

  const UserModel({
    required this.id,
    required this.email,
    this.name,
    this.avatarUrl,
    this.profile,
    this.subscription = SubscriptionPlan.free,
    required this.createdAt,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    final subRaw = json['subscription_plan'] ?? json['subscription'] ?? 'free';
    final createdRaw = json['created_at'];

    return UserModel(
      id: (json['id'] ?? '').toString(),
      email: (json['email'] ?? '') as String,
      name: json['name'] as String?,
      avatarUrl: json['avatar_url'] as String?,
      profile: json['profile'] != null
          ? UserProfile.fromJson(json['profile'] as Map<String, dynamic>)
          : null,
      subscription: SubscriptionPlan.values.firstWhere(
        (e) => e.name == subRaw,
        orElse: () => SubscriptionPlan.free,
      ),
      createdAt: createdRaw != null
          ? DateTime.tryParse(createdRaw.toString()) ?? DateTime.now()
          : DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'email': email,
        'name': name,
        'avatar_url': avatarUrl,
        'profile': profile?.toJson(),
        'subscription': subscription.name,
        'created_at': createdAt.toIso8601String(),
      };

  @override
  List<Object?> get props =>
      [id, email, name, avatarUrl, profile, subscription, createdAt];
}

class UserProfile extends Equatable {
  final Gender gender;
  final int? age;
  final int? height;
  final int? weight;
  final String? bodyType;
  final List<String> favoriteStyles;
  final List<String> favoriteColors;
  final List<String> dislikedStyles;
  final String? budgetLevel;
  final String? city;
  final List<String> marketplaces;

  const UserProfile({
    this.gender = Gender.unisex,
    this.age,
    this.height,
    this.weight,
    this.bodyType,
    this.favoriteStyles = const [],
    this.favoriteColors = const [],
    this.dislikedStyles = const [],
    this.budgetLevel,
    this.city,
    this.marketplaces = const [],
  });

  static List<String> _parseStylePreferences(dynamic raw) {
    if (raw == null) return [];
    if (raw is List) return List<String>.from(raw);
    if (raw is Map) {
      return List<String>.from(
        (raw['favorite_styles'] as List?) ?? [],
      );
    }
    return [];
  }

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    final raw = json['style_preferences'];
    final isDict = raw is Map;

    return UserProfile(
      gender: Gender.values.firstWhere(
        (e) => e.name == json['gender'],
        orElse: () => Gender.unisex,
      ),
      age: json['age'] as int?,
      height: json['height'] as int?,
      weight: json['weight'] as int?,
      bodyType: json['body_type'] as String?,
      favoriteStyles: _parseStylePreferences(raw),
      favoriteColors: isDict
          ? List<String>.from((raw['favorite_colors'] as List?) ?? [])
          : [],
      dislikedStyles: isDict
          ? List<String>.from((raw['disliked_styles'] as List?) ?? [])
          : [],
      budgetLevel: json['budget_level'] as String?,
      city: json['city'] as String?,
      marketplaces: json['marketplaces'] != null
          ? List<String>.from(json['marketplaces'] as List)
          : [],
    );
  }

  Map<String, dynamic> toJson() => {
        'gender': gender.name,
        'age': age,
        'height': height,
        'weight': weight,
        'body_type': bodyType,
        'style_preferences': {
          'favorite_styles': favoriteStyles,
          'favorite_colors': favoriteColors,
          'disliked_styles': dislikedStyles,
        },
        'budget_level': budgetLevel,
        'city': city,
        'marketplaces': marketplaces,
      };

  @override
  List<Object?> get props => [
        gender,
        age,
        height,
        weight,
        bodyType,
        favoriteStyles,
        favoriteColors,
        dislikedStyles,
        budgetLevel,
        city,
        marketplaces,
      ];
}

enum Gender { male, female, unisex }

