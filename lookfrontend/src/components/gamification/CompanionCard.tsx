import { motion } from 'framer-motion'
import type { CompanionCatalogItem, CompanionType } from '../../types/api'

export function CompanionCard({
  companion,
  selected,
  onSelect,
}: {
  companion: CompanionCatalogItem
  selected: boolean
  onSelect: (type: CompanionType) => void
}) {
  return (
    <motion.button
      type="button"
      onClick={() => onSelect(companion.companion_type)}
      whileHover={{ scale: 1.03 }}
      whileTap={{ scale: 0.98 }}
      className={`flex flex-col items-center gap-2 rounded-2xl border-2 p-4 text-center transition-colors ${
        selected ? 'border-brand-600 bg-brand-50' : 'border-slate-200 bg-white hover:border-brand-300'
      }`}
    >
      <span className="text-4xl">{companion.avatar}</span>
      <span className="font-semibold text-slate-900">{companion.name}</span>
      <span className="text-xs text-slate-500 capitalize">{companion.companion_type.replace('_', ' ')}</span>
      <p className="text-xs text-slate-600">{companion.greeting}</p>
    </motion.button>
  )
}
