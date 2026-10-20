import { HighlightedText } from '../models/pattern_models';

export class TextUtils {
  static highlight(text: string, phrase: string): HighlightedText {
    const start = text.toLowerCase().indexOf(phrase.toLowerCase());
    if (start < 0) {
      return { before: text, highlight: '', after: '' };
    }
    const end = start + phrase.length;
    return { before: text.slice(0, start), highlight: text.slice(start, end), after: text.slice(end) };
  }
}
