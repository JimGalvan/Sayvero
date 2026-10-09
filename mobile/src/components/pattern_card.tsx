import { StyleSheet, Text, View } from 'react-native';

import { COLORS, FONTS } from '../constants/theme_constants';
import { Pattern } from '../models/pattern_models';
import { TimeUtils } from '../utils/time_utils';
import { ArrowIcon } from './icons';

interface PatternCardProps {
  pattern: Pattern;
}

export function PatternCard({ pattern }: PatternCardProps) {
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
        </View>
        <Text style={styles.said}>{pattern.pattern}</Text>
        <View style={styles.betterRow}>
          <View style={styles.arrow}>
            <ArrowIcon />
          </View>
          <Text style={styles.better}>{pattern.pattern_alternative}</Text>
        </View>
        <View style={styles.example}>
          <Text style={styles.utterance}>{pattern.utterance}</Text>
          <View style={styles.tryRow}>
            <Text style={styles.tryBadge}>Try</Text>
            <Text style={styles.tryText}>{pattern.utterance_alternative}</Text>
          </View>
        </View>
        <Text style={styles.last}>Last: {TimeUtils.formatSpokenAt(pattern.spoken_at)}</Text>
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
    gap: 6,
  },
  categoryRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  categoryDot: {
    width: 5,
    height: 5,
    borderRadius: 3,
    backgroundColor: COLORS.coral,
  },
  category: {
    flexShrink: 1,
    fontFamily: FONTS.sansMedium,
    fontSize: 12,
    color: COLORS.accent,
  },
  said: {
    alignSelf: 'flex-start',
    paddingHorizontal: 7,
    paddingVertical: 1,
    borderRadius: 8,
    overflow: 'hidden',
    backgroundColor: COLORS.coralSoft,
    fontFamily: FONTS.sans,
    fontSize: 14,
    lineHeight: 19,
    color: COLORS.ink,
    textDecorationLine: 'line-through',
    textDecorationColor: COLORS.coral,
  },
  betterRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 7,
  },
  arrow: {
    paddingTop: 6,
  },
  better: {
    flex: 1,
    fontFamily: FONTS.serifMediumItalic,
    fontSize: 21,
    lineHeight: 25,
    color: COLORS.accent,
  },
  example: {
    marginTop: 6,
    paddingVertical: 14,
    paddingHorizontal: 16,
    borderRadius: 20,
    backgroundColor: COLORS.canvas,
    gap: 8,
  },
  utterance: {
    fontFamily: FONTS.serif,
    fontSize: 16,
    lineHeight: 24,
    color: COLORS.ink,
  },
  tryRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 8,
  },
  tryBadge: {
    marginTop: 1,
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
    fontFamily: FONTS.sansMedium,
    fontSize: 14,
    lineHeight: 20,
    color: COLORS.accent,
  },
  last: {
    marginTop: 6,
    fontFamily: FONTS.sans,
    fontSize: 12,
    color: COLORS.muted,
  },
});
