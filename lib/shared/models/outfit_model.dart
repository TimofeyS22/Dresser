import 'package:equatable/equatable.dart';
import 'product_model.dart';

class OutfitModel extends Equatable {
  final String id;
  final String? itemIds;
  final String imageUrl;
  final String style;
  final String season;
  final String gender;
  final String? description;
  final String? aiDescription;
  final List<String> colors;
  final List<OutfitItemModel> items;
  final double? compatibilityScore;
  final double? qualityScore;
  final String? qualityGrade;
  final String? occasion;
  final List<String> bodyTypeTags;
  final Map<String, dynamic>? weatherConditions;
  final List<String> materials;
  final bool isAnalyzed;
  final bool isSaved;
  final DateTime createdAt;

  String get signalKey => itemIds ?? id;

  const OutfitModel({
    required this.id,
    this.itemIds,
    required this.imageUrl,
    required this.style,
    required this.season,
    required this.gender,
    this.description,
    this.aiDescription,
    this.colors = const [],
    this.items = const [],
    this.compatibilityScore,
    this.qualityScore,
    this.qualityGrade,
    this.occasion,
    this.bodyTypeTags = const [],
    this.weatherConditions,
    this.materials = const [],
    this.isAnalyzed = false,
    this.isSaved = false,
    required this.createdAt,
  });

  factory OutfitModel.fromJson(Map<String, dynamic> json) => OutfitModel(
        id: json['id']?.toString() ?? '',
        itemIds: json['item_ids'] as String?,
        imageUrl: json['image_url'] as String? ?? '',
        style: json['style'] as String? ?? 'casual',
        season: json['season'] as String? ?? 'all',
        gender: json['gender'] as String? ?? 'unisex',
        description: json['description'] as String?,
        aiDescription: json['ai_description'] as String?,
        colors: List<String>.from(json['colors'] ?? []),
        items: (json['items'] as List?)
                ?.map((e) =>
                    OutfitItemModel.fromJson(e as Map<String, dynamic>))
                .toList() ??
            [],
        compatibilityScore:
            (json['compatibility_score'] as num?)?.toDouble(),
        qualityScore: (json['quality_score'] as num?)?.toDouble(),
        qualityGrade: json['quality_grade'] as String?,
        occasion: json['occasion'] as String?,
        bodyTypeTags: List<String>.from(json['body_type_tags'] ?? []),
        weatherConditions: json['weather_conditions'] as Map<String, dynamic>?,
        materials: List<String>.from(json['materials'] ?? []),
        isAnalyzed: json['is_analyzed'] as bool? ?? false,
        isSaved: json['is_saved'] as bool? ?? false,
        createdAt: json['created_at'] != null
            ? DateTime.parse(json['created_at'] as String)
            : DateTime.now(),
      );

  Map<String, dynamic> toJson() => {
        'id': id,
        if (itemIds != null) 'item_ids': itemIds,
        'image_url': imageUrl,
        'style': style,
        'season': season,
        'gender': gender,
        'description': description,
        'ai_description': aiDescription,
        'colors': colors,
        'items': items.map((e) => e.toJson()).toList(),
        'compatibility_score': compatibilityScore,
        'quality_score': qualityScore,
        'quality_grade': qualityGrade,
        'occasion': occasion,
        'body_type_tags': bodyTypeTags,
        'weather_conditions': weatherConditions,
        'materials': materials,
        'is_analyzed': isAnalyzed,
        'is_saved': isSaved,
        'created_at': createdAt.toIso8601String(),
      };

  OutfitModel copyWith({bool? isSaved}) => OutfitModel(
        id: id,
        itemIds: itemIds,
        imageUrl: imageUrl,
        style: style,
        season: season,
        gender: gender,
        description: description,
        aiDescription: aiDescription,
        colors: colors,
        items: items,
        compatibilityScore: compatibilityScore,
        qualityScore: qualityScore,
        qualityGrade: qualityGrade,
        occasion: occasion,
        bodyTypeTags: bodyTypeTags,
        weatherConditions: weatherConditions,
        materials: materials,
        isAnalyzed: isAnalyzed,
        isSaved: isSaved ?? this.isSaved,
        createdAt: createdAt,
      );

  @override
  List<Object?> get props => [id, imageUrl, style, season, gender, isSaved, qualityScore, isAnalyzed];
}

class OutfitItemModel extends Equatable {
  final String id;
  final String category;
  final String? name;
  final String imageUrl;
  final String? color;
  final String? material;
  final String? fit;
  final List<double>? boundingBox;
  final List<ProductModel> similarProducts;

  const OutfitItemModel({
    required this.id,
    required this.category,
    this.name,
    required this.imageUrl,
    this.color,
    this.material,
    this.fit,
    this.boundingBox,
    this.similarProducts = const [],
  });

  factory OutfitItemModel.fromJson(Map<String, dynamic> json) =>
      OutfitItemModel(
        id: json['id']?.toString() ?? '',
        category: json['category'] as String? ?? '',
        name: json['name'] as String?,
        imageUrl: json['image_url'] as String? ?? '',
        color: json['color'] as String?,
        material: json['material'] as String?,
        fit: json['fit'] as String?,
        boundingBox: (json['bounding_box'] as List?)
            ?.map((e) => (e as num).toDouble())
            .toList(),
        similarProducts: (json['similar_products'] as List?)
                ?.map((e) =>
                    ProductModel.fromJson(e as Map<String, dynamic>))
                .toList() ??
            [],
      );

  Map<String, dynamic> toJson() => {
        'id': id,
        'category': category,
        'name': name,
        'image_url': imageUrl,
        'color': color,
        'material': material,
        'fit': fit,
        'bounding_box': boundingBox,
        'similar_products':
            similarProducts.map((e) => e.toJson()).toList(),
      };

  @override
  List<Object?> get props => [id, category, imageUrl, color, material, fit];
}
