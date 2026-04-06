import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:geocoding/geocoding.dart';
import 'package:geolocator/geolocator.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';

class CityStep extends StatefulWidget {
  final String city;
  final ValueChanged<String> onCityChanged;

  const CityStep({
    super.key,
    required this.city,
    required this.onCityChanged,
  });

  @override
  State<CityStep> createState() => _CityStepState();
}

class _CityStepState extends State<CityStep> {
  final _controller = TextEditingController();
  bool _isDetecting = false;

  static const List<String> _popularCities = [
    'Москва',
    'Санкт-Петербург',
    'Казань',
    'Новосибирск',
    'Екатеринбург',
  ];

  @override
  void initState() {
    super.initState();
    _controller.text = widget.city;
    _controller.addListener(_onTextChanged);
  }

  void _onTextChanged() {
    widget.onCityChanged(_controller.text);
  }

  @override
  void didUpdateWidget(CityStep oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.city != widget.city && _controller.text != widget.city) {
      _controller.text = widget.city;
    }
  }

  @override
  void dispose() {
    _controller.removeListener(_onTextChanged);
    _controller.dispose();
    super.dispose();
  }

  void _onCityTap(String city) {
    HapticFeedback.selectionClick();
    _controller.text = city;
    widget.onCityChanged(city);
  }

  Future<void> _onDetectLocation() async {
    HapticFeedback.mediumImpact();
    setState(() => _isDetecting = true);

    try {
      LocationPermission permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }
      if (permission == LocationPermission.denied ||
          permission == LocationPermission.deniedForever) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Доступ к геолокации запрещён')),
          );
        }
        return;
      }

      final position = await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.low,
      );

      final placemarks = await placemarkFromCoordinates(
        position.latitude,
        position.longitude,
      );

      final city = placemarks.firstOrNull?.locality ??
          placemarks.firstOrNull?.administrativeArea;

      if (city != null && city.isNotEmpty && mounted) {
        _controller.text = city;
        widget.onCityChanged(city);
      } else if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Не удалось определить город')),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Ошибка определения местоположения')),
        );
      }
    } finally {
      if (mounted) setState(() => _isDetecting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: AppSpacing.screenAll,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          AppEntrance(
            delay: const Duration(milliseconds: 60),
            child: Text(
              'Ваш город',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Нужен для прогноза погоды',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.65),
                  ),
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 160),
            child: OutlinedButton.icon(
              onPressed: _isDetecting ? null : _onDetectLocation,
              icon: _isDetecting
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Iconsax.location, size: 20),
              label: Text(
                _isDetecting ? 'Определяем...' : 'Определить автоматически',
              ),
              style: OutlinedButton.styleFrom(
                foregroundColor: Theme.of(context).colorScheme.onSurface,
                side: BorderSide(color: Theme.of(context).colorScheme.outline),
                padding: const EdgeInsets.symmetric(
                  horizontal: AppSpacing.lg,
                  vertical: AppSpacing.md,
                ),
              ),
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 210),
            child: TextField(
              controller: _controller,
              decoration: InputDecoration(
                labelText: 'Введите город',
                hintText: 'Москва',
                prefixIcon: const Icon(Iconsax.search_normal_1),
                border: OutlineInputBorder(
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusMd),
                ),
                enabledBorder: OutlineInputBorder(
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusMd),
                  borderSide:
                      BorderSide(color: Theme.of(context).colorScheme.outline),
                ),
                focusedBorder: OutlineInputBorder(
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusMd),
                  borderSide: BorderSide(
                    color: Theme.of(context).colorScheme.tertiary,
                    width: 2,
                  ),
                ),
              ),
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 260),
            child: Text(
              'Популярные города',
              style: Theme.of(context).textTheme.titleMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 310),
            child: Wrap(
              spacing: AppSpacing.sm,
              runSpacing: AppSpacing.sm,
              children: _popularCities.map((city) {
                final isSelected = widget.city == city;
                return FilterChip(
                  label: Text(city),
                  labelStyle: TextStyle(
                    color: Theme.of(context).colorScheme.onSurface,
                  ),
                  selected: isSelected,
                  onSelected: (_) => _onCityTap(city),
                  selectedColor:
                      Theme.of(context).colorScheme.tertiary.withValues(alpha: 0.18),
                  checkmarkColor: Theme.of(context).colorScheme.tertiary,
                  side: BorderSide(
                    color: isSelected
                        ? Theme.of(context).colorScheme.tertiary
                        : Theme.of(context).colorScheme.outline,
                  ),
                );
              }).toList(),
            ),
          ),
        ],
      ),
    );
  }
}
