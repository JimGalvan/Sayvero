import { Pressable, StyleSheet, Text, View } from 'react-native';

import { SORT_OPTIONS } from '../constants/pattern_constants';
import { COLORS, FONTS, PRESSED_OPACITY } from '../constants/theme_constants';
import { PatternSort } from '../models/pattern_models';

interface SortChipsProps {
  sort: PatternSort;
  onChange: (sort: PatternSort) => void;
}

export function SortChips({ sort, onChange }: SortChipsProps) {
  const chips = [];
  for (const option of SORT_OPTIONS) {
    const isSelected = option.sort === sort;
    chips.push(
      <Pressable
        key={option.sort}
        accessibilityRole="tab"
        accessibilityState={{ selected: isSelected }}
        onPress={() => onChange(option.sort)}
        style={({ pressed }) => [styles.chip, isSelected && styles.chipSelected, pressed && styles.pressed]}
      >
        <Text style={[styles.label, isSelected && styles.labelSelected]}>{option.label}</Text>
      </Pressable>,
    );
  }
  return (
    <View accessibilityRole="tablist" accessibilityLabel="Sort patterns" style={styles.row}>
      {chips}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    gap: 6,
  },
  chip: {
    height: 40,
    paddingHorizontal: 16,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: COLORS.line,
    backgroundColor: COLORS.surface,
    justifyContent: 'center',
  },
  chipSelected: {
    borderColor: COLORS.accent,
    backgroundColor: COLORS.accent,
  },
  pressed: {
    opacity: PRESSED_OPACITY,
  },
  label: {
    fontFamily: FONTS.sansMedium,
    fontSize: 13,
    color: COLORS.ink,
  },
  labelSelected: {
    color: COLORS.surface,
  },
});
