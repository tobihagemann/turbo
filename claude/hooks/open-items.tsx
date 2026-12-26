import { atom, read, update } from 'claude-code'
import type { Args, EngineInterface, Frozen, Next, RenderInput } from 'claude-code'
import type { OpenItem } from '../types'
import { ONE_LINE, TOAST } from './shared'

export const OPEN_ITEMS_TOOL = 'mcp__turbo__open-items'
export const RESOLVED_SHOW_MS = 3_000

export const OPEN_ITEMS_RULE = `
## Open Items

- Before ending a turn that leaves something only the user can decide or do, such as a verdict or approval that a skill step ends the turn to wait for, record each item with \`${OPEN_ITEMS_TOOL}\` (\`add\`). Give it a self-contained line as \`text\`. As \`detail\`, give a decision's choices with the recommendation first. For an action, have it say that only the user can take it, what the thing involved is, and why it matters to them, stating only what you checked. Still state the items in the reply. Then reread the reply: anything in it that only the user can decide or do is an item, even under a caveat or a summary heading.
- Before treating an action as one only the user can do, whether recording it, asking for it, or listing it as a step in instructions for them, check whether a tool or skill in this session, or a session running in another repository, can do it or check it read-only, and whether it is already done. When it needs the user's go-ahead, ask them first, whoever would carry it out. Otherwise do it when you can, or ask that session to. An action that stays the user's names what to do and where it happens.
- Do not add an item that is already recorded and still open. Its id is in this conversation's earlier tool results. After a compaction, the \`openItems\` context block holds a snapshot from that compaction. When unsure, \`list\` gives the current set.
- Do not record optional offers ("I could also…"), questions the user settled within the turn, or work that is not this session's, such as a finding a peer session reports about its own repository or leftovers another session's run left on the user's machines; state those in the reply once. Record a question asked through \`AskUserQuestion\` that is still open after its answer, such as one answered with "later" or with a request for clarification.
- When an open item's wording or choices change while it stays open, \`update\` it by id with the new \`text\` or \`detail\`, rather than resolving it and adding it again.
- When a user message settles an item, or makes it moot, \`resolve\` it while acting on it. When \`resolve\` refuses the id, call \`list\` and resolve the item it shows for that question, if any. When a \`resolve\` reply names an item other than the one meant, \`add\` the named item back, then look for the meant one in \`list\`.
`

const MAX_TEXT = 200
const MAX_DETAIL = 1_000
const TEXT_SHAPE = `one line of at most ${MAX_TEXT} characters`
const DETAIL_SHAPE = `one line of at most ${MAX_DETAIL} characters`
const ACTIONS = ['add', 'update', 'resolve', 'list'] as const
const ID_SPACE = 36 ** 4
const RESOLVE_COMMAND = 'turbo:resolve-open-items'
const RESOLVE_HOTKEY = 'r'
const DETAILS_HOTKEY = 'd'
const ELBOW = '  ⎿  '

const openItems = atom({ plugin: 'turbo', key: 'openItems' } as const, [])
const detailsShown = atom({ plugin: 'turbo', key: 'openItemsDetailsShown' } as const, false)

const isAction = (action: unknown): action is (typeof ACTIONS)[number] => ACTIONS.some(known => known === action)

const isValidText = (text: unknown): text is string =>
  typeof text === 'string' && text.trim() !== '' && ONE_LINE.test(text) && text.length <= MAX_TEXT

const isValidDetail = (detail: unknown): detail is string =>
  typeof detail === 'string' && ONE_LINE.test(detail) && detail.length <= MAX_DETAIL

const bareId = (id: string) => id.replace(/^#/, '')

const notOpen = (outcome: string, id: string) =>
  `Nothing ${outcome}: #${id} is not an open item. \`list\` gives the open ones.`

const isOpen = (item: OpenItem) => item.resolvedAt === undefined

const openWithId = (items: readonly OpenItem[], id: string) => items.find(item => isOpen(item) && item.id === id)

const openWithText = (items: readonly OpenItem[], text: string, except?: OpenItem) =>
  items.find(item => item !== except && isOpen(item) && item.text === text)

const hasOpenDetail = (item: OpenItem) => isOpen(item) && item.detail !== undefined

const isExpired = (item: OpenItem, now: number) =>
  item.resolvedAt !== undefined && item.resolvedAt + RESOLVED_SHOW_MS <= now

const unexpired = (items: readonly OpenItem[], now: number) => items.filter(item => !isExpired(item, now))

const drawId = () => Math.floor(Math.random() * ID_SPACE).toString(36).padStart(4, '0')

const freshId = (items: readonly OpenItem[]) => {
  let id = drawId()

  while (items.some(item => item.id === id)) {
    id = drawId()
  }

  return id
}

const listText = (items: readonly OpenItem[]) =>
  items
    .filter(isOpen)
    .map(item => (item.detail === undefined ? `#${item.id} ${item.text}` : `#${item.id} ${item.text}\n  ${item.detail}`))
    .join('\n')

export async function registerOpenItemsTool($: EngineInterface) {
  await $.tool.register({
    name: 'open-items',
    description:
      'Records things only the user can decide or do, for the band above the prompt and for /resolve-open-items. ' +
      '`add` records one, `update` changes an open one’s text or detail by id, `resolve` settles one by id, ' +
      '`list` shows the open ones.',
    inputSchema: {
      type: 'object',
      properties: {
        action: { type: 'string', enum: [...ACTIONS] },
        text: {
          type: 'string',
          description: 'For `add`, and optionally `update`: the one-line, self-contained question or action.',
        },
        detail: {
          type: 'string',
          description:
            'For `add` and `update`, optional, one line. For a decision, the choices with the recommendation first. ' +
            'For an action, what the thing it concerns is, why it matters to the user, and that only they can do it. ' +
            'Add any context.',
        },
        id: { type: 'string', description: "For `update` and `resolve`: the item's id, as `add` or `list` gave it." },
      },
      required: ['action'],
    },
  })
}

export async function answerOpenItems($: EngineInterface, e: Frozen<Args<'tool.call'>>) {
  if (e.agentId !== undefined) {
    return { result: 'No open items for a subagent: the main session records them.' }
  }

  const { action, text, detail, id } = e as { action?: unknown; text?: unknown; detail?: unknown; id?: unknown }

  if (!isAction(action)) {
    const names = new Intl.ListFormat('en', { type: 'disjunction' }).format(ACTIONS.map(name => `\`${name}\``))

    return { result: `Nothing done: pass \`action\` as ${names}.` }
  }

  if (action === 'list') {
    return { result: listText(await read($, openItems)) || 'No open items.' }
  }

  const now = await $.clock.now()

  if (action === 'add') {
    if (!isValidText(text)) {
      return { result: `Nothing recorded: pass \`text\` as ${TEXT_SHAPE}.` }
    }

    if (detail !== undefined && !isValidDetail(detail)) {
      return { result: `Nothing recorded: pass \`detail\` as ${DETAIL_SHAPE}, or leave it out.` }
    }

    let answer = ''

    await update($, openItems, items => {
      const kept = unexpired(items, now)
      const recorded = openWithText(kept, text)

      if (recorded !== undefined) {
        answer = `Already recorded as open item #${recorded.id}: ${text}`

        return kept
      }

      const fresh = freshId(kept)
      answer = `Recorded open item #${fresh}: ${text}`

      return [...kept, { id: fresh, text, ...(detail === undefined ? {} : { detail }) }]
    })

    return { result: answer }
  }

  if (action === 'update') {
    if (typeof id !== 'string') {
      return { result: "Nothing updated: pass the item's id as `id`." }
    }

    if (text === undefined && detail === undefined) {
      return { result: 'Nothing updated: pass a new `text`, a new `detail`, or both.' }
    }

    if (text !== undefined && !isValidText(text)) {
      return { result: `Nothing updated: pass \`text\` as ${TEXT_SHAPE}, or leave it out.` }
    }

    if (detail !== undefined && !isValidDetail(detail)) {
      return { result: `Nothing updated: pass \`detail\` as ${DETAIL_SHAPE}, or leave it out.` }
    }

    const wanted = bareId(id)
    let answer = ''

    await update($, openItems, items => {
      const kept = unexpired(items, now)
      const target = openWithId(kept, wanted)

      if (target === undefined) {
        answer = notOpen('updated', wanted)

        return kept
      }

      if (text !== undefined) {
        const duplicate = openWithText(kept, text, target)

        if (duplicate !== undefined) {
          answer = `Nothing updated: open item #${duplicate.id} already has that text.`

          return kept
        }
      }

      const updated = { ...target, ...(text === undefined ? {} : { text }), ...(detail === undefined ? {} : { detail }) }
      answer = `Updated #${updated.id}: ${updated.text}`

      return kept.map(item => (item === target ? updated : item))
    })

    return { result: answer }
  }

  if (typeof id !== 'string') {
    return { result: "Nothing resolved: pass the item's id as `id`." }
  }

  const wanted = bareId(id)
  let resolved: OpenItem | undefined

  await update($, openItems, items => {
    const kept = unexpired(items, now)
    resolved = openWithId(kept, wanted)

    return kept.map(item => (item === resolved ? { ...item, resolvedAt: now } : item))
  })

  if (resolved === undefined) {
    return { result: notOpen('resolved', wanted) }
  }

  $.clock.after(RESOLVED_SHOW_MS, () => $.ui.invalidate('ui.render'))

  return { result: `Resolved #${resolved.id}: ${resolved.text}` }
}

export async function clearOpenItems($: EngineInterface) {
  await update($, openItems, () => [])
}

export async function addOpenItemsContext(
  $: EngineInterface,
  e: Frozen<Args<'prompt.context'>>,
  next: Next<'prompt.context'>,
) {
  const result = await next(e)
  const list = listText(await read($, openItems))

  if (list === '') {
    return result
  }

  const text =
    'These items waited on the user in the main session as of the last compaction. ' +
    `Only the main session resolves them, through the \`${OPEN_ITEMS_TOOL}\` tool. Its \`list\` action gives the current set.\n\n` +
    list.replaceAll('<', '‹')

  return { ...result, blocks: [...result.blocks, { name: 'openItems', text }] }
}

export async function renderOpenItems(
  $: EngineInterface,
  e: Frozen<RenderInput<'AbovePrompt'>>,
  next: Next<'ui.render', RenderInput<'AbovePrompt'>>,
) {
  if (e.props.hasSurvey) {
    return next(e)
  }

  const items = unexpired(await read($, openItems), await $.clock.now())

  if (items.length === 0) {
    return next(e)
  }

  const { Box, Button, Text } = $.ui.resolve(e)
  const resolvable = !e.props.isWorking && items.some(isOpen)
  const expandable = items.some(hasOpenDetail)
  const expanded = expandable && (await read($, detailsShown))
  const hotkeys = [...(resolvable ? [RESOLVE_HOTKEY] : []), ...(expandable ? [DETAILS_HOTKEY] : [])]

  return (
    <Box flexDirection="column">
      <Box>
        <Text bold>⏺ Open items </Text>
        <Box columnGap={1}>
          {resolvable ? (
            <Button key="resolve" label="Resolve" hotkey={RESOLVE_HOTKEY} onPress={() => runResolve($)} />
          ) : null}
          {expandable ? (
            <Button
              key="details"
              label={expanded ? 'Hide details' : 'Show details'}
              hotkey={DETAILS_HOTKEY}
              onPress={() => update($, detailsShown, shown => !shown)}
            />
          ) : null}
        </Box>
        {hotkeys.length > 0 && e.surface === 'terminal' ? (
          <Text dimColor>{` (ctrl+x tab, then ${hotkeys.join(' or ')})`}</Text>
        ) : null}
      </Box>
      {items.map((item, index) => {
        const resolved = !isOpen(item)

        return (
          <Box key={item.id}>
            <Text dimColor>{index === 0 ? ELBOW : ' '.repeat(ELBOW.length)}</Text>
            <Text dimColor={resolved}>{resolved ? '✓ ' : '☐ '}</Text>
            <Box flexDirection="column">
              <Text wrap={expanded ? 'wrap' : 'truncate-end'} dimColor={resolved} strikethrough={resolved}>
                {item.text}
              </Text>
              {expanded && hasOpenDetail(item) ? <Text dimColor>{item.detail}</Text> : null}
            </Box>
          </Box>
        )
      })}
    </Box>
  )
}

async function runResolve($: EngineInterface) {
  try {
    await $.command.run({ command: RESOLVE_COMMAND })
  } catch {
    $.ui.toast(`/${RESOLVE_COMMAND} did not start. Run it yourself.`, TOAST)
  }
}
