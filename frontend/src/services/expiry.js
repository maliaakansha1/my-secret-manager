// Django's serializer returns local time in Asia/Kolkata, without an offset.
export function expiry(value) {
  if (!value) return null;
  const [, day, month, year, hour, minute, period] =
    value.match(/^(\d+)-(\d+)-(\d+) (\d+):(\d+) (AM|PM)$/) || [];
  if (!day) return new Date(value);
  const hours = (Number(hour) % 12) + (period === "PM" ? 12 : 0);
  return new Date(Date.UTC(+year, month - 1, +day, hours, minute - 330));
}
export function inputDate(value) {
  if (!value) return "";
  const d = expiry(value);
  return new Date(+d - d.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
}
export function days(s) {
  return s.expires_at
    ? Math.ceil((expiry(s.expires_at) - Date.now()) / 86400000)
    : Infinity;
}
