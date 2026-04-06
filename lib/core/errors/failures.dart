import 'package:equatable/equatable.dart';

abstract class Failure extends Equatable {
  final String message;
  final int? code;

  const Failure({required this.message, this.code});

  @override
  List<Object?> get props => [message, code];
}

class ServerFailure extends Failure {
  const ServerFailure({super.message = 'Ошибка сервера', super.code});
}

class NetworkFailure extends Failure {
  const NetworkFailure({super.message = 'Нет подключения к интернету'});
}

class AuthFailure extends Failure {
  const AuthFailure({super.message = 'Ошибка авторизации'});
}

class CacheFailure extends Failure {
  const CacheFailure({super.message = 'Ошибка кэширования'});
}

class ValidationFailure extends Failure {
  const ValidationFailure({required super.message});
}

class RateLimitFailure extends Failure {
  const RateLimitFailure({
    super.message = 'Превышен лимит. Обновите подписку для продолжения',
  });
}

class SubscriptionRequiredFailure extends Failure {
  const SubscriptionRequiredFailure({
    super.message = 'Эта функция доступна по подписке Premium',
  });
}
