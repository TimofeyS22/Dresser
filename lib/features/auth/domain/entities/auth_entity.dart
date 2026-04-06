import 'package:equatable/equatable.dart';

import '../../../../shared/models/user_model.dart';

class AuthTokens extends Equatable {
  final String accessToken;
  final String refreshToken;
  final UserModel? user;

  const AuthTokens({
    required this.accessToken,
    required this.refreshToken,
    this.user,
  });

  @override
  List<Object?> get props => [accessToken, refreshToken, user];
}
