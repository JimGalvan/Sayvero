import { StyleSheet, Text, View } from 'react-native';

import { COLORS, FONTS, SCREEN_GUTTER } from '../constants/theme_constants';
import { PatternSort } from '../models/pattern_models';
import { RefreshButton } from './refresh_button';
import { SortChips } from './sort_chips';

interface PatternsHeaderProps {
  sort: PatternSort;
  isLoading: boolean;
  onSortChange: (sort: PatternSort) => void;
  onRefresh: () => void;
}

export function PatternsHeader({ sort, isLoading, onSortChange, onRefresh }: PatternsHeaderProps) {
  return (
    <View style={styles.header}>
      <View style={styles.titleRow}>
        <View style={styles.titleBlock}>
          <Text style={styles.eyebrow}>This week</Text>
          <Text accessibilityRole="header" style={styles.title}>
            Your <Text style={styles.titleAccent}>patterns</Text>
          </Text>
        </View>
        <RefreshButton isLoading={isLoading} onPress={onRefresh} />
      </View>
      <SortChips sort={sort} onChange={onSortChange} />
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    paddingTop: 28,
    paddingHorizontal: SCREEN_GUTTER,
    paddingBottom: 14,
    gap: 16,
  },
  titleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  titleBlock: {
    gap: 3,
  },
  eyebrow: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    color: COLORS.muted,
  },
  title: {
    fontFamily: FONTS.serif,
    fontSize: 33,
    lineHeight: 36,
    letterSpacing: -0.33,
    color: COLORS.ink,
  },
  titleAccent: {
    fontFamily: FONTS.serifItalic,
    color: COLORS.accent,
  },
});
