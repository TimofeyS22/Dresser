import 'package:dresser/core/errors/failures.dart';
import 'package:dresser/core/utils/result.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Success', () {
    test('stores data correctly', () {
      const result = Success(42);
      expect(result.data, 42);
    });

    test('can hold a complex type', () {
      final result = Success({'key': 'value'});
      expect(result.data, isA<Map<String, String>>());
      expect(result.data['key'], 'value');
    });

    test('is a subtype of Result', () {
      const Result<int> result = Success(1);
      expect(result, isA<Success<int>>());
    });
  });

  group('Error', () {
    test('stores failure correctly', () {
      const failure = ServerFailure(message: 'boom');
      const result = Error<int>(failure);
      expect(result.failure, failure);
      expect(result.failure.message, 'boom');
    });

    test('is a subtype of Result', () {
      const Result<int> result = Error(ServerFailure());
      expect(result, isA<Error<int>>());
    });
  });

  group('ResultExtension', () {
    group('dataOrNull', () {
      test('returns data for Success', () {
        const Result<String> result = Success('hello');
        expect(result.dataOrNull, 'hello');
      });

      test('returns null for Error', () {
        const Result<String> result = Error(NetworkFailure());
        expect(result.dataOrNull, isNull);
      });
    });

    group('failureOrNull', () {
      test('returns null for Success', () {
        const Result<int> result = Success(10);
        expect(result.failureOrNull, isNull);
      });

      test('returns failure for Error', () {
        const failure = AuthFailure(message: 'bad creds');
        const Result<int> result = Error(failure);
        expect(result.failureOrNull, failure);
      });
    });

    group('when', () {
      test('calls success callback for Success', () {
        const Result<int> result = Success(5);

        final output = result.when(
          success: (data) => 'Got $data',
          error: (failure) => 'Failed: ${failure.message}',
        );

        expect(output, 'Got 5');
      });

      test('calls error callback for Error', () {
        const Result<int> result = Error(
          ServerFailure(message: 'timeout'),
        );

        final output = result.when(
          success: (data) => 'Got $data',
          error: (failure) => 'Failed: ${failure.message}',
        );

        expect(output, 'Failed: timeout');
      });

      test('can return different types via when', () {
        const Result<String> result = Success('test');

        final number = result.when(
          success: (data) => data.length,
          error: (_) => -1,
        );

        expect(number, 4);
      });
    });
  });

  group('Sealed class exhaustiveness', () {
    test('switch expression covers all cases', () {
      const Result<int> success = Success(1);
      const Result<int> error = Error(ServerFailure());

      final successResult = switch (success) {
        Success<int> s => s.data,
        Error<int> _ => -1,
      };
      expect(successResult, 1);

      final errorResult = switch (error) {
        Success<int> _ => 0,
        Error<int> e => e.failure.message,
      };
      expect(errorResult, 'Ошибка сервера');
    });
  });
}
