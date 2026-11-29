// Keep UI navigation independent of new model results.
export function transitionCard(current, stage, checked, result) {
  if (!result.card)
    return {
      card: current,
      stage,
      checked: current ? checked : [],
      clarifying: !!current,
      followup: !!current,
      spoken: result.reply,
    };
  const next = result.card;
  const keep = !!current;
  return {
    card: next,
    stage: keep ? stage : 0,
    checked: keep ? checked.filter((step) => next.steps.includes(step)) : [],
    clarifying: false,
    followup: keep,
    spoken: keep
      ? result.reply
      : [next.meaning, next.evidence, next.unknown].filter(Boolean).join(" "),
  };
}
