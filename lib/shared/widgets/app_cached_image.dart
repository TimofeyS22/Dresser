import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:iconsax/iconsax.dart';

class AppCachedImage extends StatelessWidget {
  final String imageUrl;
  final double? width;
  final double? height;
  final BoxFit fit;
  final double borderRadius;
  final bool showGradient;
  final String? semanticLabel;

  const AppCachedImage({
    super.key,
    required this.imageUrl,
    this.width,
    this.height,
    this.fit = BoxFit.cover,
    this.borderRadius = 0,
    this.showGradient = false,
    this.semanticLabel,
  });

  @override
  Widget build(BuildContext context) {
    final trimmedUrl = imageUrl.trim();
    final isAsset = trimmedUrl.startsWith('asset:');
    final assetPath = isAsset ? trimmedUrl.replaceFirst('asset:', '') : null;
    final isValidNetwork = !isAsset && trimmedUrl.isNotEmpty && Uri.tryParse(trimmedUrl)?.hasScheme == true;
    final colorScheme = Theme.of(context).colorScheme;

    final clipped = ClipRRect(
      borderRadius: BorderRadius.circular(borderRadius),
      child: Stack(
        fit: StackFit.expand,
        children: [
          Positioned.fill(
            child: ColoredBox(
              color: colorScheme.surfaceContainerHighest.withValues(alpha: 0.5),
            ),
          ),
          if (isAsset && assetPath != null)
            _buildAssetImage(assetPath)
          else if (isValidNetwork)
            CachedNetworkImage(
              imageUrl: trimmedUrl,
              width: width,
              height: height,
              fit: fit,
              fadeInDuration: const Duration(milliseconds: 280),
              fadeOutDuration: const Duration(milliseconds: 120),
              placeholder: (_, __) => _AnimatedPlaceholder(scheme: colorScheme),
              errorWidget: (_, __, ___) => _buildFallback(context),
            )
          else
            _buildFallback(context),
          if (showGradient)
            Positioned(
              left: 0,
              right: 0,
              bottom: 0,
              child: Container(
                height: 80,
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [
                      Colors.transparent,
                      colorScheme.shadow.withValues(alpha: 0.7),
                    ],
                  ),
                ),
              ),
            ),
        ],
      ),
    );

    if (width != null || height != null) {
      final sized = SizedBox(width: width, height: height, child: clipped);
      if (semanticLabel == null) return sized;
      return Semantics(image: true, label: semanticLabel, child: sized);
    }

    if (semanticLabel == null) return clipped;
    return Semantics(image: true, label: semanticLabel, child: clipped);
  }

  Widget _buildAssetImage(String path) {
    if (path.endsWith('.svg')) {
      return SvgPicture.asset(path, width: width, height: height, fit: fit);
    }
    return Image.asset(
      path,
      width: width,
      height: height,
      fit: fit,
      errorBuilder: (_, __, ___) => _buildFallback(_),
    );
  }

  Widget _buildFallback(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: isDark
              ? [const Color(0xFF1A1B20), const Color(0xFF131418)]
              : [const Color(0xFFF0EDE8), const Color(0xFFE8E4DE)],
        ),
      ),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              Iconsax.gallery_slash,
              size: 28,
              color: cs.onSurface.withValues(alpha: 0.35),
            ),
            const SizedBox(height: 6),
            Text(
              'Нет фото',
              style: TextStyle(
                fontSize: 11,
                color: cs.onSurface.withValues(alpha: 0.3),
                fontWeight: FontWeight.w500,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnimatedPlaceholder extends StatefulWidget {
  final ColorScheme scheme;
  const _AnimatedPlaceholder({required this.scheme});

  @override
  State<_AnimatedPlaceholder> createState() => _AnimatedPlaceholderState();
}

class _AnimatedPlaceholderState extends State<_AnimatedPlaceholder>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1500),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [
                widget.scheme.surfaceContainerHighest.withValues(alpha: 0.4),
                widget.scheme.surfaceContainerHighest.withValues(
                  alpha: 0.2 + _controller.value * 0.25,
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
