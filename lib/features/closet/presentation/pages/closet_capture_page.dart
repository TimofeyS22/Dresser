import 'dart:io';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:iconsax/iconsax.dart';
import 'package:image_picker/image_picker.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/network/api_client.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/haptics.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

const _categories = [
  ('верх', 'Top'),
  ('низ', 'Bottom'),
  ('обувь', 'Shoes'),
  ('верхняя одежда', 'Outerwear'),
  ('платье', 'Dress'),
];

String _categoryLabel(String backendKey) {
  for (final c in _categories) {
    if (c.$1 == backendKey) return c.$2;
  }
  return backendKey;
}

enum _Phase { pick, uploading, confirm }

class ClosetCapturePage extends StatefulWidget {
  const ClosetCapturePage({super.key});

  @override
  State<ClosetCapturePage> createState() => _ClosetCapturePageState();
}

class _ClosetCapturePageState extends State<ClosetCapturePage> {
  final _picker = ImagePicker();
  final _uploadedFileHashes = <String>{};

  _Phase _phase = _Phase.pick;
  XFile? _image;
  int _savedCount = 0;

  String? _savedItemId;
  String _detectedCategory = '';
  String? _detectedColor;
  String? _detectedName;
  String _selectedCategory = '';
  bool _categoryChanged = false;
  bool _patchingCategory = false;

  Future<String> _fileFingerprint(XFile file) async {
    final stat = await File(file.path).stat();
    return '${file.path}:${stat.size}';
  }

  Future<void> _takePhoto() async {
    final picked = await _picker.pickImage(
      source: ImageSource.camera,
      maxWidth: 1200,
      maxHeight: 1200,
      imageQuality: 85,
    );
    if (picked != null) _beginUpload(picked);
  }

  Future<void> _pickFromGallery() async {
    final picked = await _picker.pickImage(
      source: ImageSource.gallery,
      maxWidth: 1200,
      maxHeight: 1200,
      imageQuality: 85,
    );
    if (picked != null) _beginUpload(picked);
  }

  Future<void> _beginUpload(XFile file) async {
    final hash = await _fileFingerprint(file);
    if (_uploadedFileHashes.contains(hash)) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('This photo was already added.'),
          duration: Duration(seconds: 2),
          behavior: SnackBarBehavior.floating,
        ),
      );
      return;
    }

    setState(() {
      _image = file;
      _phase = _Phase.uploading;
    });

    try {
      final api = getIt<ApiClient>();
      final formData = FormData.fromMap({
        'image': await MultipartFile.fromFile(file.path, filename: file.name),
      });
      final resp = await api.post('/wardrobe', data: formData);
      final data = resp.data as Map<String, dynamic>;

      _uploadedFileHashes.add(hash);

      setState(() {
        _savedItemId = data['id']?.toString();
        _detectedCategory = (data['category'] as String?) ?? 'верх';
        _detectedColor = data['color'] as String?;
        _detectedName = data['name'] as String?;
        _selectedCategory = _detectedCategory;
        _categoryChanged = false;
        _phase = _Phase.confirm;
      });
    } catch (e) {
      setState(() => _phase = _Phase.pick);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Upload failed. Check connection and try again.'),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  void _selectCategory(String cat) {
    setState(() {
      _selectedCategory = cat;
      _categoryChanged = cat != _detectedCategory;
    });
    AppHaptics.select();
  }

  Future<void> _confirmItem() async {
    if (_categoryChanged && _savedItemId != null) {
      setState(() => _patchingCategory = true);
      try {
        final api = getIt<ApiClient>();
        await api.dio.patch(
          '/wardrobe/$_savedItemId',
          data: {'category': _selectedCategory},
        );
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(
                  'Category updated to ${_categoryLabel(_selectedCategory)}.'),
              duration: const Duration(seconds: 2),
              behavior: SnackBarBehavior.floating,
            ),
          );
        }
      } catch (_) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content:
                  Text('Category correction failed. Item saved with detected category.'),
              duration: Duration(seconds: 3),
              behavior: SnackBarBehavior.floating,
            ),
          );
        }
      }
      if (!mounted) return;
      setState(() => _patchingCategory = false);
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Saved. $_savedCount + 1 added this session.'),
            duration: const Duration(seconds: 2),
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }

    AppHaptics.confirm();
    _savedCount++;

    setState(() {
      _image = null;
      _savedItemId = null;
      _phase = _Phase.pick;
    });
  }

  void _done() {
    if (_savedCount > 0) {
      context.go('/today');
    } else {
      context.pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    return Scaffold(
      backgroundColor: scheme.surface,
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Iconsax.arrow_left),
          onPressed: _done,
        ),
        title: Text(
          'Add to closet',
          style:
              AppTypography.titleMedium.copyWith(fontWeight: FontWeight.w600),
        ),
        centerTitle: true,
        actions: [
          if (_savedCount > 0)
            Padding(
              padding: const EdgeInsets.only(right: AppSpacing.md),
              child: Center(
                child: Text(
                  '$_savedCount added',
                  style: AppTypography.bodySmall.copyWith(
                    color: AppColors.champagneGold400,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ),
        ],
      ),
      body: SafeArea(
        child: switch (_phase) {
          _Phase.pick => _PickPhase(
              savedCount: _savedCount,
              onCamera: _takePhoto,
              onGallery: _pickFromGallery,
              onDone: _done,
            ),
          _Phase.uploading => _UploadingPhase(image: _image),
          _Phase.confirm => _ConfirmPhase(
              image: _image,
              detectedCategory: _detectedCategory,
              detectedColor: _detectedColor,
              detectedName: _detectedName,
              selectedCategory: _selectedCategory,
              categoryChanged: _categoryChanged,
              patching: _patchingCategory,
              savedCount: _savedCount,
              onSelectCategory: _selectCategory,
              onConfirm: _confirmItem,
              onRetake: () => setState(() {
                    _image = null;
                    _phase = _Phase.pick;
                  }),
              onDone: _done,
            ),
        },
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Phase 1: Pick image
// ---------------------------------------------------------------------------
class _PickPhase extends StatelessWidget {
  final int savedCount;
  final VoidCallback onCamera;
  final VoidCallback onGallery;
  final VoidCallback onDone;

  const _PickPhase({
    required this.savedCount,
    required this.onCamera,
    required this.onGallery,
    required this.onDone,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      children: [
        Expanded(
          child: Padding(
            padding: AppSpacing.screenAll,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 100,
                  height: 100,
                  decoration: BoxDecoration(
                    color: scheme.surfaceContainerHighest,
                    borderRadius:
                        BorderRadius.circular(AppSpacing.borderRadiusXl),
                  ),
                  child: Icon(Iconsax.camera,
                      size: 40,
                      color: scheme.onSurface.withValues(alpha: 0.4)),
                ),
                AppSpacing.vLg,
                Text(
                  'Photograph a garment on a flat surface.',
                  textAlign: TextAlign.center,
                  style: AppTypography.bodyMedium.copyWith(
                    color: scheme.onSurface.withValues(alpha: 0.6),
                  ),
                ),
                AppSpacing.vXl,
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    _ActionButton(
                        icon: Iconsax.camera,
                        label: 'Camera',
                        onTap: onCamera),
                    const SizedBox(width: 16),
                    _ActionButton(
                        icon: Iconsax.gallery,
                        label: 'Gallery',
                        onTap: onGallery),
                  ],
                ),
              ],
            ),
          ),
        ),
        if (savedCount > 0)
          Padding(
            padding: const EdgeInsets.all(AppSpacing.screenPadding),
            child: AppTapScale(
              onTap: onDone,
              child: Container(
                height: 52,
                decoration: BoxDecoration(
                  color: scheme.onSurface,
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusMd),
                ),
                alignment: Alignment.center,
                child: Text(
                  'Done',
                  style: AppTypography.bodyMedium.copyWith(
                    color: scheme.surface,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Phase 2: Uploading
// ---------------------------------------------------------------------------
class _UploadingPhase extends StatelessWidget {
  final XFile? image;
  const _UploadingPhase({this.image});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: AppSpacing.screenAll,
      child: Column(
        children: [
          Expanded(
            child: ClipRRect(
              borderRadius:
                  BorderRadius.circular(AppSpacing.borderRadiusLg),
              child: Stack(
                fit: StackFit.expand,
                children: [
                  if (image != null)
                    Image.file(File(image!.path), fit: BoxFit.cover),
                  Container(
                    color: scheme.surface.withValues(alpha: 0.6),
                    alignment: Alignment.center,
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        SizedBox(
                          width: 32,
                          height: 32,
                          child: CircularProgressIndicator(
                            strokeWidth: 2.5,
                            color: scheme.onSurface,
                          ),
                        ),
                        AppSpacing.vMd,
                        Text(
                          'Analyzing...',
                          style: AppTypography.bodyMedium.copyWith(
                            color: scheme.onSurface.withValues(alpha: 0.7),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 120),
        ],
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Phase 3: Confirm / correct category
// ---------------------------------------------------------------------------
class _ConfirmPhase extends StatelessWidget {
  final XFile? image;
  final String detectedCategory;
  final String? detectedColor;
  final String? detectedName;
  final String selectedCategory;
  final bool categoryChanged;
  final bool patching;
  final int savedCount;
  final ValueChanged<String> onSelectCategory;
  final VoidCallback onConfirm;
  final VoidCallback onRetake;
  final VoidCallback onDone;

  const _ConfirmPhase({
    required this.image,
    required this.detectedCategory,
    required this.detectedColor,
    required this.detectedName,
    required this.selectedCategory,
    required this.categoryChanged,
    required this.patching,
    required this.savedCount,
    required this.onSelectCategory,
    required this.onConfirm,
    required this.onRetake,
    required this.onDone,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    return Column(
      children: [
        Expanded(
          child: SingleChildScrollView(
            padding: AppSpacing.screenAll,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                ClipRRect(
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusLg),
                  child: AspectRatio(
                    aspectRatio: 3 / 4,
                    child: image != null
                        ? Image.file(File(image!.path), fit: BoxFit.cover)
                        : Container(color: scheme.surfaceContainerHighest),
                  ),
                ),

                AppSpacing.vLg,

                AppEntrance(
                  child: Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 12, vertical: 6),
                        decoration: BoxDecoration(
                          color: AppColors.champagneGold400
                              .withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(
                              AppSpacing.borderRadiusFull),
                        ),
                        child: Text(
                          _categoryLabel(detectedCategory),
                          style: AppTypography.labelMedium.copyWith(
                            color: AppColors.champagneGold400,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                      if (detectedColor != null) ...[
                        const SizedBox(width: 8),
                        Text(
                          detectedColor!,
                          style: AppTypography.bodySmall.copyWith(
                            color: scheme.onSurface.withValues(alpha: 0.5),
                          ),
                        ),
                      ],
                      if (detectedName != null) ...[
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            detectedName!,
                            overflow: TextOverflow.ellipsis,
                            style: AppTypography.bodySmall.copyWith(
                              color:
                                  scheme.onSurface.withValues(alpha: 0.5),
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),

                AppSpacing.vMd,

                Text(
                  categoryChanged ? 'Corrected category' : 'Correct if wrong',
                  style: AppTypography.labelMedium.copyWith(
                    fontWeight: FontWeight.w500,
                    color: scheme.onSurface.withValues(alpha: 0.4),
                  ),
                ),
                AppSpacing.vSm,
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: _categories.map((cat) {
                    final isSelected = selectedCategory == cat.$1;
                    final isDetected = detectedCategory == cat.$1;
                    return AppTapScale(
                      onTap: () => onSelectCategory(cat.$1),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 16, vertical: 10),
                        decoration: BoxDecoration(
                          color: isSelected
                              ? scheme.onSurface
                              : scheme.surfaceContainerHighest,
                          borderRadius: BorderRadius.circular(
                              AppSpacing.borderRadiusFull),
                          border: isDetected && !isSelected
                              ? Border.all(
                                  color: scheme.onSurface
                                      .withValues(alpha: 0.2))
                              : null,
                        ),
                        child: Text(
                          cat.$2,
                          style: AppTypography.labelMedium.copyWith(
                            color: isSelected
                                ? scheme.surface
                                : scheme.onSurface.withValues(alpha: 0.7),
                            fontWeight: isSelected
                                ? FontWeight.w600
                                : FontWeight.w400,
                          ),
                        ),
                      ),
                    );
                  }).toList(),
                ),

                AppSpacing.vLg,
                Center(
                  child: AppTapScale(
                    onTap: onRetake,
                    child: Text(
                      'Retake photo',
                      style: AppTypography.bodySmall.copyWith(
                        color: scheme.onSurface.withValues(alpha: 0.4),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),

        Padding(
          padding: const EdgeInsets.all(AppSpacing.screenPadding),
          child: Row(
            children: [
              Expanded(
                child: AppTapScale(
                  onTap: patching ? null : onConfirm,
                  child: Container(
                    height: 52,
                    decoration: BoxDecoration(
                      color: scheme.onSurface,
                      borderRadius:
                          BorderRadius.circular(AppSpacing.borderRadiusMd),
                    ),
                    alignment: Alignment.center,
                    child: patching
                        ? SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(
                              strokeWidth: 2,
                              color: scheme.surface,
                            ),
                          )
                        : Text(
                            categoryChanged
                                ? 'Save correction & add another'
                                : 'Looks right — add another',
                            style: AppTypography.bodyMedium.copyWith(
                              color: scheme.surface,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                  ),
                ),
              ),
              if (savedCount > 0) ...[
                const SizedBox(width: 12),
                AppTapScale(
                  onTap: onDone,
                  child: Container(
                    height: 52,
                    width: 52,
                    decoration: BoxDecoration(
                      border: Border.all(
                          color: scheme.onSurface.withValues(alpha: 0.15)),
                      borderRadius:
                          BorderRadius.circular(AppSpacing.borderRadiusMd),
                    ),
                    child: Icon(Iconsax.tick_circle,
                        color: scheme.onSurface.withValues(alpha: 0.6)),
                  ),
                ),
              ],
            ],
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Shared
// ---------------------------------------------------------------------------
class _ActionButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;

  const _ActionButton({
    required this.icon,
    required this.label,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppTapScale(
      onTap: onTap,
      child: Container(
        width: 120,
        padding: const EdgeInsets.symmetric(vertical: 16),
        decoration: BoxDecoration(
          color: scheme.surfaceContainerHighest,
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
        ),
        child: Column(
          children: [
            Icon(icon, size: 24, color: scheme.onSurface),
            const SizedBox(height: 6),
            Text(
              label,
              style: AppTypography.labelMedium.copyWith(
                color: scheme.onSurface.withValues(alpha: 0.7),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
