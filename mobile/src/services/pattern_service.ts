import { API_URL, PATTERNS_PATH } from '../constants/api_constants';
import { Pattern, PatternSort } from '../models/pattern_models';

export class PatternService {
  static async getWeekly(sort: PatternSort): Promise<Pattern[]> {
    const response = await fetch(`${API_URL}${PATTERNS_PATH}?sort=${sort}`);
    if (!response.ok) {
      throw new Error(`Patterns request failed with ${response.status}`);
    }
    return response.json();
  }

  static async delete(patternId: string): Promise<void> {
    const response = await fetch(`${API_URL}${PATTERNS_PATH}/${patternId}`, { method: 'DELETE' });
    if (!response.ok) {
      throw new Error(`Pattern delete failed with ${response.status}`);
    }
  }
}
