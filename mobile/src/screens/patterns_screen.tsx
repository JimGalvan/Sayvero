import { useState } from 'react';
import { FlatList, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { PatternCard } from '../components/pattern_card';
import { PatternsHeader } from '../components/patterns_header';
import { COLORS, FONTS, SCREEN_GUTTER } from '../constants/theme_constants';
import { useWeeklyPatterns } from '../hooks/use_weekly_patterns';
import { PatternSort } from '../models/pattern_models';

export function PatternsScreen() {
  const [sort, setSort] = useState(PatternSort.Frequent);
  const { patterns, isLoading, hasError, refresh, remove } = useWeeklyPatterns(sort);
  const emptyMessage = hasError ? 'Couldn’t load your patterns.' : 'No patterns this week yet.';

  return (
    <SafeAreaView edges={['top', 'left', 'right']} style={styles.screen}>
      <PatternsHeader sort={sort} isLoading={isLoading} onSortChange={setSort} onRefresh={refresh} />
      <FlatList
        data={patterns}
        keyExtractor={(pattern) => pattern.id}
        renderItem={({ item }) => <PatternCard pattern={item} onDelete={() => remove(item.id)} />}
        ItemSeparatorComponent={Separator}
        ListEmptyComponent={isLoading ? null : <Text style={styles.empty}>{emptyMessage}</Text>}
        contentContainerStyle={styles.list}
      />
    </SafeAreaView>
  );
}

function Separator() {
  return <View style={styles.separator} />;
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: COLORS.canvas,
  },
  list: {
    paddingTop: 2,
    paddingHorizontal: SCREEN_GUTTER,
    paddingBottom: SCREEN_GUTTER,
  },
  separator: {
    height: 12,
  },
  empty: {
    fontFamily: FONTS.sans,
    fontSize: 14,
    color: COLORS.muted,
  },
});
