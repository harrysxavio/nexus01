/* Deterministic presentation timing for authored A20 sprite sequences. */
(() => {
  "use strict";
  function frameAt(sequence, durations, elapsed) {
    if (!Array.isArray(sequence) || sequence.length === 0) return null;
    const times = sequence.map((_, index) => {
      const value = Number(durations?.[index]);
      return Number.isFinite(value) && value > 0 ? value : 100;
    });
    const duration = times.reduce((sum, value) => sum + value, 0);
    const time = Math.max(0, Number(elapsed) || 0);
    if (time >= duration) {
      return { frame: sequence[sequence.length - 1], index: sequence.length - 1, done: true, duration };
    }
    let remaining = time;
    for (let index = 0; index < times.length; index++) {
      if (remaining < times[index]) {
        return { frame: sequence[index], index, done: false, duration };
      }
      remaining -= times[index];
    }
    return { frame: sequence[sequence.length - 1], index: sequence.length - 1, done: true, duration };
  }
  function presentsTransientBattle(result) {
    return result?.status !== "replay" && !!result?.event?.battle_event;
  }
  const api = { frameAt, presentsTransientBattle };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.NexusA20Timing = api;
})();
