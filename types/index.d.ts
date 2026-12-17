export type LastRoast = {
  project: string
  overall: number | null
  critical: number
  findings: number
  date: string
}

declare module 'claude-code' {
  interface PluginState {
    greybeard: { last: LastRoast | null }
  }
}
