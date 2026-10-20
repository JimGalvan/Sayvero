import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { COLORS, FONTS, PRESSED_OPACITY } from '../constants/theme_constants';
import { Pattern } from '../models/pattern_models';
import { TextUtils } from '../utils/text_utils';
import { TimeUtils } from '../utils/time_utils';
import { TrashIcon } from './icons';

interface PatternCardProps {
  pattern: Pattern;
  onDelete: () => void;
}

export function PatternCard({ pattern, onDelete }: PatternCardProps) {
  const [isConfirmingDelete, setIsConfirmingDelete] = useState(false);
  const utterance = TextUtils.highlight(pattern.utterance, pattern.original);

  return (
    <View style={styles.card}>
      <View style={styles.count}>
        <Text style={styles.countValue}>{pattern.frequency}</Text>
        <Text style={styles.countLabel}>{pattern.frequency === 1 ? 'time' : 'times'}</Text>
      </View>
      <View style={styles.body}>
        <View style={styles.categoryRow}>
          <View style={styles.categoryDot} />
          <Text style={styles.category}>{pattern.category}</Text>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Delete pattern"
            hitSlop={8}
            onPress={() => setIsConfirmingDelete(true)}
            style={({ pressed }) => [styles.deleteButton, pressed && styles.pressed]}
          >
            <TrashIcon />
          </Pressable>
        </View>
        <Text style={styles.utterance}>
          {utterance.before}
          <Text style={styles.mistake}>{utterance.highlight}</Text>
          {utterance.after}
        </Text>
        <View style={styles.tryBox}>
          <Text style={styles.tryBadge}>Try</Text>
          <Text style={styles.tryText}>{pattern.utterance_alternative}</Text>
        </View>
        <Text style={styles.lastSeen}>Last seen: {TimeUtils.formatSpokenAt(pattern.spoken_at)}</Text>
        {isConfirmingDelete && (
          <View style={styles.confirmRow}>
            <Text style={styles.confirmText}>Delete this pattern?</Text>
            <Pressable
              accessibilityRole="button"
              onPress={() => setIsConfirmingDelete(false)}
              style={({ pressed }) => [styles.confirmButton, pressed && styles.pressed]}
            >
              <Text style={styles.cancelLabel}>Cancel</Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              onPress={onDelete}
              style={({ pressed }) => [styles.confirmButton, styles.deleteConfirmButton, pressed && styles.pressed]}
            >
              <Text style={styles.deleteLabel}>Delete</Text>
            </Pressable>
          </View>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 14,
    padding: 18,
    borderRadius: 28,
    borderWidth: 1,
    borderColor: COLORS.line,
    backgroundColor: COLORS.surface,
  },
  count: {
    width: 50,
    height: 50,
    borderRadius: 25,
    borderWidth: 1.5,
    borderColor: COLORS.accent,
    alignItems: 'center',
    justifyContent: 'center',
  },
  countValue: {
    fontFamily: FONTS.serifItalic,
    fontSize: 22,
    lineHeight: 22,
    color: COLORS.accent,
  },
  countLabel: {
    marginTop: 1,
    fontFamily: FONTS.sansMedium,
    fontSize: 9,
    letterSpacing: 0.36,
    color: COLORS.accent,
  },
  body: {
    flex: 1,
    minWidth: 0,
    gap: 12,
  },
  categoryRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 7,
  },
  categoryDot: {
    width: 6,
    height: 6,
    marginTop: 6.5,
    borderRadius: 3,
    backgroundColor: COLORS.coral,
  },
  category: {
    flex: 1,
    fontFamily: FONTS.sansMedium,
    fontSize: 14,
    lineHeight: 19,
    color: COLORS.accent,
  },
  deleteButton: {
    marginTop: -2,
    padding: 4,
  },
  pressed: {
    opacity: PRESSED_OPACITY,
  },
  utterance: {
    fontFamily: FONTS.serif,
    fontSize: 19,
    lineHeight: 28,
    color: COLORS.ink,
  },
  mistake: {
    borderRadius: 8,
    backgroundColor: COLORS.coralSoft,
    textDecorationLine: 'line-through',
    textDecorationColor: COLORS.coral,
  },
  tryBox: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    paddingVertical: 14,
    paddingHorizontal: 14,
    borderRadius: 20,
    backgroundColor: COLORS.canvas,
  },
  tryBadge: {
    marginTop: 2,
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
    overflow: 'hidden',
    backgroundColor: COLORS.accent,
    fontFamily: FONTS.sansSemiBold,
    fontSize: 11,
    color: COLORS.surface,
  },
  tryText: {
    flex: 1,
    fontFamily: FONTS.serif,
    fontSize: 17,
    lineHeight: 24,
    color: COLORS.accent,
  },
  lastSeen: {
    fontFamily: FONTS.sans,
    fontSize: 12,
    color: COLORS.muted,
  },
  confirmRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: COLORS.line,
  },
  confirmText: {
    flex: 1,
    fontFamily: FONTS.sansMedium,
    fontSize: 13,
    color: COLORS.ink,
  },
  confirmButton: {
    height: 32,
    paddingHorizontal: 12,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: COLORS.line,
    justifyContent: 'center',
  },
  deleteConfirmButton: {
    borderColor: COLORS.coral,
    backgroundColor: COLORS.coral,
  },
  cancelLabel: {
    fontFamily: FONTS.sansMedium,
    fontSize: 13,
    color: COLORS.ink,
  },
  deleteLabel: {
    fontFamily: FONTS.sansSemiBold,
    fontSize: 13,
    color: COLORS.surface,
  },
});
