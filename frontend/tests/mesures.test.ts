import { expect, test } from 'vitest'
import { trackFreshness } from '../src/domain/measures'

test('signale un relevé figé malgré des réponses API et retrouve un état frais au relevé suivant', () => {
  const first = trackFreshness(null, 'mission-01', 1000)
  expect(first.stale).toBe(false)
  expect(trackFreshness(first.sample, 'mission-01', 20_999).stale).toBe(false)
  expect(trackFreshness(first.sample, 'mission-01', 21_000).stale).toBe(true)
  expect(trackFreshness(first.sample, 'mission-02', 21_000).stale).toBe(false)
})
