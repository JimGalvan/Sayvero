import { useCallback, useEffect, useState } from 'react';

import { Pattern, PatternSort } from '../models/pattern_models';
import { PatternService } from '../services/pattern_service';

export function useWeeklyPatterns(sort: PatternSort) {
  const [patterns, setPatterns] = useState<Pattern[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [hasError, setHasError] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setPatterns(await PatternService.getWeekly(sort));
      setHasError(false);
    } catch {
      setHasError(true);
    } finally {
      setIsLoading(false);
    }
  }, [sort]);

  useEffect(() => {
    load();
  }, [load]);

  const remove = useCallback(async (patternId: string) => {
    await PatternService.delete(patternId);
    setPatterns((current) => current.filter((pattern) => pattern.id !== patternId));
  }, []);

  return { patterns, isLoading, hasError, refresh: load, remove };
}
