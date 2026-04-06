import '../errors/failures.dart';

sealed class Result<T> {
  const Result();
}

class Success<T> extends Result<T> {
  final T data;
  const Success(this.data);
}

class Error<T> extends Result<T> {
  final Failure failure;
  const Error(this.failure);
}

extension ResultExtension<T> on Result<T> {
  T? get dataOrNull => switch (this) {
        Success<T> s => s.data,
        Error<T> _ => null,
      };

  Failure? get failureOrNull => switch (this) {
        Success<T> _ => null,
        Error<T> e => e.failure,
      };

  R when<R>({
    required R Function(T data) success,
    required R Function(Failure failure) error,
  }) =>
      switch (this) {
        Success<T> s => success(s.data),
        Error<T> e => error(e.failure),
      };
}
