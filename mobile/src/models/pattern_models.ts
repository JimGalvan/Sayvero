export enum PatternSort {
  Frequent = 'frequent',
  Recent = 'recent',
}

export interface Pattern {
  id: string;
  frequency: number;
  category: string;
  original: string;
  utterance: string;
  utterance_alternative: string;
  spoken_at: string;
}

export interface HighlightedText {
  before: string;
  highlight: string;
  after: string;
}
