// Keep plugin-qualified skill commands stable when both marketplaces share a skill name.
const ringPages = new Set([
  'ring-driver/swap-planner',
  'ring-driver/liquidity-planner',
  'ring-trading/swap-integration',
]);

function skillArtifact(plugin, skill) {
  return ringPages.has(plugin + '/' + skill) ? 'ring-' + skill : skill;
}

module.exports = { skillArtifact };
