import dayjs from 'dayjs'
import isBetween from 'dayjs/plugin/isBetween'
import isSameOrAfter from 'dayjs/plugin/isSameOrAfter'
import isSameOrBefore from 'dayjs/plugin/isSameOrBefore'
import relativeTime from 'dayjs/plugin/relativeTime'
import customParseFormat from 'dayjs/plugin/customParseFormat'

dayjs.extend(isBetween)
dayjs.extend(isSameOrAfter)
dayjs.extend(isSameOrBefore)
dayjs.extend(relativeTime)
dayjs.extend(customParseFormat)

// ---------------------------------------------------------------------------
// Format constants
// ---------------------------------------------------------------------------

/** Standard date/time formats */
export const DATE_FORMATS = {
  DATE: 'YYYY-MM-DD',
  DATETIME: 'YYYY-MM-DD HH:mm:ss',
  DATETIME_COMPACT: 'YYYYMMDDHHmmss',
  TIME: 'HH:mm:ss',
  TIME_SHORT: 'HH:mm',
  MONTH: 'YYYY-MM',
  MONTH_CN: 'YYYY年MM月',
  DATETIME_MINI: 'MM-DD HH:mm',
  ISO: 'YYYY-MM-DDTHH:mm:ss.SSSZ',
  Friendly: 'YYYY年MM月DD日',
  FriendlyWithTime: 'YYYY年MM月DD日 HH:mm',
}

// ---------------------------------------------------------------------------
// Internal helpers
// ---------------------------------------------------------------------------

/**
 * Normalise any date input to a dayjs instance, or return null when invalid.
 * @param {any} date
 * @returns {dayjs.Dayjs | null}
 */
function toDayjs(date) {
  if (!date) return null
  const d = dayjs(date)
  return d.isValid() ? d : null
}

// ---------------------------------------------------------------------------
// Formatting
// ---------------------------------------------------------------------------

/**
 * Format a date with a custom pattern.
 * Falls back to empty string for null / invalid input.
 *
 * @param {any} date
 * @param {string} [format]
 * @returns {string}
 */
export function formatDate(date, format = DATE_FORMATS.DATE) {
  const d = toDayjs(date)
  return d ? d.format(format) : ''
}

/** Shortcut: YYYY-MM-DD */
export const formatDateTime = (date) => formatDate(date, DATE_FORMATS.DATETIME)

/** Shortcut: HH:mm:ss */
export const formatTime = (date) => formatDate(date, DATE_FORMATS.TIME)

/** Shortcut: YYYY年MM月DD日 */
export const formatDateCN = (date) => formatDate(date, DATE_FORMATS.Friendly)

/** Shortcut: YYYY年MM月DD日 HH:mm */
export const formatDateTimeCN = (date) => formatDate(date, DATE_FORMATS.FriendlyWithTime)

/**
 * Format a date as a relative string (e.g. "2 hours ago").
 * @param {any} date
 * @returns {string}
 */
export function formatRelative(date) {
  const d = toDayjs(date)
  return d ? d.fromNow() : ''
}

// ---------------------------------------------------------------------------
// Parsing
// ---------------------------------------------------------------------------

/**
 * Parse a string into a native Date, or null when unparseable.
 * @param {string} dateStr
 * @param {string} [format] - exact format for customParseFormat
 * @returns {Date | null}
 */
export function parseDate(dateStr, format) {
  if (!dateStr) return null
  const d = format ? dayjs(dateStr, format, true) : dayjs(dateStr)
  return d.isValid() ? d.toDate() : null
}

/**
 * Parse a string into a dayjs instance, or null when unparseable.
 * @param {string} dateStr
 * @param {string} [format]
 * @returns {dayjs.Dayjs | null}
 */
export function parseDayjs(dateStr, format) {
  if (!dateStr) return null
  const d = format ? dayjs(dateStr, format, true) : dayjs(dateStr)
  return d.isValid() ? d : null
}

// ---------------------------------------------------------------------------
// Comparison
// ---------------------------------------------------------------------------

/**
 * Check if date is before another (inclusive when inc=true).
 * @param {any} date
 * @param {any} date2
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @param {boolean} [inc]
 * @returns {boolean}
 */
export function isBefore(date, date2, unit, inc = false) {
  const d = toDayjs(date)
  const d2 = toDayjs(date2)
  if (!d || !d2) return false
  return inc ? d.isSameOrBefore(date2, unit) : d.isBefore(date2, unit)
}

/**
 * Check if date is after another (inclusive when inc=true).
 * @param {any} date
 * @param {any} date2
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @param {boolean} [inc]
 * @returns {boolean}
 */
export function isAfter(date, date2, unit, inc = false) {
  const d = toDayjs(date)
  const d2 = toDayjs(date2)
  if (!d || !d2) return false
  return inc ? d.isSameOrAfter(date2, unit) : d.isAfter(date2, unit)
}

/**
 * Check if two dates are the same unit.
 * @param {any} date
 * @param {any} date2
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @returns {boolean}
 */
export function isSame(date, date2, unit) {
  const d = toDayjs(date)
  const d2 = toDayjs(date2)
  if (!d || !d2) return false
  return d.isSame(date2, unit)
}

/**
 * Check if date is between two others (inclusive when inc=true).
 * @param {any} date
 * @param {any} start
 * @param {any} end
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @param {boolean} [inc]
 * @returns {boolean}
 */
export function isBetweenDates(date, start, end, unit, inc = false) {
  const d = toDayjs(date)
  const s = toDayjs(start)
  const e = toDayjs(end)
  if (!d || !s || !e) return false
  return d.isBetween(s, e, unit, inc ? '[]' : '()')
}

/**
 * Check if a date is today.
 * @param {any} date
 * @returns {boolean}
 */
export function isToday(date) {
  return isSame(date, dayjs(), 'day')
}

/**
 * Check if a date is in the past (strictly before now).
 * @param {any} date
 * @returns {boolean}
 */
export function isPast(date) {
  const d = toDayjs(date)
  return d ? d.isBefore(dayjs()) : false
}

/**
 * Check if a date is in the future (strictly after now).
 * @param {any} date
 * @returns {boolean}
 */
export function isFuture(date) {
  const d = toDayjs(date)
  return d ? d.isAfter(dayjs()) : false
}

// ---------------------------------------------------------------------------
// Calculation
// ---------------------------------------------------------------------------

/**
 * Add time to a date.
 * @param {any} date
 * @param {number} amount
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @returns {dayjs.Dayjs | null}
 */
export function addTime(date, amount, unit = 'day') {
  const d = toDayjs(date)
  return d ? d.add(amount, unit) : null
}

/**
 * Subtract time from a date.
 * @param {any} date
 * @param {number} amount
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @returns {dayjs.Dayjs | null}
 */
export function subtractTime(date, amount, unit = 'day') {
  const d = toDayjs(date)
  return d ? d.subtract(amount, unit) : null
}

/**
 * Get the difference between two dates in the given unit.
 * @param {any} start
 * @param {any} end
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @param {boolean} [float] - return fractional value when true
 * @returns {number}
 */
export function getDaysBetween(start, end, unit = 'day', float = false) {
  const s = toDayjs(start)
  const e = toDayjs(end)
  if (!s || !e) return 0
  return e.diff(s, unit, float)
}

/**
 * Get the start of a given unit (e.g. start of day).
 * @param {any} date
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @returns {dayjs.Dayjs | null}
 */
export function getStartOf(date, unit = 'day') {
  const d = toDayjs(date)
  return d ? d.startOf(unit) : null
}

/**
 * Get the end of a given unit (e.g. end of day).
 * @param {any} date
 * @param {'year'|'month'|'day'|'hour'|'minute'|'second'} [unit]
 * @returns {dayjs.Dayjs | null}
 */
export function getEndOf(date, unit = 'day') {
  const d = toDayjs(date)
  return d ? d.endOf(unit) : null
}

/**
 * Get a date N days from now.
 * @param {number} [days]
 * @returns {dayjs.Dayjs}
 */
export function getDateFromNow(days = 0) {
  return dayjs().add(days, 'day')
}

/**
 * Get a timestamp (Unix ms) for a date.
 * @param {any} [date]
 * @returns {number}
 */
export function getTimestamp(date) {
  const d = toDayjs(date)
  return d ? d.valueOf() : Date.now()
}

// ---------------------------------------------------------------------------
// Validation helpers
// ---------------------------------------------------------------------------

/**
 * Check if a value is a valid, non-null date-like value.
 * @param {any} date
 * @returns {boolean}
 */
export function isValidDate(date) {
  return toDayjs(date) !== null
}

/**
 * Check if date string matches a given format exactly.
 * @param {string} dateStr
 * @param {string} format
 * @returns {boolean}
 */
export function isValidFormat(dateStr, format) {
  if (!dateStr || !format) return false
  return dayjs(dateStr, format, true).isValid()
}

// ---------------------------------------------------------------------------
// Convenience shortcuts (backward-compatible re-exports)
// ---------------------------------------------------------------------------

/** @deprecated use isPast */
export const isOverdue = isPast

export default {
  DATE_FORMATS,
  formatDate,
  formatDateTime,
  formatTime,
  formatDateCN,
  formatDateTimeCN,
  formatRelative,
  parseDate,
  parseDayjs,
  isBefore,
  isAfter,
  isSame,
  isBetweenDates,
  isToday,
  isPast,
  isFuture,
  isOverdue,
  addTime,
  subtractTime,
  getDaysBetween,
  getStartOf,
  getEndOf,
  getDateFromNow,
  getTimestamp,
  isValidDate,
  isValidFormat,
}
