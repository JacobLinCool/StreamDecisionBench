/** Shared visual identity for leaderboard figures and animations. */
// Most settings use the published leaderboard label verbatim.
const figureLabels = {
  Perplexity: 'Perplexity Decider 27B',
  GeminiDecision: 'Gemini Decision 1',
  GeminiDecision2: 'Gemini Decision 2',
  LiquidD13Ultra: 'Liquid d1.3 Ultra', LiquidD13: 'Liquid d1.3',
  NemotronDecision: 'Nemotron 3.5 Decision 8B', MicrosoftDecision: 'Microsoft Decision 1.1',
  HaikuLow: 'Claude Haiku 5.5 · low', HaikuNoThink: 'Claude Haiku 5.5 · thinking off',
  Clef: 'Cloudflare Clef', ClefFlash: 'Cloudflare Clef Flash',
  QwenLogits: 'Qwen3.5-4B · direct logits',
  LayaTyped: 'Laya · typed decisions',
  LayaEnglish: 'Laya · English', LayaMultilingual: 'Laya · multilingual',
};

export function figureName({id, label}) {
  if (!Object.hasOwn(colors, id) || typeof label !== 'string' || !label.trim()) {
    throw new Error(`Missing visual identity or leaderboard label: ${id}`);
  }
  return Object.hasOwn(figureLabels, id) ? figureLabels[id] : label;
}

export const colors = {
  Perplexity: '#0E7490',
  Glide: '#059669',
  LunaDecisions: '#C026D3',
  GeminiDecision: '#1E3A8A',
  GeminiDecision2: '#0369A1',
  SubQSnap: '#E11D48',
  LiquidD13Ultra: '#4F46E5', LiquidD13: '#818CF8',
  NemotronDecision: '#7F1D1D', MicrosoftDecision: '#57534E',
  HaikuLow: '#A16207', HaikuNoThink: '#D4A84A',
  Jev: '#0F766E', TerraNone: '#2563EB', Terra: '#6387CA',
  Luna: '#7C3AED', Astra: '#475569', LunaNone: '#A17CC5',
  Clef: '#E27602', ClefFlash: '#D94A21', WityAuto: '#447A95', WityOff: '#7B6040',
  Winnow12B: '#087F8C', WinnowE4B: '#9564A8',
  DecisionKai: '#168875',
  DecisionEos: '#646CC9',
  DecisionSol: '#AB6B28',
  DecisionNox: '#C04774',
  DecisionLux: '#388AB0',
  DecisionVega: '#758A28',
  DJev: '#B45309', Kev: '#CA8A04', KevNine: '#0891B2', KevTwentySeven: '#DC2626', QwenLogits: '#BE185D', Nimble: '#60813B',
  LayaTyped: '#8A9CAF', LayaEnglish: '#64748B', LayaMultilingual: '#334155',
};
