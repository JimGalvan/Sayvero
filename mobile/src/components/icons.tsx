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

export function TrashIcon() {
  return (
    <Svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke={COLORS.muted} strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round">
      <Path d="M4 7h16" />
      <Path d="M10 11v6M14 11v6" />
      <Path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12" />
      <Path d="M9 7V4h6v3" />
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
