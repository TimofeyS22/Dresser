import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/haptics.dart';
import '../../../../shared/widgets/confetti_burst.dart';
import '../../../../shared/widgets/dresser_loading.dart';
import '../../../auth/presentation/bloc/auth_bloc.dart';
import '../bloc/onboarding_bloc.dart';
import '../widgets/welcome_step.dart';
import '../widgets/register_step.dart';
import '../widgets/gender_age_step.dart';
import '../widgets/body_params_step.dart';
import '../widgets/style_preferences_step.dart';
import '../widgets/color_preferences_step.dart';
import '../widgets/budget_step.dart';
import '../widgets/city_step.dart';
import '../widgets/marketplace_step.dart';

bool _isAuthenticated() {
  try {
    final box = Hive.box('auth');
    final token = (box.get('access_token') as String?)?.trim();
    return token != null && token.isNotEmpty;
  } catch (_) {
    return false;
  }
}

class OnboardingPage extends StatefulWidget {
  const OnboardingPage({super.key});

  @override
  State<OnboardingPage> createState() => _OnboardingPageState();
}

class _OnboardingPageState extends State<OnboardingPage>
    with SingleTickerProviderStateMixin {
  final PageController _pageController = PageController();
  int _currentStep = 0;
  bool _showCelebration = false;
  bool _isEditMode = false;
  bool _registered = false;

  late final AnimationController _progressCtrl;
  late Animation<double> _progressAnim;

  List<_StepConfig> _steps = [];

  @override
  void initState() {
    super.initState();
    _progressCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 600),
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final uri = GoRouterState.of(context).uri;
    _isEditMode = uri.queryParameters.containsKey('edit');
    _registered = _isAuthenticated();
    _buildSteps();
    _progressAnim = Tween<double>(
      begin: 1 / _steps.length,
      end: 1 / _steps.length,
    ).animate(CurvedAnimation(parent: _progressCtrl, curve: AppMotion.emphasized));
  }

  void _buildSteps() {
    _steps = [];
    if (!_isEditMode) {
      _steps.add(const _StepConfig(label: 'Добро пожаловать', type: _StepType.welcome));
      if (!_registered) {
        _steps.add(const _StepConfig(label: 'Регистрация', type: _StepType.register));
      }
    }
    _steps.addAll(const [
      _StepConfig(label: 'О вас', type: _StepType.genderAge),
      _StepConfig(label: 'Ваша фигура', type: _StepType.bodyParams),
      _StepConfig(label: 'Стиль', type: _StepType.style),
      _StepConfig(label: 'Палитра', type: _StepType.colors),
      _StepConfig(label: 'Бюджет', type: _StepType.budget),
      _StepConfig(label: 'Город', type: _StepType.city),
      _StepConfig(label: 'Магазины', type: _StepType.marketplace),
    ]);
  }

  int get _totalSteps => _steps.length;
  _StepType get _currentType => _steps[_currentStep].type;
  bool get _isRegisterStep => _currentType == _StepType.register;

  void _onRegistered() {
    setState(() => _registered = true);
    _goToNextStep();
  }

  void _goToNextStep() {
    if (_isRegisterStep && !_registered) return;

    if (_currentStep < _totalSteps - 1) {
      AppHaptics.confirm();
      final next = _currentStep + 1;

      _progressAnim = Tween<double>(
        begin: (_currentStep + 1) / _totalSteps,
        end: (next + 1) / _totalSteps,
      ).animate(CurvedAnimation(parent: _progressCtrl, curve: AppMotion.emphasized));
      _progressCtrl.forward(from: 0);

      _pageController.nextPage(
        duration: const Duration(milliseconds: 450),
        curve: AppMotion.emphasized,
      );
      setState(() => _currentStep = next);

      final nextType = _steps[next].type;
      if (nextType == _StepType.colors || nextType == _StepType.marketplace) {
        setState(() => _showCelebration = true);
        Future.delayed(const Duration(milliseconds: 1400), () {
          if (mounted) setState(() => _showCelebration = false);
        });
      }
    } else {
      AppHaptics.milestone();
      context.read<OnboardingBloc>().add(const SaveOnboardingData());
    }
  }

  void _goToPreviousStep() {
    if (_currentStep > 0) {
      final prevType = _steps[_currentStep - 1].type;
      if (prevType == _StepType.register && _registered) {
        if (_currentStep > 1) {
          AppHaptics.tap();
          final prev = _currentStep - 2;
          _progressAnim = Tween<double>(
            begin: (_currentStep + 1) / _totalSteps,
            end: (prev + 1) / _totalSteps,
          ).animate(CurvedAnimation(parent: _progressCtrl, curve: AppMotion.emphasized));
          _progressCtrl.forward(from: 0);
          _pageController.animateToPage(prev,
              duration: const Duration(milliseconds: 400), curve: AppMotion.emphasized);
          setState(() => _currentStep = prev);
        }
        return;
      }

      AppHaptics.tap();
      final prev = _currentStep - 1;
      _progressAnim = Tween<double>(
        begin: (_currentStep + 1) / _totalSteps,
        end: (prev + 1) / _totalSteps,
      ).animate(CurvedAnimation(parent: _progressCtrl, curve: AppMotion.emphasized));
      _progressCtrl.forward(from: 0);
      _pageController.previousPage(
        duration: const Duration(milliseconds: 400),
        curve: AppMotion.emphasized,
      );
      setState(() => _currentStep = prev);
    }
  }

  @override
  void dispose() {
    _progressCtrl.dispose();
    _pageController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return BlocListener<OnboardingBloc, OnboardingState>(
      listener: (context, state) {
        if (state.isSaved) context.go('/today');
        if (state.error != null) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text(state.error!)),
          );
        }
      },
      child: Scaffold(
        backgroundColor: Theme.of(context).scaffoldBackgroundColor,
        body: SafeArea(
          child: ConfettiBurst(
            trigger: _showCelebration,
            child: Column(
              children: [
                _buildProgressHeader(),
                Expanded(
                  child: BlocBuilder<OnboardingBloc, OnboardingState>(
                    builder: (context, state) {
                      return PageView(
                        controller: _pageController,
                        physics: const NeverScrollableScrollPhysics(),
                        onPageChanged: (index) => setState(() => _currentStep = index),
                        children: _steps.map((step) => _buildStep(step, state)).toList(),
                      );
                    },
                  ),
                ),
                if (!_isRegisterStep) _buildBottomBar(),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildStep(_StepConfig step, OnboardingState state) {
    final bloc = context.read<OnboardingBloc>();
    switch (step.type) {
      case _StepType.welcome:
        return const WelcomeStep();
      case _StepType.register:
        return RegisterStep(onRegistered: _onRegistered);
      case _StepType.genderAge:
        return GenderAgeStep(
          gender: state.gender,
          age: state.age,
          onGenderChanged: (v) => bloc.add(UpdateGender(v)),
          onAgeChanged: (v) => bloc.add(UpdateAge(v)),
        );
      case _StepType.bodyParams:
        return BodyParamsStep(
          gender: state.gender,
          height: state.height,
          weight: state.weight,
          bodyType: state.bodyType,
          shoulderScale: state.shoulderScale,
          waistScale: state.waistScale,
          hipScale: state.hipScale,
          muscleTone: state.muscleTone,
          onGenderChanged: (v) => bloc.add(UpdateGender(v)),
          onHeightChanged: (v) => bloc.add(UpdateHeight(v)),
          onWeightChanged: (v) => bloc.add(UpdateWeight(v)),
          onBodyTypeChanged: (v) => bloc.add(UpdateBodyType(v)),
          onShoulderScaleChanged: (v) => bloc.add(UpdateShoulderScale(v)),
          onWaistScaleChanged: (v) => bloc.add(UpdateWaistScale(v)),
          onHipScaleChanged: (v) => bloc.add(UpdateHipScale(v)),
          onMuscleToneChanged: (v) => bloc.add(UpdateMuscleTone(v)),
        );
      case _StepType.style:
        return StylePreferencesStep(
          selectedStyles: state.styles,
          onStylesChanged: (v) => bloc.add(UpdateStyles(v)),
        );
      case _StepType.colors:
        return ColorPreferencesStep(
          selectedColors: state.favoriteColors,
          onColorsChanged: (v) => bloc.add(UpdateFavoriteColors(v)),
        );
      case _StepType.budget:
        return BudgetStep(
          selectedBudget: state.budget,
          onBudgetChanged: (v) => bloc.add(UpdateBudget(v)),
        );
      case _StepType.city:
        return CityStep(
          city: state.city,
          onCityChanged: (v) => bloc.add(UpdateCity(v)),
        );
      case _StepType.marketplace:
        return MarketplaceStep(
          selectedMarketplaces: state.marketplaces,
          onMarketplacesChanged: (v) => bloc.add(UpdateMarketplaces(v)),
        );
    }
  }

  Widget _buildProgressHeader() {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.screenPadding, AppSpacing.md, AppSpacing.screenPadding, 0,
      ),
      child: Column(
        children: [
          Row(
            children: [
              AnimatedOpacity(
                opacity: _currentStep > 0 && !_isRegisterStep ? 1.0 : 0.0,
                duration: AppMotion.fast,
                child: Semantics(
                  button: true,
                  label: 'Назад',
                  child: IconButton(
                    key: const Key('onboarding-back-button'),
                    onPressed: _currentStep > 0 && !_isRegisterStep ? _goToPreviousStep : null,
                    icon: const Icon(Icons.arrow_back_ios_new_rounded, size: 18),
                    color: scheme.onSurface,
                    style: IconButton.styleFrom(
                      padding: const EdgeInsets.all(AppSpacing.sm),
                    ),
                  ),
                ),
              ),
              Expanded(
                child: AnimatedBuilder(
                  animation: _progressAnim,
                  builder: (context, child) {
                    return ClipRRect(
                      borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
                      child: LinearProgressIndicator(
                        value: _progressAnim.value,
                        backgroundColor: scheme.surfaceContainerHighest.withValues(alpha: 0.4),
                        valueColor: const AlwaysStoppedAnimation<Color>(AppColors.burgundy600),
                        minHeight: 3,
                      ),
                    );
                  },
                ),
              ),
              const SizedBox(width: 48),
            ],
          ),
          const SizedBox(height: 6),
          AnimatedSwitcher(
            duration: AppMotion.fast,
            child: Text(
              _steps[_currentStep].label,
              key: ValueKey(_currentStep),
              style: AppTypography.labelSmall.copyWith(
                color: scheme.onSurface.withValues(alpha: 0.45),
                letterSpacing: 0.5,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBottomBar() {
    final isLastStep = _currentStep == _totalSteps - 1;
    final scheme = Theme.of(context).colorScheme;

    return BlocBuilder<OnboardingBloc, OnboardingState>(
      builder: (context, state) {
        return Padding(
          padding: const EdgeInsets.fromLTRB(
            AppSpacing.screenPadding, AppSpacing.sm, AppSpacing.screenPadding, AppSpacing.md,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              SizedBox(
                width: double.infinity,
                child: AnimatedContainer(
                  duration: AppMotion.fast,
                  child: FilledButton(
                    key: const Key('onboarding-next-button'),
                    onPressed: state.isSaving ? null : _goToNextStep,
                    style: FilledButton.styleFrom(
                      backgroundColor: isLastStep ? AppColors.burgundy600 : scheme.onSurface,
                      foregroundColor: isLastStep ? Colors.white : scheme.surface,
                      minimumSize: const Size(double.infinity, 52),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(14),
                      ),
                    ),
                    child: state.isSaving
                        ? const SizedBox(width: 24, height: 24, child: DresserLoading(size: 24))
                        : AnimatedSwitcher(
                            duration: AppMotion.fast,
                            child: Text(
                              isLastStep ? 'Начать' : 'Далее',
                              key: ValueKey(isLastStep),
                            ),
                          ),
                  ),
                ),
              ),
              if (_currentStep == 0 && !_isEditMode) ...[
                const SizedBox(height: 12),
                GestureDetector(
                  onTap: () => context.go('/login'),
                  child: Text(
                    'Уже есть аккаунт? Войти',
                    style: AppTypography.labelMedium.copyWith(
                      color: scheme.onSurface.withValues(alpha: 0.5),
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
              ] else if (_currentStep > 0 && !isLastStep) ...[
                const SizedBox(height: 8),
                GestureDetector(
                  onTap: _goToPreviousStep,
                  child: Text(
                    'Назад',
                    style: AppTypography.labelMedium.copyWith(
                      color: scheme.onSurface.withValues(alpha: 0.4),
                    ),
                  ),
                ),
              ],
            ],
          ),
        );
      },
    );
  }
}

enum _StepType { welcome, register, genderAge, bodyParams, style, colors, budget, city, marketplace }

class _StepConfig {
  final String label;
  final _StepType type;
  const _StepConfig({required this.label, required this.type});
}
