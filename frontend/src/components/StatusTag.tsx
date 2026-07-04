import { Tag } from '@carbon/react'
import type { TagProps } from '@carbon/react'

type TagColor = NonNullable<TagProps<'span'>['type']>

/**
 * Renders a status string as a Carbon Tag, colored per an entity-specific map.
 * Each entity's status vocabulary/colors differ (see per-entity COLOR maps) —
 * mirrors the bespoke if/elif badge-color chains in the old Jinja templates.
 */
export default function StatusTag({
  status,
  colorMap,
  fallback = 'gray',
}: {
  status: string
  colorMap: Record<string, TagColor>
  fallback?: TagColor
}) {
  return <Tag type={colorMap[status] ?? fallback}>{status}</Tag>
}
