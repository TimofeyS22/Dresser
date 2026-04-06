import 'package:dresser/shared/models/product_model.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final fullJson = <String, dynamic>{
    'id': 'prod-001',
    'external_id': 'wb-12345',
    'marketplace': 'wildberries',
    'name': 'Кроссовки мужские',
    'image_url': 'https://cdn.example.com/shoe.jpg',
    'images': ['https://cdn.example.com/shoe1.jpg', 'https://cdn.example.com/shoe2.jpg'],
    'price': 4990.0,
    'original_price': 7990.0,
    'rating': 4.7,
    'review_count': 312,
    'brand': 'Nike',
    'size': '42',
    'in_stock': true,
    'deep_link': 'https://www.wildberries.ru/catalog/12345',
    'similarity_score': 0.92,
    'is_saved': true,
  };

  group('ProductModel.fromJson', () {
    test('parses a complete JSON object', () {
      final product = ProductModel.fromJson(fullJson);

      expect(product.id, 'prod-001');
      expect(product.externalId, 'wb-12345');
      expect(product.marketplace, Marketplace.wildberries);
      expect(product.name, 'Кроссовки мужские');
      expect(product.imageUrl, 'https://cdn.example.com/shoe.jpg');
      expect(product.images.length, 2);
      expect(product.price, 4990.0);
      expect(product.originalPrice, 7990.0);
      expect(product.rating, 4.7);
      expect(product.reviewCount, 312);
      expect(product.brand, 'Nike');
      expect(product.size, '42');
      expect(product.inStock, true);
      expect(product.deepLink, 'https://www.wildberries.ru/catalog/12345');
      expect(product.similarityScore, 0.92);
      expect(product.isSaved, true);
    });

    test('handles null optional fields with defaults', () {
      final minimalJson = <String, dynamic>{
        'id': 'prod-002',
        'external_id': 'oz-999',
        'marketplace': 'ozon',
        'name': 'Рубашка',
        'image_url': 'https://cdn.example.com/shirt.jpg',
        'price': 2000,
        'deep_link': 'https://ozon.ru/product/999',
      };

      final product = ProductModel.fromJson(minimalJson);

      expect(product.originalPrice, isNull);
      expect(product.rating, isNull);
      expect(product.reviewCount, isNull);
      expect(product.brand, isNull);
      expect(product.size, isNull);
      expect(product.inStock, true);
      expect(product.images, isEmpty);
      expect(product.similarityScore, isNull);
      expect(product.isSaved, false);
    });

    test('defaults to wildberries for unknown marketplace', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..['marketplace'] = 'unknown_shop';

      final product = ProductModel.fromJson(json);
      expect(product.marketplace, Marketplace.wildberries);
    });

    test('handles integer price from JSON', () {
      final json = Map<String, dynamic>.from(fullJson)..['price'] = 5000;

      final product = ProductModel.fromJson(json);
      expect(product.price, 5000.0);
    });
  });

  group('ProductModel.toJson', () {
    test('serializes all fields', () {
      final product = ProductModel.fromJson(fullJson);
      final json = product.toJson();

      expect(json['id'], 'prod-001');
      expect(json['external_id'], 'wb-12345');
      expect(json['marketplace'], 'wildberries');
      expect(json['price'], 4990.0);
      expect(json['original_price'], 7990.0);
      expect(json['in_stock'], true);
      expect(json['is_saved'], true);
    });

    test('roundtrip preserves data', () {
      final original = ProductModel.fromJson(fullJson);
      final roundTripped = ProductModel.fromJson(original.toJson());

      expect(roundTripped, original);
    });
  });

  group('discountPercent', () {
    test('calculates correct discount', () {
      final product = ProductModel.fromJson(fullJson);
      // (7990 - 4990) / 7990 * 100 = 37.547...
      expect(product.discountPercent, closeTo(37.55, 0.01));
    });

    test('returns null when originalPrice is null', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..remove('original_price');

      final product = ProductModel.fromJson(json);
      expect(product.discountPercent, isNull);
    });

    test('returns null when originalPrice <= price', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..['original_price'] = 4990.0;

      final product = ProductModel.fromJson(json);
      expect(product.discountPercent, isNull);
    });

    test('returns null when originalPrice is less than price', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..['original_price'] = 3000.0;

      final product = ProductModel.fromJson(json);
      expect(product.discountPercent, isNull);
    });

    test('calculates 50% discount correctly', () {
      final json = Map<String, dynamic>.from(fullJson)
        ..['price'] = 500.0
        ..['original_price'] = 1000.0;

      final product = ProductModel.fromJson(json);
      expect(product.discountPercent, 50.0);
    });
  });

  group('Marketplace enum', () {
    test('displayName returns readable strings', () {
      expect(Marketplace.wildberries.displayName, 'Wildberries');
      expect(Marketplace.ozon.displayName, 'OZON');
      expect(Marketplace.lamoda.displayName, 'Lamoda');
      expect(Marketplace.yandexMarket.displayName, 'Яндекс.Маркет');
    });

    test('iconAsset returns asset paths', () {
      for (final m in Marketplace.values) {
        expect(m.iconAsset, startsWith('assets/images/'));
        expect(m.iconAsset, endsWith('.png'));
      }
    });
  });

  group('Equality', () {
    test('products with same props are equal', () {
      final a = ProductModel.fromJson(fullJson);
      final b = ProductModel.fromJson(fullJson);
      expect(a, b);
    });

    test('products with different ids are not equal', () {
      final other = Map<String, dynamic>.from(fullJson)..['id'] = 'different';
      expect(
        ProductModel.fromJson(fullJson),
        isNot(ProductModel.fromJson(other)),
      );
    });
  });
}
