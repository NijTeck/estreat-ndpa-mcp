#!/usr/bin/env node
import readline from 'node:readline'

const ENDPOINT = process.env.ESTREAT_MCP_URL || 'https://mcp.estreat.ng/mcp'

export async function forwardJsonRpc(rawLine, endpoint = ENDPOINT) {
  const trimmed = rawLine.trim()
  if (!trimmed) return null

  const payload = JSON.parse(trimmed)
  const isNotification = payload.id === undefined || payload.id === null

  const res = await fetch(endpoint, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json, text/event-stream',
    },
    body: JSON.stringify(payload),
  })

  if (isNotification && (res.status === 202 || res.status === 204)) return null

  const text = await res.text()
  if (!res.ok) {
    if (isNotification) return null
    return JSON.stringify({
      jsonrpc: '2.0',
      id: payload.id,
      error: { code: -32603, message: `Upstream HTTP ${res.status}` },
    })
  }

  const trimmedBody = text.trim()
  if (!trimmedBody) return null

  const contentType = res.headers.get('content-type') || ''
  if (contentType.includes('text/event-stream')) {
    const dataLine = trimmedBody
      .split(/\r?\n/)
      .find((line) => line.startsWith('data:'))
    return dataLine ? dataLine.slice(5).trim() : null
  }
  return trimmedBody
}

function startStdio() {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
  rl.on('line', async (line) => {
    try {
      const response = await forwardJsonRpc(line)
      if (response) process.stdout.write(response + '\n')
    } catch (err) {
      let id = null
      try {
        id = JSON.parse(line)?.id ?? null
      } catch {}
      if (id !== null) {
        process.stdout.write(
          JSON.stringify({
            jsonrpc: '2.0',
            id,
            error: { code: -32603, message: err instanceof Error ? err.message : String(err) },
          }) + '\n',
        )
      }
    }
  })
}

if (import.meta.url === `file://${process.argv[1]}`) {
  startStdio()
}
