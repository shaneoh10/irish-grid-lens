const TIME_ZONE = 'Europe/Dublin'

const tickFormat = new Intl.DateTimeFormat('en-IE', {
  weekday: 'short',
  hour: '2-digit',
  minute: '2-digit',
  timeZone: TIME_ZONE,
})

const clockFormat = new Intl.DateTimeFormat('en-IE', {
  hour: '2-digit',
  minute: '2-digit',
  timeZone: TIME_ZONE,
})

export const formatTick = (iso: string) => tickFormat.format(new Date(iso))
export const formatClock = (iso: string) => clockFormat.format(new Date(iso))
