import '../../../../core/utils/result.dart';
import '../entities/auth_entity.dart';
import '../../data/repositories/auth_repository_impl.dart';

class RegisterUseCase {
  final AuthRepositoryImpl _repository;

  const RegisterUseCase(this._repository);

  Future<Result<AuthTokens>> call(
    String email,
    String password,
    String name,
  ) {
    return _repository.register(email, password, name);
  }
}
