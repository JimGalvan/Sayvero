const LOCALE = 'en-US';

export class TimeUtils {
  static formatSpokenAt(value: string): string {
    const spokenAt = new Date(value);
    const clock = spokenAt.toLocaleTimeString(LOCALE, { hour: 'numeric', minute: '2-digit' });
    const today = new Date();
    const yesterday = new Date(today);
    yesterday.setDate(today.getDate() - 1);
    if (TimeUtils.isSameDay(spokenAt, today)) {
      return `Today, ${clock}`;
    }
    if (TimeUtils.isSameDay(spokenAt, yesterday)) {
      return `Yesterday, ${clock}`;
    }
    const day = spokenAt.toLocaleDateString(LOCALE, { weekday: 'short', month: 'short', day: 'numeric' });
    return `${day}, ${clock}`;
  }

  static isSameDay(first: Date, second: Date): boolean {
    return first.toDateString() === second.toDateString();
  }
}
