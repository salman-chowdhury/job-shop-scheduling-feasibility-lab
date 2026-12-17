import test from 'node:test';
import assert from 'node:assert/strict';
import { plan, policies, machines, exportPlan } from './planner.js';

test('60-minute outage changes which tickets are at risk', () => {
  const booked = plan(60, 'fcfs');
  assert.deepEqual(booked.late.map(x => x.job.id), ['B', 'D', 'E']);
  assert.equal(booked.lateMinutes, 90);
  const next = plan(60, 'edd');
  assert.equal(next.onTime, 5);
  assert.deepEqual(next.queue.map(x => x.job.id), ['B', 'D', 'E', 'C', 'A']);
  assert.equal(next.orders[0].ready, 260);
});

test('the last banner finishes exactly on time at 85 minutes, then misses pickup', () => {
  assert.equal(plan(85, 'edd').onTime, 5);
  assert.equal(plan(86, 'edd').lateMinutes, 1);
  assert.equal(plan(90, 'edd').lateMinutes, 5);
  assert.equal(plan(90, 'spt').onTime, 3);
});

test('every rule and minute respects work order, the outage and exclusive machines', () => {
  for (const rule of Object.keys(policies)) {
    for (let delay = 0; delay <= 90; delay++) {
      const result = plan(delay, rule);
      assert.equal(result.orders.length, 5);
      for (const row of result.orders) {
        assert.equal(row.steps.length, machines.length);
        let last = delay;
        for (const [i, step] of row.steps.entries()) {
          assert.equal(step.station, i);
          assert.ok(step.start >= last);
          assert.equal(step.end - step.start, row.job.minutes[i]);
          last = step.end;
        }
        assert.equal(last, row.ready);
      }
      machines.forEach((_, i) => {
        const steps = result.orders.map(row => row.steps[i]).sort((a,b) => a.start-b.start);
        for (let n = 1; n < steps.length; n++) assert.ok(steps[n-1].end <= steps[n].start);
      });
      assert.equal(result.onTime, result.orders.filter(r => r.ready <= r.job.due).length);
    }
  }
});

test('reject invalid delays and unknown policies', () => {
  for (const d of [NaN, -1, 9.5, 91, '0', null]) assert.throws(() => plan(d,'edd'), RangeError);
  assert.throws(() => plan(0,'toString'), RangeError);
});

test('CSV traces both schedules, 15 operations per plan and the correct delay', () => {
  const current = plan(60, 'fcfs');
  assert.throws(() => exportPlan(current, plan(20, 'edd')));
  const lines = exportPlan(current,plan(60,'edd')).trim().split('\r\n');
  assert.equal(lines.length, 31);
  assert.equal(lines.filter(s=>s.startsWith('Fictional,60,Original')).length,15);
  assert.ok(lines.includes('Fictional,60,Comparison,edd,B,Menus,4,10:30,Pack,09:35,09:45,09:45,0'));
});
