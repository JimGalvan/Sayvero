export enum PatternSort {
  Frequent = 'frequent',
  Recent = 'recent',
}

export interface Pattern {
  id: string;
  frequency: number;
  pattern: string;
  pattern_alternative: string;
  category: string;
  utterance: string;
  utterance_alternative: string;
  spoken_at: string;
}
