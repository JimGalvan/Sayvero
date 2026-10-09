import { useEffect, useRef } from 'react';
import { Animated, Easing, Pressable, StyleSheet, Text } from 'react-native';

import { COLORS, FONTS, PRESSED_OPACITY, REFRESH_SPIN_DURATION_MS } from '../constants/theme_constants';
import { RefreshIcon } from './icons';

interface RefreshButtonProps {
  isLoading: boolean;
  onPress: () => void;
}

export function RefreshButton({ isLoading, onPress }: RefreshButtonProps) {
  const rotation = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (!isLoading) {
      return;
    }
    const spin = Animated.loop(
      Animated.timing(rotation, { toValue: 1, duration: REFRESH_SPIN_DURATION_MS, easing: Easing.linear, useNativeDriver: true }),
    );
    spin.start();
    return () => {
      spin.stop();
      rotation.setValue(0);
    };
  }, [isLoading, rotation]);

  const rotate = rotation.interpolate({ inputRange: [0, 1], outputRange: ['0deg', '360deg'] });

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Refresh patterns"
      disabled={isLoading}
      onPress={onPress}
      style={({ pressed }) => [styles.button, pressed && styles.pressed]}
    >
      <Animated.View style={{ transform: [{ rotate }] }}>
        <RefreshIcon />
      </Animated.View>
      <Text style={styles.label}>Refresh</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    height: 44,
    paddingLeft: 14,
    paddingRight: 16,
    borderRadius: 22,
    borderWidth: 1,
    borderColor: COLORS.line,
    backgroundColor: COLORS.surface,
  },
  pressed: {
    opacity: PRESSED_OPACITY,
  },
  label: {
    fontFamily: FONTS.sansMedium,
    fontSize: 13,
    color: COLORS.ink,
  },
});
