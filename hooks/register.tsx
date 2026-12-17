import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { LastRoast } from '../types'

const last = atom({ plugin: 'greybeard', key: 'last' } as const, null)

// The newest roast of the repo this session is in, read from ~/.greybeard/data/<repo>/.
async function loadLast($: EngineInterface): Promise<LastRoast | null> {
  const git = await $.process.run(['git', 'rev-parse', '--show-toplevel'])
  if (git.exitCode !== 0) return null
  const project = git.stdout.trim().split('/').pop() as string
  const home = await $.env.get('HOME')
  const files = await $.fs.list(`${home}/.greybeard/data/${project}`).catch(() => [])
  const names = files.map(f => f.name).filter(n => n.endsWith('.json')).sort()
  if (!names.length) return { project, overall: null, critical: 0, findings: 0, date: '' }
  const r = JSON.parse(await $.fs.read(`${home}/.greybeard/data/${project}/${names[names.length - 1]}`))
  return {
    project,
    overall: r.overall,
    critical: r.findings.filter((f: { severity: string }) => f.severity === 'critical').length,
    findings: r.findings.length,
    date: String(r.date).slice(0, 10),
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    void loadLast($).then(v => update($, last, () => v))
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    void loadLast($).then(v => update($, last, () => v))
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const r = await read($, last)
    if (e.props.hasSurvey || r === null) return next(e)

    const { Box, Button, Text } = $.ui.resolve(e)
    const roast = (target: string) => () => void $.prompt.submit({ text: `/greybeard:greybeard ${target}` })
    const score = r.overall === null
      ? 'no roast yet. Brave.'
      : `${r.overall}/10 · ${r.critical} critical · ${r.findings} findings · ${r.date}`

    return (
      <Box gap="sm">
        <Text bold>🧔 greybeard</Text>
        <Text dimColor>{r.project} · {score}</Text>
        <Button key="branch" label="Roast branch" onPress={roast('branch')} />
        <Button key="master" label="Roast master" onPress={roast('master')} />
        <Button
          key="dash"
          label="Dashboard"
          onPress={() => void $.process.run(['python3', `${$.plugin.root}/skills/greybeard/roast.py`, 'open'])}
        />
      </Box>
    )
  })
}
