import 'package:get_it/get_it.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../network/api_client.dart';
import '../../features/auth/data/datasources/auth_local_datasource.dart';
import '../../features/auth/data/datasources/auth_remote_datasource.dart';
import '../../features/auth/data/repositories/auth_repository_impl.dart';
import '../../features/auth/domain/usecases/login_usecase.dart';
import '../../features/auth/domain/usecases/register_usecase.dart';
import '../../features/auth/presentation/bloc/auth_bloc.dart';
import '../../features/onboarding/presentation/bloc/onboarding_bloc.dart';
import '../../features/today/data/datasources/today_remote_datasource.dart';
import '../../features/today/data/repositories/today_repository.dart';
import '../../features/today/presentation/bloc/today_bloc.dart';
import '../../features/profile/data/datasources/profile_remote_datasource.dart';

final getIt = GetIt.instance;

Future<void> configureDependencies() async {
  await Hive.openBox('auth');
  await Hive.openBox('settings');
  await Hive.openBox('cache');

  // Core
  getIt.registerLazySingleton<ApiClient>(() => ApiClient());

  // Auth
  getIt.registerLazySingleton<AuthRemoteDataSource>(
    () => AuthRemoteDataSource(getIt<ApiClient>()),
  );
  getIt.registerLazySingleton<AuthLocalDataSource>(
    () => AuthLocalDataSource(),
  );
  getIt.registerLazySingleton<AuthRepositoryImpl>(
    () => AuthRepositoryImpl(
      remoteDataSource: getIt<AuthRemoteDataSource>(),
      localDataSource: getIt<AuthLocalDataSource>(),
    ),
  );
  getIt.registerLazySingleton<LoginUseCase>(
    () => LoginUseCase(getIt<AuthRepositoryImpl>()),
  );
  getIt.registerLazySingleton<RegisterUseCase>(
    () => RegisterUseCase(getIt<AuthRepositoryImpl>()),
  );
  getIt.registerFactory<AuthBloc>(
    () => AuthBloc(
      loginUseCase: getIt<LoginUseCase>(),
      registerUseCase: getIt<RegisterUseCase>(),
      localDataSource: getIt<AuthLocalDataSource>(),
    ),
  );

  // Onboarding
  getIt.registerFactory<OnboardingBloc>(() => OnboardingBloc());

  // Today
  getIt.registerLazySingleton<TodayRemoteDataSource>(
    () => TodayRemoteDataSource(getIt<ApiClient>()),
  );
  getIt.registerLazySingleton<TodayRepository>(
    () => TodayRepository(remote: getIt<TodayRemoteDataSource>()),
  );
  getIt.registerFactory<TodayBloc>(
    () => TodayBloc(repository: getIt<TodayRepository>()),
  );

  // Profile
  getIt.registerLazySingleton<ProfileRemoteDataSource>(
    () => ProfileRemoteDataSource(getIt<ApiClient>()),
  );
}
