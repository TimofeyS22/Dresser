import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:get_it/get_it.dart';
import 'package:go_router/go_router.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/constants/api_constants.dart';
import '../../../../core/network/api_client.dart';
import '../../../../core/services/notification_service.dart';
import '../../../../core/services/subscription_service.dart';
import '../../../../core/utils/haptics.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/theme/theme_mode_controller.dart';
import '../../../../shared/widgets/app_cached_image.dart';
import '../../../../shared/widgets/app_entrance.dart';
import 'legal_page.dart';
import '../../../../shared/widgets/app_screen_state.dart';
import '../../../../shared/widgets/app_tap_scale.dart';
import '../../../../shared/models/user_model.dart';
import '../../../auth/presentation/bloc/auth_bloc.dart';

class ProfilePage extends StatefulWidget {
  const ProfilePage({super.key});

  @override
  State<ProfilePage> createState() => _ProfilePageState();
}

class _ProfilePageState extends State<ProfilePage> {
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    AppHaptics.navigate();
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      body: SafeArea(
        child: BlocConsumer<AuthBloc, AuthState>(
          listener: (context, state) {
            if (state is AuthUnauthenticated) {
              context.go('/login');
            }
          },
          builder: (context, state) {
            if (state is AuthLoading || state is AuthInitial) {
              return _buildProfileSkeleton(context);
            }
            if (state is AuthError) {
              return AppScreenState(
                type: ScreenStateType.error,
                title: 'Не удалось загрузить профиль',
                message: state.message,
                actionLabel: 'Повторить',
                onAction: () => context.read<AuthBloc>().add(const CheckAuthStatus()),
              );
            }
            final user = state is AuthAuthenticated ? state.user : null;
            final onboardingData = _getOnboardingData();

            return ListView(
              controller: _scrollController,
              padding: const EdgeInsets.symmetric(
                horizontal: AppSpacing.screenPadding,
              ),
              children: [
                AppSpacing.vLg,
                AppEntrance(
                  delay: const Duration(milliseconds: 60),
                  child: _buildAvatar(context, user),
                ),
                AppSpacing.vMd,
                AppEntrance(
                  delay: const Duration(milliseconds: 100),
                  child: _buildName(context, user),
                ),
                AppSpacing.vLg,
                AppEntrance(
                  delay: const Duration(milliseconds: 160),
                  child: _buildSubscriptionCard(context, user),
                ),
                AppSpacing.vLg,
                AppEntrance(
                  delay: const Duration(milliseconds: 200),
                  child: _buildSettingsSection(context, onboardingData),
                ),
                AppSpacing.vXxl,
              ],
            );
          },
        ),
      ),
    );
  }

  Map<String, dynamic>? _getOnboardingData() {
    try {
      final box = Hive.box('settings');
      return box.get('onboarding_data') as Map<String, dynamic>?;
    } catch (_) {
      return null;
    }
  }

  Widget _buildAvatar(BuildContext context, UserModel? user) {
    return Center(
      child: Stack(
        children: [
          Container(
            width: 96,
            height: 96,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  Theme.of(context).colorScheme.surfaceContainerHighest,
                  Theme.of(context).colorScheme.tertiary.withValues(alpha: 0.2),
                ],
              ),
            ),
            child: (user?.avatarUrl != null && user!.avatarUrl!.trim().isNotEmpty)
                ? ClipOval(
                    child: AppCachedImage(
                      imageUrl: user!.avatarUrl!,
                      width: 96,
                      height: 96,
                      fit: BoxFit.cover,
                    ),
                  )
                : Center(
                    child: Text(
                      _getInitials(user),
                      style: AppTypography.displaySmall.copyWith(
                        color: Theme.of(context).colorScheme.tertiary,
                      ),
                    ),
                  ),
          ),
          Positioned(
            bottom: 0,
            right: 0,
            child: AppTapScale(
              onTap: () => context.push('/onboarding?edit=true'),
              child: Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: Theme.of(context).colorScheme.tertiary,
                ),
                child: const Icon(Iconsax.edit_2, size: 18, color: Colors.white),
              ),
            ),
          ),
        ],
      ),
    );
  }

  String _getInitials(UserModel? user) {
    if (user?.name != null && user!.name!.isNotEmpty) {
      final parts = user.name!.split(' ');
      if (parts.length >= 2) return '${parts[0][0]}${parts[1][0]}'.toUpperCase();
      return parts[0][0].toUpperCase();
    }
    return 'D';
  }

  Widget _buildName(BuildContext context, UserModel? user) {
    return Column(
      children: [
        Text(
          user?.name ?? 'Пользователь Dresser',
          style: AppTypography.headlineMedium.copyWith(
            color: Theme.of(context).colorScheme.onSurface,
          ),
          textAlign: TextAlign.center,
        ),
        AppSpacing.vXs,
        Text(user?.email ?? '', style: AppTypography.bodySmall, textAlign: TextAlign.center),
      ],
    );
  }

  Widget _buildSubscriptionCard(BuildContext context, UserModel? user) {
    final isPremium = user?.subscription == SubscriptionPlan.premium || user?.subscription == SubscriptionPlan.pro;
    final scheme = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.all(AppSpacing.screenPadding),
      decoration: BoxDecoration(
        gradient: isPremium
            ? LinearGradient(colors: [scheme.onSurface, scheme.onSurface.withValues(alpha: 0.85)])
            : null,
        color: isPremium ? null : scheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
      ),
      child: Row(
        children: [
          Container(
            width: 48, height: 48,
            decoration: BoxDecoration(
              color: scheme.tertiary.withValues(alpha: isPremium ? 0.2 : 0.1),
              borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            ),
            child: Icon(isPremium ? Iconsax.crown5 : Iconsax.crown, color: scheme.tertiary, size: 24),
          ),
          AppSpacing.hMd,
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(isPremium ? 'Premium' : 'Free',
                    style: AppTypography.titleMedium.copyWith(color: isPremium ? scheme.surface : scheme.onSurface)),
                AppSpacing.vXs,
                Text(
                  isPremium ? 'Все функции доступны' : '${SubscriptionService.limits.dailyOutfits} образов в день',
                  style: AppTypography.bodySmall.copyWith(
                    color: isPremium ? scheme.surface.withValues(alpha: 0.7) : scheme.onSurface.withValues(alpha: 0.65),
                  ),
                ),
              ],
            ),
          ),
          if (!isPremium)
            FilledButton(
              onPressed: () => context.push('/subscription'),
              style: FilledButton.styleFrom(
                backgroundColor: scheme.tertiary,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd)),
                padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.sm),
              ),
              child: Text('Premium', style: AppTypography.labelMedium.copyWith(color: Colors.white)),
            ),
        ],
      ),
    );
  }

  Widget _buildSettingsSection(BuildContext context, Map<String, dynamic>? onboardingData) {
    final city = onboardingData?['city'] as String? ?? 'Не указан';

    final settings = [
      _SettingItem(icon: Iconsax.ruler, title: 'Параметры тела', action: _SettingAction.editBody),
      _SettingItem(icon: Iconsax.brush_1, title: 'Стилевые предпочтения', action: _SettingAction.editStyle),
      _SettingItem(
        icon: Iconsax.moon, title: 'Тема приложения',
        trailing: ThemeModeController.label(ThemeModeController.mode.value),
        action: _SettingAction.theme,
      ),
      _SettingItem(
        icon: Iconsax.location, title: 'Город',
        trailing: city.isNotEmpty ? city : 'Не указан',
        action: _SettingAction.editCity,
      ),
      _SettingItem(icon: Iconsax.notification, title: 'Уведомления', action: _SettingAction.notifications),
      _SettingItem(icon: Iconsax.document_text, title: 'Условия использования', action: _SettingAction.terms),
      _SettingItem(icon: Iconsax.shield_tick, title: 'Политика конфиденциальности', action: _SettingAction.privacy),
      _SettingItem(icon: Iconsax.info_circle, title: 'О приложении', action: _SettingAction.about),
      _SettingItem(icon: Iconsax.logout, title: 'Выйти', isDestructive: true, action: _SettingAction.logout),
    ];

    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft, end: Alignment.bottomRight,
          colors: [
            Theme.of(context).colorScheme.surfaceContainerHighest.withValues(alpha: 0.68),
            Theme.of(context).colorScheme.surface,
          ],
        ),
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
      ),
      child: Column(
        children: settings.map((item) {
          return AppTapScale(
            onTap: () {
              if (item.isDestructive) {
                _showLogoutDialog(context);
              } else {
                _handleSettingTap(context, item, onboardingData);
              }
            },
            child: ListTile(
              minVerticalPadding: 10,
              contentPadding: EdgeInsets.zero,
              leading: Container(
                width: 44, height: 44,
                decoration: BoxDecoration(
                  color: item.isDestructive
                      ? AppColors.error.withValues(alpha: 0.1)
                      : Theme.of(context).colorScheme.surfaceContainerHighest,
                  borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
                ),
                child: Icon(item.icon, size: 20,
                    color: item.isDestructive ? AppColors.error : Theme.of(context).colorScheme.onSurface),
              ),
              title: Text(item.title,
                  style: AppTypography.bodyMedium.copyWith(
                      color: item.isDestructive ? AppColors.error : Theme.of(context).colorScheme.onSurface)),
              trailing: item.isDestructive
                  ? null
                  : Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        if (item.trailing != null)
                          Flexible(
                            child: Text(item.trailing!, style: AppTypography.bodySmall,
                                maxLines: 1, overflow: TextOverflow.ellipsis),
                          ),
                        const SizedBox(width: AppSpacing.xs),
                        const Icon(Iconsax.arrow_right_3, size: 18, color: AppColors.textTertiary),
                      ],
                    ),
            ),
          );
        }).toList(),
      ),
    );
  }

  void _handleSettingTap(BuildContext context, _SettingItem item, Map<String, dynamic>? onboardingData) {
    switch (item.action) {
      case _SettingAction.editBody:
      case _SettingAction.editStyle:
      case _SettingAction.editCity:
        context.push('/onboarding?edit=true');
      case _SettingAction.theme:
        _showThemePicker(context);
      case _SettingAction.notifications:
        _showNotificationSettings(context);
      case _SettingAction.terms:
        Navigator.of(context).push(MaterialPageRoute(builder: (_) => const LegalPage(type: LegalPageType.terms)));
      case _SettingAction.privacy:
        Navigator.of(context).push(MaterialPageRoute(builder: (_) => const LegalPage(type: LegalPageType.privacy)));
      case _SettingAction.about:
        _showInfoDialog(context, title: 'О приложении', content: 'Dresser v1.0\nDaily Outfit Decision Engine.');
      case _SettingAction.logout:
        _showLogoutDialog(context);
    }
  }

  void _showLogoutDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg)),
        title: const Text('Выйти из аккаунта?'),
        content: const Text('Вы уверены, что хотите выйти?'),
        actions: [
          TextButton(onPressed: () => Navigator.of(ctx).pop(),
              child: Text('Отмена', style: TextStyle(color: AppColors.textSecondary))),
          TextButton(
            onPressed: () { Navigator.of(ctx).pop(); context.read<AuthBloc>().add(const LogoutRequested()); },
            child: Text('Выйти', style: TextStyle(color: AppColors.error)),
          ),
        ],
      ),
    );
  }

  void _showInfoDialog(BuildContext context, {required String title, required String content}) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg)),
        title: Text(title),
        content: Text(content),
        actions: [TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('OK'))],
      ),
    );
  }

  void _showNotificationSettings(BuildContext context) async {
    final granted = await NotificationService.requestPermission();
    if (!context.mounted) return;
    if (granted) {
      await NotificationService.registerDeviceToken();
      if (!context.mounted) return;
      _showInfoDialog(context, title: 'Уведомления',
          content: 'Push-уведомления включены. Утром вы получите персональный образ дня.');
    } else {
      _showInfoDialog(context, title: 'Уведомления',
          content: 'Разрешите уведомления в настройках устройства.');
    }
  }

  void _showThemePicker(BuildContext context) {
    showModalBottomSheet<void>(
      context: context,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(AppSpacing.borderRadiusLg))),
      builder: (ctx) {
        return SafeArea(
          child: ValueListenableBuilder<ThemeMode>(
            valueListenable: ThemeModeController.mode,
            builder: (context, current, _) {
              return Padding(
                padding: const EdgeInsets.all(AppSpacing.screenPadding),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text('Тема приложения', style: AppTypography.titleLarge),
                    AppSpacing.vMd,
                    ...[(ThemeMode.system, 'Системная'), (ThemeMode.light, 'Светлая'), (ThemeMode.dark, 'Тёмная')]
                        .map((option) {
                      final isSelected = current == option.$1;
                      return ListTile(
                        contentPadding: EdgeInsets.zero,
                        title: Text(option.$2),
                        trailing: isSelected
                            ? Icon(Icons.check_rounded, color: Theme.of(context).colorScheme.tertiary)
                            : null,
                        onTap: () async {
                          await ThemeModeController.setMode(option.$1);
                          if (context.mounted) Navigator.of(ctx).pop();
                        },
                      );
                    }),
                  ],
                ),
              );
            },
          ),
        );
      },
    );
  }
}

Widget _buildProfileSkeleton(BuildContext context) {
  final cs = Theme.of(context).colorScheme;
  return ListView(
    padding: const EdgeInsets.symmetric(horizontal: AppSpacing.screenPadding),
    children: [
      AppSpacing.vLg,
      Center(child: Container(width: 96, height: 96, decoration: BoxDecoration(shape: BoxShape.circle, color: cs.surfaceContainerHighest))),
      AppSpacing.vMd,
      Center(child: Container(width: 180, height: 20, decoration: BoxDecoration(color: cs.surfaceContainerHighest, borderRadius: BorderRadius.circular(AppSpacing.borderRadiusSm)))),
      AppSpacing.vLg,
      ...List.generate(6, (_) => Padding(
        padding: const EdgeInsets.only(bottom: AppSpacing.sm),
        child: Container(height: 56, decoration: BoxDecoration(color: cs.surfaceContainerHighest, borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd))),
      )),
    ],
  );
}

class _SettingItem {
  final IconData icon;
  final String title;
  final String? trailing;
  final bool isDestructive;
  final _SettingAction action;
  const _SettingItem({required this.icon, required this.title, this.trailing, this.isDestructive = false, required this.action});
}

enum _SettingAction { editBody, editStyle, theme, editCity, notifications, terms, privacy, about, logout }
