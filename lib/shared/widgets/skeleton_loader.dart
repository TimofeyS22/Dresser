import 'package:flutter/material.dart';
import 'package:shimmer/shimmer.dart';

import '../../core/theme/app_spacing.dart';

class SkeletonLoader extends StatelessWidget {
  final double? width;
  final double? height;
  final double borderRadius;

  const SkeletonLoader({
    super.key,
    this.width,
    this.height,
    this.borderRadius = 12,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final base = isDark ? const Color(0xFF1C1F26) : const Color(0xFFE8E8ED);
    final highlight = isDark ? const Color(0xFF262B36) : const Color(0xFFF5F5F8);

    return Shimmer.fromColors(
      baseColor: base,
      highlightColor: highlight,
      child: Container(
        width: width,
        height: height,
        decoration: BoxDecoration(
          color: base,
          borderRadius: BorderRadius.circular(borderRadius),
        ),
      ),
    );
  }
}

class HomeSkeletonView extends StatelessWidget {
  const HomeSkeletonView({super.key});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final base = isDark ? const Color(0xFF1C1F26) : const Color(0xFFE8E8ED);
    final highlight = isDark ? const Color(0xFF262B36) : const Color(0xFFF5F5F8);
    final w = MediaQuery.of(context).size.width;

    return Shimmer.fromColors(
      baseColor: base,
      highlightColor: highlight,
      child: SingleChildScrollView(
        physics: const NeverScrollableScrollPhysics(),
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.screenPadding),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const SizedBox(height: AppSpacing.md),
            // Daily tip skeleton
            Row(
              children: [
                Container(width: 3, height: 36, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(2))),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Container(width: w * 0.7, height: 12, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(6))),
                      const SizedBox(height: 6),
                      Container(width: w * 0.5, height: 12, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(6))),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.lg),
            // Filter chips skeleton
            SizedBox(
              height: 32,
              child: Row(
                children: List.generate(4, (i) => Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: Container(width: 72, height: 32, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(16))),
                )),
              ),
            ),
            const SizedBox(height: AppSpacing.xl),
            // Section header skeleton
            Container(width: 80, height: 10, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(5))),
            const SizedBox(height: 6),
            Container(width: 140, height: 20, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(8))),
            const SizedBox(height: AppSpacing.md),
            // Hero card skeleton
            Container(
              width: double.infinity,
              height: w * 1.2,
              decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg)),
            ),
            const SizedBox(height: AppSpacing.xxl),
            // Section header
            Container(width: 100, height: 10, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(5))),
            const SizedBox(height: 6),
            Container(width: 120, height: 20, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(8))),
            const SizedBox(height: AppSpacing.md),
            // Masonry grid skeleton
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(
                  child: Column(
                    children: [
                      Container(height: 200, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(12))),
                      const SizedBox(height: 10),
                      Container(height: 260, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(12))),
                    ],
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    children: [
                      Container(height: 240, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(12))),
                      const SizedBox(height: 10),
                      Container(height: 180, decoration: BoxDecoration(color: base, borderRadius: BorderRadius.circular(12))),
                    ],
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
