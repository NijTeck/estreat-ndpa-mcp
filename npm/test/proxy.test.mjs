import test from 'node:test'
import assert from 'node:assert/strict'
import { forwardJsonRpc } from '../bin/estreat-ndpa-mcp.mjs'

test('forwardJsonRpc returns all 5 read-only tools from mcp.estreat.ng', async () => {
  const raw = await forwardJsonRpc(
    JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list' }),
  )
  assert.ok(raw)
  const parsed = JSON.parse(raw)
  assert.equal(parsed.id, 1)
  const names = parsed.result.tools.map((t) => t.name)
  assert.ok(names.includes('get_ndpa_gaid_overview'))
  assert.ok(names.includes('calculate_ndpa_breach_deadline'))
  assert.ok(names.includes('get_gaid_schedule2_checklist'))
  assert.ok(names.includes('check_car_filing_deadline'))
  assert.ok(names.includes('lookup_ndpa_rights_and_lawful_bases'))
})
