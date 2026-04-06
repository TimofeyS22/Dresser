import 'package:equatable/equatable.dart';

class ProductModel extends Equatable {
  final String id;
  final String? externalId;
  final Marketplace marketplace;
  final String name;
  final String imageUrl;
  final List<String> images;
  final double price;
  final double? originalPrice;
  final double? rating;
  final int? reviewCount;
  final String? brand;
  final String? category;
  final String? gender;
  final String? season;
  final Map<String, dynamic>? attributes;
  final String? size;
  final bool inStock;
  final String? deepLink;
  final double? similarityScore;
  final bool isSaved;

  const ProductModel({
    required this.id,
    this.externalId,
    required this.marketplace,
    required this.name,
    required this.imageUrl,
    this.images = const [],
    required this.price,
    this.originalPrice,
    this.rating,
    this.reviewCount,
    this.brand,
    this.category,
    this.gender,
    this.season,
    this.attributes,
    this.size,
    this.inStock = true,
    this.deepLink,
    this.similarityScore,
    this.isSaved = false,
  });

  double? get discountPercent {
    if (originalPrice == null || originalPrice! <= price) return null;
    return ((originalPrice! - price) / originalPrice! * 100);
  }

  String? get color => attributes?['color'] as String?;
  String? get material => attributes?['material'] as String?;

  factory ProductModel.fromJson(Map<String, dynamic> json) => ProductModel(
        id: json['id']?.toString() ?? '',
        externalId: json['external_id'] as String?,
        marketplace: Marketplace.fromApiName(json['marketplace'] as String?),
        name: json['name'] as String? ?? '',
        imageUrl: json['image_url'] as String? ?? '',
        images: List<String>.from(json['images'] ?? []),
        price: (json['price'] as num?)?.toDouble() ?? 0,
        originalPrice: (json['original_price'] as num?)?.toDouble(),
        rating: (json['rating'] as num?)?.toDouble(),
        reviewCount: json['review_count'] as int?,
        brand: json['brand'] as String?,
        category: json['category'] as String?,
        gender: json['gender'] as String?,
        season: json['season'] as String?,
        attributes: json['attributes'] is Map
            ? Map<String, dynamic>.from(json['attributes'] as Map)
            : null,
        size: json['size'] as String?,
        inStock: json['in_stock'] as bool? ?? true,
        deepLink: json['deep_link'] as String?,
        similarityScore:
            (json['similarity_score'] as num?)?.toDouble(),
        isSaved: json['is_saved'] as bool? ?? false,
      );

  Map<String, dynamic> toJson() => {
        'id': id,
        'external_id': externalId,
        'marketplace': marketplace.apiName,
        'name': name,
        'image_url': imageUrl,
        'images': images,
        'price': price,
        'original_price': originalPrice,
        'rating': rating,
        'review_count': reviewCount,
        'brand': brand,
        'category': category,
        'gender': gender,
        'season': season,
        'attributes': attributes,
        'size': size,
        'in_stock': inStock,
        'deep_link': deepLink,
        'similarity_score': similarityScore,
        'is_saved': isSaved,
      };

  @override
  List<Object?> get props => [id, marketplace, name, price];
}

enum Marketplace {
  befree,
  zarina,
  lime,
  gloriaJeans,
  twelveStoreez,
  oodji,
  sela,
  loveRepublic,
  lichi,
  monochrome,
  ostin,
  tvoe,
  mango,
  finnFlare,
  henderson,
  ekonika,
  respect,
  pompa,
  charuel,
  tezenis;

  static const _apiNameMap = <String, Marketplace>{
    'befree': befree,
    'zarina': zarina,
    'lime': lime,
    'gloria_jeans': gloriaJeans,
    '12storeez': twelveStoreez,
    'oodji': oodji,
    'sela': sela,
    'love_republic': loveRepublic,
    'lichi': lichi,
    'monochrome': monochrome,
    'ostin': ostin,
    'tvoe': tvoe,
    'mango': mango,
    'finn_flare': finnFlare,
    'henderson': henderson,
    'ekonika': ekonika,
    'respect': respect,
    'pompa': pompa,
    'charuel': charuel,
    'tezenis': tezenis,
  };

  static Marketplace fromApiName(String? raw) =>
      _apiNameMap[raw] ?? befree;

  String get apiName =>
      _apiNameMap.entries
          .firstWhere((e) => e.value == this, orElse: () => MapEntry(name, this))
          .key;

  String get displayName => switch (this) {
        Marketplace.befree => 'Befree',
        Marketplace.zarina => 'Zarina',
        Marketplace.lime => 'Lime',
        Marketplace.gloriaJeans => 'Gloria Jeans',
        Marketplace.twelveStoreez => '12 STOREEZ',
        Marketplace.oodji => 'oodji',
        Marketplace.sela => 'SELA',
        Marketplace.loveRepublic => 'Love Republic',
        Marketplace.lichi => 'LICHI',
        Marketplace.monochrome => 'MONOCHROME',
        Marketplace.ostin => "O'STIN",
        Marketplace.tvoe => 'ТВОЕ',
        Marketplace.mango => 'Mango',
        Marketplace.finnFlare => 'FINN FLARE',
        Marketplace.henderson => 'Henderson',
        Marketplace.ekonika => 'Ekonika',
        Marketplace.respect => 'Respect',
        Marketplace.pompa => 'POMPA',
        Marketplace.charuel => 'Charuel',
        Marketplace.tezenis => 'Tezenis',
      };

  String get baseUrl => switch (this) {
        Marketplace.befree => 'https://www.befree.ru',
        Marketplace.zarina => 'https://www.zarina.ru',
        Marketplace.lime => 'https://www.lime-shop.com',
        Marketplace.gloriaJeans => 'https://www.gloria-jeans.ru',
        Marketplace.twelveStoreez => 'https://12storeez.com',
        Marketplace.oodji => 'https://www.oodji.com',
        Marketplace.sela => 'https://www.sela.ru',
        Marketplace.loveRepublic => 'https://www.loverepublic.ru',
        Marketplace.lichi => 'https://lichi.com',
        Marketplace.monochrome => 'https://monochrome.ru',
        Marketplace.ostin => 'https://www.ostin.com',
        Marketplace.tvoe => 'https://www.tvoe.ru',
        Marketplace.mango => 'https://shop.mango.com/ru',
        Marketplace.finnFlare => 'https://www.finn-flare.ru',
        Marketplace.henderson => 'https://henderson.ru',
        Marketplace.ekonika => 'https://www.ekonika.ru',
        Marketplace.respect => 'https://respect-shoes.ru',
        Marketplace.pompa => 'https://pompafashion.ru',
        Marketplace.charuel => 'https://www.charuel.ru',
        Marketplace.tezenis => 'https://www.tezenis.com/ru',
      };

  String get iconAsset => 'assets/images/marketplace_logo.svg';
}
