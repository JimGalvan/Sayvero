import Svg, { Path } from 'react-native-svg';

import { COLORS } from '../constants/theme_constants';

export function RefreshIcon() {
  return (
    <Svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke={COLORS.ink} strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round">
      <Path d="M21 12a9 9 0 1 1-2.64-6.36" />
      <Path d="M21 3v6h-6" />
    </Svg>
  );
}

export function ArrowIcon() {
  return (
    <Svg width={18} height={14} viewBox="0 0 18 14" fill="none" stroke={COLORS.coral} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round">
      <Path d="M1 2c0 6 4 8 13 8" />
      <Path d="M11 6.5l3.5 3.5-3.5 3.5" />
    </Svg>
  );
}
