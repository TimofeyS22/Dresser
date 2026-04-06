import '../../../../core/utils/result.dart';
import '../entities/auth_entity.dart';
import '../../data/repositories/auth_repository_impl.dart';

class LoginUseCase {
  final AuthRepositoryImpl _repository;

  const LoginUseCase(this._repository);

  Future<Result<AuthTokens>> call(String email, String password) {
    return _repository.login(email, password);
  }
}
